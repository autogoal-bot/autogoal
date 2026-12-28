"""
El ano natural 2026 en LaLiga: datos cerrados en datos/2026.json, sin usar la API.
Lo comparten los dos especiales de fin de ano.
"""

import json
from pathlib import Path

from equipos import EQUIPOS, POPULAR

DATOS = Path("datos/2026.json")
MESES = ("ENERO", "FEBRERO", "MARZO", "ABRIL", "MAYO", "JUNIO", "JULIO", "AGOSTO",
         "SEPTIEMBRE", "OCTUBRE", "NOVIEMBRE", "DICIEMBRE")

# Los tres que bajaron en mayo no estan en equipos.py. Solo hacen falta aqui.
EQUIPOS.update({
    "RCD Mallorca": {"abrev": "MLL", "color": "#C8102E", "texto": "#FFFFFF", "hashtag": "RCDMallorca"},
    "Girona FC": {"abrev": "GIR", "color": "#CD2534", "texto": "#FFFFFF", "hashtag": "GironaFC"},
    "Real Oviedo": {"abrev": "OVI", "color": "#1B458F", "texto": "#FFFFFF", "hashtag": "RealOviedo"},
})
POPULAR.update({"RCD Mallorca": ("el", "Mallorca"), "Girona FC": ("el", "Girona"),
                "Real Oviedo": ("el", "Oviedo")})
DESCENDIDOS = ("RCD Mallorca", "Girona FC", "Real Oviedo")
ASCENDIDOS = ("Real Racing Club de Santander", "RC Deportivo La Coruña", "Málaga CF")


def cargar():
    return json.loads(DATOS.read_text(encoding="utf-8"))["partidos"]


def mes(partidos, i):
    return MESES[int(partidos[i]["dia"][5:7]) - 1]


def verano(partidos):
    """Indice del primer partido de la temporada nueva."""
    return next(i for i, p in enumerate(partidos) if p["dia"] >= "2026-07-01")
