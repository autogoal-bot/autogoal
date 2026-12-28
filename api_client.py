"""
Cliente de football-data.org.
Todas las llamadas a la API pasan por aqui.

Docs: https://www.football-data.org/documentation/quickstart
"""

import time

import requests
from config import FOOTBALL_DATA_TOKEN, FOOTBALL_DATA_BASE, LALIGA_CODE

# Si football-data lleva este rato caida, los resultados salen de respaldo.py.
RESPALDO_TRAS_MIN = 10
_caida_desde = None


def es_caida(e):
    """
    True si el fallo es de la red o del servidor de la API y se arregla
    esperando. Un token malo o una peticion mal hecha (403, 400...), no.
    """
    if isinstance(e, (requests.ConnectionError, requests.Timeout)):
        return True
    r = getattr(e, "response", None)
    return r is not None and (r.status_code >= 500 or r.status_code == 429)


def _headers():
    """Cabecera de autenticacion que va en cada request."""
    return {"X-Auth-Token": FOOTBALL_DATA_TOKEN}


def get_partidos_por_rango(fecha_desde, fecha_hasta):
    """
    Devuelve los partidos de LaLiga entre dos fechas.
    Fechas en formato 'YYYY-MM-DD'.

    football-data.org usa el endpoint:
    /competitions/PD/matches?dateFrom=...&dateTo=...
    """
    url = f"{FOOTBALL_DATA_BASE}/competitions/{LALIGA_CODE}/matches"
    params = {
        "dateFrom": fecha_desde,
        "dateTo": fecha_hasta,
    }

    global _caida_desde
    try:
        response = requests.get(url, headers=_headers(), params=params, timeout=30)
        response.raise_for_status()  # lanza excepcion si algo va mal
        data = response.json()
    except requests.RequestException as e:
        if not es_caida(e):
            raise
        _caida_desde = _caida_desde or time.time()
        minutos = (time.time() - _caida_desde) / 60
        if minutos < RESPALDO_TRAS_MIN:
            raise
        try:
            import respaldo
            partidos = respaldo.partidos_por_rango(fecha_desde, fecha_hasta)
        except Exception as e2:
            print(f"[RESPALDO] Tampoco ha funcionado: {type(e2).__name__}: {e2}")
            raise e
        print(f"[RESPALDO] football-data lleva {minutos:.0f} min caida: resultados de ESPN.")
        return partidos
    _caida_desde = None

    # football-data.org devuelve los partidos en la clave "matches"
    return data.get("matches", [])


def get_temporada():
    """Todos los partidos de la temporada, jugados y por jugar, en una peticion."""
    r = requests.get(f"{FOOTBALL_DATA_BASE}/competitions/{LALIGA_CODE}/matches",
                     headers=_headers(), timeout=30)
    r.raise_for_status()
    return r.json().get("matches", [])

def get_clasificacion():
    """
    Devuelve la tabla de clasificacion de LaLiga.
    Endpoint /competitions/PD/standings, mismo token que el resto.
    """
    url = f"{FOOTBALL_DATA_BASE}/competitions/{LALIGA_CODE}/standings"
    headers = {"X-Auth-Token": FOOTBALL_DATA_TOKEN}
    r = requests.get(url, headers=headers, timeout=30)
    if r.status_code != 200:
        raise Exception(f"Error clasificacion: {r.status_code} - {r.text}")
    return r.json()


def get_partidos_jornada(numero_jornada):
    """
    Devuelve todos los partidos de una jornada concreta.
    Sirve para saber si la jornada esta completa (todos FINISHED).
    """
    url = f"{FOOTBALL_DATA_BASE}/competitions/{LALIGA_CODE}/matches"
    headers = {"X-Auth-Token": FOOTBALL_DATA_TOKEN}
    params = {"matchday": numero_jornada}
    r = requests.get(url, headers=headers, params=params, timeout=30)
    if r.status_code != 200:
        raise Exception(f"Error partidos jornada: {r.status_code} - {r.text}")
    return r.json().get("matches", [])


def get_temporada_terminada():
    """
    Todos los partidos ya jugados de la temporada, en UNA sola peticion.
    Necesario para rachas y evolucion de tabla sin gastar el limite del
    plan gratuito (10 peticiones/minuto).
    """
    r = requests.get(
        f"{FOOTBALL_DATA_BASE}/competitions/{LALIGA_CODE}/matches",
        headers=_headers(), params={"status": "FINISHED"}, timeout=20)
    r.raise_for_status()
    return sorted(r.json().get("matches", []), key=lambda m: m["utcDate"])
