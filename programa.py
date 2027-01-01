"""
Decide si toca publicar un Reel ahora, y cual. Lo llama reel.yml varias veces al dia.

  en_juego    una vez por jornada: desde las 16:00 de la vispera hasta dos horas
              antes del primer partido.
  calendario  una vez cada cinco jornadas, entre semana.
  rachas      las demas semanas, con la jornada ya acabada.
  historial   los dias de partido, si dos de los que juegan tienen una cuenta
              pendiente que llame la atencion. Una al dia como mucho.
  UNA_VEZ     especiales con fecha. Los lanza Claude a su hora; si no ha podido,
              salen con la primera tanda que arranque dentro de su plazo.

Desde el 4 de enero de 2027 nada de lo anterior se publica solo: manda la cola de
Reels con voz (cola.py), uno al dia.

Solo entre las 10:00 y las 22:30 de Madrid. Escribe una palabra: el formato o
'nada'. Ante cualquier duda, 'nada': un Reel de menos no pasa nada, uno con
cuentas mal si. El motivo va por la salida de errores, para verlo en el registro.
"""

import json
import sys
from datetime import datetime, time, timedelta, timezone
from importlib import import_module
from pathlib import Path
from zoneinfo import ZoneInfo

import cola
import historial
import rachas
from en_juego import Jornada, JornadaRara, comprobar
from reel_en_juego import historias, marca

MADRID = ZoneInfo("Europe/Madrid")
ABRE, CIERRA = time(10, 0), time(22, 30)
ESTRENO = time(16, 0)                           # de la vispera de la jornada
CALENDARIO_DESDE, CALENDARIO_CADA = 18, 5       # J18, J23, J28 y J33
ULTIMA = 38                                     # la jornada en que acaba LaLiga
DESCANSO = timedelta(hours=14)                  # tras acabar la jornada anterior
UNA_VEZ = (                                     # formato, desde y hasta, hora de Madrid
    ("goleadores_2026", datetime(2026, 12, 29, 20, 0), datetime(2026, 12, 30, 22, 30)),
    ("puntos_2026", datetime(2026, 12, 31, 12, 0), datetime(2026, 12, 31, 22, 30)),
)


def especial(publicados, ahora):
    """El especial que toque ahora y aun no haya salido, o None."""
    local = ahora.astimezone(MADRID).replace(tzinfo=None)
    for formato, desde, hasta in UNA_VEZ:
        if desde <= local <= hasta and ABRE <= local.time() <= CIERRA:
            if import_module(f"reel_{formato}").MARCA not in publicados:
                return formato
    return None


def cuenta(partidos, publicados, ahora):
    """Por que toca hoy la cuenta pendiente, o None."""
    local = ahora.astimezone(MADRID)
    if not ABRE <= local.time() <= CIERRA:
        return None
    if any(p.startswith(f"{historial.MARCA} {local:%d/%m/%Y}:") for p in publicados):
        return None
    # Con un cuarto de hora de sobra: entre decidir y montar el video pasa un rato.
    hallada = historial.elegir(partidos, publicados, ahora + timedelta(minutes=15))
    return hallada and historial.marca(hallada[0], local.date())


def decide(tabla, partidos, publicados, ahora):
    """(formato o 'nada', motivo). Primero lo que caduca hoy: la cuenta pendiente."""
    motivo = cuenta(partidos, publicados, ahora)
    if motivo:
        return "historial", motivo
    return toca(tabla, partidos, publicados, ahora)


def toca(tabla, partidos, publicados, ahora):
    """(formato o 'nada', motivo)."""
    local = ahora.astimezone(MADRID)
    if not ABRE <= local.time() <= CIERRA:
        return "nada", f"fuera de horario ({local:%H:%M})"
    try:
        comprobar(tabla, partidos)
        jo = Jornada(tabla, partidos, ahora)
    except JornadaRara as e:
        return "nada", str(e)

    inicio = jo.inicio.astimezone(MADRID)
    vispera = datetime.combine(inicio.date() - timedelta(days=1), ESTRENO, MADRID)
    if local >= vispera:
        if marca(jo) in publicados:
            return "nada", f"el de la jornada {jo.numero} ya esta publicado"
        if local > inicio - timedelta(hours=2):
            return "nada", f"la jornada {jo.numero} empieza en menos de dos horas"
        if not historias(jo):
            return "nada", f"en la jornada {jo.numero} no hay peleas abiertas"
        return "en_juego", f"jornada {jo.numero}, empieza el {inicio:%d/%m a las %H:%M}"

    n = jo.numero
    espera = f"el de la jornada {n} sale a partir del {vispera:%d/%m a las %H:%M}"
    ultimo = max((m["utcDate"] for m in partidos if m["status"] == "FINISHED"), default=None)
    if not ultimo:
        return "nada", espera
    fin = datetime.fromisoformat(ultimo.replace("Z", "+00:00")) + timedelta(hours=2)
    reciente = ahora - fin < DESCANSO
    if (n - CALENDARIO_DESDE) % CALENDARIO_CADA == 0 and n + 4 <= ULTIMA:
        if any(p.startswith(f"Jornadas {n} a ") for p in publicados):
            return "nada", f"el calendario de la {n} a la {n + 4} ya esta publicado"
        if reciente:
            return "nada", "la jornada acaba de terminar"
        return "calendario", f"jornadas {n} a {n + 4}"
    if any(p.startswith(f"{rachas.MARCA} {n - 1}:") for p in publicados):
        return "nada", f"las rachas ya estan publicadas; {espera}"
    if reciente:
        return "nada", "la jornada acaba de terminar"
    if not rachas.elegir(partidos, n - 1, publicados):
        return "nada", f"no hay rachas que llamen la atencion; {espera}"
    return "rachas", f"tras la jornada {n - 1}"


def main():
    try:
        from reel_calendario import cargar_datos
        registro = Path("reels.json")
        fichas = json.loads(registro.read_text(encoding="utf-8-sig")) if registro.exists() else {}
        ahora = datetime.now(timezone.utc)
        if ahora.astimezone(MADRID).date() >= cola.ESTRENO:
            formato, motivo = cola.decide(fichas, ahora)
        else:
            formato, motivo = especial(set(fichas), ahora), "especial con fecha"
            if not formato:
                formato, motivo = decide(*cargar_datos(), set(fichas), ahora)
    except Exception as e:
        formato, motivo = "nada", f"no se pudo decidir: {type(e).__name__}"
    print(motivo, file=sys.stderr)
    print(formato)


if __name__ == "__main__":
    main()
