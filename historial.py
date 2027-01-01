"""
Cuentas pendientes: cuanto lleva un equipo sin ganarle a otro en Liga.

Los partidos desde 1993 salen de datos/historial.json (lo hace historial_datos.py
cada verano); los de esta temporada, de la API. Son solo de Primera, asi que se
descarta cualquier racha durante la que los dos pudieron cruzarse en Segunda: la
aficion se acuerda y aqui no constaria.
"""

import json
from collections import namedtuple
from datetime import date, datetime, time, timedelta
from functools import lru_cache
from math import log
from pathlib import Path
from zoneinfo import ZoneInfo

from equipos import get_equipo, popular
from rachas import GRANDES, Partido

MADRID = ZoneInfo("Europe/Madrid")
MARCA = "Cuenta pendiente del"
# campo: '' (en cualquiera), 'fuera' (en casa del rival) o 'casa' (en la suya)
# ultima: su ultima victoria, o None si nunca le ha ganado
Cuenta = namedtuple("Cuenta", "equipo rival campo partidos ultima")

# campo: (probabilidad de no ganar un partido cualquiera, desde cuantos llama la atencion)
CAMPOS = {"": (0.63, 8), "fuera": (0.73, 7), "casa": (0.53, 6)}
ANOS = 5                            # menos que esto sin ganar no es una cuenta pendiente
INTERES = 6                         # por debajo, mejor no publicar nada ese dia
MARGEN = timedelta(hours=2, minutes=30)     # como muy tarde, antes del partido
DESCANSO = 4                        # Reels que tarda un equipo en volver a ser protagonista
DERBIS = {frozenset(x) for x in (
    ("ESP", "BAR"), ("RMA", "ATM"), ("RMA", "BAR"), ("SEV", "BET"), ("ATH", "RSO"),
    ("CEL", "DEP"), ("VAL", "LEV"), ("RAY", "ATM"), ("RAY", "RMA"), ("GET", "RMA"),
    ("VIL", "VAL"), ("ALA", "ATH"), ("OSA", "ATH"), ("BAR", "ATM"))}


@lru_cache(maxsize=1)
def _datos():
    return json.loads((Path(__file__).parent / "datos/historial.json").read_text(encoding="utf-8"))


def _temporada(dia):
    return dia.year if dia.month >= 7 else dia.year - 1


def _kickoff(m):
    return datetime.fromisoformat(m["utcDate"].replace("Z", "+00:00")).astimezone(MADRID)


def entre(a, b, partidos):
    """Todos los partidos de Liga entre los dos, del primero al ultimo: (dia, casa, fuera, g, g)."""
    d = _datos()
    try:
        i, j = d["equipos"].index(a), d["equipos"].index(b)
    except ValueError:
        return None                 # un recien ascendido que no esta en el fichero
    jugados = [(date.fromisoformat(f), d["equipos"][h], d["equipos"][v], g, c)
               for f, h, v, g, c in d["partidos"] if {h, v} == {i, j}]
    for m in partidos:
        if {m["homeTeam"]["name"], m["awayTeam"]["name"]} == {a, b} and \
                m["status"] in ("FINISHED", "AWARDED"):
            g = m["score"]["fullTime"]
            jugados.append((_kickoff(m).date(), m["homeTeam"]["name"], m["awayTeam"]["name"],
                            g["home"], g["away"]))
    return sorted(jugados)


def _en_segunda(a, b, desde, hoy):
    """Si en alguna temporada de la racha faltaban los dos de Primera, pudieron cruzarse abajo."""
    d = _datos()
    return any(t not in d["primera"][a] and t not in d["primera"][b]
               for t in range(_temporada(desde), d["hasta"] + 1))


def _mira(equipo, p):
    dia, casa, fuera, g, c = p
    return Partido(casa, fuera, (g, c), *((g, c) if casa == equipo else (c, g)), dia)


def cuentas(local, visitante, partidos, hoy):
    """[(interes, Cuenta)] de un partido, de la que mas llama a la que menos."""
    todos = entre(local, visitante, partidos)
    if todos is None:
        return []
    d, lista = _datos(), []
    previos = {tuple(x) for x in d["previos"]}
    i, j = d["equipos"].index(local), d["equipos"].index(visitante)
    aqui = [p for p in todos if p[1] == local]
    for equipo, rival, suyo in ((visitante, local, "fuera"), (local, visitante, "casa")):
        for campo, jugados in (("", todos), (suyo, aqui)):
            racha, ultima = [], None
            for p in reversed(jugados):
                p = _mira(equipo, p)
                if p.favor > p.contra:
                    ultima = p
                    break
                racha.insert(0, p)
            p_no, minimo = CAMPOS[campo]
            if len(racha) < minimo:
                continue
            antes = (i, j) in previos or (not campo and (j, i) in previos)
            if ultima is None and antes:
                continue            # se vieron antes de 1993: no se sabe si llego a ganar
            desde = ultima.fecha if ultima else racha[0].fecha
            anos = (hoy - desde).days / 365.25
            if anos < ANOS or _en_segunda(local, visitante, desde, hoy):
                continue
            derbi = frozenset(get_equipo(x)["abrev"] for x in (local, visitante)) in DERBIS
            interes = (-len(racha) * log(p_no) * (1 + min(anos, 20) / 20) * (2 if derbi else 1)
                       * max(GRANDES.get(local, 1), GRANDES.get(visitante, 1))
                       * (1.3 if ultima is None else 1))
            if interes >= INTERES:
                lista.append((interes, Cuenta(equipo, rival, campo, racha, ultima)))
    return sorted(lista, key=lambda x: -x[0])


def marca(c, hoy):
    """Texto del pie que identifica este Reel: sirve para no publicar dos el mismo dia."""
    return f"{MARCA} {hoy:%d/%m/%Y}: {popular(c.equipo)[1]}-{popular(c.rival)[1]}"


def _dia(texto):
    return datetime.strptime(texto[len(MARCA) + 1:].split(":")[0], "%d/%m/%Y").date()


def elegir(partidos, publicados, ahora):
    """
    (Cuenta, partido de hoy) con la que mas llama la atencion, o None. Solo partidos
    de hoy a los que aun les quede un rato. Repetido el mismo dia, da lo mismo.
    """
    local = ahora.astimezone(MADRID)
    previos = sorted((p for p in publicados if p.startswith(MARCA) and _dia(p) < local.date()),
                     key=_dia)[-DESCANSO:]
    candidatas = []
    for m in partidos:
        if m["status"] not in ("SCHEDULED", "TIMED"):
            continue
        k = _kickoff(m)
        if k.date() != local.date() or k - local < MARGEN or k.time() == time(0, 0):
            continue
        for interes, c in cuentas(m["homeTeam"]["name"], m["awayTeam"]["name"], partidos, local.date()):
            if not any(p.split(": ")[1].startswith(popular(c.equipo)[1] + "-") for p in previos):
                candidatas.append((interes, c, m))
    if not candidatas:
        return None
    _, c, m = max(candidatas, key=lambda x: x[0])
    return c, m
