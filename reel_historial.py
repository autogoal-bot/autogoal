"""
Reel "Cuenta pendiente", para los dias de partido.

Guion (unos 9 segundos):
  1. Gancho: ¿Cuanto lleva sin ganar el Espanyol al Barça?
  2. Los partidos caen uno a uno, corren los años y el contador sube hasta la respuesta.
  3. La ultima vez que gano.
  4. El partido de hoy: ¿se acaba?

Las cuentas las hace historial.py. Aqui solo se dibuja y se escribe el pie.

Uso:
  python reel_historial.py                     con la API. Si hoy no toca ninguna y no
                                               se va a publicar, ensaya con la siguiente
  python reel_historial.py --datos datos.json --dia "2027-01-02 12:00"
"""

import argparse
import json
import os
from datetime import datetime, time, timedelta, timezone
from math import ceil
from pathlib import Path

from PIL import Image, ImageDraw

from equipos import a_equipo, con_articulo, de_equipo, get_equipo, popular
from historial import MADRID, _kickoff, elegir, marca
from reel import _rgb
from reel_calendario import (
    ALTO, ANCHO, BEBAS, BLANCO, BOLD, CARPETA_SALIDA, FONDO, GRIS, NEGRO, ORO, SIGUENOS,
    SIGUENOS_PIE, SS, T_PIDE, _ajusta, _bloque, _f, _lienzo, _pega, _pildora, _rebote, _reducir,
    _sale, _texto, cargar_datos, codificar, etiquetas)
from reel_en_juego import _bloques
from reel_rachas import MESES, T_CUENTA, _contador, _ficha, _n, _rejilla

CONTADOR = {"": "sin ganarle", "fuera": "visitas", "casa": "en casa"}
DONDE = {"": "", "fuera": " allí", "casa": " en casa"}      # la ultima vez que gano...


# ------------------------------------------------------------------ textos

def contra_quien(c):
    """'al Barça', 'en casa del Atlético', 'en casa al Sevilla'."""
    return {"": a_equipo(c.rival), "fuera": f"en casa {de_equipo(c.rival)}",
            "casa": f"en casa {a_equipo(c.rival)}"}[c.campo]


def _fecha(dia):
    return f"{dia.day} de {MESES[dia.month - 1]} de {dia.year}"


def hace(desde, hoy):
    """'casi 18 años', '7 años'."""
    anos = (hoy - desde).days / 365.25
    return f"casi {ceil(anos)} años" if anos % 1 >= 0.8 else f"{int(anos)} años"


def detalle(c):
    e = sum(p.favor == p.contra for p in c.partidos)
    d = len(c.partidos) - e
    return " y ".join(_n(*x) for x in ((e, "empate", "empates"), (d, "derrota", "derrotas")) if x[0])


def _resultado(p):
    return f"{popular(p.casa)[1]} {p.goles[0]}-{p.goles[1]} {popular(p.fuera)[1]}"


def pie_de_foto(c, m, hoy):
    k, n = _kickoff(m), len(c.partidos)
    que = {"": f"{n} partidos de Liga seguidos", "fuera": f"{n} visitas de Liga seguidas",
           "casa": f"{n} partidos de Liga seguidos en casa"}[c.campo]
    yo = con_articulo(c.equipo)
    lineas = [f"¿Cuánto lleva {yo} sin ganar {contra_quien(c)}? 👇", "", f"{que}: {detalle(c)}."]
    if c.ultima:
        lineas.append(f"La última vez que ganó{DONDE[c.campo]}, el {_fecha(c.ultima.fecha)}: "
                      f"{_resultado(c.ultima)}.")
    else:
        lineas.append(f"Nunca le ha ganado {'ahí ' if c.campo == 'fuera' else ''}en Primera.")
    casa, fuera = popular(m["homeTeam"]["name"])[1], popular(m["awayTeam"]["name"])[1]
    lineas += ["", f"Hoy, a las {k:%H:%M}, {casa}-{fuera}. ¿Se acaba?", "", SIGUENOS_PIE, "",
               f"{marca(c, hoy)}. Solo cuentan los partidos de Liga en Primera.",
               "Datos: football-data.org y football-data.co.uk", "", etiquetas([c.equipo, c.rival])]
    return "\n".join(lineas)


