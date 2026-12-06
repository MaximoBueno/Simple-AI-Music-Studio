
from dataclasses import dataclass, field
from pathlib import Path
from datetime import datetime
from uuid import uuid4
from math import gcd

import numpy as np

from scipy.io.wavfile import read, write
from scipy.signal import resample_poly

from engine.config import BASE_DIR


EXPORT_DIR = BASE_DIR / "exports"

SAMPLE_RATE = 32000


def cargar_audio(ruta):

    frecuencia, datos = read(str(ruta))

    if np.issubdtype(datos.dtype, np.unsignedinteger):

        info = np.iinfo(datos.dtype)
        centro = (info.max + 1) / 2

        datos = (
            datos.astype(np.float32) - centro
        ) / centro

    elif np.issubdtype(datos.dtype, np.signedinteger):

        info = np.iinfo(datos.dtype)

        datos = datos.astype(np.float32) / max(
            abs(info.min), info.max
        )

    else:

        datos = datos.astype(np.float32)

    # Convertir audio mono a estéreo
    if datos.ndim == 1:

        datos = np.column_stack((datos, datos))

    elif datos.shape[1] == 1:

        datos = np.repeat(datos, 2, axis=1)

    elif datos.shape[1] > 2:

        raise ValueError(
            "Solo se admite audio mono o estéreo."
        )

    # Unificar frecuencia de muestreo
    if frecuencia != SAMPLE_RATE:

        divisor = gcd(frecuencia, SAMPLE_RATE)

        datos = resample_poly(
            datos,
            SAMPLE_RATE // divisor,
            frecuencia // divisor,
            axis=0
        ).astype(np.float32)

    return datos


@dataclass
class ClipAudio:

    ruta: Path

    posicion: float = 0.0

    recorte_inicio: float = 0.0
    recorte_fin: float = 0.0

    volumen: float = 1.0

    pista: int = 0

    id: str = field(
        default_factory=lambda: uuid4().hex
    )

    datos: np.ndarray = field(
        init=False,
        repr=False
    )

    def __post_init__(self):

        self.ruta = Path(self.ruta)

        self.datos = cargar_audio(self.ruta)

    @property
    def nombre(self):

        return self.ruta.stem

    @property
    def duracion_original(self):

        return len(self.datos) / SAMPLE_RATE

    @property
    def duracion(self):

        return max(
            0.0,
            self.duracion_original
            - self.recorte_inicio
            - self.recorte_fin
        )

    @property
    def posicion_final(self):

        return self.posicion + self.duracion

    def obtener_audio(self):

        inicio = int(
            self.recorte_inicio * SAMPLE_RATE
        )

        fin = len(self.datos) - int(
            self.recorte_fin * SAMPLE_RATE
        )

        inicio = max(0, min(inicio, len(self.datos)))

        fin = max(inicio, min(fin, len(self.datos)))

        return (
            self.datos[inicio:fin]
            * self.volumen
        )

    def mover(self, posicion):

        self.posicion = max(
            0.0, float(posicion)
        )

    def recortar(self, inicio, fin):

        inicio = max(0.0, float(inicio))
        fin = max(0.0, float(fin))

        if inicio + fin >= self.duracion_original:

            raise ValueError(
                "El recorte supera la duración del audio."
            )

        self.recorte_inicio = inicio
        self.recorte_fin = fin

    def duplicar(self):

        # Reutilizar los datos sin volver a leer el WAV
        import copy

        nuevo = copy.copy(self)

        nuevo.id = uuid4().hex

        return nuevo


class EditorAudio:

    def __init__(self):

        self.clips = []

    def agregar_clip(
        self,
        ruta,
        posicion=0.0,
        pista=0
    ):

        clip = ClipAudio(
            ruta=Path(ruta),
            posicion=max(0.0, posicion),
            pista=pista
        )

        self.clips.append(clip)

        return clip

    def obtener_clip(self, clip_id):

        return next(
            (
                clip for clip in self.clips
                if clip.id == clip_id
            ),
            None
        )

    def quitar_clip(self, clip_id):

        self.clips = [
            clip for clip in self.clips
            if clip.id != clip_id
        ]

    def duplicar_clip(self, clip_id):

        original = self.obtener_clip(clip_id)

        if original is None:

            return None

        nuevo = original.duplicar()

        nuevo.posicion = original.posicion_final

        self.clips.append(nuevo)

        return nuevo

    @property
    def duracion_total(self):

        return max(
            (
                clip.posicion_final
                for clip in self.clips
            ),
            default=0.0
        )

    def mezclar(self):

        if not self.clips:

            raise ValueError(
                "No hay pistas en la composición."
            )

        total_muestras = max(
            int(clip.posicion * SAMPLE_RATE)
            + len(clip.obtener_audio())
            for clip in self.clips
        )

        mezcla = np.zeros(
            (total_muestras, 2),
            dtype=np.float32
        )

        for clip in self.clips:

            audio = clip.obtener_audio()

            inicio = int(
                clip.posicion * SAMPLE_RATE
            )

            fin = inicio + len(audio)

            mezcla[inicio:fin] += audio

        # Evitar saturación al superponer pistas
        if mezcla.size:

            pico = np.max(np.abs(mezcla))

            if pico > 1.0:

                mezcla /= pico

        return mezcla

    def exportar(self):

        mezcla = self.mezclar()

        EXPORT_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        fecha = datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )

        archivo = (
            EXPORT_DIR
            / f"composicion_{fecha}.wav"
        )

        audio_pcm = (
            np.clip(mezcla, -1.0, 1.0)
            * 32767
        ).astype(np.int16)

        write(
            str(archivo),
            SAMPLE_RATE,
            audio_pcm
        )

        return archivo
