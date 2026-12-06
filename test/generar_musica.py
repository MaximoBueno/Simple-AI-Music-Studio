
from config import MODEL_DIR, OUTPUT_DIR
from datetime import datetime

import torch
from transformers import AutoProcessor
from transformers import MusicgenForConditionalGeneration
from scipy.io.wavfile import write

# Limitar el uso de hilos del procesador
# Limitar recursos del procesador
torch.set_num_threads(2)
torch.set_num_interop_threads(1)

print("Cargando modelo de inteligencia artificial...")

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

print("Modelo cargado correctamente.")

# Descripcion de nuestra composicion
prompt = (
    "Dreamy alternative indie pop, "
    "warm analog electric piano, "
    "expressive melodic bass guitar, "
    "clean electric guitar with subtle reverb, "
    "organic groovy drums, "
    "rich jazz-inspired chords, "
    "nostalgic yet uplifting atmosphere, "
    "intimate and organic studio recording, "
    "memorable instrumental melody."
)

inputs = processor(
    text=[prompt],
    padding=True,
    return_tensors="pt"
)

print("Generando musica...")
print("Este proceso puede tardar varios minutos.")

with torch.inference_mode():
    audio = model.generate(
        **inputs,
        do_sample=True,
        guidance_scale=3.0,
        max_new_tokens=512
    )

# Obtener frecuencia de muestreo
sampling_rate = model.config.audio_encoder.sampling_rate

# Nombre unico para evitar sobrescribir canciones
fecha = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
archivo = OUTPUT_DIR / f"indie_{fecha}.wav"

# Exportar audio
write(
    str(archivo),
    rate=sampling_rate,
    data=audio[0, 0].cpu().numpy()
)

print("Musica generada correctamente.")
print(f"Archivo: {archivo}")
