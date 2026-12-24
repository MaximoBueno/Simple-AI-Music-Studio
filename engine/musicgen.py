import argparse

import numpy as np
import torch
from transformers import AutoProcessor, MusicgenForConditionalGeneration

from config import MODEL_DIR


def opciones(parser):
    parser.add_argument("--temperatura", type=float, default=1.0)
    parser.add_argument("--top-k", type=int, default=250)
    parser.add_argument("--guia", type=float, default=3.0)
    parser.add_argument("--semilla", type=int)


def cargar(semilla=None):
    torch.set_num_threads(4)
    if semilla is not None:
        torch.manual_seed(semilla)
    print("Cargando MusicGen...", flush=True)
    processor = AutoProcessor.from_pretrained(MODEL_DIR, local_files_only=True)
    modelo = MusicgenForConditionalGeneration.from_pretrained(
        MODEL_DIR, local_files_only=True
    ).to("cpu").eval()
    return processor, modelo


def generar(processor, modelo, prompt, tokens, ajustes, contexto=None):
    frecuencia = modelo.config.audio_encoder.sampling_rate
    entrada = {"text": [prompt], "padding": True, "return_tensors": "pt"}
    if contexto is not None:
        # MusicGen comparte el límite de 30 segundos entre referencia y salida.
        max_contexto = int((29.9 - tokens / 50) * frecuencia)
        contexto = contexto[-max_contexto:]
        entrada.update(audio=contexto, sampling_rate=frecuencia)
    with torch.inference_mode():
        audio = modelo.generate(
            **processor(**entrada),
            do_sample=True,
            temperature=ajustes.temperatura,
            top_k=ajustes.top_k,
            guidance_scale=ajustes.guia,
            max_new_tokens=tokens,
        )[0, 0].cpu().numpy()
    if contexto is not None:
        audio = audio[len(contexto):]
    if not audio.size:
        raise ValueError("MusicGen no generó muestras de audio.")
    return np.asarray(audio, dtype=np.float32)


def ajustes_predeterminados():
    parser = argparse.ArgumentParser()
    opciones(parser)
    return parser.parse_args([])
