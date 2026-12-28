"""
Reel "Que se juega cada equipo", para antes de cada jornada.

Guion (12 segundos: la respuesta, a los 3; la tabla de los 20, a los 7):
  1. Gancho: la pelea mas abierta (liderato, Champions o descenso).
  2. Si es cosa de dos, que resultado le vale a cada uno; si son mas, quienes son.
  3. La segunda pelea de la jornada.
  4. Los 20 equipos: hasta donde puede subir o caer cada uno.

Las cuentas las hace en_juego.py. Aqui solo se dibuja y se escribe el pie.

Uso:
  python reel_en_juego.py                     con la API
  python reel_en_juego.py --datos datos.json  con un JSON guardado
"""

import argparse
from zoneinfo import ZoneInfo

from PIL import Image, ImageDraw

from en_juego import PUNTOS, ZONAS, Jornada, comprobar
from equipos import con_articulo, de_equipo, get_equipo, popular
from reel import _breve, _nombre_reel, _rgb
from reel_calendario import (
    ALTO, ANCHO, BEBAS, BLANCO, BOLD, CARPETA_SALIDA, FILA_ALT, FONDO, GRIS, GRIS_CLARO,
    NEGRO, ORO, SEMI, SIGUENOS, SIGUENOS_PIE, SS, T_CAMBIO, T_PIDE, _ajusta, _bloque, _capsula, _f,
    _lienzo, _pega, _pildora, _rebote, _reducir, _sale, _texto, cargar_datos, codificar)

AZUL = (58, 104, 168)               # Champions
ROJO = (196, 62, 58)                # descenso
AZUL_SUAVE = (217, 227, 240)
ROJO_SUAVE = (243, 220, 219)
NARANJA = (206, 122, 40)            # Europa
TINTA_ZONA = {"liderato": ORO, "champions": AZUL, "descenso": ROJO, "europa": NARANJA}

# Guion, en segundos.
T_PELEA = 1.25                      # corto: la gente decide en el primer segundo
T_CELDAS = 1.9                      # la primera celda; luego una cada PASO
PASO = 0.125
T_CLIMAX = 3.0
T_SEGUNDA = 5.0
T_TABLA = 7.0
T_FIN = 12.0
MAX_LISTA = 6
VERBOS = {"G": "GANA", "E": "EMPATA", "P": "PIERDE"}


# ------------------------------------------------------------------ textos

def historias(jo):
    """
    Las peleas de la jornada, la mejor primero: liderato, duelos y las mas
    cerradas. Europa va siempre la ultima: es el recambio si no hay otra cosa.
    """
    todas = [k for k in map(jo.pelea, ZONAS) if k]
    return sorted(todas, key=lambda k: (k["zona"] == "europa", k["zona"] != "liderato",
                                        len(k["equipos"]) != 2, len(k["equipos"])))


def es_duelo(pelea):
    return pelea is not None and len(pelea["equipos"]) == 2 and pelea["plazas"] == 1


def _condicion(resultados, quien=None):
    """'gana', 'el Betis no gana'... para el conjunto de resultados que valen."""
    frase = {frozenset("G"): "gana", frozenset("GE"): "puntúa", frozenset("E"): "empata",
             frozenset("EP"): "no gana", frozenset("P"): "pierde",
             frozenset("GP"): "no empata"}.get(frozenset(resultados))
    return frase and (f"{quien} {frase}" if quien else frase)


