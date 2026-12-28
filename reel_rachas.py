"""
Reel "Rachas", para entre semana, con la jornada ya acabada.

Guion (unos 11 segundos):
  1. Gancho: la racha mas llamativa, como pregunta. ¿Cuanto lleva sin ganar el Malaga?
  2. Los partidos caen uno a uno y el contador sube hasta la respuesta.
  3. Los ultimos 5 de los 20 equipos: cada uno busca el suyo.

Las cuentas las hace rachas.py. Aqui solo se dibuja y se escribe el pie.

Uso:
  python reel_rachas.py                     con la API
  python reel_rachas.py --datos datos.json  con un JSON guardado
"""

import argparse
import json
from math import ceil
from pathlib import Path

from PIL import Image, ImageDraw

from en_juego import comprobar, proxima_jornada
from equipos import con_articulo, de_equipo, get_equipo, popular
from rachas import elegir, forma, historial, llamativas, marca
from reel import _rgb
from reel_calendario import (
    ALTO, ANCHO, BEBAS, BLANCO, BOLD, CARPETA_SALIDA, FILA_ALT, FONDO, GRIS, GRIS_CLARO, NEGRO,
    ORO, ROJO, SEMI, SIGUENOS, SIGUENOS_PIE, SS, T_CAMBIO, T_PIDE, VERDE, _ajusta, _bloque, _f, _lienzo,
    _pega, _pildora, _rebote, _reducir, _sale, _texto, cargar_datos, codificar)

T_CUENTA = 1.25                     # se acaba el gancho
FILA_H = 57
COLOR = {"G": VERDE, "E": (138, 144, 156), "P": ROJO}
GANCHO = {"sin ganar": "SIN GANAR?", "ganando": "GANANDO?", "sin perder": "SIN PERDER?",
          "perdiendo": "PERDIENDO?", "sin marcar": "SIN MARCAR?", "sin encajar": "SIN ENCAJAR?"}
MESES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre")


# ------------------------------------------------------------------ textos

def _cuantos(tipo):
    """Lo que se cuenta: '17' + 'partidos', 'sin ganar'."""
    return {"ganando": ("victorias", "seguidas"),
            "perdiendo": ("derrotas", "seguidas")}.get(tipo, ("partidos", tipo))


def frase(r):
    return f"{len(r.partidos)} {' '.join(_cuantos(r.tipo))}"


def _n(n, uno, varios):
    return f"{n} {uno if n == 1 else varios}"


def detalle(r):
    """De que esta hecha la racha y desde cuando."""
    g = sum(p.favor > p.contra for p in r.partidos)
    e = sum(p.favor == p.contra for p in r.partidos)
    d = len(r.partidos) - g - e
    favor, contra = sum(p.favor for p in r.partidos), sum(p.contra for p in r.partidos)
    trozos = {"sin ganar": [(e, "empate", "empates"), (d, "derrota", "derrotas")],
              "sin perder": [(g, "victoria", "victorias"), (e, "empate", "empates")],
              "sin marcar": [(contra, "gol en contra", "goles en contra")],
              "sin encajar": [(favor, "gol a favor", "goles a favor")]}.get(
        r.tipo, [(favor, "gol a favor", "goles a favor"), (contra, "en contra", "en contra")])
    que = " y ".join(_n(*x) for x in trozos if x[0]) or _n(*trozos[0])
    dia = r.partidos[0].fecha
    desde = "que empezó la Liga" if r.completa else f"el {dia.day} de {MESES[dia.month - 1]}"
    return f"{que} desde {desde}"


def pie_de_foto(r, otras, jornada):
    articulo, corto = popular(r.equipo)
    lineas = [f"¿Cuánto lleva {r.tipo} {con_articulo(r.equipo)}? 👇", "",
              f"{frase(r)}: {detalle(r)}.", ""]
    if otras:
        lineas.append("Otras rachas en LaLiga:")
        lineas += [f"· {popular(o.equipo)[1]}: {frase(o)}" for o in otras[:4]] + [""]
    lineas += ["¿Cómo llega el tuyo? Te leemos.", f"Y mándaselo a uno {de_equipo(r.equipo)} 😏", "",
               SIGUENOS_PIE, "", f"{marca(r, jornada)}.", "Datos: football-data.org", ""]
    tags = ["LaLiga", "futbol"] + [get_equipo(x.equipo)["hashtag"] for x in [r] + otras[:3]]
    return "\n".join(lineas + [" ".join(f"#{t}" for t in dict.fromkeys(tags))])


