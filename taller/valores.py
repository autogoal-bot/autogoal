"""Las cifras que usan las escenas, sacadas de los datos, y la comprobacion de lo que dice la voz."""
from datos import *
C = collections.Counter
M, B, A, S = "Real Madrid", "Barcelona", "Ath Madrid", "Sociedad"
HOY = TEMPS[-1]
coma = lambda x, n=1: f"{x:.{n}f}".replace(".", ",")
de_t = lambda t: [p for p in P if p["t"] == t]


def suma(ps, campo):
    c, n = C(), C()
    for p in ps:
        for e, o in ((p["h"], "H"), (p["a"], "A")):
            c[e] += p[o + campo]; n[e] += 1
    return c, n


def dif_amarillas():
    s = []
    for t in range(2005, HOY + 1):
        f, _ = suma(de_t(t), "F"); y, _ = suma(de_t(t), "Y")
        s.append(f[M] / y[M] - f[B] / y[B])
    return s


def faltas(t, mas=False):
    f, n = suma(de_t(t), "F")
    return [(e, f[e] / n[e]) for e in sorted(f, key=lambda e: f[e] / n[e], reverse=mas)]


def dif_casa():
    return [(sum(p["AY"] for p in q) - sum(p["HY"] for p in q)) / len(q) for q in map(de_t, range(2005, HOY))]


def remontadas():
    c = C()
    for p in P:
        if p["HTHG"] is None: continue
        for e in (p["h"], p["a"]):
            a, b, _, x, y = lado(p, e); c[e] += x < y and a > b
    return c.most_common(6)


def duelos(e, r, desde=0):
    return [lado(p, e)[0] - lado(p, e)[1] for p in vs(e, r, lambda p: p["t"] >= desde)]


def uno_cero():
    c = C()
    for p in P:
        if p["t"] >= 2011:
            for e in (p["h"], p["a"]): c[e] += lado(p, e)[:2] == (1, 0)
    return c


def real_atleti():
    s = []
    for t in range(2020, 2026):
        f, n = suma(de_t(t), "F")
        s.append((f"{t}/{t % 100 + 1}", f"{coma(f[S] / n[S])}  ·  {coma(f[A] / n[A])}", S))
    return s


def betis_sevilla():
    s = []
    for t in range(2022, 2026):
        pt = tabla(de_t(t))[1]; s.append((f"{t}/{t % 100 + 1}", f"{pt['Betis']}  ·  {pt['Sevilla']}", "Betis"))
    return s


def riazor():
    return [(f"{p['f'].year}", f"{p['FTHG']}-{p['FTAG']}", M if p["FTAG"] > p["FTHG"] else None) for p in P if p["h"] == "La Coruna" and p["a"] == M and p["f"].year >= 2010]


def recibidas(t):
    c, n = C(), C()
    for p in de_t(t):
        for e, o in ((p["h"], "A"), (p["a"], "H")): c[e] += p[o + "F"]; n[e] += 1
    return [(e, c[e] / n[e]) for e in sorted(c, key=lambda e: -c[e] / n[e])]


V = {"recibidas_2007": lambda: recibidas(2007), "faltas_2007": lambda: faltas(2007), "vascos": lambda: duelos(S, "Ath Bilbao"), "gallegos": lambda: duelos("Celta", "La Coruna"),
     "dif_amarillas": dif_amarillas, "faltas_2026": lambda: faltas(HOY), "faltas_2020": lambda: faltas(2020), "mas_faltas_2011": lambda: faltas(2011, True),
     "mas_faltas_2022": lambda: faltas(2022, True), "dif_casa": dif_casa, "remontadas": remontadas, "derbis": lambda: duelos(M, A, 2013),
     "sevillanos": lambda: duelos("Sevilla", "Betis"), "clasicos": lambda: duelos(B, M), "valencianos": lambda: duelos("Villarreal", "Valencia"),
     "real_atleti": real_atleti, "betis_sevilla": betis_sevilla, "riazor": riazor, "uno_cero": lambda: uno_cero().most_common(6)}


def _mitad(t):
    c = C(); ps = []; n = len(tabla(de_t(t))[0]) - 1
    for p in de_t(t):
        if c[p["h"]] < n and c[p["a"]] < n: ps.append(p)
        c[p["h"]] += 1; c[p["a"]] += 1
    return tabla(ps)