def conclusion(jo, pelea):
    """
    La condicion del que lo tiene mas dificil, en una frase:
    'El Sevilla solo entra si gana y el Betis no.'
    """
    a, b = pelea["equipos"]
    celdas = jo.rejilla(a, b, pelea["zona"])
    if None in celdas.values():
        return "Hay resultados que dependen de los goles."
    cuenta = {t: sum(v == t for v in celdas.values()) for t in (a, b)}
    menor = min((b, a), key=cuenta.get)
    otro = a if menor == b else b
    verbo = {"liderato": "solo acaba líder si", "champions": "solo entra si",
             "descenso": "solo cae si", "europa": "solo entra si"}[pelea["zona"]]
    suyas = [(ra, rb) if menor == a else (rb, ra) for (ra, rb), v in celdas.items() if v == menor]
    mios, ajenos = {x for x, _ in suyas}, {y for _, y in suyas}
    sujeto = con_articulo(menor)
    sujeto = sujeto[0].upper() + sujeto[1:]
    cruce = jo.rival.get(menor) == otro
    if len(suyas) != len(mios) * len(ajenos) and not cruce:
        for signo, que in ((1, "mejor"), (-1, "peor")):
            if set(suyas) == {(x, y) for x in PUNTOS for y in PUNTOS
                              if signo * (PUNTOS[x] - PUNTOS[y]) > 0}:
                return f"{sujeto} {verbo} saca {que} resultado que {con_articulo(otro)}."
        return f"{sujeto}: le toca en {len(suyas)} de {len(celdas)} combinaciones."
    if cruce:
        return f"{sujeto} {verbo} {_condicion(mios)}."
    partes = []
    if len(mios) < 3:
        partes.append(_condicion(mios))
    if len(ajenos) < 3:
        rival = con_articulo(otro)
        if partes and (partes[0], frozenset(ajenos)) in (("gana", frozenset("EP")),
                                                         ("pierde", frozenset("GE"))):
            partes.append(f"{rival} no")
        else:
            partes.append(_condicion(ajenos, rival))
    return f"{sujeto} {verbo} {' y '.join(partes)}."


def marca(jo):
    """Texto del pie que identifica este Reel: sirve para no repetirlo."""
    return f"Lo que se juega en la jornada {jo.numero}:"


def _lista(nombres):
    n = [con_articulo(x) for x in nombres]
    return n[0] if len(n) == 1 else ", ".join(n[:-1]) + f" y {n[-1]}"


def _plazas(pelea):
    n, zona = pelea["plazas"], pelea["zona"]
    if zona == "liderato":
        return "el liderato"
    que = {"champions": "de Champions", "descenso": "de descenso",
           "europa": "europeas" if n > 1 else "europea"}[zona]
    return f"{n} plaza{'s' if n > 1 else ''} {que}"


def pie_de_foto(jo):
    peleas = historias(jo)
    p = peleas[0]
    dias = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")
    ultimo = dias[jo.fin.astimezone(ZoneInfo("Europe/Madrid")).weekday()]
    pregunta = {"liderato": "¿Quién acaba líder", "champions": "¿Quién se queda la Champions",
                "descenso": "¿Quién se queda en descenso",
                "europa": "¿Quién se mete en Europa"}[p["zona"]]
    lineas = [f"{pregunta} en la jornada {jo.numero}? 👇", ""]
    if es_duelo(p):
        a, b = p["equipos"]
        que = {"liderato": "el liderato", "champions": f"el {ZONAS['champions'][1]}º puesto",
               "descenso": "no caer", "europa": f"el {ZONAS['europa'][1]}º puesto"}[p["zona"]]
        inicio = _lista([a, b])
        lineas += [f"{inicio[0].upper()}{inicio[1:]} se juegan {que}: {jo.puntos[a]} puntos "
                   f"contra {jo.puntos[b]}.", conclusion(jo, p)]
    else:
        inicio = _lista(p["equipos"][:MAX_LISTA])
        lineas.append(f"{len(p['equipos'])} equipos para {_plazas(p)}: {inicio}.")
    for q in peleas[1:2]:
        lineas += ["", f"Y {len(q['equipos'])} equipos para {_plazas(q)}: "
                       f"{_lista(q['equipos'][:MAX_LISTA])}."]
    quietos = jo.inmoviles()
    if len(quietos) > 1:
        lineas += ["", f"Pase lo que pase, {_lista(quietos)} no se mueven de su puesto."]
    lineas += ["", f"Guárdalo y compruébalo el {ultimo}.",
               f"Y mándaselo a uno {de_equipo(p['equipos'][0])} 😏", "",
               SIGUENOS_PIE, "",
               f"{marca(jo)} mejor y peor puesto posible de los 20 equipos.",
               "Datos: football-data.org", ""]
    tags = ["LaLiga", "futbol"] + [get_equipo(t)["hashtag"] for t in p["equipos"][:3]]
    if len(peleas) > 1:
        tags += [get_equipo(t)["hashtag"] for t in peleas[1]["equipos"][:2]]
    lineas.append(" ".join(f"#{t}" for t in dict.fromkeys(tags)))
    return "\n".join(lineas)


