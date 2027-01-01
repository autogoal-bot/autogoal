"""
Locuta guiones con la voz 1, siempre la misma. Es una voz inventada con Qwen3-TTS
(licencia Apache 2.0), no la de nadie: voz1.wav es la muestra de la que se copia.
  python locuta.py CLAVE[:semilla] ...      deja voces/CLAVE.wav (unos 4 minutos cada una sin tarjeta grafica)
Si monta.py dice que la voz se ha equivocado, se repite con otra semilla.
"""
import json, os, pathlib, sys, time
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel
AQUI = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(AQUI))
from historias import HISTORIAS
S = AQUI / "voces"; S.mkdir(exist_ok=True); torch.set_num_threads(os.cpu_count())
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.bfloat16)
p = m.create_voice_clone_prompt(ref_audio=str(AQUI / "voz1.wav"), ref_text=json.loads((AQUI / "voz1.json").read_text(encoding="utf-8"))["texto"], x_vector_only_mode=False)
for x in sys.argv[1:]:
    k, _, s = x.partition(":"); t = time.time(); torch.manual_seed(int(s or 7))
    w, sr = m.generate_voice_clone(text=" ".join(f for f, _ in HISTORIAS[k]["guion"]).replace("*", ""), language="Spanish", voice_clone_prompt=p, max_new_tokens=900)
    tmp = S / f"{k}_tmp.wav"; sf.write(tmp, w[0], sr); tmp.rename(S / f"{k}.wav"); print(k, s or 7, f"{len(w[0]) / sr:.1f} s, tarda {time.time() - t:.0f}", flush=True)
