"""
Que se juega cada equipo en la proxima jornada.

Para cada equipo calcula el mejor y el peor puesto con el que puede acabar la
jornada, y a partir de ahi quien pelea por el liderato, por los puestos de
Champions (1 a 4), por no caer a descenso (18 a 20) y por Europa (1 a 6).

Prueba todas las combinaciones de resultados. Desempate a puntos, segun LaLiga:
  1. Miniliga entre los empatados (puntos y luego goles), pero solo si ya se
     han jugado todos los partidos entre ellos.
  2. Diferencia de goles general.
Cuando el orden depende de cuantos goles se marquen, se toma el caso mas
favorable para el mejor puesto y el mas desfavorable para el peor.
"""

from collections import defaultdict
from datetime import datetime, timedelta, timezone
from itertools import combinations

import numpy as np

PUNTOS = {"G": 3, "E": 1, "P": 0}
CONTRARIO = {"G": "P", "E": "E", "P": "G"}
OPCIONES = (("G", "P"), ("E", "E"), ("P", "G"))
GOLEADA = 10 ** 6                   # un margen tan grande como haga falta
MARGENES = tuple(range(1, 61)) + (GOLEADA,)

ZONAS = {"liderato": (1, 1), "champions": (1, 4), "descenso": (18, 20), "europa": (1, 6)}
PENDIENTE = ("SCHEDULED", "TIMED")
MIN_PARTIDOS = 6                    # menos que eso no es una jornada, es un adelanto
DIAS_JORNADA = 5


class JornadaRara(Exception):
    """La jornada no permite un calculo limpio. Mejor no publicar que equivocarse."""


def _hora(m):
    return datetime.fromisoformat(m["utcDate"].replace("Z", "+00:00"))


def proxima_jornada(partidos, ahora=None):
    """Numero de la proxima jornada y sus partidos por jugar, en orden."""
    ahora = ahora or datetime.now(timezone.utc)
    por_jornada = defaultdict(list)
    for m in partidos:
        if m["status"] in PENDIENTE and _hora(m) > ahora and m.get("matchday"):
            por_jornada[m["matchday"]].append(m)
    candidatas = [(min(map(_hora, ms)), j) for j, ms in por_jornada.items()
                  if len(ms) >= MIN_PARTIDOS]
    if not candidatas:
        raise JornadaRara("No hay ninguna jornada completa por delante")
    inicio, j = min(candidatas)
    ms = sorted((m for m in por_jornada[j]
                 if _hora(m) <= inicio + timedelta(days=DIAS_JORNADA)), key=_hora)
    fin = _hora(ms[-1])

    # Si ya se ha jugado algo de esta jornada hace poco, las cuentas ya no son "antes de".
    if any(m.get("matchday") == j and m not in ms
           and ahora - timedelta(days=DIAS_JORNADA) < _hora(m) <= ahora for m in partidos):
        raise JornadaRara(f"La jornada {j} ya ha empezado")

    # Un aplazado de otra jornada metido en medio cambiaria las cuentas.
    ajenos = [m for m in partidos if m["status"] in PENDIENTE and m not in ms
              and ahora < _hora(m) <= fin + timedelta(hours=3)]
    if ajenos:
        raise JornadaRara(f"Hay {len(ajenos)} partido(s) de otra jornada antes de que acabe la {j}")
    sin_acabar = [m for m in partidos if m["status"] in ("IN_PLAY", "PAUSED")]
    if sin_acabar:
        raise JornadaRara("Hay partidos en juego ahora mismo")
    return j, ms


def comprobar(tabla, partidos):
    """
    La API a veces devuelve la tabla o los partidos a medio actualizar. Si los
    jugados de la tabla no son los que constan como terminados, no hay cuentas.
    """
    jugados = defaultdict(int)
    for m in partidos:
        if m["status"] in ("FINISHED", "AWARDED"):
            jugados[m["homeTeam"]["name"]] += 1
            jugados[m["awayTeam"]["name"]] += 1
    mal = [f["team"]["name"] for f in tabla if f["playedGames"] != jugados[f["team"]["name"]]]
    if len(tabla) != 20 or mal:
        raise JornadaRara(f"La tabla y los resultados no cuadran: {mal or len(tabla)}")


