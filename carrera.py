"""
Motor de carreras de barras: quien va ganando, partido a partido, hasta el final.

Un segundo de gancho con dos nombres que todo el mundo conoce y, enseguida, la
carrera: las barras adelantan y se dejan adelantar al ritmo de la musica, y la
respuesta no llega hasta la meta.

Lo usan los Reels de carreras (goleadores, puntos, rachas). Cada uno trae sus
corredores y su linea de tiempo; aqui solo se anima y se dibuja.
"""

import math

from PIL import Image, ImageDraw

from equipos import get_equipo
from reel import FRANJA_DIAGONAL, _rgb, _sin_tildes, _texto_sobre
from reel_calendario import (
    ALTO, ANCHO, BEBAS, BLANCO, BOLD, FONDO, FPS, GRIS, GRIS_CLARO, NEGRO, ORO, SEMI,
    SIGUENOS, SS,
    _ajusta, _bloque, _capsula, _f, _lienzo, _pega, _pildora, _reducir, _sale, _texto, codificar)

FILAS = 7
X0, ALTO_BARRA, PASO_FILA = 126, 96, 110
Y0 = 560
LARGO_MIN, LARGO_MAX = 560, 900
COLA = 312                          # tramo final de la capsula: franja, circulo y remate
TIC = 0.25                          # media pulsacion a 120: cada tic, las barras se recolocan
SUAVE = 0.07                        # lo que tardan en hacerlo


class Corredor:
    """
    Una barra: nombre y camisetas, una lista de (desde que hito, linea pequena o
    None, equipo que le da el color). Un jugador puede cambiar de equipo a mitad.
    """

    def __init__(self, clave, nombre, camisetas):
        self.clave, self.nombre, self.camisetas = clave, nombre, camisetas

    def camiseta(self, i):
        return max(k for k, (desde, _, _) in enumerate(self.camisetas) if desde <= i or k == 0)


def _posiciones(valores, desde):
    """Orden de los corredores: mas valor primero; a igualdad, quien llego antes."""
    return sorted(valores, key=lambda c: (-valores[c], desde[c]))


def simular(corredores, hitos, t_salida, t_meta, t_fin):
    """
    hitos: lista de {clave: valor acumulado}, uno por partido, en orden.
    Devuelve, para cada fotograma, donde esta cada barra. Avanza a tics, no
    partido a partido: entre salto y salto da tiempo a leer.
    """
    n = len(hitos)
    tope = max(max(h.values()) for h in hitos)
    llega = {c.clave: 0 for c in corredores}        # en que hito alcanzo su valor actual
    ordenes = []
    antes = {c.clave: 0 for c in corredores}
    for i, h in enumerate(hitos):
        for c in corredores:
            if h.get(c.clave, 0) != antes[c.clave]:
                llega[c.clave] = i
                antes[c.clave] = h.get(c.clave, 0)
        ordenes.append((dict(antes), {k: r for r, k in enumerate(_posiciones(antes, llega))}))

    k = 1 - math.exp(-1 / (FPS * SUAVE))
    tics = round((t_meta - t_salida) / TIC)
    cuadros, y, largo, visto, ultimo = [], {}, {}, {}, {}
    for f in range(int(t_fin * FPS) + 1):
        t = f / FPS
        tic = min(tics, max(0, int((t - t_salida) / TIC + 1e-6)))
        i = min(n - 1, round((tic + 1) / (tics + 1) * n) - 1)
        valores, puesto = ordenes[i]
        cuadro = {}
        for c in corredores:
            q = c.clave
            fila = min(puesto[q], FILAS)
            yo = Y0 + fila * PASO_FILA
            lo = LARGO_MIN + (LARGO_MAX - LARGO_MIN) * valores[q] / tope
            ao = 1.0 if puesto[q] < FILAS else 0.0
            if f == 0:
                y[q], largo[q], visto[q], ultimo[q] = yo, lo, ao, (valores[q], -9)
            if visto[q] < 0.05 and ao:
                y[q] = Y0 + (FILAS - 0.4) * PASO_FILA       # entra desde abajo
            y[q] += (yo - y[q]) * k
            largo[q] += (lo - largo[q]) * k
            visto[q] += (ao - visto[q]) * k
            if valores[q] != ultimo[q][0]:
                ultimo[q] = (valores[q], t)
            cuadro[q] = (y[q], largo[q], visto[q], valores[q], t - ultimo[q][1], puesto[q])
        cuadros.append((i, cuadro))
    return cuadros


# ------------------------------------------------------------------ dibujo

