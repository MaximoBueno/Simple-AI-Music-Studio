
from dataclasses import dataclass, field
from pathlib import Path
from datetime import datetime
from uuid import uuid4
from math import gcd

import numpy as np

from scipy.io.wavfile import read, write
from scipy.signal import butter, resample_poly, sosfilt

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

    fade_in: float = 0.0
    fade_out: float = 0.0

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

    @property
    def limites_audio(self):

        inicio = int(
            self.recorte_inicio * SAMPLE_RATE
        )

        fin = len(self.datos) - int(
            self.recorte_fin * SAMPLE_RATE
        )

        inicio = max(0, min(inicio, len(self.datos)))

        fin = max(inicio, min(fin, len(self.datos)))

        return inicio, fin

    def obtener_audio(self):
        inicio, fin = self.limites_audio
        audio = self.datos[inicio:fin] * self.volumen

        entrada = min(len(audio), round(self.fade_in * SAMPLE_RATE))
        salida = min(len(audio), round(self.fade_out * SAMPLE_RATE))
        if entrada:
            audio[:entrada] *= np.linspace(0, 1, entrada)[:, None]
        if salida:
            audio[-salida:] *= np.linspace(1, 0, salida)[:, None] if salida > 1 else 0

        return audio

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
        self.volumen_pistas = {}
        self.crossfade = False
        self.ecualizacion = (0.0, 0.0, 0.0)
        self.reverberacion = 0.0
        self.delay = 0.0
        self.tempo = 100
        self.normalizar = False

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

    @property
    def reflexiones(self):
        ecos = []
        if self.reverberacion:
            ecos.extend(
                (round(segundos * SAMPLE_RATE), self.reverberacion * ganancia)
                for segundos, ganancia in (
                    (0.023, 0.42), (0.041, 0.30), (0.067, 0.21),
                    (0.101, 0.15), (0.149, 0.10), (0.211, 0.06)
                )
            )
        if self.delay:
            ecos.extend(
                (round(0.3 * repeticion * SAMPLE_RATE), self.delay * 0.5 ** repeticion)
                for repeticion in range(1, 5)
            )
        return ecos

    @property
    def duracion_renderizada(self):
        if not self.clips:
            return 0.0
        cola = max((muestras for muestras, _ in self.reflexiones), default=0)
        return self.duracion_total * 100 / self.tempo + cola / SAMPLE_RATE

    def mezclar(self):

        if not self.clips:

            raise ValueError(
                "No hay pistas en la composición."
            )

        segmentos = []
        for clip in self.clips:
            inicio = int(clip.posicion * SAMPLE_RATE)
            recorte_inicio, recorte_fin = clip.limites_audio
            segmentos.append((clip, inicio, inicio + recorte_fin - recorte_inicio))

        entradas = {}
        salidas = {}
        if self.crossfade:
            anterior_por_pista = {}
            for clip, inicio, fin in sorted(segmentos, key=lambda segmento: segmento[1]):
                anterior = anterior_por_pista.get(clip.pista)
                if anterior:
                    clip_anterior, comienzo, final = anterior
                    if comienzo < inicio < final <= fin:
                        solape = final - inicio
                        salidas[clip_anterior.id] = solape
                        entradas[clip.id] = solape
                anterior_por_pista[clip.pista] = clip, inicio, fin

        mezcla = np.zeros((max(fin for _, _, fin in segmentos), 2), dtype=np.float32)
        for clip, inicio, fin in segmentos:
            audio = clip.obtener_audio()
            entrada = entradas.get(clip.id, 0)
            salida = salidas.get(clip.id, 0)
            if entrada:
                audio[:entrada] *= np.linspace(0, 1, entrada)[:, None]
            if salida:
                audio[-salida:] *= 1 - np.linspace(0, 1, salida)[:, None]
            mezcla[inicio:fin] += audio * self.volumen_pistas.get(clip.pista, 1.0)

        if not mezcla.size:
            return mezcla

        if any(self.ecualizacion):
            graves = sosfilt(butter(2, 250, fs=SAMPLE_RATE, output="sos"), mezcla, axis=0)
            agudos = sosfilt(
                butter(2, 4000, btype="highpass", fs=SAMPLE_RATE, output="sos"),
                mezcla, axis=0
            )
            medios = mezcla - graves - agudos
            ganancias = 10 ** (np.asarray(self.ecualizacion) / 20)
            mezcla = (graves * ganancias[0] + medios * ganancias[1]
                      + agudos * ganancias[2]).astype(np.float32)

        if self.tempo != 100:
            divisor = gcd(100, self.tempo)
            mezcla = resample_poly(mezcla, 100 // divisor, self.tempo // divisor, axis=0)

        reflexiones = self.reflexiones
        if reflexiones:
            muestras = len(mezcla)
            cola = max(desfase for desfase, _ in reflexiones)
            procesada = np.zeros((muestras + cola, 2), dtype=np.float32)
            procesada[:muestras] = mezcla
            for desfase, ganancia in reflexiones:
                procesada[desfase:desfase + muestras] += mezcla * ganancia
            mezcla = procesada

        pico = np.max(np.abs(mezcla))
        if pico > 1.0 or (self.normalizar and pico > 0):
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