# ------------------------------------------------------------------ piezas

def _ficha(p, equipo, w, h):
    """Un partido: marcador oficial, sobre el color de lo que le paso al protagonista."""
    img, d = _lienzo(w, h)
    letra = "G" if p.favor > p.contra else "E" if p.favor == p.contra else "P"
    d.rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=20 * SS, fill=COLOR[letra])
    suave = tuple(int(c + (255 - c) * 0.72) for c in COLOR[letra])
    tam = min(h * 0.62, w * 0.4)
    y1, y2 = h * 0.24, h * 0.63
    for x, eq, goles in ((0.27, p.casa, p.goles[0]), (0.73, p.fuera, p.goles[1])):
        propio = BLANCO if eq == equipo else suave
        d.text((x * w * SS, y1 * SS), get_equipo(eq)["abrev"], font=_f(BOLD, int(h * 0.2) * SS),
               fill=propio, anchor="mm")
        d.text((x * w * SS, y2 * SS), str(goles), font=_f(BEBAS, int(tam) * SS), fill=propio,
               anchor="mm")
    d.rounded_rectangle([(w / 2 - 9) * SS, (y2 - 6) * SS, (w / 2 + 9) * SS, (y2 - 1) * SS],
                        radius=2 * SS, fill=suave)
    return _reducir(img)


def _rejilla(n):
    """Donde va cada ficha: columnas, tamano y esquinas. La ultima fila, centrada."""
    x0, y0, ancho, alto, sep = 75, 424, 930, 740, 14
    col = 2 if n <= 4 else 3 if n <= 9 else 4 if n <= 20 else 5 if n <= 30 else 6
    filas = ceil(n / col)
    w = (ancho - sep * (col - 1)) // col
    h = min(190, int(w * 0.62), (alto - sep * (filas - 1)) // filas)
    y0 += (alto - filas * h - sep * (filas - 1)) // 2
    sitios = []
    for i in range(n):
        f, c = divmod(i, col)
        en_fila = min(col, n - f * col)
        x = x0 + (ancho - en_fila * w - sep * (en_fila - 1)) / 2 + c * (w + sep)
        sitios.append((x, y0 + f * (h + sep)))
    return w, h, sitios


def _contador(n, tipo, final=False):
    """El numero y lo que cuenta. Al llegar al final se enciende."""
    que, como = (x.upper() for x in _cuantos(tipo))
    if n == 1:
        que = {"PARTIDOS": "PARTIDO", "VICTORIAS": "VICTORIA", "DERROTAS": "DERROTA"}[que]
        como = {"SEGUIDAS": ""}.get(como, como)
    num, f1 = _f(BEBAS, 300 * SS), _f(BEBAS, 112 * SS)
    a = num.getlength(str(n)) / SS
    b = max(f1.getlength(que), f1.getlength(como)) / SS
    w, h = int(a + b + 28 + 110), 252
    img, d = _lienzo(w, h)
    if final:
        d.rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=36 * SS, fill=NEGRO)
    tinta = BLANCO if final else NEGRO
    d.text((55 * SS, (h / 2 + 14) * SS), str(n), font=num, fill=ORO if final else NEGRO, anchor="lm")
    x = (55 + a + 28) * SS
    d.text((x, (h / 2 - 48) * SS), que, font=f1, fill=tinta, anchor="lm")
    d.text((x, (h / 2 + 58) * SS), como, font=f1, fill=tinta, anchor="lm")
    return _reducir(img)


def _fila(i, equipo, letras, puntos):
    img, d = _lienzo(930, FILA_H)
    cy = FILA_H * SS // 2
    if i % 2 == 0:
        d.rounded_rectangle([0, SS, 930 * SS, (FILA_H - 2) * SS], radius=10 * SS, fill=FILA_ALT)
    d.text((62 * SS, cy + 2 * SS), str(i + 1), font=_f(BEBAS, 40 * SS),
           fill=ORO if i == 0 else GRIS_CLARO, anchor="rm")
    d.rounded_rectangle([82 * SS, 12 * SS, 92 * SS, (FILA_H - 12) * SS], radius=4 * SS,
                        fill=_rgb(get_equipo(equipo)["color"]))
    nombre = popular(equipo)[1]
    d.text((110 * SS, cy), nombre, font=_ajusta(nombre, SEMI, 33, 22, 330), fill=NEGRO, anchor="lm")
    r = 20 * SS
    for k, letra in enumerate(letras):
        x = (506 + 54 * (k + 5 - len(letras))) * SS
        d.ellipse([x - r, cy - r, x + r, cy + r], fill=COLOR[letra])
        d.text((x, cy), letra, font=_f(BOLD, 22 * SS), fill=BLANCO, anchor="mm")
    d.text((900 * SS, cy + 2 * SS), str(puntos), font=_f(BEBAS, 46 * SS), fill=NEGRO, anchor="rm")
    return _reducir(img)


