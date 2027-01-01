"""
Monta un video de "El autogol" a partir de su guion y su voz.
  python monta.py prepara CLAVE...   quita silencios, sincroniza y comprueba que la voz dice lo que pone
  python monta.py fotos CLAVE...     una hoja con los momentos clave, para revisarlo
  python monta.py video CLAVE...     el MP4, la portada y el texto
  python monta.py texto CLAVE...     solo el texto
"""
import difflib, json, math, os, re, subprocess, sys, unicodedata
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import numpy as np
import soundfile as sf
from historias import HISTORIAS
VOCES, SALE = AQUI / "voces", AQUI / "sale"
SALE.mkdir(exist_ok=True)
MARCA_CTA = "¿De qué equipo hacemos el siguiente?"


def norm(x):
    x = unicodedata.normalize("NFD", x.lower()); return re.sub(r"[^a-z0-9]", "", "".join(c for c in x if unicodedata.category(c) != "Mn"))


UNI = "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis diecisiete dieciocho diecinueve veinte veintiuno veintidos veintitres veinticuatro veinticinco veintiseis veintisiete veintiocho veintinueve".split()
DEC = {3: "treinta", 4: "cuarenta", 5: "cincuenta", 6: "sesenta", 7: "setenta", 8: "ochenta", 9: "noventa"}
CEN = {1: "ciento", 2: "doscientos", 3: "trescientos", 4: "cuatrocientos", 5: "quinientos", 6: "seiscientos", 7: "setecientos", 8: "ochocientos", 9: "novecientos"}


