"""
Segunda fuente de resultados. Entra sola cuando football-data.org lleva diez
minutos sin responder (el 28-12-2026 estuvo fallando a ratos toda la manana).

El marcador sale de ESPN y el identificador, de datos/partidos.json: es el mismo
de football-data, el que se apunta al publicar. Con otro, al volver football-data
se repetirian todas las Stories.

La lista vale para toda la temporada. Para rehacerla: python respaldo.py
(en GitHub: Chequeo Autogoal, marcando "lista").
"""

import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import requests

from partidos import _normalizar_nombre_espn

LISTA = Path("datos/partidos.json")
ESPN = "https://site.api.espn.com/apis/site/v2/sports/soccer/esp.1/scoreboard"
# Por si ESPN da un final antes de tiempo: ningun partido acaba antes de esto.
DURACION_MINIMA = timedelta(minutes=105)


def _clave(local, visitante):
    return _normalizar_nombre_espn(local), _normalizar_nombre_espn(visitante)


def partidos_por_rango(fecha_desde, fecha_hasta, ahora=None):
    """Lo mismo que api_client.get_partidos_por_rango, sin football-data."""
    dia, fin = date.fromisoformat(fecha_desde), date.fromisoformat(fecha_hasta)
    dias = [str(dia + timedelta(days=n)) for n in range((fin - dia).days + 1)]
    return _partidos(dias, ahora)


def _partidos(dias, ahora=None):
    ahora = ahora or datetime.now(timezone.utc)
    lista = {_clave(p["homeTeam"]["name"], p["awayTeam"]["name"]): p
             for p in json.loads(LISTA.read_text(encoding="utf-8"))}
    eventos = []
    for dia in dias:                # ESPN no admite rangos: hay que ir dia a dia
        r = requests.get(ESPN, params={"dates": dia.replace("-", "")}, timeout=20)
        r.raise_for_status()
        eventos += r.json()["events"]

    salida = []
    for e in eventos:
        c = e["competitions"][0]
        lado = {x["homeAway"]: x for x in c["competitors"]}
        p = lista.get(_clave(*(lado[q]["team"]["displayName"] for q in ("home", "away"))))
        if p is None:
            print(f"[RESPALDO] {e.get('name')} no esta en la lista: no se publica.")
            continue
        inicio = datetime.fromisoformat(e["date"].replace("Z", "+00:00"))
        acabado = (c["status"]["type"]["name"] == "STATUS_FULL_TIME"
                   and ahora >= inicio + DURACION_MINIMA)
        salida.append({
            **p,
            "utcDate": f"{inicio:%Y-%m-%dT%H:%M:%SZ}",
            "status": "FINISHED" if acabado else "TIMED",
            "score": {"fullTime": {q: int(lado[q]["score"]) if acabado else None
                                   for q in ("home", "away")}},
        })
    return salida


def diferencias(oficiales):
    """Partidos que football-data da por acabados y que aqui no salen igual."""
    gol = lambda m: (m["score"]["fullTime"]["home"], m["score"]["fullTime"]["away"])
    jugados = [m for m in oficiales if m["status"] == "FINISHED"]
    nuestros = {m["id"]: gol(m) for m in _partidos(sorted({m["utcDate"][:10] for m in jugados}))
                if m["status"] == "FINISHED"}
    return [f"{m['homeTeam']['shortName']}-{m['awayTeam']['shortName']} "
            f"{gol(m)} / {nuestros.get(m['id'])}"
            for m in jugados if nuestros.get(m["id"]) != gol(m)]


def main():
    """Rehace la lista y la contrasta con todo lo jugado hasta hoy."""
    from api_client import get_temporada
    partidos = sorted(get_temporada(), key=lambda m: m["id"])
    equipo = lambda e: {k: e[k] for k in ("name", "shortName", "tla")}
    filas = [json.dumps({"id": m["id"], "matchday": m["matchday"],
                         "homeTeam": equipo(m["homeTeam"]), "awayTeam": equipo(m["awayTeam"])},
                        ensure_ascii=False) for m in partidos]
    LISTA.parent.mkdir(exist_ok=True)
    LISTA.write_text("[\n" + ",\n".join(filas) + "\n]\n", encoding="utf-8")

    jugados = sum(m["status"] == "FINISHED" for m in partidos)
    malos = diferencias(partidos)
    print(f"{len(partidos)} partidos en la lista. De los {jugados} jugados, "
          f"{len(malos)} salen distintos en ESPN.", *malos, sep="\n  ")


if __name__ == "__main__":
    main()