# ------------------------------------------------------------------ escenas

def _tiempos(n):
    """
    Cuando cae cada ficha y cuando llega la respuesta, siempre al ritmo de la musica
    (120 pulsaciones): cuantas mas fichas, mas deprisa.
    """
    paso = 0.5 if n <= 6 else 0.25 if n <= 11 else 0.125
    climax = ceil((T_CUENTA + 0.25 + (n - 1) * paso) * 2) / 2
    return [climax - (n - 1 - i) * paso for i in range(n)], climax


def _prepara(r, tabla_forma, jornada):
    n, nombre = len(r.partidos), popular(r.equipo)[1].upper()
    s = {"marca": _texto("AUTOGOAL", BEBAS, 44, NEGRO), "usuario": _texto("@autogoal.es", BOLD, 36, NEGRO)}
    s["bloque"] = _bloque(r.equipo, nombre, 1080, 460, 330)
    s["h1"] = _texto("¿CUÁNTO LLEVA", BEBAS, 128, NEGRO, 960)
    s["h2"] = _texto(GANCHO[r.tipo], BEBAS, 214, BLANCO, 860)
    s["h3"] = _texto(f"RACHAS DE LALIGA · TRAS LA JORNADA {jornada}", BOLD, 34, GRIS, 960)
    s["banda"] = _bloque(r.equipo, nombre, 1080, 150, 136)
    w, h, sitios = _rejilla(n)
    s["fichas"] = [(_ficha(p, r.equipo, w, h), x + w / 2, y + h / 2)
                   for p, (x, y) in zip(r.partidos, sitios)]
    s["t"], s["climax"] = _tiempos(n)
    s["t_tabla"] = s["climax"] + 2.0
    s["cuenta"] = [_contador(i, r.tipo) for i in range(1, n)] + [_contador(n, r.tipo, True)]
    s["detalle"] = _texto(detalle(r).upper(), BOLD, 30, GRIS, 960)
    s["tit"] = _texto("¿CÓMO LLEGA EL TUYO?", BEBAS, 118, NEGRO, 930)
    s["cta"] = _pildora(f"MÁNDASELO A UNO {de_equipo(r.equipo).upper()}", 32)
    s["cta2"] = _pildora(SIGUENOS, 32)
    s["cab"] = [(_texto("ÚLTIMOS 5 PARTIDOS", BOLD, 22, GRIS), 654), (_texto("PTS", BOLD, 22, GRIS), 918)]
    s["filas"] = [_fila(i, *f) for i, f in enumerate(tabla_forma)]
    s["ley"] = _texto("G GANADO · E EMPATADO · P PERDIDO · EL ÚLTIMO, A LA DERECHA", BOLD, 24, GRIS, 960)
    return s


def _escena_gancho(im, s, t):
    # En el fotograma 0 ya esta todo en su sitio: es la portada.
    late = 1 + 0.05 * max(0.0, 1 - abs(t - 0.28) / 0.2)
    _pega(im, s["bloque"], 0, 300)
    _pega(im, s["h1"], 540, 868, centro=True)
    y = 1066
    bw, bh = (s["h2"].width + 100) * late, (s["h2"].height + 76) * late
    ImageDraw.Draw(im).rounded_rectangle([540 - bw / 2, y - bh / 2, 540 + bw / 2, y + bh / 2],
                                         radius=36, fill=NEGRO)
    _pega(im, s["h2"], 540, y, escala=late, centro=True)
    _pega(im, s["h3"], 540, y + 214, centro=True)