def letras(n):
    if n < 30: return UNI[n]
    if n < 100: return DEC[n // 10] + ("" if n % 10 == 0 else "y" + UNI[n % 10])
    if n == 100: return "cien"
    if n < 1000: return CEN[n // 100] + ("" if n % 100 == 0 else letras(n % 100))
    return ("" if n < 2000 else letras(n // 1000)) + "mil" + ("" if n % 1000 == 0 else letras(n % 1000))


def frases(h): return [f for f, _ in h["guion"]]
def limpio(h): return " ".join(frases(h)).replace("*", "").split()


_w = None
def oir(ruta):
    global _w
    if _w is None:
        from faster_whisper import WhisperModel
        _w = WhisperModel("small", device="cpu", compute_type="int8")
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ruta), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(b, np.float32); s, _ = _w.transcribe(a, language="es", beam_size=5, word_timestamps=True)
    return [(w.word.strip(), w.start, w.end) for x in s for w in x.words], len(a) / 16000


def alinea(ruta, pal):
    """Segundo de cada palabra del guion y parecido (0-1) entre lo que se oye y lo que pone."""
    oido, dur = oir(ruta); A = [norm(p) for p in pal]
    def nn(x):
        x = x.replace(".", "") if re.fullmatch(r"\d{1,3}(\.\d{3})+\W*", x) else x; m = re.sub(r"\D", "", x); return letras(int(m)) if m and re.fullmatch(r"\W*\d+\W*", x) else norm(x)
    B = [nn(o[0]) for o in oido]; par = difflib.SequenceMatcher(None, "".join(A), "".join(B), autojunk=False).ratio()
    t = [None] * len(pal); raro = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if op == "equal":
            for k in range(i2 - i1): t[i1 + k] = (oido[j1 + k][1], oido[j1 + k][2])
        elif op == "replace":
            a0, a1 = oido[j1][1], oido[j2 - 1][2]; L = [max(1, len(x)) for x in A[i1:i2]]; c = 0
            for k in range(i1, i2): t[k] = (a0 + (a1 - a0) * c / sum(L), a0 + (a1 - a0) * (c + L[k - i1]) / sum(L)); c += L[k - i1]
            if "".join(A[i1:i2]) != "".join(B[j1:j2]): raro.append(f"{' '.join(pal[i1:i2])} → {' '.join(o[0] for o in oido[j1:j2])}")
        elif op == "delete": raro.append(f"falta: {' '.join(pal[i1:i2])}")
        else: raro.append(f"sobra: {' '.join(o[0] for o in oido[j1:j2])}")
    for i in range(len(t)):
        if t[i] is None: p = t[i - 1][1] if i else 0; t[i] = (p, p + .1)
    return t, dur, par, raro


def ritmo(ent, sal, pal, t, cortes, meta=3.2):
    x, sr = sf.read(ent); x = x if x.ndim == 1 else x.mean(1); h = int(.01 * sr)
    r = np.array([np.sqrt(np.mean(x[i:i + h] ** 2)) for i in range(0, len(x) - h, h)]); mudo = r < np.percentile(r, 95) * 10 ** (-34 / 20); runs = []; i = 0
    while i < len(mudo):
        if mudo[i]:
            j = i
            while j < len(mudo) and mudo[j]: j += 1
            if (j - i) * .01 > .14: runs.append((i * .01, j * .01))
            i = j
        else: i += 1
    ini = [a for a, _ in t]
    def deja(s):
        k = next((i for i, a in enumerate(ini) if a >= s - .12), None)
        if k is None: return .3
        if pal[k] == "¡el": return .42
        if k and pal[k - 1] == "autogol!": return .5
        return cortes.get(k, .15)
    tr = []; c = 0
    for a, b in runs:
        o = deja(b) if a > .02 else .04
        if b - a <= o: continue
        tr.append(x[int(c * sr):int((a + o / 2) * sr)]); c = b - o / 2
    tr.append(x[int(c * sr):]); f = int(.006 * sr); y = tr[0].copy()
    for s in tr[1:]:
        w = np.linspace(0, 1, f); y[-f:] = y[-f:] * (1 - w) + s[:f] * w; y = np.concatenate([y, s[f:]])
    sf.write("/tmp/r.wav", y, sr); tempo = round(min(1.12, max(.96, meta / (len(pal) / (len(y) / sr)))), 3)   # palabras por segundo, como la muestra
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/r.wav", "-af", f"atempo={tempo},highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=4,loudnorm=I=-15:TP=-1.5:LRA=7", "-ar", "48000", "-ac", "1", str(sal)], check=True)


def prepara(k):
    h = HISTORIAS[k]; pal = limpio(h); cru = VOCES / f"{k}.wav"; t, _, par, raro = alinea(cru, pal); cortes = {}; i = 0
    for f, _ in h["guion"]:
        cortes[i] = .24
        for w in f.split():
            if w.startswith("*") and f is h["guion"][-1][0]: cortes[i] = .34
            i += 1
    fin = VOCES / f"{k}_fin.wav"; ritmo(cru, fin, pal, t, cortes); t, dur, par2, raro2 = alinea(fin, pal)
    json.dump({"pal": pal, "t": t, "dur": dur}, open(VOCES / f"{k}_fin.json", "w"), ensure_ascii=False)
    print(f"{k}: {dur:.1f} s, parecido {par:.3f} y {par2:.3f}", "|", "; ".join(raro2) or "perfecto", flush=True)


class Reel:
    def __init__(self, k):
        import escenas as E, valores
        self.E, self.h = E, HISTORIAS[k]; mal = valores.comprueba(k); assert not mal, f"{k}: no cuadra {mal}"
        v = json.load(open(VOCES / f"{k}_fin.json")); self.pal, self.t, self.fin = v["pal"], v["t"], v["dur"] + 1.1; self.voz = VOCES / f"{k}_fin.wav"
        g = self.h["guion"]; i = 0; seg = []
        for f, (tipo, p) in g:
            pp = f.split(); seg.append((i, [i + j for j, w in enumerate(pp) if w.startswith("*")], tipo, p)); i += len(pp)
        assert i == len(self.pal); ini = [0] + [self.t[s[0]][0] - .04 for s in seg[1:]] + [self.fin]; nec = {s[3]["v"] for s in seg if "v" in s[3]}; val = {n: valores.V[n]() for n in nec}; self.es = []
        for n, (i0, cu, tipo, p) in enumerate(seg):
            c = [self.t[x][0] - ini[n] for x in cu] if tipo != "autogol" else [self.t[i0 + 3][0] - ini[n]]
            self.es.append((ini[n], ini[n + 1], E.CLASES[tipo](p, c, ini[n + 1] - ini[n], n == 0, val)))
        self.golpes = [(a + x, y) for a, _, e in self.es for x, y in e.golpes]; self.tics = [(a + x, y) for a, _, e in self.es for x, y in e.tics]; self.memo = {}; self.grupos = self._grupos()
        self.caja = self.es[-1][0] + self.es[-1][2].tc; self.tg = next((a + e.tg, a) for a, _, e in self.es if isinstance(e, E.Autogol))
        self.marca = {c: E._texto("AUTOGOAL", E.BEBAS, 44, c) for c in (E.NEGRO, E.BLANCO)}; self.us = {c: E._texto("@autogoal.es", E.BOLD, 36, c) for c in (E.NEGRO, E.BLANCO)}
    def _grupos(self, tope=21):
        P = self.pal; fr, act = [], []; ini = set()
        i = 0
        for f, _ in self.h["guion"]: ini.add(i); i += len(f.split())
        for i, p in enumerate(P):
            act.append(i)
            if re.search(r"[.,:;?!]$", p) and len(" ".join(P[j] for j in act)) > 9 or re.search(r"[.?!]$", p) or i + 1 in ini: fr.append(act); act = []
        largo = lambda g: len(" ".join(P[j] for j in g))
        def parte(g):
            if largo(g) <= tope or len(g) == 1: return [g]
            mejor = None
            for c in range(1, len(g)):
                if largo(g[:c]) <= tope or c == 1:
                    r = [g[:c]] + parte(g[c:]); n = (len(r), max(map(largo, r)) - min(map(largo, r)))
                    if mejor is None or n < mejor[0]: mejor = (n, r)
            return mejor[1]
        return [x for f in fr for x in parte(f)]
    def _sub(self, g, viva):
        E = self.E; lim = [re.sub(r"[.,:;]+$", "", self.pal[i]) for i in g]; ft = E._f(E.BOLD, 62 * E.SS); an = [ft.getlength(x) / E.SS for x in lim]; esp = ft.getlength(" ") / E.SS; w = sum(an) + esp * (len(lim) - 1)
        img, d = E._lienzo(int(w + 76), 108); d.rounded_rectangle([0, 0, img.width - 1, img.height - 1], radius=26 * E.SS, fill=E.NEGRO); x = 38
        for j, (p, a) in enumerate(zip(lim, an)): d.text((x * E.SS, 54 * E.SS), p, font=ft, fill=E.AMARILLA if g[j] == viva else E.BLANCO, anchor="lm"); x += a + esp
        img = E._reducir(img); k = min(1, 960 / img.width); return img if k == 1 else img.resize((int(img.width * k), int(img.height * k)), E.Image.LANCZOS)
    def frame(self, t):
        E = self.E; a, b, e = next(x for x in reversed(self.es) if t >= x[0]); u = t - a; im = E.Image.new("RGB", (E.ANCHO, E.ALTO), E.FONDO); e.dibuja(im, u); col = E.BLANCO if e.oscura else E.NEGRO
        if u > 0 and not isinstance(e, E.Autogol):      # todo se acerca despacio: nada se queda quieto mas de un segundo
            z, y = (1 + min(.05, .018 * u), 840) if isinstance(e, E.Grito) else (1 + min(.035, .011 * u), 784); w, h = E.ANCHO / z, E.ALTO / z
            im = im.resize((E.ANCHO, E.ALTO), E.Image.BICUBIC, box=((E.ANCHO - w) / 2, y - y / z, (E.ANCHO + w) / 2, y - y / z + h))
        if getattr(e, "pill", None): E._pega(im, e.pill, 540, 172, centro=True)
        elif not e.oscura: E._pega(im, self.marca[col], 540, 176, centro=True); E.ImageDraw.Draw(im).rectangle([468, 204, 612, 209], fill=E.ORO)
        E._pega(im, self.us[col], 540, 1790, centro=True)
        if a > 0 and u < .16 and not isinstance(e, E.Autogol):
            z = 1 + .05 * (1 - E._sale(u, 0, .16)); w, h = E.ANCHO / z, E.ALTO / z; im = im.resize((E.ANCHO, E.ALTO), E.Image.BILINEAR, box=((E.ANCHO - w) / 2, (E.ALTO - h) / 2, (E.ANCHO + w) / 2, (E.ALTO + h) / 2))
        if e.sub and t < self.caja - .02:
            for n, g in enumerate(self.grupos):
                i0, i1 = self.t[g[0]][0], self.t[g[-1]][1]; sig = self.t[self.grupos[n + 1][0]][0] if n + 1 < len(self.grupos) else i1 + .4
                if i0 - .03 <= t < min(sig - .03, i1 + .45):
                    viva = max((i for i in g if self.t[i][0] <= t + .02), default=g[0]); cl = (g[0], viva)
                    if cl not in self.memo: self.memo[cl] = self._sub(g, viva)
                    E._pega(im, self.memo[cl], 540, 1446, centro=True, escala=.92 + .08 * E._sale(t, i0 - .03, .1)); break
        return im
    def banda(self, sal):
        import sonido; sr = 48000; n = int(self.fin * sr); sonido.generar("/tmp/_base.wav", self.fin + .1); base = sf.read("/tmp/_base.wav")[0][:, 0][:n]; base = np.pad(base, (0, n - len(base)))
        voz = sf.read(self.voz)[0]; voz = np.pad(voz, (0, max(0, n - len(voz))))[:n]; eje = np.arange(n) / sr; tg, ta = self.tg; hueco = np.clip(np.minimum((eje - (ta - .1)) / .15, (tg + .55 - eje) / .2), 0, 1)
        k = int(.18 * sr); env = np.convolve(np.abs(voz), np.ones(k) / k, "same"); m = voz + base * .15 * (1 - .55 * np.clip(env / (np.percentile(env, 90) + 1e-9), 0, 1)) * (1 - hueco); rng = np.random.default_rng(3); imp = sonido._impacto(rng)
        for t, v in self.golpes:
            i = max(0, int(t * sr)); q = min(len(imp), n - i)
            if q > 0: m[i:i + q] += imp[:q] * .30 * v
        d = int(.035 * sr); e = np.arange(d) / sr; tic = np.sin(2 * np.pi * 1900 * e) * np.exp(-e / .007)
        for t, v in self.tics:
            i = int(t * sr)
            if 0 <= i < n - d: m[i:i + d] += tic * .085 * v
        ba = sonido._barrido(rng, .5); i = max(0, int((tg - .5) * sr)); m[i:i + len(ba)] += ba * .16; m = np.tanh(m * 1.02); f = int(.16 * sr); m[-f:] *= np.linspace(1, 0, f); sf.write(sal, m, sr)


def fotos(ks, ancho=170):
    for k in ks:
        r = Reel(k); E = r.E; ts = [0]
        for a, b, e in r.es: ts += [a + x + .32 for x in (e.c[:3] or [.5]) if a + x + .32 < b][:3] or [b - .1]; ts.append(b - .06)
        ts = sorted({round(min(t, r.fin - .05), 2) for t in ts}); ts = [t for i, t in enumerate(ts) if i == 0 or t - ts[i - 1] > .22]; im = [E.portada(r.h["portada"])] + [r.frame(t) for t in ts]; alto = ancho * 16 // 9; c = 14; f = math.ceil(len(im) / c)
        hoja = E.Image.new("RGB", (c * (ancho + 6), f * (alto + 6)), (120, 120, 120))
        for i, x in enumerate(im): hoja.paste(x.resize((ancho, alto), E.Image.LANCZOS), ((i % c) * (ancho + 6) + 3, (i // c) * (alto + 6) + 3))
        hoja.save(SALE / f"{k}_fotos.png"); print(k, hoja.size, len(im), "imagenes,", round(r.fin, 1), "s", flush=True)


def texto(ks):
    for k in ks:
        h = HISTORIAS[k]
        nota = f"{h['nota']} " if h["nota"] else ""; tags = " ".join("#" + x for x in ["LaLiga", "Autogol"][: 5 - len(h["etiquetas"])] + h["etiquetas"])
        (SALE / f"{k}.txt").write_text(f"{h['titulo']}\n\n{h['pie']}\n\n{MARCA_CTA}\n\n{nota}Fuente: football-data.co.uk. Voz hecha con IA.\n\n{tags}\n", encoding="utf-8")


def video(ks):
    for k in ks:
        r = Reel(k); E = r.E; h = r.h; wav = f"/tmp/{k}.wav"; r.banda(wav); tmp = SALE / f"_tmp_{k}.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{E.ANCHO}x{E.ALTO}", "-r", "30", "-i", "-", "-i", wav, "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-shortest", "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "fast", "-g", "60", "-bf", "0", "-use_editlist", "0", "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
        for i in range(int(r.fin * 30)): p.stdin.write(r.frame(i / 30).tobytes())
        p.stdin.close(); assert p.wait() == 0; tmp.rename(SALE / f"{k}.mp4"); E.portada(h["portada"]).save(SALE / f"{k}.jpg", quality=92)
        texto([k]); print(k, round(r.fin, 1), "s", (SALE / f"{k}.mp4").stat().st_size // 1024, "KB", flush=True)


if __name__ == "__main__":
    o, ks = sys.argv[1], sys.argv[2:]
    if o == "prepara": [prepara(k) for k in ks]
    elif o == "fotos": fotos(ks)
    elif o == "video": video(ks)
    elif o == "texto": texto(ks)