# ------------------------------------------------------------------ piezas

def _caja(texto, equipo, alto_letra, ancho_max):
    """Texto dentro de una caja con los colores del equipo."""
    eq = get_equipo(equipo)
    t = _texto(texto, BEBAS, alto_letra, _rgb(eq["texto"]), ancho_max)
    w, h = t.width + 100, t.height + 76
    img, d = _lienzo(w, h)
    d.rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=36 * SS, fill=_rgb(eq["color"]))
    img = _reducir(img)
    img.alpha_composite(t, (50, 38))
    return img


def _banda(equipo, nombre, ano):
    """La franja del protagonista, con el año por el que va la cuenta."""
    img, d = _lienzo(1080, 150)
    eq = get_equipo(equipo)
    tinta = _rgb(eq["texto"])
    d.rectangle([0, 0, 1080 * SS, 150 * SS], fill=_rgb(eq["color"]))
    d.text((75 * SS, 81 * SS), nombre, font=_ajusta(nombre, BEBAS, 120, 60, 620), fill=tinta, anchor="lm")
    d.text((1005 * SS, 81 * SS), str(ano), font=_f(BEBAS, 120 * SS), fill=tinta, anchor="rm")
    return _reducir(img)


def _marcador(equipo, goles, gana):
    """Media ficha del ultimo triunfo: el equipo y sus goles."""
    img, d = _lienzo(930, 220)
    eq = get_equipo(equipo)
    nombre = popular(equipo)[1].upper()
    d.rounded_rectangle([0, 0, 930 * SS - 1, 220 * SS - 1], radius=30 * SS, fill=_rgb(eq["color"]))
    d.text((52 * SS, 118 * SS), nombre, font=_ajusta(nombre, BEBAS, 150, 70, 620),
           fill=_rgb(eq["texto"]), anchor="lm")
    d.rounded_rectangle([738 * SS, 26 * SS, 904 * SS, 194 * SS], radius=22 * SS, fill=BLANCO)
    d.text((821 * SS, 119 * SS), str(goles), font=_f(BEBAS, 170 * SS),
           fill=NEGRO if gana else GRIS, anchor="mm")
    return _reducir(img)


# ------------------------------------------------------------------ escenas

def _tiempos(n):
    """La respuesta, siempre a los 3,5 segundos como mucho y al ritmo de la musica."""
    paso = 0.25 if n <= 9 else 0.125 if n <= 17 else 0.0625
    climax = ceil((T_CUENTA + 0.25 + (n - 1) * paso) * 2) / 2
    return [climax - (n - 1 - i) * paso for i in range(n)], climax


