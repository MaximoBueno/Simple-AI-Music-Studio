import json
import os
from math import isfinite
from pathlib import Path
from tempfile import NamedTemporaryFile

from engine.editor_audio import EditorAudio


MEZCLA = ("crossfade", "ecualizacion", "reverberacion", "delay", "tempo", "normalizar")
CLIP = ("posicion", "pista", "recorte_inicio", "recorte_fin", "volumen", "fade_in", "fade_out")


def numero(valor, minimo, maximo):
    if type(valor) not in (int, float) or not isfinite(valor) or not minimo <= valor <= maximo:
        raise ValueError("El proyecto contiene un valor fuera de rango.")
    return valor


def guardar_proyecto(ruta, motor, pistas):
    ruta = Path(ruta).resolve()
    clips = []
    for clip in motor.clips:
        origen = clip.ruta.resolve()
        try:
            enlace = os.path.relpath(origen, ruta.parent)
        except ValueError:
            enlace = str(origen)
        clips.append({"ruta": enlace, **{campo: getattr(clip, campo) for campo in CLIP}})
    documento = {
        "version": 1,
        "pistas": pistas,
        "clips": clips,
        "mezcla": {campo: getattr(motor, campo) for campo in MEZCLA},
        "volumen_pistas": motor.volumen_pistas,
    }
    with NamedTemporaryFile(mode="w", dir=ruta.parent, encoding="utf-8", delete=False) as temporal:
        pendiente = Path(temporal.name)
        try:
            json.dump(documento, temporal, ensure_ascii=False, indent=2, allow_nan=False)
            temporal.close()
            pendiente.replace(ruta)
        finally:
            temporal.close()
            pendiente.unlink(missing_ok=True)


def abrir_proyecto(ruta):
    ruta = Path(ruta).resolve()
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    if datos["version"] != 1 or type(datos["pistas"]) is not int or datos["pistas"] < 1:
        raise ValueError("Formato de proyecto incompatible.")
    pistas = datos["pistas"]
    motor = EditorAudio()
    mezcla = datos["mezcla"]
    motor.ecualizacion = tuple(numero(nivel, -12, 12) for nivel in mezcla["ecualizacion"])
    if len(motor.ecualizacion) != 3:
        raise ValueError("La ecualización debe contener tres bandas.")
    motor.tempo = int(numero(mezcla["tempo"], 50, 200))
    motor.reverberacion = numero(mezcla["reverberacion"], 0, 1)
    motor.delay = numero(mezcla["delay"], 0, 1)
    for opcion in ("crossfade", "normalizar"):
        if type(mezcla[opcion]) is not bool:
            raise ValueError("El proyecto contiene un ajuste inválido.")
        setattr(motor, opcion, mezcla[opcion])
    motor.volumen_pistas = {
        int(pista): numero(volumen, 0, 2) for pista, volumen in datos["volumen_pistas"].items()
    }

    for info in datos["clips"]:
        pista = info["pista"]
        if type(pista) is not int or not 0 <= pista < pistas:
            raise ValueError("El clip apunta a una pista inexistente.")
        clip = motor.agregar_clip(ruta.parent / info["ruta"], pista=pista)
        clip.mover(numero(info["posicion"], 0, float("inf")))
        clip.recortar(
            numero(info["recorte_inicio"], 0, clip.duracion_original),
            numero(info["recorte_fin"], 0, clip.duracion_original),
        )
        clip.volumen = numero(info["volumen"], 0, 2)
        clip.fade_in = numero(info["fade_in"], 0, float("inf"))
        clip.fade_out = numero(info["fade_out"], 0, float("inf"))
    return motor, pistas
