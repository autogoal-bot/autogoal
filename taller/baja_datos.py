"""Baja (o actualiza) los partidos de LaLiga desde 1993/94. Fuente: football-data.co.uk, via datasets/football-datasets (dominio publico)."""
import datetime, pathlib, urllib.request
D = pathlib.Path(__file__).resolve().parent / "hist"; D.mkdir(exist_ok=True)
hoy = datetime.date.today(); ult = hoy.year if hoy.month >= 8 else hoy.year - 1
for a in range(1993, ult + 1):
    n = f"{a % 100:02d}{(a + 1) % 100:02d}"; f = D / f"fd_{n}.csv"
    if f.exists() and a != ult: continue
    f.write_bytes(urllib.request.urlopen(f"https://raw.githubusercontent.com/datasets/football-datasets/main/datasets/la-liga/season-{n}.csv", timeout=60).read())
print("temporada en curso:", sum(1 for x in open(D / f"fd_{ult % 100:02d}{(ult + 1) % 100:02d}.csv")) - 1, "partidos")
