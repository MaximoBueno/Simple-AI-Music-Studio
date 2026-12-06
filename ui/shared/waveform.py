
import numpy as np

from scipy.io.wavfile import read

from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter, QColor, QPen
from PySide6.QtCore import Qt, Signal


def formato_tiempo(segundos):

    segundos = max(0, int(segundos))

    minutos, segundos = divmod(segundos, 60)

    return f"{minutos:02d}:{segundos:02d}"


def leer_audio(ruta, cantidad_barras=120):

    frecuencia, datos = read(str(ruta))

    muestras = len(datos)

    canales = 1 if datos.ndim == 1 else datos.shape[1]

    duracion = muestras / frecuencia

    datos = datos.astype(np.float32)

    if canales > 1:
        datos = np.max(np.abs(datos), axis=1)
    else:
        datos = np.abs(datos)

    barras = np.zeros(cantidad_barras, dtype=np.float32)

    if muestras > 0:

        limites = np.linspace(
            0,
            muestras,
            cantidad_barras + 1,
            dtype=int
        )

        for i in range(cantidad_barras):

            bloque = datos[limites[i]:limites[i + 1]]

            if bloque.size:
                barras[i] = np.max(bloque)

        maximo = np.max(barras)

        if maximo > 0:
            barras /= maximo

    return {
        "duracion": duracion,
        "frecuencia": frecuencia,
        "canales": canales,
        "barras": barras
    }


class Waveform(QWidget):

    posicion_solicitada = Signal(float)

    def __init__(
        self,
        barras=None,
        interactivo=False,
        parent=None
    ):
        super().__init__(parent)

        self.barras = (
            barras if barras is not None else []
        )

        self.progreso = 0.0
        self.interactivo = interactivo

        self.setMinimumHeight(35)

        if interactivo:

            self.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

    def set_progreso(self, progreso):

        self.progreso = max(
            0.0,
            min(1.0, progreso)
        )

        self.update()

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        ancho = self.width()
        alto = self.height()

        centro = alto / 2

        cantidad = len(self.barras)

        if cantidad == 0:

            painter.end()
            return

        espacio = ancho / cantidad

        ancho_barra = max(1.0, espacio * 0.55)

        for i, valor in enumerate(self.barras):

            x = (i + 0.5) * espacio

            altura = max(
                2.0,
                float(valor) * (alto - 6)
            )

            if self.interactivo:

                color = (
                    "#A89AFF"
                    if i / cantidad < self.progreso
                    else "#514B70"
                )

            else:

                color = "#8173D5"

            pen = QPen(QColor(color))

            pen.setWidthF(ancho_barra)

            pen.setCapStyle(
                Qt.PenCapStyle.RoundCap
            )

            painter.setPen(pen)

            painter.drawLine(
                int(x),
                int(centro - altura / 2),
                int(x),
                int(centro + altura / 2)
            )

        if self.interactivo:

            x = int(
                self.progreso * max(0, ancho - 1)
            )

            painter.setPen(
                QPen(QColor("#FFFFFF"), 1)
            )

            painter.drawLine(x, 0, x, alto)

        painter.end()

    def mousePressEvent(self, event):

        if (
            self.interactivo
            and event.button() == Qt.MouseButton.LeftButton
        ):

            posicion = event.position().x()

            proporcion = posicion / max(1, self.width())

            self.posicion_solicitada.emit(
                max(0.0, min(1.0, proporcion))
            )

        super().mousePressEvent(event)
