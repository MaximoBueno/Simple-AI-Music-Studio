import argparse
from datetime import datetime
from math import gcd
from pathlib import Path

import numpy as np
from scipy.io.wavfile import read, write
from scipy.signal import resample_poly

from config import OUTPUT_DIR
from musicgen import ajustes_predeterminados, cargar, generar, opciones


def extender_musica(archivo, prompt, tokens, segundos_contexto, ajustes=None):
    ajustes = ajustes or ajustes_predeterminados()
    print("Leyendo audio de referencia...", flush=True)
    frecuencia_original, referencia = read(str(Path(archivo)))
    referencia = referencia[-segundos_contexto * frecuencia_original:]
    if not referencia.size:
        raise ValueError("El audio de referencia está vacío.")

    datos = referencia.astype(np.float32)
    if np.issubdtype(referencia.dtype, np.integer):
        info = np.iinfo(referencia.dtype)
        escala = max(abs(info.min), info.max + 1)
        if info.min == 0:
            escala /= 2
            datos -= escala
        datos /= escala
    if datos.ndim > 1:
        datos = datos.mean(axis=1)

    processor, modelo = cargar(ajustes.semilla)
    frecuencia = modelo.config.audio_encoder.sampling_rate
    if frecuencia != frecuencia_original:
        divisor = gcd(frecuencia, frecuencia_original)
        datos = resample_poly(datos, frecuencia // divisor, frecuencia_original // divisor)
    print("Generando continuación musical...", flush=True)
    audio = generar(processor, modelo, prompt, tokens, ajustes, datos)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    fecha = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    archivo_final = OUTPUT_DIR / f"continuacion_{fecha}.wav"
    write(str(archivo_final), frecuencia, audio)
    print(f"Archivo: {archivo_final}", flush=True)
    return archivo_final


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--archivo", required=True)
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--tokens", type=int, default=512, choices=[256, 512, 768, 1024])
    parser.add_argument("--contexto", type=int, default=5, choices=[3, 5, 10])
    opciones(parser)
    args = parser.parse_args()
    extender_musica(args.archivo, args.prompt, args.tokens, args.contexto, args)