def _sprite(nombre, sub, equipo):
    """Capsula a su largo maximo. Al vuelo se pega el principio y el final."""
    img = _capsula(equipo, " ", LARGO_MAX, ALTO_BARRA, 40, iz=0.66, grosor=0.07)
    # Con franja, el nombre tiene que caber antes de que empiece.
    hueco = 264 if _sin_tildes(equipo).lower() in FRANJA_DIAGONAL else 330
    franja_clara = img.getpixel((LARGO_MAX // 3, ALTO_BARRA // 2))[:3]
    tinta = _texto_sobre(franja_clara)
    capa, d = _lienzo(LARGO_MIN - 150, ALTO_BARRA)
    if sub:
        d.text((36 * SS, 38 * SS), nombre, font=_ajusta(nombre, BOLD, 40, 24, hueco),
               fill=tinta, anchor="lm")
        d.text((37 * SS, 71 * SS), sub.upper(), font=_ajusta(sub.upper(), SEMI, 22, 16, hueco - 36),
               fill=tinta, anchor="lm")
    else:
        d.text((36 * SS, 49 * SS), nombre, font=_ajusta(nombre, BOLD, 44, 24, hueco),
               fill=tinta, anchor="lm")
    return img, _reducir(capa), tinta == NEGRO and franja_clara == BLANCO


def _circulo(valor, borde):
    img, d = _lienzo(120, 76)
    d.rounded_rectangle([SS, SS, 119 * SS, 75 * SS], radius=37 * SS, fill=BLANCO,
                        outline=(178, 185, 199) if borde else None, width=3 * SS)
    d.text((60 * SS, 41 * SS), str(valor), font=_f(BEBAS, 58 * SS), fill=NEGRO, anchor="mm")
    return _reducir(img)


class Dibujo:
    """
    textos: gancho ([(texto, equipo), (texto, equipo)], los dos nombres del
    principio), h1 (pregunta), h2 (caja negra), h3 (letra pequena), final1 y
    final2 (lo mismo al llegar a la meta), equipo_final (color de la caja) y cta.
    rotulo(i) da el texto grande de abajo para el partido i: el mes o la jornada.
    cola, si la hay, es (segundo, funcion): una escena mas despues de la meta.
    """

    def __init__(self, corredores, hitos, textos, rotulo, t_salida, t_meta, t_fin, cola=None):
        self.t_salida, self.t_meta, self.t_fin, self.cola = t_salida, t_meta, t_fin, cola
        self.cuadros = simular(corredores, hitos, t_salida, t_meta, t_fin)
        self.corredores = {c.clave: c for c in corredores}
        self.sprites = {(c.clave, k): _sprite(c.nombre, sub, eq)
                        for c in corredores for k, (_, sub, eq) in enumerate(c.camisetas)}
        (n1, e1), (n2, e2) = textos["gancho"]
        self.bloques = [(_bloque(e1, n1, 460, 460, 200), 0), (_bloque(e2, n2, 460, 460, 200), 620)]
        self.vs = _texto("VS", BEBAS, 96, NEGRO)
        self.g1 = _texto(textos["h1"], BEBAS, 128, NEGRO, 960)
        self.g2 = _texto(textos["h2"], BEBAS, 214, BLANCO, 860)
        self.g3 = _texto(textos["h3"], BOLD, 34, GRIS, 960)
        self.circulos, self.rotulos, self.rotulo = {}, {}, rotulo
        self.total = len(hitos)
        self.marca = _texto("AUTOGOAL", BEBAS, 44, NEGRO)
        self.usuario = _texto("@autogoal.es", BOLD, 36, NEGRO)
        self.h1 = _texto(textos["h1"], BEBAS, 112, NEGRO, 940)
        self.h2 = _texto(textos["h2"], BEBAS, 150, BLANCO, 820)
        self.h3 = _texto(textos["h3"], BOLD, 27, GRIS, 900)
        self.f1 = _texto(textos["final1"], BEBAS, 112, NEGRO, 940)
        eq = get_equipo(textos["equipo_final"])
        self.f2 = _texto(textos["final2"], BEBAS, 150, _rgb(eq["texto"]), 860)
        self.f3 = _texto(textos.get("final3", textos["h3"]), BOLD, 27, GRIS, 900)
        self.color_final = _rgb(eq["color"])
        self.cta = _pildora(textos["cta"], 34, alto=76, ancho_max=940)
        self.sigue = _texto(textos.get("sigue", SIGUENOS), BOLD, 27, GRIS, 940)
        self.puestos = [_texto(str(i + 1), BEBAS, 78 if i == 0 else 64,
                               ORO if i == 0 else GRIS_CLARO) for i in range(FILAS)]

    def _gancho(self, im, t):
        for pieza, x in self.bloques:
            _pega(im, pieza, x, 300)
        pulso = 1 + 0.16 * max(0.0, 1 - (t % 0.5) / 0.18) * (t >= 0.5)
        _pega(im, self.vs, 540, 530, escala=pulso, centro=True)
        _pega(im, self.g1, 540, 868, centro=True)
        late = 1 + 0.05 * max(0.0, 1 - abs(t - 0.28) / 0.2)
        bw, bh = (self.g2.width + 100) * late, (self.g2.height + 76) * late
        ImageDraw.Draw(im).rounded_rectangle([540 - bw / 2, 1066 - bh / 2, 540 + bw / 2,
                                              1066 + bh / 2], radius=36, fill=NEGRO)
        _pega(im, self.g2, 540, 1066, escala=late, centro=True)
        _pega(im, self.g3, 540, 1280, centro=True)

    def _barra(self, im, clave, i, y, largo, visto, valor, hace):
        capsula, letras, blanca = self.sprites[clave, self.corredores[clave].camiseta(i)]
        largo = int(round(largo))
        # La que se cae de la lista se apaga antes de pisar el rotulo de abajo.
        fuera = max(0.0, y - (Y0 + (FILAS - 1) * PASO_FILA)) / (0.5 * PASO_FILA)
        alfa = min(1.0, visto) * max(0.0, 1 - fuera)
        if alfa < 0.02:
            return
        _pega(im, capsula.crop((0, 0, largo - COLA + 1, ALTO_BARRA)), X0, y, alfa=alfa)
        _pega(im, capsula.crop((LARGO_MAX - COLA, 0, LARGO_MAX, ALTO_BARRA)),
              X0 + largo - COLA, y, alfa=alfa)
        _pega(im, letras, X0, y, alfa=alfa)
        if (valor, blanca) not in self.circulos:
            self.circulos[valor, blanca] = _circulo(valor, blanca)
        # El circulo da un golpe cada vez que suma.
        golpe = 1 + 0.22 * max(0.0, 1 - hace / 0.22)
        _pega(im, self.circulos[valor, blanca], X0 + largo - 70, y + ALTO_BARRA / 2, alfa=alfa,
              escala=golpe, centro=True)

    def __call__(self, t):
        im = Image.new("RGB", (ANCHO, ALTO), FONDO)
        d = ImageDraw.Draw(im)
        _pega(im, self.usuario, 540, 1790, centro=True)
        if self.cola and t >= self.cola[0]:
            self.cola[1](im, t - self.cola[0])
            return im
        if t < self.t_salida:
            _pega(im, self.marca, 540, 176, centro=True)
            d.rectangle([468, 204, 612, 209], fill=ORO)
            self._gancho(im, t)
            return im
        _pega(im, self.marca, 540, 142, centro=True)
        d.rectangle([468, 170, 612, 175], fill=ORO)
        fin = t >= self.t_meta
        _pega(im, self.f1 if fin else self.h1, 540, 250, centro=True)
        caja = self.f2 if fin else self.h2
        golpe = 1 + 0.10 * max(0.0, 1 - (t - self.t_meta) / 0.3) if fin else 1.0
        bw, bh = (caja.width + 84) * golpe, 154 * golpe
        d.rounded_rectangle([540 - bw / 2, 400 - bh / 2, 540 + bw / 2, 400 + bh / 2], radius=30,
                            fill=self.color_final if fin else NEGRO)
        # Lo que cuelga (la cedilla) no cuenta para centrar.
        _pega(im, caja, 540, 402 + max(0, caja.height - 108) / 2, escala=golpe, centro=True)
        _pega(im, self.f3 if fin else self.h3, 540, 510, centro=True)

        i, cuadro = self.cuadros[min(len(self.cuadros) - 1, int(round(t * FPS)))]
        for r, s in enumerate(self.puestos):
            _pega(im, s, 68, Y0 + r * PASO_FILA + ALTO_BARRA / 2, centro=True)
        # De abajo arriba, para que quien adelanta pase por encima.
        orden = sorted(cuadro.items(), key=lambda kv: -kv[1][5])
        for clave, (y, largo, visto, valor, hace, _) in orden:
            self._barra(im, clave, i, y, largo, visto, valor, hace)

        ypie = Y0 + FILAS * PASO_FILA
        if not fin:
            texto = self.rotulo(i)
            if texto not in self.rotulos:
                self.rotulos[texto] = _texto(texto, BEBAS, 128, NEGRO, 700)
            _pega(im, self.rotulos[texto], 540, ypie + 62, centro=True)
            y = ypie + 138
            d.rounded_rectangle([126, y, 1026, y + 14], radius=7, fill=(222, 226, 233))
            x = 126 + 900 * (i + 1) / self.total
            d.rounded_rectangle([126, y, max(140, x), y + 14], radius=7, fill=ORO)
        else:
            q = _sale(t, self.t_meta + 0.35, 0.3)
            late = 1 + 0.03 * max(0.0, 1 - abs(((t - self.t_meta) % 1.0) - 0.12) / 0.12)
            _pega(im, self.cta, 540, ypie + 56, alfa=q, escala=late, centro=True)
            _pega(im, self.sigue, 540, ypie + 130, alfa=_sale(t, self.t_meta + 0.7, 0.3), centro=True)
        return im


def montar(ruta, dibujo, golpes=(), con_sonido=True):
    return codificar(ruta, dibujo.t_fin, dibujo, golpes=golpes, climax=dibujo.t_meta,
                     con_sonido=con_sonido)