class Jornada:
    def __init__(self, tabla, partidos, ahora=None):
        self.numero, self.partidos = proxima_jornada(partidos, ahora)
        self.inicio, self.fin = _hora(self.partidos[0]), _hora(self.partidos[-1])
        self.equipos = [f["team"]["name"] for f in tabla]
        self.corto = {f["team"]["name"]: f["team"].get("shortName") or f["team"]["name"]
                      for f in tabla}
        self.puntos = {f["team"]["name"]: f["points"] for f in tabla}
        self.goles = {f["team"]["name"]: f["goalsFor"] - f["goalsAgainst"] for f in tabla}
        self.puesto = {f["team"]["name"]: f["position"] for f in tabla}

        self.rival, self.casa = {}, {}
        for m in self.partidos:
            h, a = m["homeTeam"]["name"], m["awayTeam"]["name"]
            for x in (h, a):
                if x not in self.puntos:
                    raise JornadaRara(f"{x} no esta en la clasificacion")
                if x in self.rival:
                    raise JornadaRara(f"{x} juega dos veces en la jornada {self.numero}")
            self.rival[h], self.rival[a] = a, h
            self.casa[h], self.casa[a] = True, False
        self.parejas = [(m["homeTeam"]["name"], m["awayTeam"]["name"]) for m in self.partidos]

        # Partidos ya jugados entre cada pareja, para el cara a cara.
        self.previos = defaultdict(list)
        for m in partidos:
            g = m["score"]["fullTime"]
            if m["status"] == "FINISHED" and g["home"] is not None:
                h, a = m["homeTeam"]["name"], m["awayTeam"]["name"]
                self.previos[frozenset((h, a))].append((h, a, g["home"], g["away"]))

        self.extremos = {t: self._extremos(t) for t in self.equipos}

    # --- Desempates -------------------------------------------------------
    def _en_grupo(self, t, grupo, res, peor):
        """
        Cuantos de los empatados a puntos con t acaban por delante de el, en el
        caso mas favorable para t (peor=False) o en el mas desfavorable.
        res es el resultado de cada uno en esta jornada, o None si no juega.
        """
        todos = [t] + grupo
        parejas = list(combinations(todos, 2))
        cruce = {frozenset(p) for p in parejas if self.rival.get(p[0]) == p[1]}
        miniliga = all(len(self.previos.get(frozenset(p), ())) + (frozenset(p) in cruce) == 2
                       for p in parejas)
        pts, dif = dict.fromkeys(todos, 0), dict.fromkeys(todos, 0)
        if miniliga:
            for p in parejas:
                for h, a, gh, ga in self.previos.get(frozenset(p), ()):
                    dif[h] += gh - ga
                    dif[a] += ga - gh
                    pts[h] += PUNTOS["G" if gh > ga else "E" if gh == ga else "P"]
                    pts[a] += PUNTOS["G" if ga > gh else "E" if gh == ga else "P"]
                if frozenset(p) in cruce:
                    for x in p:
                        pts[x] += PUNTOS[res[x]]

        def margen(x, alto):
            """Diferencia de goles de x en esta jornada, la mayor o la menor posible."""
            return {"G": GOLEADA if alto else 1, "P": -1 if alto else -GOLEADA}.get(res[x], 0)

        def clave(x, m):
            dentro = miniliga and frozenset((x, self.rival.get(x))) in cruce
            return pts[x], dif[x] + (m if dentro else 0), self.goles[x] + m

        mia = clave(t, margen(t, alto=not peor))
        gana = (lambda k: k >= mia) if peor else (lambda k: k > mia)
        total, vistos = 0, set()
        for r in grupo:
            if r in vistos:
                continue
            otro = self.rival.get(r)
            if otro in grupo and res[r] != "E":
                # Juegan entre ellos: el margen de uno es el del otro cambiado de signo.
                vistos |= {r, otro}
                signo = 1 if res[r] == "G" else -1
                casos = [gana(clave(r, signo * m)) + gana(clave(otro, -signo * m))
                         for m in MARGENES]
                total += max(casos) if peor else min(casos)
            else:
                total += gana(clave(r, margen(r, alto=peor)))
        return total

    # --- Mejor y peor puesto ----------------------------------------------
    def _puesto_limite(self, t, peor, fijos):
        """
        Puesto de t en el caso mas favorable o mas desfavorable, probando todos
        los resultados de los demas. fijos obliga alguno: {equipo: 'G'|'E'|'P'}.
        """
        res_t = fijos.get(t) or (("P" if peor else "G") if t in self.rival else None)
        pts_t = self.puntos[t] + (PUNTOS[res_t] if res_t else 0)
        finales = {r: self.puntos[r] for r in self.equipos if r != t}   # numero o vector
        ajenos = [p for p in self.parejas if t not in p]
        if res_t:
            finales[self.rival[t]] += PUNTOS[CONTRARIO[res_t]]
        opciones = []
        for a, b in ajenos:
            opciones.append(((fijos[a], CONTRARIO[fijos[a]]),) if a in fijos else
                            ((CONTRARIO[fijos[b]], fijos[b]),) if b in fijos else OPCIONES)
        casos = np.indices([len(o) for o in opciones]).reshape(len(ajenos), -1)
        for (a, b), ops, caso in zip(ajenos, opciones, casos):
            finales[a] = finales[a] + np.array([PUNTOS[x] for x, _ in ops])[caso]
            finales[b] = finales[b] + np.array([PUNTOS[y] for _, y in ops])[caso]

        delante = np.zeros(casos.shape[1], dtype=np.int64)
        empatados = np.zeros(casos.shape[1], dtype=np.int64)
        for k, (r, p) in enumerate(finales.items()):
            delante += p > pts_t
            empatados |= (np.asarray(p) == pts_t).astype(np.int64) << k

        # Quien empata con t ya dice que resultado ha hecho: solo hay uno que le lleve ahi.
        nombres = list(finales)
        inverso = {v: k for k, v in PUNTOS.items()}
        for mascara in np.unique(empatados):
            grupo = [r for k, r in enumerate(nombres) if mascara >> k & 1]
            if grupo:
                res = {r: inverso[pts_t - self.puntos[r]] if r in self.rival else None
                       for r in grupo}
                res[t] = res_t
                delante[empatados == mascara] += self._en_grupo(t, grupo, res, peor)
        return 1 + int(delante.max() if peor else delante.min())

    def _extremos(self, t, fijos=None):
        fijos = fijos or {}
        return (self._puesto_limite(t, False, fijos), self._puesto_limite(t, True, fijos))

    # --- Que hay en juego -------------------------------------------------
    def pelea(self, zona):
        """
        Quien puede entrar en la zona sin tenerlo seguro, y cuantas plazas
        quedan. None si esta todo decidido.
        """
        desde, hasta = ZONAS[zona]
        arriba = desde == 1
        seguros, posibles = [], []
        for t in self.equipos:
            mejor, peor = self.extremos[t]
            if (peor <= hasta) if arriba else (mejor >= desde):
                seguros.append(t)
            elif (mejor <= hasta) if arriba else (peor >= desde):
                posibles.append(t)
        plazas = hasta - desde + 1 - len(seguros)
        if plazas <= 0 or len(posibles) <= plazas:
            return None
        posibles.sort(key=lambda t: self.puesto[t])
        return {"zona": zona, "equipos": posibles, "plazas": plazas, "seguros": seguros}

    def rejilla(self, a, b, zona):
        """
        Duelo por una plaza entre a y b: para cada par de resultados, quien se
        la queda. {(resultado de a, resultado de b): a | b | None}. None es que
        depende de los goles o de otros partidos.
        """
        desde, hasta = ZONAS[zona]
        def dentro(t, fijos):
            mejor, peor = self._extremos(t, fijos)
            return peor <= hasta if desde == 1 else mejor >= desde
        celdas = {}
        for ra in "GEP":
            for rb in ((CONTRARIO[ra],) if self.rival.get(a) == b else "GEP"):
                fijos = {t: r for t, r in ((a, ra), (b, rb)) if t in self.rival}
                celdas[ra, rb] = (a if dentro(a, fijos) else b if dentro(b, fijos) else None)
        return celdas

    def inmoviles(self):
        """Equipos que acaban la jornada en el mismo puesto pase lo que pase."""
        return [t for t in self.equipos
                if self.extremos[t][0] == self.extremos[t][1] == self.puesto[t]]
