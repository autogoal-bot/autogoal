"""
Especial de fin de ano: la carrera de goleadores de LaLiga en 2026.
"""

import argparse
from collections import Counter
from pathlib import Path

from anuario import cargar, mes, verano
from carrera import FILAS, Corredor, Dibujo, montar
from equipos import popular
from reel_calendario import CARPETA_SALIDA, SIGUENOS_PIE

# Como los llama la gente, si no es por el nombre completo.
CORTO = {"Kylian Mbappé": "Mbappé", "Ante Budimir": "Budimir", "Georges Mikautadze": "Mikautadze",
         "Lucas Boyé": "Boyé", "Vedat Muriqi": "Muriqi", "Mikel Oyarzabal": "Oyarzabal",
         "Vinícius Júnior": "Vinícius", "Robert Lewandowski": "Lewandowski",
         "Jones El-Abdellaoui": "El-Abdellaoui", "Vladyslav Vanat": "Vanat"}
# La gente ve 3,9 s de media (Reel del 27-12-2026): la respuesta, cerca de ahi.
T_SALIDA, T_META, T_FIN = 1.0, 4.5, 8.5
MARCA = "Los goleadores de LaLiga en 2026"


def linea_de_tiempo(partidos):
    """Goles acumulados tras cada partido y camisetas de cada goleador."""
    cuenta, camisetas, hitos = Counter(), {}, []
    agosto = verano(partidos)
    for i, p in enumerate(partidos):
        for autor, eq in p["goles"]:
            cuenta[autor] += 1
            suyas = camisetas.setdefault(autor, [(0, popular(eq)[1], eq)])
            if suyas[-1][2] != eq:      # ficho en verano por otro equipo
                suyas.append((agosto if i >= agosto else i, popular(eq)[1], eq))
        hitos.append(dict(cuenta))
    return hitos, camisetas


def preparar():
    partidos = cargar()
    hitos, camisetas = linea_de_tiempo(partidos)
    final = Counter(hitos[-1])
    dentro = set()                      # basta con quien estuvo alguna vez en cabeza
    for h in hitos:
        dentro |= {a for a, _ in Counter(h).most_common(FILAS + 3)}
    corredores = [Corredor(a, CORTO.get(a, a), camisetas[a]) for a in sorted(dentro)]
    textos = {"gancho": [("MBAPPÉ", "Real Madrid CF"), ("LAMINE", "FC Barcelona")],
              "h1": "¿QUIÉN MARCÓ MÁS GOLES", "h2": "EN 2026?",
              "h3": "SOLO LALIGA, DE ENERO A DICIEMBRE",
              "final1": "EL GOLEADOR DE 2026", "final2": "RAPHINHA, 30",
              "final3": "SEIS MÁS QUE MBAPPÉ. SOLO LALIGA",
              "equipo_final": "FC Barcelona", "cta": "MÁNDASELO A UNO DEL MADRID"}
    (g1, n1), (g2, n2) = final.most_common(2)
    assert (g1, n1, g2, n2) == ("Raphinha", 30, "Kylian Mbappé", 24), "han cambiado los datos"
    return Dibujo(corredores, hitos, textos, lambda i: mes(partidos, i),
                  T_SALIDA, T_META, T_FIN), final


def pie_de_foto(final):
    lineas = ["¿Quién marcó más goles en LaLiga en 2026? 👇", ""]
    grupos = {}
    for a, n in final.most_common(8):
        grupos.setdefault(n, []).append(CORTO.get(a, a))
    puesto = 1
    for n, nombres in grupos.items():
        lineas.append(f"{puesto}. {' y '.join(nombres)}: {n}")
        puesto += len(nombres)
    lineas += ["", "¿Y quién será el de 2027? Te leemos.",
               "Mándaselo a uno del Madrid 😏", "",
               SIGUENOS_PIE, "",
               f"{MARCA}, de enero a diciembre.", "",
               "#LaLiga #futbol #Raphinha #Mbappe #LamineYamal #FCBarcelona #RealMadrid"]
    return "\n".join(lineas)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida")
    a = ap.parse_args()
    CARPETA_SALIDA.mkdir(exist_ok=True)
    ruta = Path(a.salida or CARPETA_SALIDA / "reel_goleadores_2026.mp4")
    dibujo, final = preparar()
    for x, n in final.most_common(12):
        print(f"{n:>3} {x}")
    montar(ruta, dibujo, golpes=[1.0])
    texto = pie_de_foto(final)
    ruta.with_suffix(".txt").write_text(texto, encoding="utf-8")
    ruta.with_suffix(".marca").write_text(MARCA, encoding="utf-8")
    print("\nReel:", ruta, "\n\nPie de foto:\n" + texto)


if __name__ == "__main__":
    main()