# ------------------------------------------------------------------ piezas

def _nombre_grande(t):
    return popular(t)[1].upper()


def _celda(t, w, h, texto=None):
    """Quien se queda la plaza con esos dos resultados."""
    img, d = _lienzo(w, h)
    col = _rgb(get_equipo(t)["color"]) if t else GRIS_CLARO
    d.rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=24 * SS, fill=col)
    texto = texto or (_nombre_grande(t) if t else "GOLES")
    d.text((w * SS // 2, h * SS // 2 + 5 * SS), texto, font=_ajusta(texto, BEBAS, 78, 30, w - 28),
           fill=_rgb(get_equipo(t)["texto"]) if t else BLANCO, anchor="mm")
    return _reducir(img)


def _celda_vacia(w, h):
    img, d = _lienzo(w, h)
    d.rounded_rectangle([SS, SS, w * SS - SS, h * SS - SS], radius=24 * SS, fill=FILA_ALT)
    d.text((w * SS // 2, h * SS // 2 + 5 * SS), "?", font=_f(BEBAS, 78 * SS),
           fill=GRIS_CLARO, anchor="mm")
    return _reducir(img)


def _banda(t, w, h, vertical=False):
    """Nombre del equipo sobre su color, tumbado o de pie, para rotular la rejilla."""
    img, d = _lienzo(w, h)
    d.rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=18 * SS,
                        fill=_rgb(get_equipo(t)["color"]))
    texto = "SI " + con_articulo(t).upper()
    d.text((w * SS // 2, h * SS // 2 + 3 * SS), texto, font=_ajusta(texto, BEBAS, 44, 24, w - 40),
           fill=_rgb(get_equipo(t)["texto"]), anchor="mm")
    img = _reducir(img)
    return img.transpose(Image.ROTATE_90) if vertical else img


def _rival(jo, t, w=300):
    """A quien se enfrenta y donde, a la derecha de la capsula."""
    r = jo.rival.get(t)
    img, d = _lienzo(w, 116)
    if r is None:
        d.text((0, 58 * SS), "NO JUEGA", font=_f(BOLD, 28 * SS), fill=GRIS, anchor="lm")
        return _reducir(img)
    texto = "vs " + popular(r)[1]
    d.text((0, 40 * SS), texto, font=_ajusta(texto, BOLD, 32, 20, w), fill=NEGRO, anchor="lm")
    d.text((0, 80 * SS), "EN CASA" if jo.casa[t] else "FUERA", font=_f(BOLD, 26 * SS),
           fill=GRIS, anchor="lm")
    return _reducir(img)


def _capsula_puntos(jo, t):
    """Capsula del equipo con sus puntos: el numero grande y 'PTS' al lado."""
    img = _capsula(t, _breve(jo.corto[t]), 520, 112, 44, " ", iz=0.50, grosor=0.09)
    capa, d = _lienzo(138, 92)
    n = str(jo.puntos[t])
    f1, f2 = _f(BEBAS, 62 * SS), _f(BEBAS, 28 * SS)
    a1, a2 = f1.getlength(n), f2.getlength("PTS")
    x = (138 * SS - a1 - a2 - 5 * SS) / 2
    d.text((x, 68 * SS), n, font=f1, fill=NEGRO, anchor="ls")
    d.text((x + a1 + 5 * SS, 68 * SS), "PTS", font=f2, fill=NEGRO, anchor="ls")
    capa = _reducir(capa)
    _pega_rgba(img, capa, 520 - 10 - 64 - 69, 10)
    return img


def _fila_lista(jo, t, zona):
    """Puesto de ahora, equipo con sus puntos y el rival que le espera."""
    img = Image.new("RGBA", (940, 116), (0, 0, 0, 0))
    desde, hasta = ZONAS[zona]
    dentro = desde <= jo.puesto[t] <= hasta
    num = _texto(f"{jo.puesto[t]}º", BEBAS, 78, TINTA_ZONA[zona] if dentro else GRIS_CLARO)
    _pega_rgba(img, num, 52 - num.width / 2, 58 - num.height / 2)
    _pega_rgba(img, _capsula_puntos(jo, t), 116, 2)
    _pega_rgba(img, _rival(jo, t, 284), 656, 0)
    return img


def _pega_rgba(lienzo, sprite, x, y):
    lienzo.alpha_composite(sprite, (max(0, round(x)), max(0, round(y))))


FILA_H = 57
X0, HUECO = 330, 22                 # donde empieza el eje y cuanto mide cada puesto


def _fila_tabla(jo, i, t):
    """Nombre, recorrido posible sobre el eje 1..20 y los dos puestos extremos."""
    img, d = _lienzo(930, FILA_H)
    if i % 2 == 0:
        d.rounded_rectangle([0, SS, 930 * SS, (FILA_H - 2) * SS], radius=10 * SS, fill=FILA_ALT)
    for desde, hasta, col in ((1, 4, AZUL_SUAVE), (18, 20, ROJO_SUAVE)):
        d.rectangle([(X0 + (desde - 1) * HUECO) * SS, 0, (X0 + hasta * HUECO) * SS, FILA_H * SS],
                    fill=col)
    col = _rgb(get_equipo(t)["color"])
    cy = FILA_H * SS // 2
    d.rounded_rectangle([14 * SS, 12 * SS, 24 * SS, (FILA_H - 12) * SS], radius=4 * SS, fill=col)
    d.text((40 * SS, cy), _breve(jo.corto[t]), font=_ajusta(_breve(jo.corto[t]), SEMI, 32, 22, 280),
           fill=NEGRO, anchor="lm")
    mejor, peor = jo.extremos[t]
    x = lambda p: (X0 + (p - 0.5) * HUECO) * SS
    r = 11 * SS
    d.rounded_rectangle([x(mejor) - r, cy - r, x(peor) + r, cy + r], radius=r, fill=col)
    p = 7 * SS
    xc = x(jo.puesto[t])
    d.ellipse([xc - p, cy - p, xc + p, cy + p], fill=BLANCO,
              outline=NEGRO if sum(col) > 560 else None, width=2 * SS)
    quieto = mejor == peor
    d.text((916 * SS, cy + 2 * SS), f"{mejor}º" if quieto else f"{mejor}º a {peor}º",
           font=_f(BEBAS, 40 * SS), fill=GRIS if quieto else NEGRO, anchor="rm")
    return _reducir(img)


def _leyenda():
    img, d = _lienzo(900, 40)
    f = _f(BOLD, 26 * SS)
    d.rounded_rectangle([150 * SS, 9 * SS, 230 * SS, 31 * SS], radius=11 * SS, fill=GRIS_CLARO)
    d.ellipse([183 * SS, 13 * SS, 197 * SS, 27 * SS], fill=BLANCO)
    d.text((246 * SS, 20 * SS), "DÓNDE ESTÁ Y DÓNDE PUEDE ACABAR", font=f, fill=GRIS, anchor="lm")
    return _reducir(img)


# ------------------------------------------------------------------ escenas

GANCHO = {"liderato": ("¿QUIÉN ACABA LA JORNADA", "LÍDER?"),
          "champions": ("¿QUIÉN SE QUEDA LA", "CHAMPIONS?"),
          "descenso": ("¿QUIÉN SE QUEDA EN", "DESCENSO?"),
          "europa": ("¿QUIÉN SE METE EN", "EUROPA?")}
TITULO_LISTA = {"liderato": "¿QUIÉN ACABA LÍDER?", "champions": "¿QUIÉN ENTRA EN CHAMPIONS?",
                "descenso": "¿QUIÉN CAE A DESCENSO?", "europa": "¿QUIÉN SE METE EN EUROPA?"}


def _bloques(equipos):
    """Los protagonistas sobre su color: uno contra otro, o en mosaico si son mas."""
    if len(equipos) == 2:
        return [(_bloque(equipos[0], _nombre_grande(equipos[0]), 460, 460, 200), 0, 300),
                (_bloque(equipos[1], _nombre_grande(equipos[1]), 460, 460, 200), 620, 300)]
    ver = equipos[:MAX_LISTA]
    filas = (len(ver) + 1) // 2
    alto = (460 - 16 * (filas - 1)) // filas
    piezas = []
    for i, t in enumerate(ver):
        ultima_sola = i == len(ver) - 1 and len(ver) % 2
        w = 1080 if ultima_sola else 532
        piezas.append((_bloque(t, _nombre_grande(t), w, alto, min(170, int(alto * 0.72))),
                       0 if i % 2 == 0 else 548, 300 + (i // 2) * (alto + 16)))
    return piezas


def _prepara_duelo(jo, pelea):
    a, b = pelea["equipos"]
    zona = pelea["zona"]
    s = {"tipo": "duelo"}
    s["tit"] = _texto("SOLO CABE UNO" if zona != "descenso" else "SOLO CAE UNO",
                      BEBAS, 126, NEGRO, 900)
    s["sub"] = _texto({"liderato": "EN LO MÁS ALTO DE LA TABLA",
                       "champions": "EN LA ÚLTIMA PLAZA DE CHAMPIONS",
                       "descenso": "EN LA ÚLTIMA PLAZA DE DESCENSO",
                       "europa": "EN LA ÚLTIMA PLAZA EUROPEA"}[zona], BOLD, 30, TINTA_ZONA[zona], 900)
    s["filas"] = [_fila_lista(jo, t, zona) for t in (a, b)]
    celdas = jo.rejilla(a, b, zona)
    cuenta = {t: sum(v == t for v in celdas.values()) for t in (a, b, None)}
    menor = min((b, a), key=lambda t: cuenta[t])
    s["concl"] = _pildora(conclusion(jo, pelea).rstrip(".").upper(), 38, alto=84, ancho_max=960)

    # Rejilla de 3x3 si juegan los dos por separado; si no, tres filas.
    s["fijos"], s["celdas"] = [], []
    if len(celdas) == 9 and a in jo.rival and b in jo.rival:
        cw, ch, x0, y0 = 206, 140, 354, 858
        s["fijos"] += [(_banda(b, 3 * cw + 28, 62), x0, 722),
                       (_banda(a, 3 * ch + 28, 62, vertical=True), 80, y0)]
        for k, r in enumerate("GEP"):
            t_ = _texto(VERBOS[r], BOLD, 32, GRIS)
            s["fijos"].append((t_, x0 + k * (cw + 14) + (cw - t_.width) / 2, 806))
            s["fijos"].append((t_, 248 - t_.width / 2, y0 + k * (ch + 14) + (ch - t_.height) / 2))
        sitio = {(ra, rb): (x0 + j * (cw + 14), y0 + i * (ch + 14))
                 for i, ra in enumerate("GEP") for j, rb in enumerate("GEP")}
    else:
        # Se cruzan entre ellos, o solo juega uno: basta su resultado.
        cw, ch, x0, y0 = 480, 170, 520, 760
        manda = a if a in jo.rival else b
        rotulo = {r: f"SI {VERBOS[r]} {con_articulo(manda).upper()}" for r in "GEP"}
        if jo.rival.get(a) == b:
            rotulo = {"G": rotulo["G"], "E": "SI EMPATAN", "P": f"SI GANA {con_articulo(b).upper()}"}
        una = {}
        for (ra, rb), v in celdas.items():
            una.setdefault(ra if manda == a else rb, ((ra, rb), v))
        celdas = {k: v for k, v in una.values()}
        sitio = {}
        for i, r in enumerate("GEP"):
            clave = una[r][0]
            sitio[clave] = (x0, y0 + i * (ch + 18))
            t_ = _texto(rotulo[r], BOLD, 34, NEGRO, 410)
            s["fijos"].append((t_, 80, y0 + i * (ch + 18) + (ch - t_.height) / 2))
    orden = sorted(celdas, key=lambda k: (celdas[k] is None, celdas[k] == menor))
    faciles = [k for k in orden if celdas[k] not in (menor, None)]
    vacia = _celda_vacia(cw, ch)
    paso = min(PASO, (T_CLIMAX - 0.5 - T_CELDAS) / max(1, len(faciles)))
    for k in orden:
        t0 = T_CELDAS + paso * faciles.index(k) if k in faciles else T_CLIMAX
        s["celdas"].append((_celda(celdas[k], cw, ch), vacia, *sitio[k], cw, ch, t0))
    return s


def _prepara_lista(jo, pelea, t0):
    zona, equipos = pelea["zona"], pelea["equipos"]
    s = {"tipo": "lista", "t0": t0}
    s["tit"] = _texto(TITULO_LISTA[zona], BEBAS, 118, NEGRO, 920)
    n, k = len(equipos), pelea["plazas"]
    s["sub"] = _texto(f"{n} EQUIPOS PARA {k} PLAZA{'S' if k > 1 else ''}" if zona != "liderato"
                      else f"{n} EQUIPOS, UN SOLO SITIO", BOLD, 34, TINTA_ZONA[zona], 900)
    s["filas"] = [_fila_lista(jo, t, zona) for t in equipos[:MAX_LISTA]]
    resto = n - MAX_LISTA
    nota = f"Y {resto} MÁS EN LA TABLA" if resto > 0 else ""
    if not nota and zona == "descenso" and pelea["seguros"]:
        siguen = all(jo.puesto[t] >= ZONAS[zona][0] for t in pelea["seguros"])
        nota = (f"{_lista(pelea['seguros'])} {'seguirá' if siguen else 'acabará'}"
                f"{'n' if len(pelea['seguros']) > 1 else ''} en descenso").upper()
    s["nota"] = _texto(nota, BOLD, 28, GRIS, 900) if nota else None
    return s


def _prepara_movidos(jo, t0):
    """Relleno si solo hay una pelea: los que mas pueden cambiar de puesto."""
    orden = sorted(jo.equipos, key=lambda t: jo.extremos[t][0] - jo.extremos[t][1])[:5]
    s = {"tipo": "lista", "t0": t0, "nota": None,
         "tit": _texto("LOS QUE MÁS PUEDEN MOVERSE", BEBAS, 118, NEGRO, 920),
         "sub": _texto("DEL MEJOR AL PEOR PUESTO POSIBLE", BOLD, 34, ORO, 900), "filas": []}
    for t in orden:
        img = Image.new("RGBA", (940, 116), (0, 0, 0, 0))
        num = _texto(f"{jo.puesto[t]}º", BEBAS, 78, GRIS_CLARO)
        _pega_rgba(img, num, 52 - num.width / 2, 58 - num.height / 2)
        _pega_rgba(img, _capsula_puntos(jo, t), 116, 2)
        rango = _texto("{}º a {}º".format(*jo.extremos[t]), BEBAS, 62, NEGRO, 270)
        _pega_rgba(img, rango, 664, 58 - rango.height / 2)
        s["filas"].append(img)
    return s


def _prepara(jo):
    peleas = historias(jo)
    if not peleas:
        raise ValueError(f"En la jornada {jo.numero} no hay ninguna pelea abierta")
    p = peleas[0]
    s = {"marca": _texto("AUTOGOAL", BEBAS, 44, NEGRO),
         "usuario": _texto("@autogoal.es", BOLD, 36, NEGRO)}
    s["bloques"] = _bloques(p["equipos"])
    s["vs"] = _texto("VS", BEBAS, 96, NEGRO) if len(p["equipos"]) == 2 else None
    h1, h2 = GANCHO[p["zona"]]
    s["h1"] = _texto(h1, BEBAS, 128, NEGRO, 960)
    s["h2"] = _texto(h2, BEBAS, 214, BLANCO, 860)
    s["h2_fondo"] = NEGRO
    s["h3"] = _texto(f"AL ACABAR LA JORNADA {jo.numero} · LALIGA", BOLD, 34, GRIS)
    s["principal"] = (_prepara_duelo(jo, p) if es_duelo(p) else _prepara_lista(jo, p, T_PELEA))
    s["segunda"] = (_prepara_lista(jo, peleas[1], T_SEGUNDA) if len(peleas) > 1
                    else _prepara_movidos(jo, T_SEGUNDA))
    s["tit4"] = _texto(f"¿Y TU EQUIPO TRAS LA J{jo.numero}?", BEBAS, 104, NEGRO, 920)
    s["cta"] = _pildora(f"MÁNDASELO A UNO {de_equipo(p['equipos'][0]).upper()}", 32)
    s["cta2"] = _pildora(SIGUENOS, 32)
    s["tabla"] = [_fila_tabla(jo, i, t) for i, t in enumerate(jo.equipos)]
    s["eje"] = [(_texto("CHAMPIONS", BOLD, 20, AZUL), 40 + X0 + 2 * HUECO),
                (_texto("DESCENSO", BOLD, 20, ROJO), 40 + X0 + 18.5 * HUECO)]
    s["ley"] = _leyenda()
    return s


def _escena_gancho(im, s, t):
    # En el fotograma 0 ya esta todo en su sitio: es la portada.
    late = 1 + 0.05 * max(0.0, 1 - abs(t - 0.28) / 0.2)
    for pieza, x, y in s["bloques"]:
        _pega(im, pieza, x, y)
    if s["vs"]:
        pulso = 1 + 0.16 * max(0.0, 1 - (t % 0.5) / 0.18) * (t >= 0.5)
        _pega(im, s["vs"], 540, 530, escala=pulso, centro=True)
    _pega(im, s["h1"], 540, 868, centro=True)
    y = 1066
    bw, bh = (s["h2"].width + 100) * late, (s["h2"].height + 76) * late
    ImageDraw.Draw(im).rounded_rectangle([540 - bw / 2, y - bh / 2, 540 + bw / 2, y + bh / 2],
                                         radius=36, fill=s["h2_fondo"])
    _pega(im, s["h2"], 540, y, escala=late, centro=True)
    _pega(im, s["h3"], 540, y + 214, centro=True)


def _escena_duelo(im, s, t):
    _pega(im, s["tit"], 540, 294, centro=True)
    _pega(im, s["sub"], 540, 384, centro=True)
    for i, f in enumerate(s["filas"]):
        q = _sale(t, T_PELEA + 0.12 * i, 0.26)
        _pega(im, f, 74 + (1 - q) * 80, 436 + i * 130, alfa=q)
    q = _sale(t, T_PELEA + 0.45, 0.25)
    for pieza, x, y in s["fijos"]:
        _pega(im, pieza, x, y, alfa=q)
    for llena, vacia, x, y, cw, ch, t0 in s["celdas"]:
        if t < t0:
            _pega(im, vacia, x, y, alfa=q)
        else:
            _pega(im, llena, x + cw / 2, y + ch / 2, escala=_rebote(t, t0, 0.3), centro=True)
    p = _sale(t, T_CLIMAX + 0.5, 0.3)
    _pega(im, s["concl"], 540, 1404 + (1 - p) * 24, alfa=p, centro=True)


def _escena_lista(im, s, t):
    t0 = s["t0"]
    _pega(im, s["tit"], 540, 292, centro=True)
    _pega(im, s["sub"], 540, 394, centro=True)
    n = len(s["filas"])
    alto, y0 = (176 if n <= 5 else 156), 480 + 40 * max(0, 5 - n)
    for i, f in enumerate(s["filas"]):
        q = _sale(t, t0 + 0.1 + 0.12 * i, 0.24)
        _pega(im, f, 74 + (1 - q) * 120, y0 + i * alto, alfa=q)
    if s["nota"]:
        _pega(im, s["nota"], 540, y0 + n * alto + 26, centro=True,
              alfa=_sale(t, t0 + 0.2 + 0.12 * n, 0.3))


def _escena_tabla(im, s, t):
    p = _sale(t, T_TABLA, 0.25)
    _pega(im, s["tit4"], 540, 180, centro=True)
    late = 1 + 0.03 * max(0.0, 1 - abs(((t - T_TABLA) % 1.0) - 0.12) / 0.12)
    _pega(im, s["cta2" if t - T_TABLA >= T_CAMBIO else "cta"], 540, 276, escala=late, centro=True)
    for pieza, x in s["eje"]:
        _pega(im, pieza, x, 332, alfa=p, centro=True)
    for i, f in enumerate(s["tabla"]):
        q = _sale(t, T_TABLA + 0.02 * i, 0.2)
        _pega(im, f, 40 + (1 - q) * 60, 350 + i * FILA_H, alfa=q)
    _pega(im, s["ley"], 540, 350 + 20 * FILA_H + 28, alfa=p, centro=True)


def _frame(s, t):
    im = Image.new("RGB", (ANCHO, ALTO), FONDO)
    if t < T_PELEA:
        _escena_gancho(im, s, t)
    elif t < T_SEGUNDA:
        (_escena_duelo if s["principal"]["tipo"] == "duelo" else _escena_lista)(
            im, s["principal"], t)
    elif t < T_TABLA:
        _escena_lista(im, s["segunda"], t)
    else:
        _escena_tabla(im, s, t)
    if T_CLIMAX + T_PIDE <= t < T_SEGUNDA:
        q = t - T_CLIMAX - T_PIDE
        _pega(im, s["cta"], 540, 176, alfa=_sale(q, 0, 0.2), escala=_rebote(q, 0), centro=True)
    elif t < T_TABLA:
        _pega(im, s["marca"], 540, 176, centro=True)
        ImageDraw.Draw(im).rectangle([468, 204, 612, 209], fill=ORO)
    _pega(im, s["usuario"], 540, 1790, centro=True)
    return im


def generar(jo, ruta=None, con_sonido=True):
    CARPETA_SALIDA.mkdir(exist_ok=True)
    s = _prepara(jo)
    duelo = s["principal"]["tipo"] == "duelo"
    return codificar(ruta or CARPETA_SALIDA / "reel_en_juego.mp4", T_FIN, lambda t: _frame(s, t),
                     golpes=[T_PELEA, T_SEGUNDA, T_TABLA], climax=T_CLIMAX if duelo else None,
                     con_sonido=con_sonido)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos", help="JSON guardado en vez de la API")
    ap.add_argument("--salida")
    a = ap.parse_args()
    tabla, partidos = cargar_datos(a.datos)
    comprobar(tabla, partidos)
    jo = Jornada(tabla, partidos)
    print(f"Jornada {jo.numero}: {len(jo.partidos)} partidos")
    for t in jo.equipos:
        mejor, peor = jo.extremos[t]
        print(f"{jo.puesto[t]:>2}. {_nombre_reel(jo.corto[t]):<24} {jo.puntos[t]:>3} pts   "
              f"{mejor:>2} a {peor:>2}")
    for p in historias(jo):
        print(f"{p['zona']}: {p['plazas']} plaza(s) para {[popular(t)[1] for t in p['equipos']]}")
    ruta = generar(jo, a.salida)
    texto = pie_de_foto(jo)
    ruta.with_suffix(".txt").write_text(texto, encoding="utf-8")
    ruta.with_suffix(".marca").write_text(marca(jo), encoding="utf-8")
    print("\nReel:", ruta, "\n\nPie de foto:\n" + texto)


if __name__ == "__main__":
    main()
