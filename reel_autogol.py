"""
Trae de la rama `cola` el siguiente Reel con voz y lo deja listo para publicar:
el video, la portada, el texto y su marca. Con PUBLICAR distinto de SI es un
ensayo: coge el siguiente que no haya salido, sea el dia que sea.
"""

import hashlib
import json
import os
import sys
from datetime import datetime
from pathlib import Path

import cola

SALIDA = Path("videos_generados")


def main():
    registro = Path("reels.json")
    registro = json.loads(registro.read_text(encoding="utf-8-sig")) if registro.exists() else {}
    hoy = datetime.now(cola.MADRID).date()
    if os.getenv("PUBLICAR") != "SI":
        hoy = max(hoy, cola.ESTRENO)
    v = cola.siguiente(cola.lista(), registro, hoy)
    if not v:
        sys.exit("No queda ningun video en la cola.")
    SALIDA.mkdir(exist_ok=True)
    for x in ("mp4", "jpg", "txt"):
        datos = cola.bajar(f"{v['clave']}.{x}")
        if hashlib.sha256(datos).hexdigest() != v["sha256"][x]:
            sys.exit(f"{v['clave']}.{x} ha llegado mal. No se publica nada.")
        (SALIDA / f"reel_autogol.{x}").write_bytes(datos)
    (SALIDA / "reel_autogol.marca").write_text(v["titulo"], encoding="utf-8")
    print(f"Reel: {v['titulo']}")


if __name__ == "__main__":
    main()