def _prepara(c, m, hoy):
    n, nombre, k = len(c.partidos), popular(c.equipo)[1].upper(), _kickoff(m)
    casa, fuera = m["homeTeam"]["name"], m["awayTeam"]["name"]
    s = {"marca": _texto("AUTOGOAL", BEBAS, 44, NEGRO), "usuario": _texto("@autogoal.es", BOLD, 36, NEGRO)}
    s["bloque"] = _bloque(c.equipo, nombre, 1080, 460, 330)
    s["h1"] = _texto("¿CUÁNTO LLEVA SIN GANAR", BEBAS, 128, NEGRO, 960)
    s["h2"] = _caja(f"{contra_quien(c)}?".upper(), c.rival, 214, 860)
    s["h3"] = _texto(f"EN LIGA · HOY SE VEN A LAS {k:%H:%M}", BOLD, 34, GRIS, 960)
    s["bandas"] = {a: _banda(c.equipo, nombre, a) for a in {p.fecha.year for p in c.partidos}}
    w, h, sitios = _rejilla(n)
    s["fichas"] = [(_ficha(p, c.equipo, w, h), x + w / 2, y + h / 2)
                   for p, (x, y) in zip(c.partidos, sitios)]
    s["anos"] = [p.fecha.year for p in c.partidos]
    s["t"], s["climax"] = _tiempos(n)
    que = CONTADOR[c.campo]
    s["cuenta"] = [_contador(i, que) for i in range(1, n)] + [_contador(n, que, True)]
    s["detalle"] = _texto(f"{detalle(c)} en Liga".upper(), BOLD, 34, GRIS, 960)
    s["pide"] = _pildora("¿SE ACABA HOY?", 34)
    s["ultima"] = None
    if c.ultima:
        u = c.ultima
        s["ultima"] = [_marcador(u.casa, u.goles[0], u.casa == c.equipo),
                       _marcador(u.fuera, u.goles[1], u.fuera == c.equipo)]
        s["tit3"] = _texto(f"LA ÚLTIMA VEZ QUE GANÓ{DONDE[c.campo].upper()}", BEBAS, 130, NEGRO, 940)
        s["sub3"] = _texto(f"HACE {hace(u.fecha, hoy)}".upper(), BOLD, 44, ORO, 900)
        s["dia3"] = _texto(_fecha(u.fecha).upper(), BEBAS, 92, NEGRO, 900)
    s["t3"] = s["climax"] + 1.5
    s["t4"] = s["t3"] + 2.0 if c.ultima else s["climax"] + 2.0
    s["bloques"], s["vs"] = _bloques([casa, fuera]), _texto("VS", BEBAS, 96, NEGRO)
    s["h4"] = _texto(f"HOY, A LAS {k:%H:%M}", BEBAS, 128, NEGRO, 960)
    s["h5"] = _texto("¿SE ACABA?", BEBAS, 214, BLANCO, 860)
    s["cta"] = _pildora(SIGUENOS, 32)
    return s


def _escena_gancho(im, s, t):
    # En el fotograma 0 ya esta todo en su sitio: es la portada.
    late = 1 + 0.05 * max(0.0, 1 - abs(t - 0.28) / 0.2)
    _pega(im, s["bloque"], 0, 300)
    _pega(im, s["h1"], 540, 860, centro=True)
    _pega(im, s["h2"], 540, 1072, escala=late, centro=True)
    _pega(im, s["h3"], 540, 1290, centro=True)


def _escena_cuenta(im, s, t):
    van = sum(t >= t0 for t0 in s["t"])
    _pega(im, s["bandas"][s["anos"][max(0, van - 1)]], 0, 240)
    for (ficha, x, y), t0 in zip(s["fichas"][:van], s["t"]):
        _pega(im, ficha, x, y, escala=_rebote(t, t0, 0.24), centro=True)
    if van:
        final = van == len(s["t"])
        _pega(im, s["cuenta"][van - 1], 540, 1332, centro=True,
              escala=_rebote(t, s["climax"], 0.4) if final else 1)
        p = _sale(t, s["climax"] + 0.35, 0.3)
        _pega(im, s["detalle"], 540, 1500 + (1 - p) * 20, alfa=p, centro=True)


def _escena_ultima(im, s, t):
    t -= s["t3"]
    _pega(im, s["tit3"], 540, 330, centro=True)
    _pega(im, s["sub3"], 540, 440, centro=True)
    for i, ficha in enumerate(s["ultima"]):
        q = _sale(t, 0.08 * i, 0.24)
        _pega(im, ficha, 75 + (1 - q) * 120, 540 + 244 * i, alfa=q)
    _pega(im, s["dia3"], 540, 1110, centro=True, alfa=_sale(t, 0.3, 0.25))