def _invierno():
    ok = v = vok = 0
    for t in TEMPS[:-1]:
        o, pt, _ = _mitad(t); g = tabla(de_t(t))[0][0]; d = pt[o[0]] - pt[o[1]]
        ok += o[0] == g; v += d >= 7; vok += d >= 7 and o[0] == g
    return ok, len(TEMPS) - 1, v, vok


def _colista():
    n = g = 0; quien = []
    for t in TEMPS:
        c, pts, dg, gf = C(), C(), C(), C(); eqs = len(tabla(de_t(t))[0])
        for d in sorted({p["f"] for p in de_t(t)}):
            dia = [p for p in de_t(t) if p["f"] == d]; es = sorted(pts, key=lambda e: (-pts[e], -dg[e], -gf[e]))
            for p in dia:
                if len(es) == eqs and min(c[p["h"]], c[p["a"]]) >= 5 and {p["h"], p["a"]} == {es[0], es[-1]}:
                    a, b = lado(p, es[-1])[:2]; n += 1
                    if a > b: g += 1; quien.append(es[0])
            for p in dia:
                for e in (p["h"], p["a"]):
                    a, b = lado(p, e)[:2]; pts[e] += victoria(t) * (a > b) + (a == b); dg[e] += a - b; gf[e] += a; c[e] += 1
    return n, g, quien.count(B), max(C(x for x in quien if x != B).values())


def _rojas(e):
    r, _ = suma(de(e, lambda p: p["t"] >= 2005), "R"); t = sum(r.values()); return r[e], t - r[e]


def _ritmo(e, lunes):
    q = de(e, lambda p: (p["f"].weekday() == 0) == lunes)
    return sum(3 * (lado(p, e)[0] > lado(p, e)[1]) + (lado(p, e)[0] == lado(p, e)[1]) for p in q) / len(q), len(q)


def _ppt(e, t): return tabla(de_t(t))[1][e]
def _bajan(t): return set(tabla(de_t(t))[0]) - set(tabla(de_t(t + 1))[0])


def _amar(t, e):
    f, _ = suma(de_t(t), "F"); y, _ = suma(de_t(t), "Y"); return round(f[e] / y[e])


