"""
Reel "calendario": quien tiene los 5 proximos partidos mas faciles de LaLiga.

Por que este Reel y no otro resumen de resultados: el resultado ya lo sabe
todo el mundo y nadie lo comparte. Lo que VIENE si se discute y se manda a
un amigo, y sale entero de los datos gratuitos (calendario + clasificacion).

Escenas (unos 14 s, 1080x1920, 30 fps):
  1. Pregunta         el duelo o la pregunta general, legible desde el frame 0
  2. Cuenta atras     del 5o al 1o calendario mas facil
  3. El mas dificil   sus 5 rivales, uno a uno
  4. Tabla completa   los 20 equipos: es la pantalla que se guarda

Dificultad = puesto medio en la tabla de los 5 proximos rivales. Es simple
a proposito: cualquiera puede comprobarlo.

Zona segura: Instagram tapa la parte de abajo (usuario, texto, musica) y el
borde derecho (botones). Nada importante por debajo de y=1520.

Uso:  python reel_calendario.py                 (datos de football-data.org)
      python reel_calendario.py --datos x.json  (datos guardados, para probar)
"""

import argparse
import json
import subprocess
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from equipos import get_equipo
from reel import (FRANJA_DIAGONAL, _breve, _nombre_reel, _rgb, _sin_tildes,
                  _texto_sobre)
import sonido

ANCHO, ALTO, FPS = 1080, 1920, 30
SS = 3   # los elementos se dibujan a 3x y se reducen: bordes sin dientes
CARPETA_FUENTES = Path("fuentes")
CARPETA_SALIDA = Path("videos_generados")

FONDO = (245, 246, 248)
BLANCO = (255, 255, 255)
NEGRO = (20, 22, 26)
GRIS = (128, 134, 146)
GRIS_CLARO = (170, 176, 188)
ORO = (212, 175, 55)
FILA_ALT = (236, 239, 244)

# Dificultad del rival segun su puesto. Verde = asequible, rojo = de arriba.
VERDE = (46, 150, 92)
AMBAR = (236, 180, 52)
ROJO = (206, 58, 52)

N_PARTIDOS = 5

# Guion, en segundos. El primero (15,4 s) se veia 3,7 s de media: casi nadie llegaba
# al numero 1 ni a la tabla. Por eso ahora todo llega antes.
T_FILAS = [1.25, 1.75, 2.25, 2.75, 3.5]     # 5o, 4o, 3o, 2o, 1o
T_DIFICIL = 5.0                         # la pregunta
T_REVELA = 5.5                          # el equipo
T_RIVALES = [5.7 + 0.1 * i for i in range(N_PARTIDOS)]
T_TABLA = 7.5
T_FIN = 12.5
T_CAMBIO = 2.5                          # la pastilla pasa de "mandaselo" a "siguenos"
T_PIDE = 0.45                           # tras la respuesta: a la tabla final llegan pocos

SIGUENOS = "SÍGUENOS: CADA JORNADA, QUÉ SE JUEGA TU EQUIPO"
SIGUENOS_PIE = "Síguenos: antes de cada jornada te contamos qué se juega tu equipo."

_fuentes = {}


def _f(nombre, size):
    clave = (nombre, size)
    if clave not in _fuentes:
        _fuentes[clave] = ImageFont.truetype(str(CARPETA_FUENTES / nombre), size)
    return _fuentes[clave]


BEBAS = "BebasNeue-Regular.ttf"
BOLD = "Montserrat-Bold.ttf"
SEMI = "Montserrat-SemiBold.ttf"


# ---------------------------------------------------------------- datos

def cargar_datos(ruta=None):
    """Clasificacion y partidos. Dos peticiones, dentro del plan gratuito."""
    if ruta:
        d = json.loads(Path(ruta).read_text(encoding="utf-8"))
        return d["standings"][0]["table"], d["matches"]

    import requests
    from api_client import get_clasificacion, _headers
    from config import FOOTBALL_DATA_BASE, LALIGA_CODE
    tabla = get_clasificacion()["standings"][0]["table"]
    r = requests.get(f"{FOOTBALL_DATA_BASE}/competitions/{LALIGA_CODE}/matches",
                     headers=_headers(), timeout=30)
    r.raise_for_status()
    return tabla, r.json()["matches"]