def _escena_cuenta(im, s, t):
    _pega(im, s["banda"], 0, 240)
    van = sum(t >= t0 for t0 in s["t"])
    for (ficha, x, y), t0 in zip(s["fichas"][:van], s["t"]):
        _pega(im, ficha, x, y, escala=_rebote(t, t0, 0.24), centro=True)
    if van:
        final = van == len(s["t"])
        _pega(im, s["cuenta"][van - 1], 540, 1332, centro=True,
              escala=_rebote(t, s["climax"], 0.4) if final else 1)
        p = _sale(t, s["climax"] + 0.35, 0.3)
        _pega(im, s["detalle"], 540, 1496 + (1 - p) * 20, alfa=p, centro=True)


def _escena_tabla(im, s, t):
    t -= s["t_tabla"]
    _pega(im, s["tit"], 540, 180, centro=True)
    late = 1 + 0.03 * max(0.0, 1 - abs((t % 1.0) - 0.12) / 0.12)
    _pega(im, s["cta2" if t >= T_CAMBIO else "cta"], 540, 272, escala=late, centro=True)
    for pieza, x in s["cab"]:
        _pega(im, pieza, x, 332, centro=True)
    for i, f in enumerate(s["filas"]):
        q = _sale(t, 0.02 * i, 0.2)
        _pega(im, f, 40 + (1 - q) * 60, 348 + i * FILA_H, alfa=q)
    _pega(im, s["ley"], 540, 348 + 20 * FILA_H + 24, alfa=_sale(t, 0.4, 0.2), centro=True)


def _frame(s, t):
    im = Image.new("RGB", (ANCHO, ALTO), FONDO)
    if t < T_CUENTA:
        _escena_gancho(im, s, t)
    elif t < s["t_tabla"]:
        _escena_cuenta(im, s, t)
    else:
        _escena_tabla(im, s, t)
    pide = t - s["climax"] - T_PIDE
    if 0 <= pide and t < s["t_tabla"]:
        _pega(im, s["cta"], 540, 176, alfa=_sale(pide, 0, 0.2), escala=_rebote(pide, 0), centro=True)
    elif t < s["t_tabla"]:
        _pega(im, s["marca"], 540, 176, centro=True)
        ImageDraw.Draw(im).rectangle([468, 204, 612, 209], fill=ORO)
    _pega(im, s["usuario"], 540, 1790, centro=True)
    return im


def generar(r, tabla_forma, jornada, ruta, con_sonido=True):
    s = _prepara(r, tabla_forma, jornada)
    return codificar(ruta, s["t_tabla"] + 5.0, lambda t: _frame(s, t),
                     golpes=[T_CUENTA, s["t_tabla"]], climax=s["climax"], con_sonido=con_sonido)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos", help="JSON guardado en vez de la API")
    ap.add_argument("--salida")
    a = ap.parse_args()
    tabla, partidos = cargar_datos(a.datos)
    comprobar(tabla, partidos)
    jornada = proxima_jornada(partidos)[0] - 1
    registro = Path("reels.json")
    publicados = json.loads(registro.read_text(encoding="utf-8-sig")) if registro.exists() else {}
    r = elegir(partidos, jornada, publicados)
    if not r:
        raise SystemExit("No hay ninguna racha que llame la atencion.")
    otras = [o for o in llamativas(partidos) if o.equipo != r.equipo]
    print(f"Tras la jornada {jornada}. Protagonista: {popular(r.equipo)[1]}, {frase(r)} ({detalle(r)})")
    for o in otras:
        print(f"  {popular(o.equipo)[1]}: {frase(o)}")
    tabla_forma = forma(partidos, tabla)
    for i, (e, letras, puntos) in enumerate(tabla_forma, 1):
        print(f"{i:>2} {popular(e)[1]:<14} {letras} {puntos}")
    assert len(tabla_forma) == 20 and all(len(h) >= 5 for h in historial(partidos).values())
    CARPETA_SALIDA.mkdir(exist_ok=True)
    ruta = generar(r, tabla_forma, jornada, Path(a.salida or CARPETA_SALIDA / "reel_rachas.mp4"))
    texto = pie_de_foto(r, otras, jornada)
    ruta.with_suffix(".txt").write_text(texto, encoding="utf-8")
    ruta.with_suffix(".marca").write_text(marca(r, jornada), encoding="utf-8")
    print("\nReel:", ruta, "\n\nPie de foto:\n" + texto)


if __name__ == "__main__":
    main()
