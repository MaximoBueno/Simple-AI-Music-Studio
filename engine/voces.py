from math import ceil
from pathlib import Path
from random import Random
import json


def proponer_letra(tema, semilla):
    tema = tema.strip()
    if not tema:
        raise ValueError("Escribe una frase para el estribillo.")
    azar = Random(semilla)
    versos = (
        ("Luces de la ciudad", "Bailan sobre el cristal"),
        ("Cruza la madrugada", "Sin borrar nuestras huellas"),
        ("Vuelve a latir el suelo", "Cuando la noche despierta"),
        ("Deja que el aire empuje", "Lo que callamos ayer"),
    )
    inicio, final = azar.sample(versos, 2)
    return "\n".join((*inicio, tema, *final, tema))


def crear_partitura(letra, bpm, tonica, menor, semilla):
    azar = Random(semilla)
    escala = (0, 2, 3, 5, 7, 8, 10) if menor else (0, 2, 4, 5, 7, 9, 11)
    notas = []
    ticks = 0
    grado = 0
    for linea in letra.splitlines():
        silabas = linea.replace("-", " ").split()
        if not silabas:
            continue
        for indice, silaba in enumerate(silabas):
            final = indice == len(silabas) - 1
            grado = 0 if final else min(6, max(0, grado + azar.choice((-2, -1, 1, 2))))
            duracion = 480 if final else 240
            notas.append({
                "position": ticks, "duration": duracion, "tone": tonica + escala[grado],
                "lyric": silaba,
            })
            ticks += duracion
        ticks = ceil(ticks / 1920) * 1920
    if not notas:
        raise ValueError("Escribe la letra o las sílabas que deseas cantar.")

    return {
        "name": "Voz de Simple AI Music Studio",
        "ustx_version": "0.6",
        "resolution": 480,
        "key": (tonica - (9 if menor else 0)) % 12,
        "tempos": [{"position": 0, "bpm": bpm}],
        "time_signatures": [{"bar_position": 0, "beat_per_bar": 4, "beat_unit": 4}],
        "tracks": [{"track_name": "Voz"}],
        "voice_parts": [{"name": "Melodía", "track_no": 0, "position": 0,
                         "duration": ticks, "notes": notas}],
        "wave_parts": [],
    }


def guardar_partitura(ruta, partitura):
    # JSON es un subconjunto de YAML 1.2, el formato utilizado por USTX.
    Path(ruta).write_text(json.dumps(partitura, ensure_ascii=False, indent=2), encoding="utf-8")