def calcular(tabla, partidos, ahora=None):
    """
    Lista de equipos ordenada del calendario mas facil al mas dificil.

    Solo cuenta partidos con fecha y sin jugar: los aplazados sin fecha
    (POSTPONED) no entran, porque nadie sabe cuando se jugaran.
    """
    ahora = ahora or datetime.now(timezone.utc)
    pos = {f["team"]["name"]: f["position"] for f in tabla}
    ppp = {f["team"]["name"]: f["points"] / max(1, f["playedGames"]) for f in tabla}
    corto = {f["team"]["name"]: f["team"].get("shortName") or f["team"]["name"]
             for f in tabla}

    futuros = [m for m in partidos if m["status"] in ("SCHEDULED", "TIMED")
               and datetime.fromisoformat(m["utcDate"].replace("Z", "+00:00")) > ahora]
    futuros.sort(key=lambda m: (m["utcDate"], m.get("matchday") or 0))

    equipos = []
    for nombre in pos:
        rivales, jornadas = [], []
        for m in futuros:
            h, a = m["homeTeam"]["name"], m["awayTeam"]["name"]
            if nombre not in (h, a):
                continue
            rival, casa = (a, True) if nombre == h else (h, False)
            rivales.append({"full": rival, "corto": corto[rival],
                            "pos": pos[rival], "casa": casa,
                            "abrev": get_equipo(rival)["abrev"]})
            jornadas.append(m.get("matchday"))
            if len(rivales) == N_PARTIDOS:
                break
        if len(rivales) < N_PARTIDOS:
            raise ValueError(f"{nombre} solo tiene {len(rivales)} partidos con fecha")
        equipos.append({
            "full": nombre, "corto": corto[nombre], "pos": pos[nombre],
            "rivales": rivales, "jornadas": [j for j in jornadas if j],
            "media": sum(r["pos"] for r in rivales) / N_PARTIDOS,
            "ppp": sum(ppp[r["full"]] for r in rivales) / N_PARTIDOS,
        })
    # Puesto medio alto = rivales de abajo = facil. A igualdad, menos puntos
    # por partido de los rivales.
    equipos.sort(key=lambda e: (-e["media"], e["ppp"]))
    return equipos


def rango_jornadas(equipos):
    """
    Primera y ultima jornada que cubre el Reel: la de la mayoria de equipos. A
    alguno le puede bailar una por tener un partido adelantado o aplazado.
    """
    rangos = Counter((min(e["jornadas"]), max(e["jornadas"])) for e in equipos if e["jornadas"])
    return rangos.most_common(1)[0][0] if rangos else (None, None)


def _de(corto):
    """'del Barcelona', 'de la Real Sociedad'."""
    n = _nombre_reel(corto)
    return f"de la {n}" if n.startswith("Real Sociedad") else f"del {n}"


def marca(equipos):
    """Texto del pie que identifica este Reel: sirve para no repetirlo."""
    j0, j1 = rango_jornadas(equipos)
    return f"Jornadas {j0} a {j1}"


def pie_de_foto(equipos):
    fac, dif = equipos[0], equipos[-1]
    lineas = ["¿Quién tiene el calendario más fácil de LaLiga? 👇",
              f"{marca(equipos)}, los 20 equipos.", ""]
    for i, e in enumerate(equipos[:3], 1):
        lineas.append(f"{i}. {_nombre_reel(e['corto'])}: rivales de media "
                      f"{_num(e['media'])}º")
    lineas += ["", f"El más duro: {_nombre_reel(dif['corto'])} ({_num(dif['media'])}º).",
               "", f"Mándaselo a uno {_de(fac['corto'])} 😏", "", SIGUENOS_PIE, "",
               "Dificultad: puesto medio de sus 5 próximos rivales.",
               "Datos: football-data.org", ""]
    tags = ["LaLiga", "futbol", "calendario", get_equipo(fac["full"])["hashtag"],
            get_equipo(equipos[1]["full"])["hashtag"],
            get_equipo(dif["full"])["hashtag"], "LaLigaFantasy"]
    lineas.append(" ".join(f"#{t}" for t in dict.fromkeys(tags)))
    return "\n".join(lineas)


