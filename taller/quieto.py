"""
Tramos en los que la pantalla casi no se mueve, que es cuando la gente se va.
  python quieto.py CLAVE...     antes del remate no deberia salir ninguno
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import monta

PASO, MINIMO, UMBRAL = .15, 1.6, .12
for k in sys.argv[1:]:
    r = monta.Reel(k); antes = ini = None; out = []; t = 0
    while t < r.fin - .05:
        x = np.asarray(r.frame(t).crop((0, 215, 1080, 1340)).resize((135, 140)).convert("L"), float)
        quieto = antes is not None and np.abs(x - antes).mean() < UMBRAL
        if quieto and ini is None: ini = t - PASO
        if not quieto and ini is not None:
            if t - ini > MINIMO: out.append((ini, t))
            ini = None
        antes = x; t += PASO
    if ini is not None and t - ini > MINIMO: out.append((ini, t))
    print(f"{k} ({r.fin:.1f} s):", "  ".join(f"{a:.1f}-{b:.1f}" for a, b in out) or "nada quieto", flush=True)
