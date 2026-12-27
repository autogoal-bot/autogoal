"""
Dice si el bot tiene que seguir despierto. Lo usa bot.yml al acabar cada tanda.

GitHub no garantiza el cron: en diciembre de 2026 el bot estuvo dormido el
59 % de una semana y el Barça-Atletico salio 15 horas tarde. Por eso cada tanda
lanza la siguiente ella misma, pero solo si hay futbol cerca: tenerlo en
marcha 24/7 seria gastar maquina de GitHub para nada.

Horizonte de 36 h: el hueco mas largo visto entre dos arranques del cron fue
de 26,6 h, asi que siempre hay una tanda que ve venir el primer partido.

Imprime "si" o "no". Ante la duda (API caida), "si".
"""

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

HORAS_ANTES = 36
HORAS_DESPUES = 5
NO_SE_JUEGA = ("CANCELLED", "POSTPONED", "SUSPENDED", "AWARDED")


def hay_futbol(partidos, stories, ahora):
    for m in partidos:
        if m["status"] in NO_SE_JUEGA:
            continue
        if m["status"] == "FINISHED":
            if m["id"] not in stories:
                return True      # terminado y sin Story: aun hay trabajo
            continue
        inicio = datetime.fromisoformat(m["utcDate"].replace("Z", "+00:00"))
        if inicio - timedelta(hours=HORAS_ANTES) <= ahora <= inicio + timedelta(hours=HORAS_DESPUES):
            return True
    return False


def main():
    ahora = datetime.now(timezone.utc)
    try:
        from api_client import get_partidos_por_rango
        desde = (ahora - timedelta(days=1)).strftime("%Y-%m-%d")
        hasta = (ahora + timedelta(days=2)).strftime("%Y-%m-%d")
        partidos = get_partidos_por_rango(desde, hasta)
        stories = set(json.loads(Path("publicados.json").read_text(encoding="utf-8-sig"))["story"])
        print("si" if hay_futbol(partidos, stories, ahora) else "no")
    except Exception:
        print("si")


if __name__ == "__main__":
    main()
