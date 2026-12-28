"""
Portada de cada jornada: una historia con el logo "J18", los dias y el primer partido.

Sale una sola vez, tres horas antes del primer partido, asi que es la primera
historia de la jornada. Sirve ademas de portada del destacado: desde el ordenador
Instagram solo deja elegir una de las historias que lleva dentro.

Queda apuntada en publicados.json, con las stories, como el numero de la jornada
en negativo (-18). Asi no cambia el formato del registro.
"""

from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image, ImageDraw

from equipos import popular
from story import (
    ALTO, ANCHO, BLANCO, CARPETA_SALIDA, FONDO, GRIS_MEDIO, GRIS_OSCURO, MADRID, NEGRO,
    _ajustar_fuente, _cargar_fuente, _texto)

CARPETA = Path("portadas")          # J1.png a J38.png, 940 x 940
ANTES = timedelta(hours=3)
MIN_PARTIDOS = 6                    # menos que eso no es una jornada: es un adelanto o un aplazado
DIAS = 5                            # cuanto se mira a cada lado para ver la jornada entera
PENDIENTE = ("SCHEDULED", "TIMED")
SEMANA = ("LUNES", "MARTES", "MIÉRCOLES", "JUEVES", "VIERNES", "SÁBADO", "DOMINGO")
MESES = ("ENERO", "FEBRERO", "MARZO", "ABRIL", "MAYO", "JUNIO", "JULIO", "AGOSTO",
         "SEPTIEMBRE", "OCTUBRE", "NOVIEMBRE", "DICIEMBRE")


def _hora(m):
    return datetime.fromisoformat(m["utcDate"].replace("Z", "+00:00")).astimezone(MADRID)


# ------------------------------------------------------------------ cuando

def merece_mirar(fixtures, hechas, ahora):
    """Hay un partido a punto de empezar de una jornada sin portada. Evita peticiones de mas."""
    return any(m["status"] in PENDIENTE and m.get("matchday") and -m["matchday"] not in hechas
               and _hora(m) - ANTES <= ahora for m in fixtures)


def toca(partidos, hechas, ahora):
    """(jornada, sus partidos en orden) si ahora hay que publicar su portada; si no, None."""
    por_jornada = defaultdict(list)
    for m in partidos:
        if m.get("matchday"):
            por_jornada[m["matchday"]].append(m)
    for j, ms in sorted(por_jornada.items()):
        ms.sort(key=_hora)
        if (-j not in hechas and len(ms) >= MIN_PARTIDOS
                and _hora(ms[0]) - ANTES <= ahora <= _hora(ms[-1])):
            return j, ms
    return None


# ------------------------------------------------------------------ que

def _dias(ms):
    """'DEL SÁBADO 2 AL LUNES 4 DE ENERO'"""
    a, b = _hora(ms[0]), _hora(ms[-1])
    dia = lambda f: f"{SEMANA[f.weekday()]} {f.day}"
    mes = lambda f: f"DE {MESES[f.month - 1]}"
    if a.date() == b.date():
        return f"{dia(a)} {mes(a)}"
    return f"DEL {dia(a)} {mes(a) + ' ' if a.month != b.month else ''}AL {dia(b)} {mes(b)}"


def _primero(ms):
    """(rotulo, texto) del primer partido, o de los primeros si empiezan varios a la vez."""
    a = _hora(ms[0])
    a_la_vez = sum(_hora(m) == a for m in ms)
    if a_la_vez > 1:
        return "PRIMEROS PARTIDOS", f"{a_la_vez} A LA VEZ, {a:%H:%M}"
    nombres = " - ".join(popular(ms[0][k]["name"])[1] for k in ("homeTeam", "awayTeam"))
    return "PRIMER PARTIDO", f"{nombres}, {a:%H:%M}".upper()


def generar(jornada, ms):
    """La historia, 1080x1920. El logo va centrado: es lo que recorta el destacado."""
    im = Image.new("RGB", (ANCHO, ALTO), FONDO)
    d = ImageDraw.Draw(im)
    logo = Image.open(CARPETA / f"J{jornada}.png").convert("RGB")
    im.paste(logo, ((ANCHO - logo.width) // 2, (ALTO - logo.height) // 2))

    f = _cargar_fuente("Montserrat-Bold.ttf", 38)
    texto = "EMPIEZA LA JORNADA"
    w = d.textlength(texto, font=f) / 2 + 44
    d.rounded_rectangle([ANCHO / 2 - w, 324, ANCHO / 2 + w, 400], radius=38, fill=NEGRO)
    _texto(d, texto, ANCHO // 2, 361, f, BLANCO)
    dias = _dias(ms)
    _texto(d, dias, ANCHO // 2, 446,
           _ajustar_fuente(dias, "Montserrat-SemiBold.ttf", 36, 24, 900, d), GRIS_OSCURO)

    rotulo, primero = _primero(ms)
    _texto(d, rotulo, ANCHO // 2, 1476, _cargar_fuente("Montserrat-SemiBold.ttf", 29), GRIS_MEDIO)
    _texto(d, primero, ANCHO // 2, 1526,
           _ajustar_fuente(primero, "Montserrat-Bold.ttf", 42, 26, 900, d), NEGRO)
    _texto(d, "@autogoal.es", ANCHO // 2, 1610, _cargar_fuente("Montserrat-Bold.ttf", 36), NEGRO)

    CARPETA_SALIDA.mkdir(exist_ok=True)
    ruta = CARPETA_SALIDA / f"portada_J{jornada}.jpg"
    im.save(ruta, "JPEG", quality=92)
    return str(ruta)


# ------------------------------------------------------------------ hacerlo

def publicar_si_toca(fixtures, hechas, guardar):
    """La llama main.py en cada vuelta. guardar() apunta lo publicado al momento."""
    ahora = datetime.now(timezone.utc)
    if not merece_mirar(fixtures, hechas, ahora):
        return
    from api_client import get_partidos_por_rango
    from publicar import publicar_story
    hoy = ahora.date()
    ver = toca(get_partidos_por_rango(str(hoy - timedelta(days=DIAS)),
                                      str(hoy + timedelta(days=DIAS))), hechas, ahora)
    if not ver:
        return
    jornada, ms = ver
    print(f"\n--- Portada de la jornada {jornada} ---")
    publicar_story(generar(jornada, ms))
    hechas.add(-jornada)
    guardar()
    print("    PORTADA publicada y registrada.")
