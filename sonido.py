"""
Pista de sonido propia para los Reels, generada por codigo.

Por que propia: la musica de la biblioteca de Instagram obliga a subir el
video a mano desde el movil, y eso es justo lo que dejo la cuenta sin Reels
dos meses. Esta pista no tiene derechos de nadie y va dentro del MP4.

Ritmo a 120 pulsaciones por minuto con un golpe en cada revelacion, una
subida de tension antes del climax y un impacto grave al llegar.
"""

import wave

import numpy as np

SR = 48000
BPM = 120


def _env(n, ataque, caida):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(ataque, 1e-4)) * np.exp(-t / caida)


def _suma(pista, muestra, t, vol=1.0):
    i = int(t * SR)
    if i < 0 or i >= len(pista):
        return
    n = min(len(muestra), len(pista) - i)
    pista[i:i + n] += vol * muestra[:n]


def _paso_bajo(x, corte):
    """Filtro simple en frecuencia: suficiente para muestras cortas."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / np.sqrt(1 + (f / corte) ** 4), len(x))


def _paso_alto(x, corte):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * (f / corte) ** 2 / (1 + (f / corte) ** 2), len(x))


def _bombo():
    n = int(0.34 * SR)
    t = np.arange(n) / SR
    fase = 2 * np.pi * (46 * t + (150 - 46) * 0.035 * (1 - np.exp(-t / 0.035)))
    return np.tanh(1.6 * np.sin(fase) * _env(n, 0.002, 0.13))


def _palmada(rng):
    n = int(0.22 * SR)
    ruido = _paso_alto(rng.standard_normal(n), 900)
    e = np.zeros(n)
    for r in (0.0, 0.011, 0.023):
        k = int(r * SR)
        e[k:] += np.exp(-np.arange(n - k) / SR / (0.012 if r < 0.02 else 0.075))
    x = ruido * e
    return x / np.abs(x).max()


def _plato(rng, caida):
    n = int(caida * 5 * SR)
    x = _paso_alto(rng.standard_normal(n), 7000) * _env(n, 0.001, caida)
    return x / np.abs(x).max()


def _bajo(nota, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * nota * t) + 0.45 * np.sin(4 * np.pi * nota * t) \
        + 0.18 * np.sin(6 * np.pi * nota * t)
    e = np.minimum(1, t / 0.006) * np.minimum(1, (dur - t) / 0.03) * np.exp(-t / 0.5)
    return np.tanh(1.3 * x * e)


def _impacto(rng):
    """Golpe grave con cola, para las revelaciones."""
    n = int(1.1 * SR)
    t = np.arange(n) / SR
    grave = np.sin(2 * np.pi * (38 * t + 60 * 0.06 * (1 - np.exp(-t / 0.06)))) * np.exp(-t / 0.33)
    aire = _paso_bajo(rng.standard_normal(n), 2600) * np.exp(-t / 0.16)
    x = grave + 0.55 * aire / np.abs(aire).max()
    return np.tanh(1.5 * x)


def _barrido(rng, dur):
    """Ruido que sube: avisa de que llega algo."""
    n = int(dur * SR)
    p = np.arange(n) / n
    x = _paso_alto(rng.standard_normal(n), 1800) * p ** 2.4
    tono = np.sin(2 * np.pi * np.cumsum(220 + 660 * p ** 2) / SR) * p ** 2 * 0.25
    x = x / np.abs(x).max() + tono
    x[-int(0.01 * SR):] *= np.linspace(1, 0, int(0.01 * SR))
    return x


def generar(ruta, duracion, golpes=(), climax=None, semilla=7):
    rng = np.random.default_rng(semilla)
    n = int(duracion * SR)
    pista = np.zeros(n)
    negra = 60 / BPM

    bombo, palmada = _bombo(), _palmada(rng)
    cerrado, abierto = _plato(rng, 0.028), _plato(rng, 0.11)
    impacto = _impacto(rng)
    # La menor, Fa, Do, Sol: cuatro notas graves, una por compas.
    notas = [55.0, 43.65, 65.41, 49.0]

    # Silencio de bateria justo antes del climax: lo que falta da mas fuerza.
    hueco = (climax - negra, climax) if climax else (-1, -1)
    pulsos = int(duracion / negra) + 1
    for b in range(pulsos):
        t = b * negra
        if hueco[0] <= t + 1e-6 < hueco[1]:
            continue
        _suma(pista, bombo, t, 0.85)
        if b % 2 == 1:
            _suma(pista, palmada, t, 0.34)
        _suma(pista, cerrado, t, 0.10)
        _suma(pista, abierto, t + negra / 2, 0.11)
        _suma(pista, cerrado, t + negra * 0.75, 0.07)
        nota = notas[(b // 4) % 4]
        _suma(pista, _bajo(nota, negra * 0.42), t + negra / 2, 0.42)
        if b % 4 == 3:
            _suma(pista, _bajo(nota * 1.5, negra * 0.22), t + negra * 0.75, 0.32)

    for g in golpes:
        _suma(pista, impacto, g, 0.42)
    if climax:
        _suma(pista, _barrido(rng, 1.0), climax - 1.0, 0.24)
        _suma(pista, impacto, climax, 0.85)
        _suma(pista, _plato(rng, 0.5), climax, 0.16)

    # El Reel se repite: entrada y salida limpias para que el bucle no chasquee.
    f = int(0.012 * SR)
    pista[:f] *= np.linspace(0, 1, f)
    pista[-f * 6:] *= np.linspace(1, 0, f * 6)
    pista = np.tanh(1.15 * pista / np.percentile(np.abs(pista), 99.7) * 0.82)
    pista *= 0.80 / np.abs(pista).max()

    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.repeat(pista[:, None], 2, axis=1) * 32767).astype("<i2").tobytes())
    return ruta
