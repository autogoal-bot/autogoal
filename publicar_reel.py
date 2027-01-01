"""
Publica un video como Reel con la API oficial de Instagram, sin tocar el movil.

Pasos:
  1. Crear el contenedor (media_type=REELS) con la direccion publica del video
  2. Esperar a que Instagram lo recoja y lo procese
  3. Publicar

Sin --publicar es un ENSAYO: hace los pasos 1 y 2 y se para. El contenedor
caduca solo a las 24 h y nadie ve nada. Sirve para saber que todo funciona.

No publica dos veces lo mismo: antes de publicar mira reels.json y ademas
pregunta a Instagram si ya hay un Reel reciente con esa misma marca.

OJO: Meta tiene otra via, la subida directa (upload_type=resumable). Con nuestra
conexion devuelve un error 500 con cualquier video, incluso uno de prueba
(comprobado el 27-12-2026). Por eso el video se deja en la rama reel-video del
repo, que es publico, e Instagram lo recoge de ahi.

Uso:
  python publicar_reel.py https://.../reel.mp4 --pie texto.txt --marca "Jornadas 18 a 22"
  python publicar_reel.py https://.../reel.mp4 --pie texto.txt --marca "..." --publicar
"""

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

from config import INSTAGRAM_ACCOUNT_ID, PAGE_ACCESS_TOKEN

API = "https://graph.facebook.com/v25.0"
REGISTRO = Path("reels.json")
ESPERA_MAX_SEG = 360
ESPERA_PASO_SEG = 10
PORTADA_MS = 1000       # el fotograma del segundo 1 es la portada
INTENTOS = 3            # si Instagram no puede recogerlo, se repite con otro contenedor


def _limpio(texto):
    """El token nunca sale en el registro: el repo es publico."""
    return str(texto).replace(PAGE_ACCESS_TOKEN or "\0", "***")


def _json(r, que):
    try:
        d = r.json()
    except ValueError:
        d = {}
    if r.status_code != 200 or "error" in d:
        raise RuntimeError(f"{que}: HTTP {r.status_code} {_limpio(r.text)[:400]}")
    return d


def crear_contenedor(url, pie, portada=None, ia=False):
    datos = {"media_type": "REELS", "video_url": url, "caption": pie, "share_to_feed": "true"}
    datos.update({"cover_url": portada} if portada else {"thumb_offset": PORTADA_MS})
    if ia:      # la voz es sintetica: Instagram obliga a decirlo y, si no, no recomienda el video
        datos["is_ai_generated"] = "true"
    r = requests.post(f"{API}/{INSTAGRAM_ACCOUNT_ID}/media", data={
        **datos, "access_token": PAGE_ACCESS_TOKEN}, timeout=60)
    return _json(r, "No se pudo crear el contenedor")["id"]


def esperar(contenedor):
    limite = time.time() + ESPERA_MAX_SEG
    while True:
        d = _json(requests.get(f"{API}/{contenedor}", params={
            "fields": "status_code,status", "access_token": PAGE_ACCESS_TOKEN},
            timeout=60), "No se pudo leer el estado")
        estado = d.get("status_code")
        print(f"      Estado: {estado}")
        if estado == "FINISHED":
            return
        if estado in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram no acepta el video: {_limpio(d)[:400]}")
        if time.time() > limite:
            raise RuntimeError("Instagram sigue procesando el video tras 6 minutos")
        time.sleep(ESPERA_PASO_SEG)


def preparar(url, pie, portada=None, ia=False):
    """Deja el video recogido y procesado, listo para publicar. Devuelve el contenedor."""
    for n in range(1, INTENTOS + 1):
        try:
            print(f"[1/3] Creando contenedor (intento {n} de {INTENTOS})...")
            contenedor = crear_contenedor(url, pie, portada, ia)
            print("[2/3] Esperando a que Instagram lo recoja...")
            esperar(contenedor)
            return contenedor
        except (RuntimeError, requests.RequestException) as e:
            print(f"      Fallo: {_limpio(e)}")
            if n < INTENTOS:
                time.sleep(20 * n)
    return None


def publicar(contenedor):
    # Sin reintentos a proposito: repetir a ciegas podria publicarlo dos veces.
    r = requests.post(f"{API}/{INSTAGRAM_ACCOUNT_ID}/media_publish", data={
        "creation_id": contenedor, "access_token": PAGE_ACCESS_TOKEN}, timeout=120)
    return _json(r, "No se pudo publicar")["id"]


def _registro():
    if REGISTRO.exists():
        return json.loads(REGISTRO.read_text(encoding="utf-8-sig"))
    return {}


def ya_publicado(marca):
    """Dice donde consta que ya se publico, o None."""
    if marca in _registro():
        return "reels.json"
    d = _json(requests.get(f"{API}/{INSTAGRAM_ACCOUNT_ID}/media", params={
        "fields": "caption,timestamp", "limit": 15,
        "access_token": PAGE_ACCESS_TOKEN}, timeout=60),
        "No se pudo comprobar lo ya publicado")
    for m in d.get("data", []):
        if marca in (m.get("caption") or ""):
            return f"Instagram ({m.get('timestamp', '')[:10]})"
    return None


def anotar(marca, media_id):
    d = _registro()
    d[marca] = {"id": media_id,
                "fecha": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")}
    REGISTRO.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url", help="direccion publica del MP4")
    ap.add_argument("--pie", required=True, help="archivo de texto con el pie de foto")
    ap.add_argument("--marca", required=True, help="texto del pie que identifica este Reel")
    ap.add_argument("--portada", help="direccion publica de la imagen de portada")
    ap.add_argument("--ia", action="store_true", help="marcarlo como hecho con IA")
    ap.add_argument("--publicar", action="store_true")
    a = ap.parse_args()

    pie = Path(a.pie).read_text(encoding="utf-8").strip()
    if a.marca not in pie:
        sys.exit(f"La marca '{a.marca}' no esta en el pie: no podria evitar duplicados.")

    previo = ya_publicado(a.marca)
    if previo:
        print(f"Ya publicado ({previo}). No se repite.")
        if a.publicar and a.marca not in _registro():
            anotar(a.marca, previo)     # salio, pero el registro no llego a guardarse
        return

    contenedor = preparar(a.url, pie, a.portada, a.ia)
    if not contenedor:
        sys.exit("Instagram no ha aceptado el video en ningun intento. No se publica nada.")
    if not a.publicar:
        print("[3/3] ENSAYO: todo listo y NO se publica. El contenedor caduca solo.")
        return
    media_id = publicar(contenedor)
    anotar(a.marca, media_id)
    print(f"[3/3] REEL PUBLICADO. ID: {media_id}")


if __name__ == "__main__":
    main()