def _escena_hoy(im, s, t):
    t -= s["t4"]
    for pieza, x, y in s["bloques"]:
        _pega(im, pieza, x, y)
    _pega(im, s["vs"], 540, 530, centro=True)
    _pega(im, s["h4"], 540, 868, centro=True)
    late = 1 + 0.05 * max(0.0, 1 - abs((t % 1.0) - 0.28) / 0.2)
    bw, bh = (s["h5"].width + 100) * late, (s["h5"].height + 76) * late
    ImageDraw.Draw(im).rounded_rectangle([540 - bw / 2, 1066 - bh / 2, 540 + bw / 2, 1066 + bh / 2],
                                         radius=36, fill=NEGRO)
    _pega(im, s["h5"], 540, 1066, escala=late, centro=True)
    _pega(im, s["cta"], 540, 1290, centro=True, alfa=_sale(t, 0.5, 0.25))


def _frame(s, t):
    im = Image.new("RGB", (ANCHO, ALTO), FONDO)
    if t < T_CUENTA:
        _escena_gancho(im, s, t)
    elif t < (s["t3"] if s["ultima"] else s["t4"]):
        _escena_cuenta(im, s, t)
    elif t < s["t4"]:
        _escena_ultima(im, s, t)
    else:
        _escena_hoy(im, s, t)
    pide = t - s["climax"] - T_PIDE
    if 0 <= pide and t < s["t4"]:
        _pega(im, s["pide"], 540, 176, alfa=_sale(pide, 0, 0.2), escala=_rebote(pide, 0), centro=True)
    else:
        _pega(im, s["marca"], 540, 176, centro=True)
        ImageDraw.Draw(im).rectangle([468, 204, 612, 209], fill=ORO)
    _pega(im, s["usuario"], 540, 1790, centro=True)
    return im


def generar(c, m, hoy, ruta, con_sonido=True):
    s = _prepara(c, m, hoy)
    golpes = [T_CUENTA, s["t4"]] + ([s["t3"]] if s["ultima"] else [])
    return codificar(ruta, s["t4"] + 2.5, lambda t: _frame(s, t), golpes=sorted(golpes),
                     climax=s["climax"], con_sonido=con_sonido)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos", help="JSON guardado en vez de la API")
    ap.add_argument("--dia", help="'2027-01-02 12:00', hora de Madrid, para probar")
    ap.add_argument("--salida")
    a = ap.parse_args()
    _, partidos = cargar_datos(a.datos)
    ahora = datetime.fromisoformat(a.dia).replace(tzinfo=MADRID) if a.dia else datetime.now(timezone.utc)
    registro = Path("reels.json")
    publicados = json.loads(registro.read_text(encoding="utf-8-sig")) if registro.exists() else {}
    hallada = elegir(partidos, publicados, ahora)
    if not hallada and os.environ.get("PUBLICAR") != "SI":
        for d in range(1, 15):                  # ensayo: la del proximo dia de partido
            otro = datetime.combine(ahora.astimezone(MADRID).date() + timedelta(days=d), time(10), MADRID)
            hallada = elegir(partidos, publicados, otro)
            if hallada:
                ahora = otro
                print(f"Hoy no toca ninguna. Ensayo con la del {otro:%d/%m/%Y}.")
                break
    if not hallada:
        raise SystemExit("Hoy no hay ninguna cuenta pendiente que llame la atencion.")
    (c, m), hoy = hallada, ahora.astimezone(MADRID).date()
    for p in c.partidos:
        print(f"  {p.fecha}  {_resultado(p)}")
    CARPETA_SALIDA.mkdir(exist_ok=True)
    ruta = generar(c, m, hoy, Path(a.salida or CARPETA_SALIDA / "reel_historial.mp4"))
    texto = pie_de_foto(c, m, hoy)
    ruta.with_suffix(".txt").write_text(texto, encoding="utf-8")
    ruta.with_suffix(".marca").write_text(marca(c, hoy), encoding="utf-8")
    print("\nReel:", ruta, "\n\nPie de foto:\n" + texto)


if __name__ == "__main__":
    main()
