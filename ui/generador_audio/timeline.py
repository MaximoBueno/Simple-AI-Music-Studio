
from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter, QColor, QPen
from PySide6.QtCore import Qt


class Timeline(QWidget):

    def __init__(self):
        super().__init__()

        self.setMinimumHeight(350)

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        ancho = self.width()
        alto = self.height()

        # Fondo
        painter.fillRect(
            self.rect(),
            QColor("#10131A")
        )

        # Regla superior
        painter.fillRect(
            0, 0, ancho, 35,
            QColor("#242833")
        )

        # Marcas de tiempo
        for i in range(13):

            x = int(i * (ancho - 20) / 12)

            painter.setPen(
                QPen(QColor("#303645"), 1)
            )

            painter.drawLine(x, 35, x, alto)

            painter.setPen(QColor("#8993A5"))

            painter.drawText(
                x + 4,
                22,
                f"{i * 5}s"
            )

        # Carriles de audio
        for y in range(35, alto, 85):

            painter.setPen(
                QPen(QColor("#303645"), 1)
            )

            painter.drawLine(0, y, ancho, y)

        # Mensaje inicial
        painter.setPen(QColor("#727B8D"))

        painter.drawText(
            self.rect(),
            Qt.AlignmentFlag.AlignCenter,
            "Linea de tiempo musical"
        )

        painter.end()
