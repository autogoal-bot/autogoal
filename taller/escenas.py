"""Las escenas de "El autogol". Cada una sabe dibujarse en el segundo u y que sonidos lleva."""
import math, os, re, sys
for _k in ("FOOTBALL_DATA_TOKEN", "PAGE_ACCESS_TOKEN", "INSTAGRAM_ACCOUNT_ID", "IMGBB_API_KEY"):
    os.environ.setdefault(_k, "x")
REPO = next(r for r in (os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "/home/claude/autogoal") if os.path.exists(r + "/reel_calendario.py"))
os.chdir(REPO); sys.path.insert(0, REPO)      # las tipografias y el sonido son los del bot
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from reel_calendario import (ALTO, ANCHO, BEBAS, BLANCO, BOLD, FILA_ALT, FONDO, FPS, GRIS, GRIS_CLARO, NEGRO, ORO, SEMI, SS,
                             _f, _lienzo, _pega, _pildora, _rebote, _reducir, _sale, _texto)


AMARILLA, ROJA, LINEA = (255, 212, 0), (214, 20, 40), (222, 226, 233)
OSC = (24, 26, 31)
# clave de los datos: (nombre grande, nombre normal, fondo, tinta, color de barra)
EQ = {
    "Real Madrid": ("REAL MADRID", "Real Madrid", BLANCO, NEGRO, (176, 184, 199)), "Barcelona": ("BARÇA", "Barcelona", (165, 0, 68), BLANCO, None),
    "Ath Madrid": ("ATLETI", "Atlético", (203, 53, 36), BLANCO, None), "Ath Bilbao": ("ATHLETIC", "Athletic", (200, 20, 34), BLANCO, None),
    "Sociedad": ("REAL SOCIEDAD", "R. Sociedad", (0, 88, 160), BLANCO, None), "Betis": ("BETIS", "Betis", (0, 137, 70), BLANCO, None),
    "Sevilla": ("SEVILLA", "Sevilla", (206, 0, 34), BLANCO, None), "Valencia": ("VALENCIA", "Valencia", (238, 134, 0), NEGRO, None),
    "Villarreal": ("VILLARREAL", "Villarreal", (250, 214, 50), NEGRO, (238, 196, 20)), "La Coruna": ("DÉPOR", "Deportivo", (0, 100, 180), BLANCO, None),
    "Espanol": ("ESPANYOL", "Espanyol", (0, 118, 192), BLANCO, None), "Leganes": ("LEGANÉS", "Leganés", (0, 88, 160), BLANCO, None),
    "Mallorca": ("MALLORCA", "Mallorca", (200, 16, 46), BLANCO, None), "Zaragoza": ("ZARAGOZA", "Zaragoza", (20, 80, 170), BLANCO, None),
    "Getafe": ("GETAFE", "Getafe", (0, 92, 169), BLANCO, None), "Vallecano": ("RAYO", "Rayo", (226, 32, 42), BLANCO, None),
    "Santander": ("RACING", "Racing", (0, 128, 64), BLANCO, None), "Alaves": ("ALAVÉS", "Alavés", (20, 60, 160), BLANCO, None),
    "Malaga": ("MÁLAGA", "Málaga", (0, 130, 200), BLANCO, None), "Celta": ("CELTA", "Celta", (116, 178, 230), NEGRO, None),
    "Osasuna": ("OSASUNA", "Osasuna", (170, 20, 40), BLANCO, None), "Elche": ("ELCHE", "Elche", (0, 110, 60), BLANCO, None),
    "Levante": ("LEVANTE", "Levante", (140, 20, 60), BLANCO, None), "Granada": ("GRANADA", "Granada", (200, 16, 46), BLANCO, None),
    "Cadiz": ("CÁDIZ", "Cádiz", (246, 205, 30), NEGRO, None), "Eibar": ("EIBAR", "Eibar", (40, 70, 150), BLANCO, None),
    "Huesca": ("HUESCA", "Huesca", (30, 50, 110), BLANCO, None), "Valladolid": ("VALLADOLID", "Valladolid", (92, 44, 131), BLANCO, None),
    "Almeria": ("ALMERÍA", "Almería", (210, 30, 40), BLANCO, None), "Girona": ("GIRONA", "Girona", (200, 20, 40), BLANCO, None),
    "Sp Gijon": ("SPORTING", "Sporting", (210, 20, 40), BLANCO, None), "Oviedo": ("OVIEDO", "Oviedo", (0, 70, 160), BLANCO, None),
    "Las Palmas": ("LAS PALMAS", "Las Palmas", (250, 210, 0), NEGRO, None),
}


def nombre(e): return EQ[e][1] if e in EQ else e
def colores(e, orden=0):
    if e in EQ: return EQ[e][2], EQ[e][3]
    return (OSC, BLANCO) if orden == 0 else (BLANCO, NEGRO)
def barra(e): return (EQ[e][4] or EQ[e][2]) if e in EQ else GRIS


def encaja(texto, fuente, size, ancho):
    """El tamano mas grande que cabe en ese ancho."""
    w = _f(fuente, size * SS).getlength(texto) / SS
    return size if w <= ancho else max(20, int(size * ancho / w))


def mezcla(a, b, k): return tuple(round(x * (1 - k) + y * k) for x, y in zip(a, b))


