"""
Rachas de LaLiga: cuanto lleva cada equipo sin ganar, ganando, sin marcar...

Solo cuenta partidos de esta Liga, en el orden en que se jugaron.
"""

from collections import defaultdict, namedtuple
from datetime import datetime
from math import log
from zoneinfo import ZoneInfo

from equipos import con_articulo

Partido = namedtuple("Partido", "casa fuera goles favor contra fecha")
Racha = namedtuple("Racha", "equipo tipo partidos completa")   # completa: toda la Liga

# tipo: (la cumple, probabilidad de cumplirla en un partido, desde cuantos llama la atencion)
TIPOS = {
    "sin ganar": (lambda f, c: f <= c, 0.63, 6),
    "ganando": (lambda f, c: f > c, 0.37, 4),
    "sin perder": (lambda f, c: f >= c, 0.63, 8),
    "perdiendo": (lambda f, c: f < c, 0.37, 4),
    "sin marcar": (lambda f, c: f == 0, 0.27, 3),
    "sin encajar": (lambda f, c: c == 0, 0.27, 3),
}
# A igualdad de rareza, primero la que conoce mas gente.
GRANDES = {"Real Madrid CF": 1.25, "FC Barcelona": 1.25, "Club Atlético de Madrid": 1.1}
MARCA = "Rachas tras la jornada"
TODA_LA_LIGA = 1.3                  # no haber ganado ni uno llama mas que ganar ocho seguidos
DESCANSO = 3                        # Reels que tarda un equipo en volver a ser protagonista


def historial(partidos):
    """{equipo: [sus partidos ya jugados, del primero al ultimo]}"""
    h = defaultdict(list)
    for m in sorted(partidos, key=lambda m: m["utcDate"]):
        if m["status"] not in ("FINISHED", "AWARDED"):
            continue
        a, b = m["homeTeam"]["name"], m["awayTeam"]["name"]
        g = m["score"]["fullTime"]["home"], m["score"]["fullTime"]["away"]
        f = datetime.fromisoformat(m["utcDate"].replace("Z", "+00:00")).astimezone(
            ZoneInfo("Europe/Madrid"))
        h[a].append(Partido(a, b, g, g[0], g[1], f))
        h[b].append(Partido(a, b, g, g[1], g[0], f))
    return h


def _racha(jugados, tipo):
    cumple, n = TIPOS[tipo][0], 0
    while n < len(jugados) and cumple(jugados[-1 - n].favor, jugados[-1 - n].contra):
        n += 1
    return n


def llamativas(partidos):
    """Las que llaman la atencion, de la mas rara a la menos. Una por equipo."""
    lista = []
    for equipo, jugados in historial(partidos).items():
        suyas = []
        for tipo, (_, p, minimo) in TIPOS.items():
            n = _racha(jugados, tipo)
            if n >= minimo:
                completa = n == len(jugados)
                peso = GRANDES.get(equipo, 1) * (TODA_LA_LIGA if completa else 1)
                suyas.append((-n * log(p) * peso, Racha(equipo, tipo, jugados[-n:], completa)))
        if suyas:
            lista.append(max(suyas, key=lambda x: x[0]))
    return [r for _, r in sorted(lista, key=lambda x: -x[0])]


def elegir(partidos, jornada, publicados=()):
    """
    La protagonista: la mas rara de un equipo que no haya salido hace poco, o None.
    Solo mira los Reels de jornadas anteriores: repetido para la misma jornada, da
    lo mismo y se reconoce como ya publicado.
    """
    numero = lambda p: int(p[len(MARCA):].split(":")[0])
    previos = sorted((p for p in publicados if p.startswith(MARCA) and numero(p) < jornada),
                     key=numero)[-DESCANSO:]
    for r in llamativas(partidos):
        if not any(f": {con_articulo(r.equipo)}, " in p for p in previos):
            return r
    return None


def marca(r, jornada):
    """Texto del pie que identifica este Reel: sirve para no repetirlo."""
    return f"{MARCA} {jornada}: {con_articulo(r.equipo)}, {r.tipo}"


def forma(partidos, tabla, n=5):
    """[(equipo, 'GGEPG' del mas antiguo al ultimo, puntos)], del que mejor llega al peor."""
    puesto = {f["team"]["name"]: f["position"] for f in tabla}
    filas = []
    for equipo, jugados in historial(partidos).items():
        u = jugados[-n:]
        letras = "".join("G" if p.favor > p.contra else "E" if p.favor == p.contra else "P"
                         for p in u)
        puntos = 3 * letras.count("G") + letras.count("E")
        orden = (-puntos, sum(p.contra - p.favor for p in u), -sum(p.favor for p in u),
                 puesto[equipo])
        filas.append((orden, equipo, letras, puntos))
    return [f[1:] for f in sorted(filas)]