SINP = [p for p in P if dt.date(2020, 6, 11) <= p["f"] <= dt.date(2021, 5, 10)]
# clave: lista de (lo que dice la voz, lo que sale de los datos)
COMPRUEBA = {
    "amarillas": lambda: [((4, 7), (_amar(HOY, M), _amar(HOY, B))), ((5, 7), (_amar(2020, B), _amar(2020, M))), (HOY - 2005, max(range(22), key=lambda i: abs(dif_amarillas()[i]))),
                          ((M, B), (faltas(HOY)[0][0], faltas(2020)[0][0])), ((12, 10), (sum(x > 0 for x in dif_amarillas()), sum(x < 0 for x in dif_amarillas())))],
    "publico": lambda: [((21, 21), (sum(x > 0 for x in dif_casa()), len(dif_casa()))), ((460, "2,25", "2,27"), (len(SINP), coma(sum(p["HY"] for p in SINP) / len(SINP), 2), coma(sum(p["AY"] for p in SINP) / len(SINP), 2)))],
    "remontadas": lambda: [([(M, 46), (B, 41)], remontadas()[:2]), ((22, 21), tuple(round(100 * dict(remontadas())[e] / sum(1 for p in de(e, lambda p: p["HTHG"] is not None) if lado(p, e)[3] < lado(p, e)[4])) for e in (M, B)))],
    "derbi": lambda: [((17, 6, 0), ved([p for p in vs(M, A) if dt.date(2000, 1, 1) <= p["f"] <= dt.date(2013, 6, 30)], M)[:3]), ((7, 12, 8), ved(vs(M, A, lambda p: p["t"] >= 2013), M)[:3]), ((A, 2, 1), (vs(M, A)[-1]["h"], vs(M, A)[-1]["FTHG"], vs(M, A)[-1]["FTAG"]))],
    "rojas": lambda: [((110, 113), _rojas(M)), ((76, 137), _rojas(B)), ((0, 1), (suma(de(M, lambda p: p["t"] == 2021), "R")[0][M], min(suma(de(B, lambda p: p["t"] == t), "R")[0][B] for t in range(2005, HOY)))),
                      (1, sum(suma(de(M, lambda p: p["t"] == t), "R")[0][M] == 0 for t in range(2005, HOY)))],
    "colista": lambda: [((44, 5, 2, 1), _colista())],
    "invierno": lambda: [((25, 33, 8, 8), _invierno()), ((4, 70), (tabla(de_t(2003))[0].index(M) + 1, _ppt(M, 2003))), ([0] * 5, [int(lado(p, M)[0] >= lado(p, M)[1]) for p in de(M, lambda p: p["t"] == 2003)[-5:]]),
                         ((77, 72, 71), tuple(_ppt(e, 2003) for e in ("Valencia", B, "La Coruna")))],
    "puntos42": lambda: [([42, 42, 42, 43, 42], [_ppt("Betis", 1999), _ppt("Zaragoza", 2007), _ppt("Betis", 2008), _ppt("La Coruna", 2010), _ppt("Mallorca", 2025)]),
                         ([True] * 5, [e in _bajan(t) for e, t in (("Betis", 1999), ("Zaragoza", 2007), ("Betis", 2008), ("La Coruna", 2010), ("Mallorca", 2025))]), (29, _ppt(tabla(de_t(2017))[0][17], 2017)),
                         (5, sum(tabla(de_t(t))[1][e] >= 42 for t in range(1999, 2026) for e in _bajan(t)))],
    "fino": lambda: [((A, 18), (faltas(2011, True)[0][0], round(faltas(2011, True)[0][1]))), (6, sum(dict(faltas(t))[S] > dict(faltas(t))[A] for t in range(2020, 2026))), ((1, 17), tuple([e for e, _ in faltas(2022, True)].index(x) + 1 for x in (S, A)))],
    "sevillano": lambda: [((21, 21, 11), ved(vs("Sevilla", "Betis"), "Sevilla")[:3]), ([(60, 49), (57, 41), (60, 41), (60, 43)], [(_ppt("Betis", t), _ppt("Sevilla", t)) for t in range(2022, 2026)]), (40, _ppt(tabla(de_t(2024))[0][17], 2024))],
    "clasico": lambda: [((31, 14, 22), ved(vs(B, M), B)[:3]), ((2, 1, 7), ved(vs(B, M, lambda p: 2019 <= p["t"] <= 2023), B)[:3]), ((14, 4, 4), ved(vs(B, M, lambda p: 2008 <= p["t"] <= 2018), B)[:3])],
    "unocero": lambda: [([(A, 96), ("Sevilla", 68), (B, 63)], uno_cero().most_common(3)), (40, uno_cero()[M]), (True, uno_cero()["Getafe"] < 63 > uno_cero()["Valencia"])],
    "riazor": lambda: [((0, 5, 11), ved([p for p in P if p["h"] == "La Coruna" and p["a"] == M and p["f"].year < 2010], M)[:3]), ((7, 1, 0), ved([p for p in P if p["h"] == "La Coruna" and p["a"] == M and p["f"].year >= 2010], M)[:3]), (["2-8", "2-6", "0-3"], [r for _, r, _ in riazor() if r in ("2-8", "2-6") or _ and r == "0-3"][:2] + [riazor()[-1][1]])],
    "valencia": lambda: [((23, 11, 17), ved(vs("Villarreal", "Valencia"), "Villarreal")[:3]), (2, sum(tabla(de_t(t))[0][0] == "Valencia" for t in range(2000, HOY))), (True, "Villarreal" in _bajan(2011))],
    "lunes": lambda: [(("1,9", 62), (coma(_ritmo("Ath Bilbao", True)[0]), _ritmo("Ath Bilbao", True)[1])), ("1,4", coma(_ritmo("Ath Bilbao", False)[0])), (72, round(38 * _ritmo("Ath Bilbao", True)[0]))],
    "punto": lambda: [((17, 10), tuple(sum(tabla(de_t(t))[0][0] == e for t in TEMPS[:-1]) for e in (B, M))), ((2700, 2659), tuple(tabla([p for p in P if p["t"] < HOY], True)[1][e] for e in (B, M)))],
}


def _puesto(e, t): return tabla(de_t(t))[0].index(e) + 1
def _encima(a, b):
    x = [(tabla(de_t(t))[0].index(a), tabla(de_t(t))[0].index(b)) for t in TEMPS[:-1] if {a, b} <= set(tabla(de_t(t))[0])]
    return sum(i < j for i, j in x), sum(i > j for i, j in x)