_TIRAS = {}
def _tira(tam, color):
    """Las diez cifras en una columna, para que giren como en un marcador. Devuelve (imagen, ancho, alto de cada cifra)."""
    if (tam, color) not in _TIRAS:
        f = _f(BEBAS, tam); an = int(max(f.getlength(str(i)) for i in range(10)) * 1.04); x0, y0, x1, y1 = f.getbbox("0", anchor="ls"); cifra = y1 - y0; al = int(cifra * 1.22)
        im = Image.new("RGBA", (an, al * 11), color + (0,)); d = ImageDraw.Draw(im)
        for i in range(11): d.text((an / 2, al * i + (al + cifra) / 2), str(i % 10), font=f, fill=color + (255,), anchor="ms")
        _TIRAS[tam, color] = im.filter(ImageFilter.BoxBlur((0, max(1, tam * .012)))), an, al
    return _TIRAS[tam, color]


def rodillo(im, n, falta, tam, color, x, y, ancho, alfa):
    """El hueco de una cifra que aun no se ha dicho: n gira y se para justo cuando falta = 0."""
    f = _f(BEBAS, tam); _, an, _ = _tira(tam, color); w = sum(an if c.isdigit() else f.getlength(c) for c in n)
    if w > ancho: tam = int(tam * ancho / w); f = _f(BEBAS, tam)
    tira, an, al = _tira(tam, color); w = sum(an if c.isdigit() else f.getlength(c) for c in n); x -= w / 2; borde = int(al * .2)
    ma = Image.new("L", (1, al), 255); [ma.putpixel((0, q), int(255 * (q + 1) / borde)) or ma.putpixel((0, al - 1 - q), int(255 * (q + 1) / borde)) for q in range(borde)]; ma = ma.resize((an, al))
    for j, c in enumerate(n):
        if c.isdigit():
            p = (int(c) + falta * (3.4 + .9 * (j % 3))) % 10; t = tira.crop((0, int(p * al), an, int(p * al) + al))
            t.putalpha(ImageChops.multiply(t.getchannel("A"), ma).point(lambda v: int(v * alfa))); im.paste(t, (int(x), int(y - al / 2)), t); x += an
        else:
            g = _texto(c, BEBAS, tam, color); _pega(im, g, x + f.getlength(c) / 2, y + (al / 1.22 / 2 - g.height / 2 if c in ".," else 0), centro=True, alfa=alfa); x += f.getlength(c)


class Escena:
    oscura = sub = True
    def __init__(self, k, c, dur, primera, valores):
        self.k, self.c, self.dur, self.primera, self.golpes, self.tics = k, c, dur, primera, [], []
        self.memo = {}
        self.prepara(k, valores)
    def cue(self, i, si_no=0.0): return self.c[i] if i < len(self.c) else si_no
    def cache(self, clave, hace):
        if clave not in self.memo: self.memo[clave] = hace()
        return self.memo[clave]
    oscura = False
    sub = True


# ------------------------------------------------------------------ duelo

def _silbato(tinta, hueco):
    img, d = _lienzo(92, 70); s = SS
    d.rounded_rectangle([30*s, 10*s, 88*s, 32*s], radius=6*s, fill=tinta); d.ellipse([6*s, 10*s, 62*s, 66*s], fill=tinta)
    d.ellipse([23*s, 27*s, 45*s, 49*s], fill=hueco); d.rectangle([62*s, 10*s, 70*s, 21*s], fill=hueco)
    return _reducir(img)


