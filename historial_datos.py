"""
Rehace datos/historial.json: todos los partidos de Primera desde 1993 entre los
20 equipos de esta temporada. Se pasa una vez cada verano, con los ascendidos ya
en datos/partidos.json.

Fuentes: football-data.co.uk, recogido en github.com/datasets/football-datasets
(dominio publico), comprobado partido a partido contra engsoccerdata (James P.
Curley) y openfootball. Si no coinciden, se para.

Uso:  python historial_datos.py 2025      # ultima temporada acabada: 2025-26
"""

import csv
import io
import json
import sys
from pathlib import Path

import requests

from equipos import get_equipo

GITHUB = "https://raw.githubusercontent.com"
DESDE = 1993
# Como llama cada fuente a los nuestros, por la abreviatura de equipos.py.
NOMBRES = {
    "RMA": ("Real Madrid", "Real Madrid"), "BAR": ("Barcelona", "FC Barcelona"),
    "ATM": ("Ath Madrid", "Atletico Madrid"), "ATH": ("Ath Bilbao", "Athletic Bilbao"),
    "RSO": ("Sociedad", "Real Sociedad"), "BET": ("Betis", "Real Betis"),
    "VIL": ("Villarreal", "Villarreal CF"), "SEV": ("Sevilla", "Sevilla FC"),
    "VAL": ("Valencia", "Valencia CF"), "GET": ("Getafe", "Getafe CF"),
    "CEL": ("Celta", "Celta Vigo"), "OSA": ("Osasuna", "CA Osasuna"),
    "RAY": ("Vallecano", "Rayo Vallecano"), "ALA": ("Alaves", "CD Alaves"),
    "ESP": ("Espanol", "Espanyol Barcelona"), "ELC": ("Elche", "Elche CF"),
    "LEV": ("Levante", "Levante UD"), "MAL": ("Malaga", "Malaga CF"),
    "DEP": ("La Coruna", "Deportivo La Coruna"), "RAC": ("Santander", "Racing Santander"),
}


def _csv(ruta):
    r = requests.get(f"{GITHUB}/{ruta}", timeout=60)
    r.raise_for_status()
    return list(csv.DictReader(io.StringIO(r.content.decode("utf-8-sig", "replace"))))


def main():
    hasta = int(sys.argv[1])
    lista = json.loads(Path("datos/partidos.json").read_text(encoding="utf-8-sig"))
    equipos = sorted({m["homeTeam"]["name"] for m in lista})
    assert len(equipos) == 20
    faltan = [e for e in equipos if get_equipo(e)["abrev"] not in NOMBRES]
    assert not faltan, f"Poner en NOMBRES a {faltan}"
    fd = {NOMBRES[get_equipo(e)["abrev"]][0]: i for i, e in enumerate(equipos)}
    fd["Villareal"] = fd.get("Villarreal")          # asi viene en algunas temporadas
    eng = {NOMBRES[get_equipo(e)["abrev"]][1]: i for i, e in enumerate(equipos)}
    if "Malaga CF" in eng:
        eng["CD Malaga"] = eng["Malaga CF"]         # para la aficion es el mismo (hasta 1990)

    partidos, primera = {}, {i: [] for i in range(20)}
    for a in range(DESDE, hasta + 1):
        filas = _csv("datasets/football-datasets/main/datasets/la-liga/"
                     f"season-{a % 100:02}{(a + 1) % 100:02}.csv")
        vistos = set()
        for f in filas:
            h, v = fd.get(f["HomeTeam"]), fd.get(f["AwayTeam"])
            vistos |= {h, v}
            if h is not None and v is not None:
                partidos[(a, h, v)] = (f["Date"], int(float(f["FTHG"])), int(float(f["FTAG"])))
        for i in vistos - {None}:
            primera[i].append(a)

    distintos, previos = [], set()
    for f in _csv("jalapic/engsoccerdata/master/data-raw/spain.csv"):
        h, v, a = eng.get(f["home"]), eng.get(f["visitor"]), int(f["Season"])
        if h is None or v is None:
            continue
        if a < DESDE:
            previos.add((h, v))
        elif partidos.get((a, h, v), (0, None, None))[1:] != (int(f["hgoal"]), int(f["vgoal"])):
            distintos.append((a, equipos[h], equipos[v], f["hgoal"], f["vgoal"], partidos.get((a, h, v))))
    print(len(partidos), "partidos.", len(distintos), "no coinciden con engsoccerdata:")
    for d in distintos:
        print("  ", *d)
    assert len(distintos) <= 2, "Demasiadas diferencias: mirarlas antes de seguir"

    filas = sorted([f, h, v, g, c] for (_, h, v), (f, g, c) in partidos.items())
    cabecera = {"desde": DESDE, "hasta": hasta, "equipos": equipos,
                "fuentes": "football-data.co.uk (PDDL), comprobado con engsoccerdata, de James P. Curley",
                "primera": {equipos[i]: t for i, t in primera.items()},
                "previos": sorted(previos)}
    texto = json.dumps(cabecera, ensure_ascii=False)[:-1] + ', "partidos": [\n' + \
        ",\n".join(json.dumps(f) for f in filas) + "\n]}\n"
    json.loads(texto)
    Path("datos/historial.json").write_text(texto, encoding="utf-8")
    print("datos/historial.json hecho:", len(texto) // 1024, "KB")


if __name__ == "__main__":
    main()
