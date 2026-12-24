import argparse
from datetime import datetime

import numpy as np
from scipy.io.wavfile import write

from config import OUTPUT_DIR
from musicgen import ajustes_predeterminados, cargar, generar, opciones


def generar_musica(prompt, tokens, ajustes=None, secciones=False):
    ajustes = ajustes or ajustes_predeterminados()
    descripciones = prompt.splitlines() if secciones else [prompt]
    descripciones = [linea.strip() for linea in descripciones if linea.strip()]
    if not 1 <= len(descripciones) <= (12 if secciones else 1):
        raise ValueError("Escribe entre 1 y 12 descripciones de sección.")
    processor, modelo = cargar(ajustes.semilla)
    frecuencia = modelo.config.audio_encoder.sampling_rate
    resultado = np.empty(0, dtype=np.float32)
    for indice, descripcion in enumerate(descripciones, 1):
        print(f"Generando sección {indice}/{len(descripciones)}...", flush=True)
        contexto = resultado[-5 * frecuencia:] if resultado.size else None
        audio = generar(processor, modelo, descripcion, tokens, ajustes, contexto)
        solape = min(len(resultado), len(audio), frecuencia // 8)
        if solape:
            rampa = np.linspace(0, 1, solape, dtype=np.float32)
            resultado[-solape:] = resultado[-solape:] * (1 - rampa) + audio[:solape] * rampa
        resultado = np.concatenate((resultado, audio[solape:]))

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    fecha = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    prefijo = "secciones" if secciones else "pista"
    archivo = OUTPUT_DIR / f"{prefijo}_{fecha}.wav"
    write(str(archivo), frecuencia, resultado)
    print(f"Archivo: {archivo}", flush=True)
    return archivo


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--prompt", default="Dreamy alternative indie pop with electric piano")
    parser.add_argument("--tokens", type=int, default=512, choices=[256, 512, 768, 1024])
    parser.add_argument("--secciones", action="store_true")
    opciones(parser)
    args = parser.parse_args()
    generar_musica(args.prompt, args.tokens, args, args.secciones)
