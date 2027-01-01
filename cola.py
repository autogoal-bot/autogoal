"""
"El autogol": los Reels contados con voz. Ya estan hechos y esperan en la rama `cola`;
el bot publica uno al dia, sin que nadie toque nada.

En esa rama hay un cola.json con el orden y, de cada video, CLAVE.mp4, CLAVE.jpg
(la portada) y CLAVE.txt (el texto). Se hacen con lo que hay en la carpeta taller/.

Cuando sale cada uno: al primer aviso entre las 12:30 y las 22:30 de Madrid. Si un
dia se queda sin publicar porque GitHub no aviso, al siguiente salen dos.

La prueba se para sola (reglas acordadas con Oscar el 1 de enero de 2027):
  desde el 12 de enero, si ningun Reel con voz ha pasado de 1.000 visualizaciones;
  desde el 26 de enero, si la cuenta no tiene 50 seguidores mas que los 12 que tenia.
Se mira en cada aviso, asi que si los numeros llegan mas tarde, vuelve a publicar
sola. Si no se pueden leer, sigue: un fallo de Instagram no cierra la prueba.
"""

import json
import os
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

import requests

from config import INSTAGRAM_ACCOUNT_ID, PAGE_ACCESS_TOKEN

RAMA = "https://raw.githubusercontent.com/autogoal-bot/autogoal/cola"
API = "https://graph.facebook.com/v25.0"
MADRID = ZoneInfo("Europe/Madrid")
ESTRENO = date(2027, 1, 4)
ABRE, CIERRA = time(12, 30), time(22, 30)
SEPARACION = timedelta(hours=4)                     # entre dos del mismo dia
PRIMER_CORTE, MINIMO_VISTAS, MINIMO_REELS = date(2027, 1, 12), 1000, 6
SEGUNDO_CORTE, MINIMO_SEGUIDORES = date(2027, 1, 26), 12 + 50


def bajar(nombre):
    r = requests.get(f"{RAMA}/{nombre}", timeout=120)
    r.raise_for_status()
    return r.content


def lista():
    return json.loads(bajar("cola.json"))["videos"]


def siguiente(videos, registro, hoy):
    """El primero que no ha salido y que hoy vale, o None."""
    for v in videos:
        if v["titulo"] in registro or v.get("hasta", "9999") < hoy.isoformat() \
                or v.get("desde", "") > hoy.isoformat():
            continue
        return v
    return None


def _cuando(ficha):
    return datetime.strptime(ficha["fecha"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)


def _pregunta(ruta, **datos):
    """La respuesta de Instagram, o None. La clave no puede salir en el registro."""
    clave = os.getenv("INSIGHTS_TOKEN") or PAGE_ACCESS_TOKEN
    try:
        r = requests.get(f"{API}/{ruta}", params={**datos, "access_token": clave}, timeout=60)
        return r.json() if r.status_code == 200 else None
    except (requests.RequestException, ValueError):
        return None


def vistas(media_id):
    d = _pregunta(f"{media_id}/insights", metric="views")
    try:
        return int(d["data"][0]["values"][0]["value"])
    except (TypeError, KeyError, IndexError, ValueError):
        return None


def seguidores():
    d = _pregunta(INSTAGRAM_ACCOUNT_ID, fields="followers_count")
    return d.get("followers_count") if d else None


def prueba(fichas, hoy):
    """Por que hay que parar, o None si se sigue."""
    if hoy >= SEGUNDO_CORTE:
        n = seguidores()
        if n is not None and n < MINIMO_SEGUIDORES:
            return f"prueba parada: {n} seguidores y hacian falta {MINIMO_SEGUIDORES}"
    elif hoy >= PRIMER_CORTE and len(fichas) >= MINIMO_REELS:
        v = [x for x in (vistas(f["id"]) for f in fichas) if x is not None]
        if v and max(v) < MINIMO_VISTAS:
            return f"prueba parada: el mas visto lleva {max(v)} visualizaciones, no {MINIMO_VISTAS}"
    return None


def decide(registro, ahora, videos=None):
    """('autogol' o 'nada', motivo)."""
    local = ahora.astimezone(MADRID)
    if local.date() < ESTRENO:
        return "nada", f"la cola empieza el {ESTRENO:%d/%m/%Y}"
    if not ABRE <= local.time() <= CIERRA:
        return "nada", f"fuera de horario ({local:%H:%M})"
    videos = lista() if videos is None else videos
    fichas = [registro[v["titulo"]] for v in videos if v["titulo"] in registro]
    dias = [_cuando(f).astimezone(MADRID).date() for f in fichas]
    ayer = local.date() - timedelta(days=1)
    tocan = 2 if ayer >= ESTRENO and ayer not in dias else 1
    if dias.count(local.date()) >= tocan:
        return "nada", "lo de hoy ya esta publicado"
    if fichas and ahora - max(map(_cuando, fichas)) < SEPARACION:
        return "nada", "acaba de salir uno"
    v = siguiente(videos, registro, local.date())
    if not v:
        return "nada", "la cola esta vacia"
    return ("nada", motivo) if (motivo := prueba(fichas, local.date())) else ("autogol", v["titulo"])
