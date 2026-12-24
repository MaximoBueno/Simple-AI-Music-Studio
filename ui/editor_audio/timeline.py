
import math

from PySide6.QtCore import Qt, Signal, QRectF

from PySide6.QtGui import (
    QColor,
    QPen,
    QPainter
)

from PySide6.QtWidgets import (
    QGraphicsView,
    QGraphicsScene
)

from ui.editor_audio.clip_audio import ClipAudioItem
from ui.editor_audio.iconos import icono


class Timeline(QGraphicsView):

    clip_seleccionado = Signal(object)
    composicion_modificada = Signal()
    posicion_solicitada = Signal(float)

    ALTO_REGLA = 32
    ALTO_PISTA = 100

    def __init__(self, motor, parent=None):

        super().__init__(parent)

        self.motor = motor

        self.pixeles_segundo = 30
        self.cantidad_pistas = 4
        self.duracion_visible = 60
        self.posicion_reproduccion = 0

        self.escena = QGraphicsScene(self)

        self.setScene(self.escena)

        self.items_audio = {}

        self.setMinimumHeight(160)
        self.icono_vacio = icono("audio", "#B3A8FF", 34)
        self.setAccessibleName("Línea de tiempo multipista")

        self.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        self.setAlignment(
            Qt.AlignmentFlag.AlignLeft
            | Qt.AlignmentFlag.AlignTop
        )

        self.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        self.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        self.setStyleSheet("""
            QGraphicsView {
                background-color: #11141B;
                border: 1px solid #303645;
                border-radius: 6px;
            }
        """)

        self.escena.selectionChanged.connect(
            self.notificar_seleccion
        )

        self.actualizar_extension()

    def y_pista(self, pista):

        return (
            self.ALTO_REGLA
            + pista * self.ALTO_PISTA
            + 19
        )

    def pista_desde_y(self, y):

        pista = int(
            (y - self.ALTO_REGLA)
            / self.ALTO_PISTA
        )

        return max(
            0,
            min(self.cantidad_pistas - 1, pista)
        )

    def actualizar_extension(self):

        self.duracion_visible = max(
            60,
            math.ceil(
                self.motor.duracion_total / 10
            ) * 10 + 10
        )

        self.escena.setSceneRect(
            0,
            0,
            self.duracion_visible
            * self.pixeles_segundo,
            self.ALTO_REGLA
            + self.cantidad_pistas
            * self.ALTO_PISTA
        )

        self.viewport().update()

    def agregar_clip(self, clip):

        item = ClipAudioItem(
            clip,
            self
        )

        self.escena.addItem(item)

        self.items_audio[clip.id] = item

        self.escena.clearSelection()

        item.setSelected(True)

        self.actualizar_extension()

        self.composicion_modificada.emit()

    def quitar_clip(self, clip_id):

        item = self.items_audio.pop(
            clip_id,
            None
        )

        if item is not None:

            self.escena.removeItem(item)

        self.actualizar_extension()

        self.composicion_modificada.emit()

    def actualizar_clip(self, clip_id):

        item = self.items_audio.get(clip_id)

        if item is not None:

            item.actualizar_geometria()

        self.actualizar_extension()

        self.composicion_modificada.emit()

    def obtener_seleccionado(self):

        for item in self.escena.selectedItems():

            if isinstance(item, ClipAudioItem):

                return item.clip

        return None

    def notificar_seleccion(self):

        self.clip_seleccionado.emit(
            self.obtener_seleccionado()
        )

    def cambiar_zoom(self, valor):

        self.pixeles_segundo = valor

        for item in self.items_audio.values():

            item.actualizar_geometria()

        self.actualizar_extension()

    def agregar_pista(self):

        self.cantidad_pistas += 1

        self.actualizar_extension()

    def set_posicion_reproduccion(self, segundos):

        self.posicion_reproduccion = max(
            0,
            segundos
        )

        self.viewport().update()

    def drawBackground(self, painter, rect):

        painter.fillRect(
            rect,
            QColor("#11141B")
        )

        ancho = self.escena.sceneRect().width()

        # Regla temporal
        painter.fillRect(
            QRectF(
                0, 0,
                ancho,
                self.ALTO_REGLA
            ),
            QColor("#252A36")
        )

        # Canales de audio
        for pista in range(self.cantidad_pistas):

            y = (
                self.ALTO_REGLA
                + pista * self.ALTO_PISTA
            )

            color = (
                "#1C202A"
                if pista % 2 == 0
                else "#191D26"
            )

            painter.fillRect(
                QRectF(
                    0, y,
                    ancho,
                    self.ALTO_PISTA
                ),
                QColor(color)
            )

            painter.setPen(
                QPen(QColor("#303645"), 1)
            )

            painter.drawLine(
                0,
                int(y + self.ALTO_PISTA),
                int(ancho),
                int(y + self.ALTO_PISTA)
            )

            painter.setPen(QColor("#A9B3C9"))

            painter.drawText(
                8,
                int(y + 14),
                f"Pista {pista + 1}"
            )

        # Divisiones temporales
        intervalo = (
            1 if self.pixeles_segundo >= 60
            else 5
        )

        inicio = max(
            0,
            int(rect.left() / self.pixeles_segundo)
            // intervalo * intervalo
        )

        fin = min(
            int(self.duracion_visible),
            math.ceil(
                rect.right() / self.pixeles_segundo
            ) + intervalo
        )

        for segundo in range(
            inicio,
            fin + 1,
            intervalo
        ):

            x = int(
                segundo * self.pixeles_segundo
            )

            painter.setPen(
                QPen(QColor("#303645"), 1)
            )

            painter.drawLine(
                x,
                self.ALTO_REGLA,
                x,
                int(self.escena.sceneRect().height())
            )

            minutos, segundos = divmod(
                segundo,
                60
            )

            painter.setPen(QColor("#B4BDCE"))

            painter.drawText(
                x + 5,
                20,
                f"{minutos:02d}:{segundos:02d}"
            )

    def drawForeground(self, painter, rect):

        if not self.motor.clips:
            painter.save()
            painter.resetTransform()
            zona = self.viewport().rect().adjusted(0, self.ALTO_REGLA, 0, 0)
            centro = zona.center()
            self.icono_vacio.paint(painter, centro.x() - 17, centro.y() - 36, 34, 34)
            fuente = painter.font()
            fuente.setBold(True)
            fuente.setPixelSize(15)
            painter.setFont(fuente)
            painter.setPen(QColor("#DCE1F3"))
            painter.drawText(
                zona.translated(0, 15), Qt.AlignmentFlag.AlignCenter,
                "Agrega tu primer clip"
            )
            painter.restore()

        x = int(
            self.posicion_reproduccion
            * self.pixeles_segundo
        )

        painter.setPen(
            QPen(QColor("#F4B86A"), 2)
        )

        painter.drawLine(
            x,
            0,
            x,
            int(self.escena.sceneRect().height())
        )

    def mousePressEvent(self, event):

        posicion = self.mapToScene(
            event.position().toPoint()
        )

        if (
            event.button() == Qt.MouseButton.LeftButton
            and posicion.y() <= self.ALTO_REGLA
        ):

            segundos = max(
                0,
                posicion.x()
                / self.pixeles_segundo
            )

            self.set_posicion_reproduccion(
                segundos
            )

            self.posicion_solicitada.emit(
                segundos
            )

            event.accept()
            return

        super().mousePressEvent(event)
