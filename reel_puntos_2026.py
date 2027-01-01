"""
Especial de fin de ano: quien ha sumado mas puntos en LaLiga en 2026, y en que
puesto ha quedado cada uno de los 20 de Primera.
"""

import argparse
from pathlib import Path

from anuario import ASCENDIDOS, DESCENDIDOS, cargar, mes
from carrera import FILAS, Corredor, Dibujo, montar
from equipos import get_equipo, popular
from reel import _rgb
from reel_calendario import (
    BEBAS, BOLD, CARPETA_SALIDA, FILA_ALT, GRIS, GRIS_CLARO, NEGRO, ORO, SEMI, SIGUENOS,
    SIGUENOS_PIE, SS, _ajusta, _f,
    _lienzo, _pega, _pildora, _reducir, _sale, _texto)

# La gente ve 3,9 s de media (Reel del 27-12-2026): la respuesta, cerca de ahi.
T_SALIDA, T_META, T_TABLA, T_FIN = 1.0, 4.5, 6.5, 11.5
MARCA = "La clasificación de LaLiga en 2026"
FILA_H = 57


def linea_de_tiempo(partidos):
    """Puntos acumulados tras cada partido, y el balance final de cada equipo."""
    b = {}                              # equipo: [ganados, empatados, perdidos, favor, contra]
    hitos = []
    for p in partidos:
        gc, gf = p["marcador"]
        for eq, f, c in ((p["casa"], gc, gf), (p["fuera"], gf, gc)):
            x = b.setdefault(eq, [0] * 5)
            x[0 if f > c else 1 if f == c else 2] += 1
            x[3] += f
            x[4] += c
        hitos.append({eq: 3 * x[0] + x[1] for eq, x in b.items()})
    return hitos, b


def _fila(i, eq, balance):
    img, d = _lienzo(930, FILA_H)
    cy = FILA_H * SS // 2
    if i % 2 == 0:
        d.rounded_rectangle([0, SS, 930 * SS, (FILA_H - 2) * SS], radius=10 * SS, fill=FILA_ALT)
    g, e, p, _, _ = balance
    d.text((62 * SS, cy + 2 * SS), str(i + 1), font=_f(BEBAS, 40 * SS),
           fill=ORO if i == 0 else GRIS_CLARO, anchor="rm")
    d.rounded_rectangle([82 * SS, 12 * SS, 92 * SS, (FILA_H - 12) * SS], radius=4 * SS,
                        fill=_rgb(get_equipo(eq)["color"]))
    nombre = popular(eq)[1] + ("*" if eq in ASCENDIDOS else "")
    d.text((110 * SS, cy), nombre, font=_ajusta(nombre, SEMI, 33, 22, 330), fill=NEGRO, anchor="lm")
    for x, n in ((560, g), (650, e), (740, p)):
        d.text((x * SS, cy), str(n), font=_f(SEMI, 30 * SS), fill=GRIS, anchor="mm")
    d.text((900 * SS, cy + 2 * SS), str(3 * g + e), font=_f(BEBAS, 46 * SS), fill=NEGRO, anchor="rm")
    return _reducir(img)


def _tabla(balance):
    equipos = [e for e in balance if e not in DESCENDIDOS]
    orden = sorted(equipos, key=lambda e: (-(3 * balance[e][0] + balance[e][1]),
                                           balance[e][4] - balance[e][3]))
    tit = _texto("¿Y EL TUYO EN 2026?", BEBAS, 118, NEGRO, 930)
    pil = _pildora(SIGUENOS, 30, ancho_max=960)
    cab = [(_texto(t, BOLD, 22, GRIS), x) for t, x in
           (("G", 600), ("E", 690), ("P", 780), ("PTS", 918))]
    filas = [_fila(i, e, balance[e]) for i, e in enumerate(orden)]
    nota = _texto("* Ascendidos: solo desde agosto", BOLD, 24, GRIS)

    def dibuja(im, t):
        _pega(im, tit, 540, 180, centro=True)
        _pega(im, pil, 540, 272, centro=True)
        for s, x in cab:
            _pega(im, s, x, 330, centro=True)
        for i, f in enumerate(filas):
            q = _sale(t, 0.02 * i, 0.2)
            _pega(im, f, 40 + (1 - q) * 60, 348 + i * FILA_H, alfa=q)
        _pega(im, nota, 540, 348 + 20 * FILA_H + 24, alfa=_sale(t, 0.4, 0.2), centro=True)
    return dibuja, orden


def preparar():
    partidos = cargar()
    hitos, balance = linea_de_tiempo(partidos)
    dentro = set()
    for h in hitos:
        dentro |= set(sorted(h, key=lambda e: -h[e])[:FILAS + 3])
    corredores = [Corredor(e, popular(e)[1], [(0, None, e)]) for e in sorted(dentro)]
    barsa = balance["FC Barcelona"]
    assert barsa[:3] == [33, 0, 5], "han cambiado los datos"
    textos = {"gancho": [("MADRID", "Real Madrid CF"), ("BARÇA", "FC Barcelona")],
              "h1": "¿QUIÉN SUMÓ MÁS PUNTOS", "h2": "EN 2026?",
              "h3": "SOLO LALIGA, DE ENERO A DICIEMBRE",
              "final1": "EL MEJOR DE 2026", "final2": "BARÇA, 99 PUNTOS",
              "final3": "33 VICTORIAS, 5 DERROTAS Y NI UN EMPATE",
              "equipo_final": "FC Barcelona", "cta": "MÁNDASELO A UNO DEL MADRID"}
    tabla, orden = _tabla(balance)
    return Dibujo(corredores, hitos, textos, lambda i: mes(partidos, i),
                  T_SALIDA, T_META, T_FIN, cola=(T_TABLA, tabla)), balance, orden


def pie_de_foto(balance, orden):
    pts = lambda e: 3 * balance[e][0] + balance[e][1]
    lineas = ["¿Quién sumó más puntos en LaLiga en 2026? 👇", ""]
    lineas += [f"{i}. {popular(e)[1]}: {pts(e)}" for i, e in enumerate(orden[:6], 1)]
    lineas += ["", "El Barça ha jugado 38 partidos, una liga entera, y no ha empatado ninguno: "
                   "33 victorias y 5 derrotas.", "",
               "¿En qué puesto quedó el tuyo? Te leemos.",
               "Mándaselo a uno del Madrid 😏", "",
               SIGUENOS_PIE, "",
               f"{MARCA}, de enero a diciembre. Los tres ascendidos cuentan desde agosto.", "",
               "#LaLiga #futbol #FCBarcelona #RealMadrid #Atleti #Villarreal #RealBetis"]
    return "\n".join(lineas)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida")
    a = ap.parse_args()
    CARPETA_SALIDA.mkdir(exist_ok=True)
    ruta = Path(a.salida or CARPETA_SALIDA / "reel_puntos_2026.mp4")
    dibujo, balance, orden = preparar()
    for i, e in enumerate(orden, 1):
        g, x, p, f, c = balance[e]
        print(f"{i:>2} {popular(e)[1]:<14} {g + x + p} {g}-{x}-{p} {f}:{c} {3 * g + x}")
    montar(ruta, dibujo, golpes=[1.0, T_TABLA])
    texto = pie_de_foto(balance, orden)
    ruta.with_suffix(".txt").write_text(texto, encoding="utf-8")
    ruta.with_suffix(".marca").write_text(MARCA, encoding="utf-8")
    print("\nReel:", ruta, "\n\nPie de foto:\n" + texto)


if __name__ == "__main__":
    main()