# --------------------------------------------------------------- dibujo

def _num(x):
    return f"{x:.1f}".replace(".", ",")


def _color_dif(p):
    return ROJO if p <= 6 else (AMBAR if p <= 14 else VERDE)


def _lienzo(w, h):
    img = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def _reducir(img):
    return img.resize((img.width // SS, img.height // SS), Image.LANCZOS)


def _ajusta(texto, fuente, smax, smin, ancho):
    for s in range(smax, smin - 1, -2):
        if _f(fuente, s * SS).getlength(texto) <= ancho * SS:
            return _f(fuente, s * SS)
    return _f(fuente, smin * SS)


def _capsula(e_full, texto, w, h, size, dato=None, iz=None, grosor=0.13):
    """
    Capsula del equipo con el mismo lenguaje que el Pichichi. Si lleva dato,
    la franja diagonal se corre a la izquierda: blanca sobre el circulo
    blanco se fundia con el (Real Sociedad, Espanyol). En capsulas cortas hay
    que decirle donde empieza (iz) y lo ancha que es (grosor).
    """
    img, d = _lienzo(w, h)
    W, H = w * SS, h * SS
    franja = FRANJA_DIAGONAL.get(_sin_tildes(e_full).lower())
    if franja:
        base, color_franja, txt = franja
        capa = Image.new("RGB", (W, H), base)
        iz = iz or (0.55 if dato else 0.62)
        ImageDraw.Draw(capa).polygon(
            [((iz + 0.11) * W, 0), ((iz + 0.11 + grosor) * W, 0),
             ((iz + grosor) * W, H), (iz * W, H)],
            fill=color_franja)
        masc = Image.new("L", (W, H), 0)
        ImageDraw.Draw(masc).rounded_rectangle([0, 0, W - 1, H - 1], radius=H // 2, fill=255)
        img.paste(capa, (0, 0), masc)
        d = ImageDraw.Draw(img)
    else:
        col = _rgb(get_equipo(e_full)["color"])
        d.rounded_rectangle([0, 0, W - 1, H - 1], radius=H // 2, fill=col)
        txt = _texto_sobre(col)
    clara = franja is not None and txt == NEGRO   # Rayo: blanca sobre fondo claro
    if clara:
        d.rounded_rectangle([SS, SS, W - SS, H - SS], radius=H // 2,
                            outline=(178, 185, 199), width=4 * SS)
    ancho_txt = int(w * (0.52 if franja else 0.74 if dato else 0.9)) - 34
    d.text((34 * SS, H // 2), texto, font=_ajusta(texto, BOLD, size, 24, ancho_txt),
           fill=txt, anchor="lm")
    if dato:
        r = (h - 20) // 2
        x1, cy, an = w - 10, h // 2, max(128, int(h * 1.12))
        d.rounded_rectangle([(x1 - an) * SS, (cy - r) * SS, x1 * SS, (cy + r) * SS],
                            radius=r * SS, fill=BLANCO,
                            outline=(178, 185, 199) if clara else None, width=3 * SS)
        d.text(((x1 - an / 2) * SS, (cy + 3) * SS), dato,
               font=_f(BEBAS, int(h * 0.56) * SS), fill=NEGRO, anchor="mm")
    return _reducir(img)


def _hueco(w, h, primero=False):
    """Capsula vacia: ensena desde el principio que falta algo por revelar."""
    img, d = _lienzo(w, h)
    d.rounded_rectangle([SS, SS, w * SS - SS, h * SS - SS], radius=h * SS // 2, fill=FILA_ALT,
                        outline=ORO if primero else None, width=4 * SS)
    d.text((w * SS // 2, h * SS // 2 + 3 * SS), "?", font=_f(BEBAS, int(h * 0.7) * SS),
           fill=ORO if primero else GRIS_CLARO, anchor="mm")
    return _reducir(img)


def _chip(r, w, h):
    """Rival + su puesto, con el color de la dificultad."""
    img, d = _lienzo(w, h)
    c = _color_dif(r["pos"])
    tinta = NEGRO if c == AMBAR else BLANCO
    d.rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=16 * SS, fill=c)
    d.text((16 * SS, h * SS // 2), r["abrev"], font=_f(BOLD, 27 * SS), fill=tinta, anchor="lm")
    d.text(((w - 14) * SS, (h // 2 + 2) * SS), f"{r['pos']}º", font=_f(BEBAS, 38 * SS),
           fill=tinta, anchor="rm")
    return _reducir(img)


def _texto(texto, fuente, size, color, ancho=None):
    ft = _ajusta(texto, fuente, size, 20, ancho) if ancho else _f(fuente, size * SS)
    x0, y0, x1, y1 = ft.getbbox(texto, anchor="ls")
    img = Image.new("RGBA", (x1 - x0 + 4 * SS, y1 - y0 + 4 * SS), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((2 * SS - x0, 2 * SS - y0), texto, font=ft, fill=color, anchor="ls")
    return _reducir(img)


def _pildora(texto, size=30, fondo=NEGRO, color=BLANCO, alto=68, margen=36, ancho_max=940):
    ft = _ajusta(texto, BOLD, size, 20, ancho_max - 2 * margen)
    w = int(ft.getlength(texto) / SS) + 2 * margen
    img, d = _lienzo(w, alto)
    d.rounded_rectangle([0, 0, w * SS - 1, alto * SS - 1], radius=alto * SS // 2, fill=fondo)
    d.text((w * SS // 2, alto * SS // 2), texto, font=ft, fill=color, anchor="mm")
    return _reducir(img)


def _pega(lienzo, sprite, x, y, alfa=1.0, escala=1.0, centro=False):
    """Pega un elemento. (x, y) es la esquina, o el centro si centro=True."""
    if alfa <= 0:
        return
    if escala != 1.0:
        sprite = sprite.resize((max(1, round(sprite.width * escala)),
                                max(1, round(sprite.height * escala))), Image.BILINEAR)
    if centro:
        x, y = x - sprite.width / 2, y - sprite.height / 2
    m = sprite.getchannel("A")
    if alfa < 1:
        m = m.point(lambda v: int(v * alfa))
    lienzo.paste(sprite, (round(x), round(y)), m)


def _sale(t, t0, dur=0.32):
    """Avance 0..1 con frenada suave."""
    p = min(1.0, max(0.0, (t - t0) / dur))
    return 1 - (1 - p) ** 3


def _rebote(t, t0, dur=0.34):
    """Entra un poco mas grande y se asienta: da pegada al revelar."""
    p = min(1.0, max(0.0, (t - t0) / dur))
    return 1 + 0.16 * (1 - p) ** 2


# -------------------------------------------------------------- escenas

def _prepara(equipos):
    s = {}
    fac, dif = equipos[0], equipos[-1]
    j0, j1 = rango_jornadas(equipos)
    s["marca"] = _texto("AUTOGOAL", BEBAS, 44, NEGRO)
    s["rango"] = (f"JORNADAS {j0} A {j1}" if j0 else "PRÓXIMOS 5 PARTIDOS")

    top5 = {e["full"] for e in equipos[:5]}
    s["duelo"] = {"Real Madrid CF", "FC Barcelona"} <= top5
    s["h1"] = _texto("¿QUIÉN TIENE", BEBAS, 168, NEGRO, 940)
    s["h2"] = _texto("EL CALENDARIO", BEBAS, 168, NEGRO, 940)
    s["h3"] = _texto("MÁS FÁCIL?", BEBAS, 214, BLANCO, 860)
    s["hrango"] = _texto(f"{s['rango']} · LALIGA", BOLD, 34, GRIS)

    s["tit2"] = _texto("LOS 5 MÁS FÁCILES", BEBAS, 118, NEGRO, 900)
    s["sub2"] = _texto("PUESTO MEDIO DE SUS 5 PRÓXIMOS RIVALES", BOLD, 28, ORO, 900)
    s["filas"] = []
    for i, e in enumerate(equipos[:5]):
        s["filas"].append({
            "num": _texto(str(i + 1), BEBAS, 92 if i == 0 else 74,
                          ORO if i == 0 else GRIS_CLARO),
            "cap": _capsula(e["full"], _nombre_reel(e["corto"]), 830,
                            112 if i == 0 else 98, 46 if i == 0 else 42,
                            f"{_num(e['media'])}º"),
            "hueco": _hueco(830, 112 if i == 0 else 98, i == 0),
            "chips": [_chip(r, 154, 58) for r in e["rivales"]],
        })

    s["tit3"] = _texto("¿Y EL MÁS DIFÍCIL?", BEBAS, 118, NEGRO, 900)
    s["cap3"] = _capsula(dif["full"], _nombre_reel(dif["corto"]), 920, 160, 68,
                         f"{_num(dif['media'])}º")
    s["hueco3"] = _hueco(920, 160, True)
    s["sub3"] = _texto("SUS 5 PRÓXIMOS RIVALES", BOLD, 30, ORO)
    s["riv3"] = []
    for r in dif["rivales"]:
        img, d = _lienzo(920, 116)
        cap = _capsula(r["full"], _nombre_reel(r["corto"]), 630, 108, 44)
        d.rounded_rectangle([0, 4 * SS, 116 * SS, 112 * SS], radius=26 * SS,
                            fill=_color_dif(r["pos"]))
        d.text((58 * SS, 61 * SS), f"{r['pos']}º", font=_f(BEBAS, 64 * SS),
               fill=NEGRO if _color_dif(r["pos"]) == AMBAR else BLANCO, anchor="mm")
        d.text((902 * SS, 58 * SS), "CASA" if r["casa"] else "FUERA",
               font=_f(BOLD, 32 * SS), fill=GRIS, anchor="rm")
        base = _reducir(img)
        base.paste(cap, (136, 4), cap.getchannel("A"))
        s["riv3"].append(base)

    s["tit4"] = _texto("LOS 20 CALENDARIOS", BEBAS, 92, NEGRO, 900)
    s["cta"] = _pildora(f"MÁNDASELO A UNO {_de(fac['corto']).upper()}", 32)
    s["cta2"] = _pildora(SIGUENOS, 32)
    s["ley"] = _texto("MAYÚSCULA: EN CASA  ·  minúscula: fuera", BOLD, 26, GRIS)
    s["usuario"] = _texto("@autogoal.es", BOLD, 36, NEGRO)
    s["tabla"] = [_fila_tabla(i, e) for i, e in enumerate(equipos)]
    return s


FILA_H = 57


def _fila_tabla(i, e):
    img, d = _lienzo(930, FILA_H)
    if i % 2 == 0:
        d.rounded_rectangle([0, 1 * SS, 930 * SS, (FILA_H - 2) * SS], radius=10 * SS, fill=FILA_ALT)
    cy = FILA_H * SS // 2
    col = _rgb(get_equipo(e["full"])["color"])
    d.rounded_rectangle([14 * SS, 12 * SS, 24 * SS, (FILA_H - 12) * SS], radius=4 * SS, fill=col)
    d.text((40 * SS, cy), _breve(e["corto"]), font=_f(SEMI, 32 * SS), fill=NEGRO, anchor="lm")
    x = 300
    for r in e["rivales"]:
        c = _color_dif(r["pos"])
        d.rounded_rectangle([x * SS, 6 * SS, (x + 116) * SS, (FILA_H - 7) * SS],
                            radius=10 * SS, fill=c)
        d.text(((x + 58) * SS, cy), r["abrev"] if r["casa"] else r["abrev"].lower(),
               font=_f(BOLD, 28 * SS), fill=NEGRO if c == AMBAR else BLANCO, anchor="mm")
        x += 124
    return _reducir(img)


def _franja_equipos(equipos, t):
    """Banda con los colores de los 20 equipos: presenta el tema sin texto."""
    n = len(equipos)
    w = 940 / n
    img, d = _lienzo(940, 26)
    k = int(t * 9) % n
    for i in range(n):
        e = equipos[(i + k) % n]
        d.rounded_rectangle([int(i * w * SS) + 3 * SS, 0, int((i + 1) * w * SS) - 3 * SS, 26 * SS],
                            radius=8 * SS, fill=_rgb(get_equipo(e["full"])["color"]))
    return _reducir(img)


def _bloque(nombre_full, texto, w, h, size):
    """Tarjeta plana del equipo, como las del resultado de la Story."""
    img, d = _lienzo(w, h)
    eq = get_equipo(nombre_full)
    d.rectangle([0, 0, w * SS, h * SS], fill=_rgb(eq["color"]))
    d.text((w * SS // 2, h * SS // 2 + 6 * SS), texto,
           font=_ajusta(texto, BEBAS, size, 60, w - 60), fill=_rgb(eq["texto"]), anchor="mm")
    return _reducir(img)


def _escena1(im, s, equipos, t):
    # La clave de la pregunta late una vez. En el frame 0 ya esta en su sitio:
    # es la portada y lo primero que ve quien viene deslizando.
    late = 1 + 0.05 * max(0.0, 1 - abs(t - 0.28) / 0.2)
    if s["duelo"]:
        _pega(im, s["b_izq"], 0, 300)
        _pega(im, s["b_der"], 620, 300)
        _pega(im, s["b_vs"], 540, 530, centro=True)
        _pega(im, s["h1p"], 540, 868, centro=True)
        y = 1066
    else:
        _pega(im, s["h1"], 540, 500, centro=True)
        _pega(im, s["h2"], 540, 690, centro=True)
        y = 930
    bw, bh = (s["h3"].width + 100) * late, (s["h3"].height + 76) * late
    ImageDraw.Draw(im).rounded_rectangle([540 - bw / 2, y - bh / 2, 540 + bw / 2, y + bh / 2],
                                         radius=36, fill=NEGRO)
    _pega(im, s["h3"], 540, y, escala=late, centro=True)
    _pega(im, s["hrango"], 540, y + 214, centro=True)
    _pega(im, _franja_equipos(equipos, t), 70, y + 290)


def _escena2(im, s, t):
    _pega(im, s["tit2"], 540, 296, centro=True)
    _pega(im, s["sub2"], 540, 382, centro=True)
    y = 440
    for i, fila in enumerate(s["filas"]):
        t0 = T_FILAS[4 - i]
        p = _sale(t, t0)
        alto = fila["cap"].height
        cy = y + alto / 2
        _pega(im, fila["num"], 74, cy, centro=True)
        if p <= 0:
            espera = 1 + (0.02 if i == 0 else 0) * max(0.0, 1 - abs((t % 0.5) - 0.12) / 0.12)
            _pega(im, fila["hueco"], 535, cy, escala=espera, centro=True)
        else:
            esc = _rebote(t, t0, 0.4) if i == 0 else 1 + 0.4 * (_rebote(t, t0, 0.3) - 1)
            _pega(im, fila["cap"], 535, cy, escala=esc, centro=True)
            for k, ch in enumerate(fila["chips"]):
                q = _sale(t, t0 + 0.14 + 0.05 * k, 0.22)
                _pega(im, ch, 124 + k * 165, y + alto + 12 + (1 - q) * 14, alfa=q)
        y += alto + 12 + 58 + 38


def _escena3(im, s, t):
    _pega(im, s["tit3"], 540, 310, centro=True)
    if t < T_REVELA:
        _pega(im, s["hueco3"], 540, 492, centro=True)
    else:
        _pega(im, s["cap3"], 540, 492, escala=_rebote(t, T_REVELA, 0.4), centro=True)
        _pega(im, s["sub3"], 540, 640, alfa=_sale(t, T_REVELA + 0.15), centro=True)
    for i, r in enumerate(s["riv3"]):
        q = _sale(t, T_RIVALES[i], 0.26)
        _pega(im, r, 80 + (1 - q) * 120, 694 + i * 146, alfa=q)


def _escena4(im, s, t):
    p = _sale(t, T_TABLA, 0.25)
    _pega(im, s["tit4"], 540, 196, centro=True)
    late = 1 + 0.03 * max(0.0, 1 - abs(((t - T_TABLA) % 1.0) - 0.12) / 0.12)
    _pega(im, s["cta2" if t - T_TABLA >= T_CAMBIO else "cta"], 540, 284, escala=late, centro=True)
    for i, f in enumerate(s["tabla"]):
        q = _sale(t, T_TABLA + 0.02 * i, 0.2)
        _pega(im, f, 40 + (1 - q) * 60, 340 + i * (FILA_H + 1), alfa=q)
    _pega(im, s["ley"], 540, 340 + 20 * (FILA_H + 1) + 28, alfa=p, centro=True)


def _frame(s, equipos, t):
    im = Image.new("RGB", (ANCHO, ALTO), FONDO)
    if t < T_FILAS[0]:
        _escena1(im, s, equipos, t)
    elif t < T_DIFICIL:
        _escena2(im, s, t)
    elif t < T_TABLA:
        _escena3(im, s, t)
    else:
        _escena4(im, s, t)
    if t < T_TABLA:
        _pega(im, s["marca"], 540, 176, centro=True)
        ImageDraw.Draw(im).rectangle([468, 204, 612, 209], fill=ORO)
    # En la pestaña Reels esto queda bajo la interfaz; en el perfil, firma.
    _pega(im, s["usuario"], 540, 1790, centro=True)
    return im


def _ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def codificar(ruta, duracion, dibuja, golpes=(), climax=None, con_sonido=True):
    """Monta el MP4: dibuja(t) da el fotograma del segundo t, y encima va la musica."""
    ruta = Path(ruta)
    wav = ruta.with_suffix(".wav")
    if con_sonido:
        sonido.generar(wav, duracion, golpes=golpes, climax=climax)
    cmd = [_ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{ANCHO}x{ALTO}", "-r", str(FPS), "-i", "-"]
    if con_sonido:
        cmd += ["-i", str(wav), "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-shortest"]
    # Meta exige MP4 sin "edit lists" y ffmpeg las mete por defecto: de ahi -bf 0 y
    # -use_editlist 0.
    cmd += ["-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", "18",
            "-preset", "medium", "-g", "60", "-bf", "0", "-use_editlist", "0",
            "-movflags", "+faststart", str(ruta)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(duracion * FPS)):
        p.stdin.write(dibuja(i / FPS).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("ffmpeg fallo al montar el Reel")
    if con_sonido:
        wav.unlink(missing_ok=True)
    return ruta


def generar(equipos, ruta=None, con_sonido=True):
    CARPETA_SALIDA.mkdir(exist_ok=True)
    ruta = Path(ruta or CARPETA_SALIDA / "reel_calendario.mp4")
    s = _prepara(equipos)
    if s["duelo"]:
        s["b_izq"] = _bloque("Real Madrid CF", "MADRID", 460, 460, 200)
        s["b_der"] = _bloque("FC Barcelona", "BARÇA", 460, 460, 200)
        s["b_vs"] = _texto("VS", BEBAS, 96, NEGRO)
        s["h1p"] = _texto("¿QUIÉN TIENE EL CALENDARIO", BEBAS, 112, NEGRO, 980)

    return codificar(ruta, T_FIN, lambda t: _frame(s, equipos, t),
                     golpes=T_FILAS[:4] + [T_REVELA, T_TABLA], climax=T_FILAS[4],
                     con_sonido=con_sonido)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos", help="JSON guardado en vez de la API")
    ap.add_argument("--salida")
    a = ap.parse_args()
    equipos = calcular(*cargar_datos(a.datos))
    j0, j1 = rango_jornadas(equipos)
    print(f"Jornadas {j0} a {j1}")
    for i, e in enumerate(equipos, 1):
        print(f"{i:>2}. {_nombre_reel(e['corto']):<24} {_num(e['media']):>5}  "
              + " ".join(f"{r['abrev']}{'' if r['casa'] else '*'}({r['pos']})" for r in e["rivales"]))
    ruta = generar(equipos, a.salida)
    texto = pie_de_foto(equipos)
    ruta.with_suffix(".txt").write_text(texto, encoding="utf-8")
    ruta.with_suffix(".marca").write_text(marca(equipos), encoding="utf-8")
    print("\nReel:", ruta, "\n\nPie de foto:\n" + texto)


if __name__ == "__main__":
    main()
