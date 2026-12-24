
import numpy as np

from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QColor, QPen, QBrush
from PySide6.QtWidgets import (
    QGraphicsItem,
    QGraphicsRectItem
)

from engine.editor_audio import SAMPLE_RATE


class ClipAudioItem(QGraphicsRectItem):

    ALTO = 76
    MARGEN_RECORTE = 8

    COLORES = [
        "#8173D5",
        "#428DAD",
        "#459D85",
        "#C38A55",
        "#B76C98"
    ]

    def __init__(self, clip, timeline):

        super().__init__()

        self.clip = clip
        self.setToolTip(clip.nombre)
        self.timeline = timeline

        self.modo = None
        self.inicio_mouse = None

        self.cache_onda = None
        self.clave_onda = None

        self.setFlag(
            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable,
            True
        )

        self.setAcceptHoverEvents(True)

        self.actualizar_geometria()

    def actualizar_geometria(self):

        escala = self.timeline.pixeles_segundo

        self.color = QColor(
            self.COLORES[
                self.clip.pista % len(self.COLORES)
            ]
        )

        ancho = max(
            4,
            self.clip.duracion * escala
        )

        self.setRect(
            0, 0, ancho, self.ALTO
        )

        self.setPos(
            self.clip.posicion * escala,
            self.timeline.y_pista(self.clip.pista)
        )

        self.update()

    def obtener_onda(self, cantidad):

        clave = (
            cantidad,
            self.clip.recorte_inicio,
            self.clip.recorte_fin
        )

        if clave == self.clave_onda:
            return self.cache_onda

        inicio = int(
            self.clip.recorte_inicio * SAMPLE_RATE
        )

        fin = len(self.clip.datos) - int(
            self.clip.recorte_fin * SAMPLE_RATE
        )

        datos = self.clip.datos[inicio:fin]

        amplitudes = []

        if len(datos) > 0:

            limites = np.linspace(
                0,
                len(datos),
                cantidad + 1,
                dtype=int
            )

            for i in range(cantidad):

                bloque = datos[
                    limites[i]:limites[i + 1]
                ]

                amplitud = (
                    float(np.max(np.abs(bloque)))
                    if bloque.size
                    else 0.0
                )

                amplitudes.append(
                    min(1.0, amplitud)
                )

        self.clave_onda = clave
        self.cache_onda = amplitudes

        return amplitudes

    def paint(self, painter, option, widget=None):

        rect = self.rect()

        fondo = QColor(self.color)
        fondo.setAlpha(85)

        borde = (
            QColor("#FFFFFF")
            if self.isSelected()
            else self.color
        )

        painter.setPen(QPen(borde, 1.5))
        painter.setBrush(QBrush(fondo))

        painter.drawRoundedRect(rect, 5, 5)

        painter.save()
        painter.setClipRect(rect)

        # Nombre del clip
        painter.setPen(QColor("#FFFFFF"))

        painter.drawText(
            QRectF(
                12, 4,
                max(0, rect.width() - 24),
                20
            ),
            Qt.AlignmentFlag.AlignLeft
            | Qt.AlignmentFlag.AlignVCenter,
            painter.fontMetrics().elidedText(
                self.clip.nombre, Qt.TextElideMode.ElideRight, max(0, int(rect.width()) - 24)
            )
        )

        # Forma de onda real
        cantidad = min(
            500,
            max(1, int(rect.width() / 3))
        )

        amplitudes = self.obtener_onda(cantidad)

        espacio = rect.width() / cantidad
        centro = 48

        painter.setPen(
            QPen(self.color.lighter(140), 1.5)
        )

        for i, amplitud in enumerate(amplitudes):

            altura = max(1, amplitud * 22)

            x = (i + 0.5) * espacio

            painter.drawLine(
                int(x),
                int(centro - altura),
                int(x),
                int(centro + altura)
            )

        # Indicadores de recorte
        if self.isSelected():

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#FFFFFF"))

            painter.drawRoundedRect(
                QRectF(2, 28, 4, 24),
                2, 2
            )

            painter.drawRoundedRect(
                QRectF(
                    rect.width() - 6,
                    28, 4, 24
                ),
                2, 2
            )

        painter.restore()

    def hoverMoveEvent(self, event):

        x = event.pos().x()

        margen = min(
            self.MARGEN_RECORTE,
            self.rect().width() / 3
        )

        if (
            x <= margen
            or x >= self.rect().width() - margen
        ):

            self.setCursor(
                Qt.CursorShape.SizeHorCursor
            )

        else:

            self.setCursor(
                Qt.CursorShape.OpenHandCursor
            )

        super().hoverMoveEvent(event)

    def mousePressEvent(self, event):

        if event.button() != Qt.MouseButton.LeftButton:

            super().mousePressEvent(event)
            return

        self.scene().clearSelection()
        self.setSelected(True)

        x = event.pos().x()

        margen = min(
            self.MARGEN_RECORTE,
            self.rect().width() / 3
        )

        if x <= margen:

            self.modo = "recortar_inicio"

        elif x >= self.rect().width() - margen:

            self.modo = "recortar_fin"

        else:

            self.modo = "mover"

            self.setCursor(
                Qt.CursorShape.ClosedHandCursor
            )

        self.inicio_mouse = event.scenePos()

        self.posicion_original = self.clip.posicion

        self.recorte_inicio_original = (
            self.clip.recorte_inicio
        )

        self.recorte_fin_original = (
            self.clip.recorte_fin
        )

        self.pista_original = self.clip.pista

        event.accept()

    def mouseMoveEvent(self, event):

        if self.inicio_mouse is None:
            return

        desplazamiento = (
            event.scenePos() - self.inicio_mouse
        )

        segundos = (
            desplazamiento.x()
            / self.timeline.pixeles_segundo
        )

        minimo = min(
            0.1,
            self.clip.duracion_original
        )

        if self.modo == "mover":

            self.clip.posicion = max(
                0,
                self.posicion_original + segundos
            )

            self.clip.pista = (
                self.timeline.pista_desde_y(
                    self.timeline.y_pista(
                        self.pista_original
                    )
                    + desplazamiento.y()
                    + self.ALTO / 2
                )
            )

        elif self.modo == "recortar_inicio":

            limite = (
                self.clip.duracion_original
                - self.recorte_fin_original
                - minimo
            )

            inferior = max(
                0,
                self.recorte_inicio_original
                - self.posicion_original
            )

            nuevo = max(
                inferior,
                min(
                    limite,
                    self.recorte_inicio_original
                    + segundos
                )
            )

            diferencia = (
                nuevo - self.recorte_inicio_original
            )

            self.clip.recorte_inicio = nuevo

            self.clip.posicion = (
                self.posicion_original + diferencia
            )

        elif self.modo == "recortar_fin":

            limite = (
                self.clip.duracion_original
                - self.recorte_inicio_original
                - minimo
            )

            self.clip.recorte_fin = max(
                0,
                min(
                    limite,
                    self.recorte_fin_original
                    - segundos
                )
            )

        self.actualizar_geometria()

        self.timeline.composicion_modificada.emit()

        event.accept()

    def mouseReleaseEvent(self, event):

        self.modo = None
        self.inicio_mouse = None

        self.setCursor(
            Qt.CursorShape.OpenHandCursor
        )

        self.timeline.actualizar_extension()

        self.timeline.composicion_modificada.emit()

        event.accept()
