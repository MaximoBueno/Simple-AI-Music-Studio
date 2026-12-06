
from config import MODEL_DIR, OUTPUT_DIR

import argparse
from datetime import datetime

import torch
from transformers import AutoProcessor
from transformers import MusicgenForConditionalGeneration
from scipy.io.wavfile import write


def generar_musica(prompt, tokens):

    torch.set_num_threads(4)

    print("Cargando modelo de inteligencia artificial...",
          flush=True)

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

    print("Modelo cargado correctamente.", flush=True)

    inputs = processor(
        text=[prompt],
        padding=True,
        return_tensors="pt"
    )

    print("Generando pista musical...", flush=True)

    with torch.inference_mode():

        audio = model.generate(
            **inputs,
            do_sample=True,
            guidance_scale=3.0,
            max_new_tokens=tokens
        )

    sampling_rate = model.config.audio_encoder.sampling_rate

    fecha = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    archivo = OUTPUT_DIR / f"pista_{fecha}.wav"

    print("Guardando archivo WAV...", flush=True)

    write(
        str(archivo),
        rate=sampling_rate,
        data=audio[0, 0].cpu().numpy()
    )

    print("Musica generada correctamente.", flush=True)
    print(f"Archivo: {archivo}", flush=True)


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--prompt",
        type=str,
        default="Dreamy alternative indie pop, melodic bass, "
                "electric piano, clean guitar and organic drums."
    )

    parser.add_argument(
        "--tokens",
        type=int,
        default=512,
        choices=[256, 512, 768, 1024]
    )

    args = parser.parse_args()

    generar_musica(args.prompt, args.tokens)
