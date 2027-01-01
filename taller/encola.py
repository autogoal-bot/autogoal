"""
Pone videos terminados en la rama `cola`, que es de donde publica el bot.
  python encola.py CLAVE[,desde=AAAA-MM-DD][,hasta=AAAA-MM-DD] ...     los anade al final (si ya estaba, lo cambia en su sitio)
  python encola.py --orden CLAVE CLAVE ...                             cambia el orden de los que no han salido
"""
import hashlib, json, pathlib, shutil, subprocess, sys, tempfile
AQUI = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(AQUI))
from historias import HISTORIAS
REPO = "https://github.com/autogoal-bot/autogoal.git"
def git(*a, d): return subprocess.run(["git", "-c", "user.name=autogoal-bot", "-c", "user.email=bot@autogoal.es", *a], cwd=d, check=True, capture_output=True, text=True).stdout
d = pathlib.Path(tempfile.mkdtemp())
hay = subprocess.run(["git", "ls-remote", "--exit-code", REPO, "refs/heads/cola"], capture_output=True).returncode == 0
if hay: git("clone", "-q", "--depth", "1", "-b", "cola", REPO, ".", d=d)
else: git("init", "-q", "-b", "cola", d=d); git("remote", "add", "origin", REPO, d=d)
j = d / "cola.json"; v = json.loads(j.read_text(encoding="utf-8"))["videos"] if j.exists() else []
if sys.argv[1] == "--orden":
    o = sys.argv[2:]; v.sort(key=lambda x: o.index(x["clave"]) if x["clave"] in o else -1)
else:
    for x in sys.argv[1:]:
        k, *r = x.split(","); f = {"clave": k, "titulo": HISTORIAS[k]["titulo"], **dict(y.split("=") for y in r), "sha256": {}}
        assert f["titulo"] in (AQUI / "sale" / f"{k}.txt").read_text(encoding="utf-8")
        for e in ("mp4", "jpg", "txt"): shutil.copy(AQUI / "sale" / f"{k}.{e}", d / f"{k}.{e}"); f["sha256"][e] = hashlib.sha256((d / f"{k}.{e}").read_bytes()).hexdigest()
        i = next((i for i, y in enumerate(v) if y["clave"] == k), None)
        if i is None: v.append(f)
        else: v[i] = f
assert len({x["titulo"] for x in v}) == len(v), "dos videos con el mismo titulo"
j.write_text(json.dumps({"videos": v}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
git("add", "-A", d=d); git("commit", "-q", "-m", "Cola de Reels con voz: " + " ".join(sys.argv[1:])[:120], d=d); git("push", "-q", "origin", "cola", d=d)
print(len(v), "en la cola:", ", ".join(x["clave"] for x in v)); shutil.rmtree(d)
