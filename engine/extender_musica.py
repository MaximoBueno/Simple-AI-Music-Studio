from config import MODEL_DIR, OUTPUT_DIR

import argparse
from pathlib import Path
from datetime import datetime

import torch
import numpy as np

from transformers import AutoProcessor
from transformers import MusicgenForConditionalGeneration
from scipy.io.wavfile import read, write


def extender_musica(archivo, prompt, tokens, segundos_contexto):

    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)

    archivo_original = Path(archivo)

    if not archivo_original.is_file():
        raise ValueError("No existe el audio de referencia.")

    print("Leyendo audio de referencia...", flush=True)

    sampling_rate, composicion = read(
        str(archivo_original)
    )

    # Normalizar audio
    if np.issubdtype(composicion.dtype, np.unsignedinteger):

        punto_medio = (
            np.iinfo(composicion.dtype).max + 1
        ) / 2

        composicion = (
            composicion.astype(np.float32) - punto_medio
        ) / punto_medio

    elif np.issubdtype(composicion.dtype, np.signedinteger):

        composicion = composicion.astype(np.float32) / (
            np.iinfo(composicion.dtype).max + 1
        )

    else:

        composicion = composicion.astype(np.float32)

    # Convertir a mono
    if composicion.ndim > 1:
        composicion = composicion.mean(axis=1)

    if len(composicion) == 0:
        raise ValueError("El audio de referencia está vacío.")

    # Obtener los últimos segundos del audio
    contexto = composicion[
        -segundos_contexto * sampling_rate:
    ]

    print(
        f"Contexto musical: "
        f"{len(contexto) / sampling_rate:.2f} segundos",
        flush=True
    )

    print(
        "Cargando modelo de inteligencia artificial...",
        flush=True
    )

    processor = AutoProcessor.from_pretrained(
        MODEL_DIR,
        local_files_only=True
    )

    model = MusicgenForConditionalGeneration.from_pretrained(
        MODEL_DIR,
        local_files_only=True
    )

    model = model.to("cpu")
    model.eval()

    if sampling_rate != model.config.audio_encoder.sampling_rate:
        raise ValueError("Frecuencia de audio incompatible.")

    print("Modelo cargado correctamente.", flush=True)

    inputs = processor(
        audio=contexto,
        sampling_rate=sampling_rate,
        text=[prompt],
        padding=True,
        return_tensors="pt"
    )

    print("Generando continuación musical...", flush=True)

    with torch.inference_mode():

        audio = model.generate(
            **inputs,
            do_sample=True,
            guidance_scale=3.0,
            max_new_tokens=tokens
        )

    generado = audio[0, 0].cpu().numpy()

    # Retirar el audio utilizado como contexto
    continuacion = generado[len(contexto):]

    if len(continuacion) == 0:
        raise ValueError(
            "No se generó una continuación musical."
        )

    fecha = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    archivo_final = (
        OUTPUT_DIR / f"continuacion_{fecha}.wav"
    )

    print("Guardando continuación WAV...", flush=True)

    write(
        str(archivo_final),
        sampling_rate,
        continuacion
    )

    print(
        "Continuación generada correctamente.",
        flush=True
    )

    print(
        f"Duración: "
        f"{len(continuacion) / sampling_rate:.2f} segundos",
        flush=True
    )

    print(f"Archivo: {archivo_final}", flush=True)


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--archivo",
        type=str,
        required=True
    )

    parser.add_argument(
        "--prompt",
        type=str,
        required=True
    )

    parser.add_argument(
        "--tokens",
        type=int,
        default=512,
        choices=[256, 512, 768, 1024]
    )

    parser.add_argument(
        "--contexto",
        type=int,
        default=5,
        choices=[3, 5, 10]
    )

    args = parser.parse_args()

    extender_musica(
        args.archivo,
        args.prompt,
        args.tokens,
        args.contexto
    )