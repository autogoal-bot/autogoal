"""
Publica un MP4 como Reel con la API oficial de Instagram, sin tocar el movil.

Pasos:
  1. Crear el contenedor (media_type=REELS) con subida directa
  2. Subir el archivo a los servidores de Meta
  3. Esperar a que Instagram lo procese (puede tardar un par de minutos)
  4. Publicar

Sin --publicar es un ENSAYO: hace los pasos 1 a 3 y se para. El contenedor
caduca solo a las 24 h y nadie ve nada. Sirve para saber que todo funciona.

No publica dos veces lo mismo: antes de publicar mira reels.json y ademas
pregunta a Instagram si ya hay un Reel reciente con esa misma marca.

Uso:
  python publicar_reel.py video.mp4 --pie texto.txt --marca "Jornadas 18 a 22"
  python publicar_reel.py video.mp4 --pie texto.txt --marca "..." --publicar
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
SUBIDA = "https://rupload.facebook.com/ig-api-upload/v25.0"
REGISTRO = Path("reels.json")
ESPERA_MAX_SEG = 360
ESPERA_PASO_SEG = 10
INTENTOS = 3            # Meta falla a veces al recibir y pide repetir con otro contenedor
PORTADA_MS = 1000   # fotograma de la pregunta: es lo que se ve en el perfil


def _limpio(texto):
    """El token nunca sale en el registro: el repositorio es publico."""
    return str(texto).replace(PAGE_ACCESS_TOKEN or "\0", "***")


def _json(r, que):
    try:
        d = r.json()
    except ValueError:
        d = {}
    if r.status_code != 200 or "error" in d:
        raise RuntimeError(f"{que}: HTTP {r.status_code} {_limpio(r.text)[:400]}")
    return d


def crear_contenedor(pie):
    r = requests.post(f"{API}/{INSTAGRAM_ACCOUNT_ID}/media", data={
        "media_type": "REELS", "upload_type": "resumable", "caption": pie,
        "share_to_feed": "true", "thumb_offset": PORTADA_MS,
        "access_token": PAGE_ACCESS_TOKEN}, timeout=60)
    d = _json(r, "No se pudo crear el contenedor")
    return d["id"], d.get("uri") or f"{SUBIDA}/{d['id']}"


def subir(uri, video):
    datos = Path(video).read_bytes()
    r = requests.post(uri, data=datos, headers={
        "Authorization": f"OAuth {PAGE_ACCESS_TOKEN}",
        "offset": "0", "file_size": str(len(datos))}, timeout=300)
    d = _json(r, "No se pudo subir el video")
    if d.get("success") is False:
        raise RuntimeError(f"Meta rechazo el video: {_limpio(d)[:400]}")
    return len(datos)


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


def preparar(pie, video):
    """Deja el video subido y procesado, listo para publicar. Devuelve el contenedor."""
    for n in range(1, INTENTOS + 1):
        try:
            print(f"[1/4] Creando contenedor (intento {n} de {INTENTOS})...")
            contenedor, uri = crear_contenedor(pie)
            print("[2/4] Subiendo video...")
            print(f"      {subir(uri, video) / 1e6:.1f} MB")
            print("[3/4] Esperando a Instagram...")
            esperar(contenedor)
            return contenedor
        except (RuntimeError, requests.RequestException) as e:
            print(f"      Fallo: {_limpio(e)}")
            if n == INTENTOS:
                raise RuntimeError("Instagram no ha aceptado el video en ningun intento") from None
            time.sleep(20 * n)


def publicar(contenedor):
    return _json(requests.post(f"{API}/{INSTAGRAM_ACCOUNT_ID}/media_publish", data={
        "creation_id": contenedor, "access_token": PAGE_ACCESS_TOKEN},
        timeout=120), "No se pudo publicar")["id"]


def _registro():
    if REGISTRO.exists():
        return json.loads(REGISTRO.read_text(encoding="utf-8-sig"))
    return {}


def ya_publicado(marca):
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
    d[marca] = {"id": media_id, "fecha": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")}
    REGISTRO.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--pie", required=True, help="archivo de texto con el pie de foto")
    ap.add_argument("--marca", required=True, help="texto del pie que identifica este Reel")
    ap.add_argument("--publicar", action="store_true")
    a = ap.parse_args()

    pie = Path(a.pie).read_text(encoding="utf-8").strip()
    if a.marca not in pie:
        sys.exit(f"La marca '{a.marca}' no esta en el pie: no podria evitar duplicados.")

    previo = ya_publicado(a.marca)
    if previo:
        print(f"Ya publicado ({previo}). No se repite.")
        return

    cid = preparar(pie, a.video)
    if not a.publicar:
        print("[4/4] ENSAYO: todo listo y NO se publica. El contenedor caduca solo.")
        return
    media_id = publicar(cid)
    anotar(a.marca, media_id)
    print(f"[4/4] REEL PUBLICADO. ID: {media_id}")


if __name__ == "__main__":
    main()