def tarjeta(w=70, h=98, giro=9, color=AMARILLA):
    k = 4 if w < 200 else 2
    im = Image.new("RGBA", ((w+60)*k, (h+60)*k), (0, 0, 0, 0)); som = im.copy()
    ImageDraw.Draw(som).rounded_rectangle([34*k, 38*k, (w+34)*k, (h+38)*k], radius=10*k, fill=(0, 0, 0, 90))
    im.alpha_composite(som.filter(ImageFilter.GaussianBlur(7*k))); d = ImageDraw.Draw(im)
    d.rounded_rectangle([30*k, 30*k, (w+30)*k, (h+30)*k], radius=10*k, fill=color, outline=mezcla(color, NEGRO, .1), width=3*k)
    im = im.rotate(giro, Image.BICUBIC, expand=True)
    return im.resize((im.width//k, im.height//k), Image.LANCZOS)


class Duelo(Escena):
    Y = (236, 792)
    def prepara(self, k, _):
        self.pill = _pildora(k["p"], 36) if k.get("p") else None
        q = k.get("cues", ((0, 0, 0), (1, 1, 1))); self.m = []
        for j, (lado, cc) in enumerate(zip(("a", "b"), q)):
            eq, n, l1, l2, ic = k[lado]; fondo, tinta = colores(eq, j)
            img, d = _lienzo(1080, 540); d.rectangle([0, 0, 1080*SS, 540*SS], fill=fondo)
            if fondo == BLANCO:
                for y in (0, 537): d.rectangle([0, y*SS, 1080*SS, (y+3)*SS], fill=LINEA)
            suave = mezcla(tinta, fondo, .34); nb = EQ[eq][0] if eq in EQ else eq
            xn = 888 if len(n) == 1 else 830
            libre = xn - (110 if len(n) == 1 else 215) - 70
            t = encaja(nb, BEBAS, 168, libre if ic == 0 or len(n) > 1 else 660)
            d.text((70*SS, 128*SS), nb, font=_f(BEBAS, t*SS), fill=tinta, anchor="lm")
            d.text((74*SS, 250*SS), l1, font=_f(BOLD, encaja(l1, BOLD, 40, libre)*SS), fill=suave, anchor="lm")
            if l2:
                if ic > 0: d.text((xn*SS, 358*SS), l2, font=_f(BOLD, 42*SS), fill=suave, anchor="mm")
                else: d.text((74*SS, 308*SS), l2, font=_f(BOLD, encaja(l2, BOLD, 40, libre)*SS), fill=suave, anchor="lm")
            base = _reducir(img)
            tam = encaja(n, BEBAS, 400 if ic > 0 else 470, 300 if len(n) == 1 else 360 if " " in n else 430); num = _texto(n, BEBAS, tam, tinta)
            t0, t1, tn = (self.cue(i, .2 + .6*j) for i in cc)
            self.m.append(dict(base=base, num=num, n=n, tam=tam, tinta=tinta, ic=ic, t0=t0, tn=tn, xn=xn, yn=190 if ic > 0 else 274, sil=_silbato(tinta, fondo) if ic > 0 else None,
                               card=tarjeta() if ic > 0 else tarjeta(96, 134, 9, ROJA) if ic < 0 else None))
        for j, h in enumerate(self.m):
            if h["ic"] > 0:
                fin = min(h["tn"] + .55, self.dur - .25) if j else min(h["tn"] + .75, self.m[1]["t0"] - .3 if self.m[1]["t0"] > h["tn"] + .4 else h["tn"] + .75)
                h["fin"] = fin; h["ini"] = h["t0"] - .05; n = h["ic"]
                self.tics += [(h["ini"] + (fin - h["ini"]) / n * (i + .5), 1) for i in range(n)]; self.golpes.append((fin + .06, .5))
            else: self.golpes.append((h["tn"], .55))
        self.juntas = abs(self.m[0]["t0"] - self.m[1]["t0"]) < .05
    def _media(self, im, u, j):
        h, y = self.m[j], self.Y[j]; _pega(im, h["base"], 0, y); todo = self.primera and u < .12
        if h["ic"] > 0 or self.primera or u >= h["tn"]:
            _pega(im, h["num"], h["xn"], y + h["yn"], centro=True, escala=_rebote(u, h["tn"], .3) if u >= h["tn"] else 1)
        else: rodillo(im, h["n"], h["tn"] - u, h["tam"], h["tinta"], h["xn"], y + h["yn"], 440 if len(h["n"]) > 1 else 300, .24 * _sale(u, 0, .2))
        if h["ic"] > 0:
            paso = (h["fin"] - h["ini"]) / h["ic"]; x = 74
            for i in range(h["ic"]):
                ti = h["ini"] + paso*(i+.5); p = max(0, 1 - abs(u - ti - .05)/.13) if not todo else 0
                _pega(im, h["sil"], x + 46, y + 450, centro=True, alfa=1 if u >= ti or todo else .2, escala=1 + .34*p); x += 97
            tc = h["fin"] + .06
            if u >= tc or todo: _pega(im, h["card"], x + 58, y + 446, centro=True, escala=1 if todo else 1 + .9*(1 - _sale(u, tc, .16)))
        elif h["ic"] < 0: _pega(im, h["card"], 140, y + 418, centro=True, escala=1 if todo else .6 + .4*_sale(u, h["tn"] - .1, .2), alfa=1 if todo else _sale(u, h["tn"] - .1, .15))
    def dibuja(self, im, u):
        self._media(im, u, 0); self._media(im, u, 1)
        if not (self.primera and u < .12) and not self.juntas:
            p = _sale(u, self.m[1]["t0"] - .25, .2); listo = _sale(u, max(self.m[1].get("fin", 0), self.m[1]["tn"]) + .5, .25)
            for y, al in ((792, .72*(1-p)), (236, .72*p*(1-listo))):
                if al > 0: im.paste(Image.blend(im.crop((0, y, 1080, y+540)), Image.new("RGB", (1080, 540), FONDO), al), (0, y))


# ------------------------------------------------------------------ graficas

X0, X1 = 72, 1008


def _columna(im, i, n, y0, alto, color, borde=None):
    if abs(alto) < 2: return
    paso = (X1 - X0)/n; w = max(5, paso*.72); x = X0 + paso*(i+.5) - w/2; a, b = sorted((y0 - alto, y0))
    ImageDraw.Draw(im).rounded_rectangle([x, a, x + w, b], radius=min(5, w/2), fill=color, outline=borde, width=(3 if w > 16 else 2) if borde else 0)


class Serie(Escena):
    def prepara(self, k, v):
        self.v = v[k["v"]]; n = len(self.v); self.mx = max(map(abs, self.v)); self.paso = (X1 - X0)/n
        self.t = [_texto(x, BEBAS, 142, NEGRO, 960) for x in k["t"]]; self.s = _texto(k["sub"], BOLD, 30, GRIS, 940)
        self.e = [_texto(k["eje"][0], BOLD, 30, GRIS), _texto(k["eje"][1], BOLD, 30, NEGRO)]
        self.ult = "ultimo" in k; self.et = _pildora(k.get("ultimo") or k["todas"], 32 if self.ult else 48, AMARILLA, NEGRO, 62 if self.ult else 92, 26 if self.ult else 40)
        self.tu = min(.95, self.dur*.45) if self.ult else self.cue(0, self.dur*.6)
        fin = self.tu - .2; self.ti = [self.tu if self.ult and i == n-1 else .04 + (fin - .04)*i/n for i in range(n)]
        self.tics = [(t, .35) for t in self.ti[:-1:2]]; self.golpes = [(self.tu, .55)]
    def dibuja(self, im, u):
        n = len(self.v); base = 1300
        for x, y in ((self.t[0], 330), (self.t[1], 462), (self.s, 566)): _pega(im, x, 540, y, centro=True)
        ImageDraw.Draw(im).rectangle([X0, base, X1, base+4], fill=NEGRO)
        for i, d in enumerate(self.v):
            fuerte = i == n-1 if self.ult else u >= self.tu
            _columna(im, i, n, base, abs(d)/self.mx*(600 if self.ult else 540)*_sale(u, self.ti[i], .3), NEGRO if fuerte else GRIS_CLARO)
        _pega(im, self.e[0], X0 + self.paso*.5 + 24, base + 34, centro=True); _pega(im, self.e[1], X1 - self.paso*.5 - 30, base + 34, centro=True)
        if u >= self.tu:
            x, y = (X1 + 8 - self.et.width/2, base - 646) if self.ult else (540, base - 640)
            _pega(im, self.et, x, y, centro=True, escala=_rebote(u, self.tu, .3), alfa=_sale(u, self.tu, .12))


def _ftxt(v): return f"{v:.1f}".replace(".", ",") if isinstance(v, float) else str(v)


def _fila(pos, eq, valor, prop, p, alto, fuerte, xb=350):
    w, h = 980, alto; img, d = _lienzo(w, h); tinta = BLANCO if fuerte else NEGRO
    if fuerte: d.rounded_rectangle([0, 0, w*SS-1, h*SS-1], radius=12*SS, fill=NEGRO)
    elif pos % 2 == 0: d.rounded_rectangle([0, 0, w*SS-1, h*SS-1], radius=10*SS, fill=FILA_ALT)
    k = h/47; d.text((48*SS, (h/2+2)*SS), f"{pos}", font=_f(BEBAS, int(34*k)*SS), fill=AMARILLA if fuerte else GRIS, anchor="mm")
    ft = BOLD if fuerte else SEMI; d.text((88*SS, h/2*SS), nombre(eq), font=_f(ft, encaja(nombre(eq), ft, int(28*min(k, 1.9)), xb - 104)*SS), fill=tinta, anchor="lm")
    largo = (w - xb - 110)*prop*p
    if largo > 14: d.rounded_rectangle([xb*SS, h*.27*SS, (xb+largo)*SS, h*.73*SS], radius=h*.2*SS, fill=BLANCO if fuerte and eq == "Real Madrid" else barra(eq))
    d.text(((w-26)*SS, (h/2+2)*SS), _ftxt(valor*p if p < 1 and isinstance(valor, float) else valor), font=_f(BEBAS, int(40*k)*SS), fill=tinta, anchor="rm")
    return _reducir(img)


class Tabla(Escena):
    def prepara(self, k, v):
        self.f = v[k["v"]]; self.mx = max(x for _, x in self.f); self.t = _texto(k["t"], BEBAS, 136, NEGRO, 940); self.p = _pildora(k["p"], 32)
        pos = [[e for e, _ in self.f].index(d) for d in k["d"]]; self.d = {i: self.cue(j, .6) for j, i in enumerate(pos)}
        self.golpes = [(t, .4) for t in self.d.values()]; self.tics = [(.04*i, .25) for i in range(8)]
    def dibuja(self, im, u):
        _pega(im, self.t, 540, 300, centro=True); _pega(im, self.p, 540, 396, centro=True)
        for i, (eq, x) in enumerate(self.f):
            if i in self.d and u >= self.d[i]: continue
            if i in self.d and self.k.get("tapa"): _pega(im, self.cache("tapada", self._tapada), 50, 466 + 45*i); continue
            p = round(_sale(u, .02 + .014*i, .4), 2)
            _pega(im, self.cache((i, p), lambda: _fila(i+1, eq, float(x), x/self.mx, p, 45, False)), 50, 466 + 45*i)
        for i, t0 in self.d.items():
            if u >= t0:
                eq, x = self.f[i]; g = self.cache(("g", i), lambda: _fila(i+1, eq, float(x), x/self.mx, 1, 62 if i == 0 else 54, True))
                _pega(im, g, 540, 466 + 45*i + (12 if i == 0 else 22), centro=True, escala=.92 + .1*_sale(u, t0, .2) + .1*max(0, 1 - abs(u - t0 - .12)/.12))


    def _tapada(self):
        img, d = _lienzo(980, 45); d.rounded_rectangle([0, 0, 980*SS-1, 45*SS-1], radius=10*SS, fill=AMARILLA)
        d.text((490*SS, 24*SS), "¿QUIÉN?", font=_f(BEBAS, 40*SS), fill=NEGRO, anchor="mm"); return _reducir(img)


class Barras(Escena):
    """Los primeros de una lista, en grande; el que se pregunta sale tapado hasta su momento."""
    def prepara(self, k, v):
        self.f = v[k["v"]][:6]; self.mx = max(x for _, x in self.f); self.t = _texto(k["t"], BEBAS, 150, NEGRO, 940); self.p = _pildora(k["p"], 36)
        self.i = k["d"]; self.tc = self.cue(0, self.dur*.5); self.golpes = [(self.tc, .7)]; self.tics = [(.05 + .07*i, .5) for i in range(6)]
    def dibuja(self, im, u):
        _pega(im, self.t, 540, 320, centro=True); _pega(im, self.p, 540, 432, centro=True)
        for i, (eq, x) in enumerate(self.f):
            p = round(_sale(u, .05 + .07*i, .4), 2); es = i == self.i; y = 540 + 136*i + 62
            if es and u < self.tc: g = self.cache("tapada", self._tapada)
            else: g = self.cache((i, 1 if es else p), lambda: _fila(i+1, eq, x, x/self.mx, 1 if es else p, 124, es, 440))
            _pega(im, g, 540, y, centro=True, escala=_rebote(u, self.tc, .3) if es and u >= self.tc else 1)
    def _tapada(self):
        img, d = _lienzo(980, 124); d.rounded_rectangle([0, 0, 980*SS-1, 124*SS-1], radius=14*SS, fill=AMARILLA)
        d.text((490*SS, 66*SS), "¿QUIÉN?", font=_f(BEBAS, 100*SS), fill=NEGRO, anchor="mm"); return _reducir(img)


class Lista(Escena):
    def prepara(self, k, v):
        self.f = k.get("f") or v[k["v"]]; n = len(self.f); self.t = _texto(k["t"], BEBAS, 146, NEGRO, 940); self.p = _pildora(k["p"], 36)
        self.h = min(160, int(800/n)); self.g = []
        for a, b, e in self.f:
            fondo, tinta = colores(e) if e in EQ else ((228, 232, 238), NEGRO); w, h = 950, self.h - 14; img, d = _lienzo(w, h)
            d.rounded_rectangle([2*SS, 2*SS, (w-2)*SS, (h-2)*SS], radius=20*SS, fill=fondo, outline=LINEA if fondo == BLANCO else None, width=4*SS)
            s = int(h*.50); d.text((38*SS, h/2*SS), a, font=_f(BOLD, encaja(a, BOLD, s, 560)*SS), fill=tinta, anchor="lm")
            d.text(((w-38)*SS, (h/2+3)*SS), b, font=_f(BEBAS, encaja(b, BEBAS, int(h*.82), 430)*SS), fill=tinta, anchor="rm"); self.g.append(_reducir(img))
        self.hueco = []
        for a, b, e in self.f:
            w, h = 950, self.h - 14; img, d = _lienzo(w, h); d.rounded_rectangle([2*SS, 2*SS, (w-2)*SS, (h-2)*SS], radius=20*SS, fill=(233, 236, 241)); s = int(h*.50)
            d.text((38*SS, h/2*SS), a, font=_f(BOLD, encaja(a, BOLD, s, 560)*SS), fill=GRIS, anchor="lm"); d.text(((w-38)*SS, (h/2+3)*SS), "?", font=_f(BEBAS, int(h*.82)*SS), fill=GRIS, anchor="rm"); self.hueco.append(_reducir(img))
        t = self.cue(0, .2); self.ti = [(max(.05, t - .1) if k.get("v") else .05) + min(.16, max(.05, self.dur - t - .8)/n)*i for i in range(n)] if k.get("todas") else [self.cue(i, .3*i) for i in range(n)]
        self.d = k.get("d"); self.td = self.cue(0); self.tics = [(x, .8) for x in self.ti]; self.golpes = [(self.td, .7)] if self.d is not None else [] if k.get("todas") else [(x, .4) for x in self.ti]
    def dibuja(self, im, u):
        _pega(im, self.t, 540, 320, centro=True); _pega(im, self.p, 540, 430, centro=True)
        espera = self.k.get("todas") and self.d is None and self.ti[0] > .9
        for i, g in enumerate(self.g):
            if espera and u < self.ti[i] + .1: q = _sale(u, .05 + .05*i, .2); _pega(im, self.hueco[i], 540 + 60*(1-q), 520 + self.h*i + self.h/2, centro=True, alfa=q)
            if u < self.ti[i] or (i == self.d and u < self.td): continue
            t0 = self.td if i == self.d else self.ti[i]; p = _sale(u, t0, .2)
            _pega(im, g, 540 + 60*(1-p), 520 + self.h*i + self.h/2, centro=True, alfa=p, escala=_rebote(u, t0, .3) if i == self.d else 1)


class Cuentas(Escena):
    """Marcador que se va llenando: a favor de a hacia arriba, de b hacia abajo, empates en el eje."""
    def prepara(self, k, v):
        self.v = v[k["v"]]; self.a, self.b = k["a"], k["b"]; self.t = _texto(k["t"], BEBAS, 150, NEGRO, 940); self.s = _texto(k["sub"], BOLD, 30, GRIS, 940)
        self.ta, self.tb = self.cue(0, 1.5), self.cue(1, 2.2); fin = max(.9, self.ta - .1); n = len(self.v); self.ti = [.3 + (fin - .3)*i/n for i in range(n)]
        self.sube = max([x for x in self.v if x > 0] or [1]); self.baja = -min([x for x in self.v if x < 0] or [-1]); self.esc = 640/(self.sube + self.baja); self.eje = 672 + self.sube*self.esc + 16
        self.et = {i: _texto(x, BOLD, 27, NEGRO) for i, x in k.get("m", {}).items()}; self.tics = [(t, .3) for t in self.ti[::max(1, n//22)]]; self.golpes = [(self.ta, .45), (self.tb, .45)]
    def _caja(self, eq, n):
        fondo, tinta = colores(eq); img, d = _lienzo(455, 176); d.rounded_rectangle([2*SS, 2*SS, 453*SS, 174*SS], radius=26*SS, fill=fondo, outline=LINEA if fondo == BLANCO else None, width=4*SS)
        x = {"Real Madrid": "MADRID"}.get(eq, EQ[eq][0]); d.text((34*SS, 93*SS), x, font=_f(BEBAS, encaja(x, BEBAS, 92, 245)*SS), fill=tinta, anchor="lm")
        d.text((420*SS, 95*SS), str(n), font=_f(BEBAS, 150*SS), fill=tinta, anchor="rm"); return _reducir(img)
    def dibuja(self, im, u):
        _pega(im, self.t, 540, 292, centro=True); _pega(im, self.s, 540, 390, centro=True); n = len(self.v); va = vb = 0
        for i, x in enumerate(self.v):
            if u < self.ti[i]: continue
            va += x > 0; vb += x < 0; p = _sale(u, self.ti[i], .25)
            if x == 0: _columna(im, i, n, self.eje + 7, 14, GRIS_CLARO); continue
            e = self.a if x > 0 else self.b; f = colores(e)[0]; al = x*self.esc*p
            if p >= 1 and abs(al) < 8: al = math.copysign(8, al)
            _columna(im, i, n, self.eje + (-3 if x > 0 else 5), al, f, NEGRO if f == BLANCO else None)
        ImageDraw.Draw(im).rectangle([X0, self.eje-2, X1, self.eje+3], fill=NEGRO)
        for i, e in self.et.items():
            if u >= self.ti[i] + .15: _pega(im, e, min(X1-36, max(X0+36, X0 + (X1-X0)/n*(i+.5))), self.eje - self.v[i]*self.esc + (-26 if self.v[i] > 0 else 30), centro=True)
        for eq, c, x, t in ((self.a, va, 300, self.ta), (self.b, vb, 780, self.tb)):
            _pega(im, self.cache((eq, c), lambda: self._caja(eq, c)), x, 532, centro=True, escala=_rebote(u, t, .3) if u >= t else 1)


# ------------------------------------------------------------------ textos

def _bocadillo(texto, size=58):
    ft = _f(SEMI, size*SS); w = int(ft.getlength(texto)/SS) + 88; h = size + 62; img, d = _lienzo(w+26, h+20)
    d.rounded_rectangle([0, 0, w*SS, h*SS], radius=34*SS, fill=NEGRO); d.polygon([((w-44)*SS, (h-30)*SS), ((w+20)*SS, (h+14)*SS), ((w-8)*SS, (h-52)*SS)], fill=NEGRO)
    d.text((w/2*SS, h/2*SS), texto, font=ft, fill=BLANCO, anchor="mm"); return _reducir(img)


class Fan(Escena):
    def prepara(self, k, _):
        self.a = _texto(k["t"], BEBAS, 158, NEGRO, 940); self.b = [_bocadillo(x, encaja(x, SEMI, 58, 780)) for x in k["b"]]; self.r = _texto(k["r"], BEBAS, 214, NEGRO, 830)
        self.tc = self.cue(0, self.dur*.6); self.tb = [self.tc*.38, self.tc*.68]; self.golpes = [(self.tc, .4)]; self.tics = [(x, .8) for x in self.tb]
    def dibuja(self, im, u):
        d = ImageDraw.Draw(im); d.rectangle([0, 236, 1080, 1332], fill=BLANCO)
        for y in (236, 1329): d.rectangle([0, y, 1080, y+3], fill=LINEA)
        _pega(im, self.a, 540, 400, centro=True)
        for s, y, t0 in zip(self.b, (580, 740), self.tb):
            if u >= t0:
                p = _sale(u, t0, .2); q = s if p >= 1 else s.resize((max(1, int(s.width*(.6+.4*p))), max(1, int(s.height*(.6+.4*p)))), Image.BILINEAR); _pega(im, q, 1010 - q.width, y + s.height - q.height, alfa=p)
        if u >= self.tc:
            e = _rebote(u, self.tc, .3); bw, bh = 940*e, 270*e; d.rounded_rectangle([540-bw/2, 1100-bh/2, 540+bw/2, 1100+bh/2], radius=34, fill=AMARILLA); _pega(im, self.r, 540, 1104, centro=True, escala=e)


def _balon(r=150):
    k = 3; R = r*k; im = Image.new("RGBA", (2*R+8, 2*R+8), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = R+4; d.ellipse([4, 4, 2*R+4, 2*R+4], fill=(250, 250, 250))
    pen = lambda cx, cy, rr, g: [(cx + rr*math.sin(math.radians(g+72*j)), cy - rr*math.cos(math.radians(g+72*j))) for j in range(5)]
    capa = Image.new("RGBA", im.size, (0, 0, 0, 0)); dc = ImageDraw.Draw(capa); cen = pen(c, c, R*.36, 0); dc.polygon(cen, fill=NEGRO); g = int(R*.05)
    for j, (x, y) in enumerate(cen):
        a = math.radians(72*j); dc.line([(x, y), (c + R*.70*math.sin(a), c - R*.70*math.cos(a))], fill=NEGRO, width=g); dc.polygon(pen(c + R*.98*math.sin(a), c - R*.98*math.cos(a), R*.36, 72*j+36), fill=NEGRO)
        for s in (-1, 1):
            e, h = math.radians(72*j + s*13), math.radians(72*j + s*36); dc.line([(c + R*.74*math.sin(e), c - R*.74*math.cos(e)), (c + R*.80*math.sin(h), c - R*.80*math.cos(h))], fill=NEGRO, width=g)
    ma = Image.new("L", im.size, 0); ImageDraw.Draw(ma).ellipse([4, 4, 2*R+4, 2*R+4], fill=255); im.paste(capa, (0, 0), Image.composite(capa.getchannel("A"), Image.new("L", im.size, 0), ma))
    ImageDraw.Draw(im).ellipse([4, 4, 2*R+4, 2*R+4], outline=(200, 204, 212), width=int(R*.025)); return im


def red(mueve=lambda x, y: (x, y), color=(62, 66, 77)):
    capa = Image.new("RGB", (ANCHO, ALTO), NEGRO); d = ImageDraw.Draw(capa)
    for k in range(-ALTO-88, ANCHO+88, 88):
        d.line([mueve(k+j, j) for j in range(-24, ALTO+48, 24)], fill=color, width=5); d.line([mueve(k+j, ALTO-j) for j in range(-24, ALTO+48, 24)], fill=color, width=5)
    return capa


class Autogol(Escena):
    oscura, sub = True, False
    HUECO = 318
    def prepara(self, k, _):
        ft = _f(BEBAS, 430*SS); self.w1 = ft.getlength("AUTOG")/SS; w2 = ft.getlength("L")/SS; self.e = 980/(self.w1 + self.HUECO + w2); s = int(430*self.e)
        self.a = {c: _texto("AUTOG", BEBAS, s, c) for c in (BLANCO, AMARILLA)}; self.l = {c: _texto("L", BEBAS, s, c) for c in (BLANCO, AMARILLA)}; self.y = _texto("Y AHORA…", BEBAS, 130, BLANCO)
        self.b = _balon(); self.fija = red(); self.tg = min(self.c[-1] + .22, self.dur - .35); self.tp = max(.3, self.c[-1] - .15); self.golpes = [(self.tg, 1)]
    def dibuja(self, im, u):
        g = u - self.tg; cx, cy = 50 + self.w1*self.e + self.HUECO*self.e/2, 900; golpe = math.exp(-g*4.5)*math.cos(g*17) if g >= 0 else 0
        def mueve(x, y):
            h = 90*golpe*math.exp(-((x-cx)**2 + (y-cy)**2)/(2*230**2)); dx, dy = x-cx, y-cy; r = math.hypot(dx, dy)+1; return x + dx/r*h*1.3, y + dy/r*h + h*.5
        im.paste(red(mueve) if g >= 0 and abs(golpe) > .01 or 0 <= g < .8 else self.fija, (0, 0))
        tx, ty = (math.sin(g*95)*16*math.exp(-g*9), math.cos(g*80)*12*math.exp(-g*9)) if g >= 0 else (0, 0); col = AMARILLA if g >= 0 else BLANCO
        _pega(im, self.y, 540, 640, centro=True, alfa=_sale(u, .05, .15)); al = _sale(u, self.tp, .12)
        _pega(im, self.a[col], 50+tx, cy - self.a[col].height/2 + ty, alfa=al); _pega(im, self.l[col], 50 + (self.w1+self.HUECO)*self.e + tx, cy - self.l[col].height/2 + ty, alfa=al)
        if g >= -.34:
            p = min(1, (g+.34)/.34); x = 1250 + (cx-1250)*p; y = 1500 + (cy-1500)*p - 190*math.sin(math.pi*p); j = 306*self.e; di = int(j + (620-j)*(1-p) if p < 1 else j + 30*max(0, golpe))
            _pega(im, self.b.rotate(-620*(1-p), Image.BILINEAR).resize((di, di), Image.LANCZOS), x+tx, y+ty, centro=True)


class Ano(Escena):
    def prepara(self, k, _):
        self.de, self.a = k["de"], k["a"]; n = self.de - self.a; self.s = {x: _texto(f"{2000+x}/{x+1:02d}", BEBAS, 300, BLANCO, 860) for x in range(self.a, self.de+1)}; self.t = _texto("TEMPORADA", BEBAS, 190, NEGRO)
        self.tf = max(.5, self.cue(0, .8) - .1); self.n = n; self.tics = [(self.tf/n*i, .5) for i in range(n)]; self.golpes = [(self.tf, .5)]
    def dibuja(self, im, u):
        _pega(im, self.t, 540, 572, centro=True); i = min(self.n, int(u/self.tf*self.n)); x = self.de - i; e = _rebote(u, self.tf, .25) if x == self.a else 1; bw, bh = 940*e, 350*e
        ImageDraw.Draw(im).rounded_rectangle([540-bw/2, 880-bh/2, 540+bw/2, 880+bh/2], radius=40, fill=NEGRO); _pega(im, self.s[x], 540, 884, centro=True, escala=e)


class Pregunta(Escena):
    def prepara(self, k, _):
        self.a, self.b = _texto(k["a"], BEBAS, 142, NEGRO, 940), _texto(k["b"], BEBAS, 142, NEGRO, 940); self.t = tarjeta(330, 462, 8); self.q = _texto("?", BEBAS, 420, NEGRO).rotate(8, Image.BICUBIC, expand=True); self.golpes = [(.06, .35)]
    def dibuja(self, im, u):
        _pega(im, self.a, 540, 360, centro=True); _pega(im, self.b, 540, 496, centro=True); e = 1 + .5*(1 - _sale(u, .05, .22)) + .012*math.sin(u*7); _pega(im, self.t, 540, 920, centro=True, escala=e); _pega(im, self.q, 536, 916, centro=True, escala=e)


class Grito(Escena):
    oscura, sub = True, False
    def prepara(self, k, _):
        self.f, t = colores(k["f"]) if k.get("f") else (NEGRO, BLANCO); self.oscura = t == BLANCO; s2 = ORO if self.f == BLANCO else t if self.f in (EQ["Villarreal"][2], EQ["Valencia"][2], EQ["Celta"][2]) else AMARILLA
        self.a = _texto(k["a"], BEBAS, encaja(k["a"], BEBAS, 400, 880), t); self.b = _texto(k["b"], BEBAS, encaja(k["b"], BEBAS, 460, 880), s2)
        if k.get("reves"): self.b = self.b.rotate(180)
        self.tc = self.cue(0, .3); self.red = None if k.get("f") else red(color=(34, 37, 44)); tot = self.a.height + self.b.height; self.ya = 840 - tot/2 + self.a.height/2; self.yb = self.ya + self.a.height/2 + self.b.height/2 + 10
        self.golpes = [(self.tc, .5)] if self.primera else [(0, .5), (self.tc, .5)]
    def dibuja(self, im, u):
        im.paste(self.red or self.f, (0, 0) if self.red else (0, 0, ANCHO, ALTO)); _pega(im, self.a, 540, self.ya, centro=True, escala=1 if self.primera else _rebote(u, 0, .25))
        if self.primera or u >= self.tc: _pega(im, self.b, 540, self.yb, centro=True, escala=_rebote(u, self.tc, .28) if u >= self.tc else 1)


class Dato(Escena):
    def prepara(self, k, _):
        self.f, t = colores(k["f"]) if k.get("f") else (NEGRO, BLANCO); self.t = t; self.k = k; n = k["n"]; tam = encaja(n, BEBAS, 760, 900); self.tam = tam; self.s = self._sup(k["s"], t)
        self.i = _texto(k["i"], BEBAS, encaja(k["i"], BEBAS, 128, 900), t) if k["i"] else None; self.tc = self.cue(0, .4); self.ent = int(n) if n.isdigit() and 9 < int(n) < 1000 else None
        self.golpes = [(self.tc + .05, .7)]; self.tics = [(self.tc - .32 + .05*j, .5) for j in range(7)] if self.ent else []
    def _sup(self, x, t):
        pal, l = x.split(), []
        if _f(BOLD, 46*SS).getlength(x)/SS > 900:
            k = min(range(1, len(pal)), key=lambda j: abs(len(" ".join(pal[:j])) - len(" ".join(pal[j:])))); l = [" ".join(pal[:k]), " ".join(pal[k:])]
        else: l = [x]
        return [_texto(y, BOLD, encaja(y, BOLD, 50, 900), t) for y in l]
    def dibuja(self, im, u):
        d = ImageDraw.Draw(im); d.rectangle([0, 236, 1080, 1332], fill=self.f)
        if self.f == BLANCO:
            for y in (236, 1329): d.rectangle([0, y, 1080, y+3], fill=LINEA)
        for j, s in enumerate(self.s): _pega(im, s, 540, 350 + 66*j - 33*(len(self.s)-1), centro=True)
        n = self.k["n"]
        if self.ent and u < self.tc + .05: n = str(int(self.ent*max(0, 1 - (self.tc + .05 - u)/.37))) if u > self.tc - .32 else None
        elif not self.ent and u < self.tc: n = None
        if n is None and self.primera: n = self.k["n"]
        if n is None: rodillo(im, self.k["n"], self.tc - u, self.tam, AMARILLA if self.f == NEGRO else self.t, 540, 770 if self.i else 840, 960, (.34 if self.f != BLANCO else .2) * _sale(u, 0, .2))
        if n is not None: _pega(im, self.cache(("n", n), lambda: _texto(n, BEBAS, self.tam, AMARILLA if self.f == NEGRO else self.t)), 540, 770 if self.i else 840, centro=True, escala=_rebote(u, self.tc + .05, .3) if u >= self.tc + .05 else 1)
        if self.i: _pega(im, self.i, 540, 1180, centro=True, alfa=_sale(u, self.tc + .15, .2) if not self.primera else 1)


class Final(Escena):
    def prepara(self, k, _):
        self.a, self.b = _texto(k["a"], BEBAS, 150, NEGRO, 940), _texto(k["b"], BEBAS, 150, NEGRO, 940); self.c_ = _texto(k["c"], BEBAS, encaja(k["c"], BEBAS, 270, 850), BLANCO); self.cta = _pildora("SÍGUENOS: DATOS QUE MARCAN EN PROPIA", 34)
        self.n = _texto("DATOS: FOOTBALL-DATA.CO.UK", BOLD, 26, GRIS, 900); self.tc = self.cue(0, self.dur*.6); self.tb = self.tc*.45; self.golpes = [(self.tc, .8)]
    def dibuja(self, im, u):
        _pega(im, self.a, 540, 470, centro=True); _pega(im, self.b, 540, 612, centro=True, alfa=_sale(u, self.tb, .15))
        if u >= self.tc:
            e = _rebote(u, self.tc, .32); bw, bh = 950*e, 340*e; ImageDraw.Draw(im).rounded_rectangle([540-bw/2, 890-bh/2, 540+bw/2, 890+bh/2], radius=40, fill=NEGRO); _pega(im, self.c_, 540, 894, centro=True, escala=e)
        al = _sale(u, self.tc + .7, .25); _pega(im, self.cta, 540, 1150, centro=True, alfa=al); _pega(im, self.n, 540, 1240, centro=True, alfa=al)


CLASES = dict(duelo=Duelo, serie=Serie, tabla=Tabla, barras=Barras, lista=Lista, cuentas=Cuentas, fan=Fan, autogol=Autogol, ano=Ano, pregunta=Pregunta, grito=Grito, dato=Dato, final=Final)


def portada(k):
    """La imagen que se ve en el perfil. Instagram ensena solo el centro (1080 x 1440)."""
    l1, l2, eqs = k; im = red(color=(40, 43, 51)); d = ImageDraw.Draw(im)
    _pega(im, _pildora("EL AUTOGOL", 46, AMARILLA, NEGRO, 88, 40), 540, 470, centro=True)
    a = _texto(l1, BEBAS, encaja(l1, BEBAS, 190, 940), BLANCO); b = _texto(l2, BEBAS, encaja(l2, BEBAS, 250, 940), AMARILLA)
    _pega(im, a, 540, 700, centro=True); _pega(im, b, 540, 700 + a.height/2 + b.height/2 + 20, centro=True)
    if eqs:
        w = 940/len(eqs)
        for i, e in enumerate(eqs):
            f, t = colores(e); x = 70 + w*i; d.rounded_rectangle([x+8, 1180, x+w-8, 1340], radius=26, fill=f); _pega(im, _texto(EQ[e][0], BEBAS, encaja(EQ[e][0], BEBAS, 120, w-70), t), x+w/2, 1264, centro=True)
    else: _pega(im, _balon(110).resize((240, 240), Image.LANCZOS), 540, 1260, centro=True)
    _pega(im, _texto("@autogoal.es", BOLD, 36, BLANCO), 540, 1480, centro=True); return im