def _subidos():
    x = [(e, t) for t in TEMPS[1:-1] for e in set(tabla(de_t(t))[0]) - set(tabla(de_t(t - 1))[0])]
    return len(x), sum(e not in tabla(de_t(t + 1))[0] for e, t in x), all((e, t) in x for e, t in (("Betis", 1994), ("Celta", 2005), ("Villarreal", 2013), ("Granada", 2019)))


COMPRUEBA.update({
    "getafe": lambda: [(5, sum(faltas(t, True)[0][0] == "Getafe" for t in range(2017, 2026))), (("Getafe", B, "Getafe"), (recibidas(2007)[0][0], faltas(2007)[0][0], faltas(2007)[1][0]))],
    "tamudo": lambda: [((40, 16, 4), ved(vs(B, "Espanol"), B)[:3]), ((76, 76), (_ppt(B, 2006), _ppt(M, 2006))), ([(M, 2, 0), (B, 3, 3)], [(p["h"], p["FTHG"], p["FTAG"]) for p in vs(M, B, lambda p: p["t"] == 2006)]),
                       ((dt.date(2007, 6, 9), 2, 2), [(p["f"], p["FTHG"], p["FTAG"]) for p in vs(B, "Espanol", lambda p: p["t"] == 2006)][1])],
    "ascendidos": lambda: [((97, 34, True), _subidos()), ((3, 6, 6, 7), tuple(_puesto(e, t) for e, t in (("Betis", 1994), ("Celta", 2005), ("Villarreal", 2013), ("Granada", 2019))))],
    "vasco": lambda: [((20, 22, 19), ved(vs(S, "Ath Bilbao"), S)[:3]), ((19, 11), _encima("Ath Bilbao", S))],
    "gallego": lambda: [((13, 11, 12, 39, 45), ved(vs("Celta", "La Coruna"), "Celta")), ((0, 1), tuple(sum(tabla(de_t(t))[0][0] == e for t in TEMPS[:-1]) for e in ("Celta", "La Coruna"))), ("La Coruna", tabla(de_t(1999))[0][0])],
})


def _ventaja(e, hasta, tope=None):
    """Puntos que le sacaba e al segundo antes de ese dia, y jornadas que le quedaban."""
    t = next(p["t"] for p in P if p["f"] >= hasta); q = [p for p in de_t(t) if p["f"] < hasta]; o, pt, _ = tabla(q); j = sum(e in (p["h"], p["a"]) for p in q)
    return pt[e] - max(pt[x] for x in o if x != e), 38 - j


COMPRUEBA.update({k: (lambda vieja, nuevas: lambda: vieja() + nuevas())(COMPRUEBA[k], n) for k, n in {
    "colista": lambda: [(10, _ventaja(B, dt.date(2009, 2, 21))[0]), ((B, 1, 2), next((p["h"], p["FTHG"], p["FTAG"]) for p in vs(B, "Espanol") if p["f"] == dt.date(2009, 2, 21))),
                        (("Leganes", 2, 1), next((p["h"], p["FTHG"], p["FTAG"]) for p in vs(B, "Leganes") if p["f"] == dt.date(2018, 9, 26)))],
    "invierno": lambda: [((8, 12), _ventaja(M, dt.date(2004, 3, 1)))],
    "unocero": lambda: [((52, 58), (uno_cero()["Getafe"], uno_cero()["Valencia"]))],
    "derbi": lambda: [(23, len([p for p in vs(M, A) if dt.date(2000, 1, 1) <= p["f"] <= dt.date(2013, 6, 30)]))],
    "clasico": lambda: [(10, len(vs(B, M, lambda p: 2019 <= p["t"] <= 2023)))],
    "riazor": lambda: [(16, len([p for p in P if p["h"] == "La Coruna" and p["a"] == M and p["f"].year < 2010]))],
}.items()})


def comprueba(k):
    mal = [(d, s) for d, s in COMPRUEBA[k]() if d != s]
    return mal


if __name__ == "__main__":
    for k in COMPRUEBA:
        mal = comprueba(k); print(k, "bien" if not mal else f"NO CUADRA (dice, sale): {mal}")
