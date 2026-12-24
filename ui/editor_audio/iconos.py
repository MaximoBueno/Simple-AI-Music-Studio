"""Iconos vectoriales del editor con variantes para pantallas de alta densidad."""

from PySide6.QtCore import QByteArray, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer


TRAZOS = {
    "proyecto": "M3 18V5a2 2 0 0 1 2-2h5l3 3h6a2 2 0 0 1 2 2v2M3 18l3-8h16l-3 10H5a2 2 0 0 1-2-2Z",
    "subir": "M6 15l6-6 6 6",
    "bajar": "M6 9l6 6 6-6",
    "guardar": "M5 3h11l5 5v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2ZM7 3v6h9V3M7 21v-8h10v8",
    "exportar": "M12 16V3m-5 5 5-5 5 5M4 14v5a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-5",
    "importar": "M12 3v13m-5-5 5 5 5-5M4 16v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3",
    "reiniciar": "M3 4v6h6M3 10a9 9 0 1 1 2 8",
    "reproducir": "M7 4 20 12 7 20Z",
    "pausar": "M6 4h4v16H6zM14 4h4v16h-4z",
    "detener": "M5 5h14v14H5z",
    "mezcla": "M4 6h5m4 0h7M9 4h4v4H9zM4 12h10m4 0h2M14 10h4v4h-4zM4 18h2m4 0h10M6 16h4v4H6z",
    "actualizar": "M20 4v6h-6M4 20v-6h6M20 10a8.2 8.2 0 0 0-15-3M4 14a8.2 8.2 0 0 0 15 3",
    "agregar": "M12 5v14M5 12h14",
    "audio": "M3 10v4M7.5 6v12M12 3v18M16.5 8v8M21 10v4",
    "duplicar": "M8 8h13v13H8zM16 5V3H3v13h2",
    "dividir": "M9 7a3 3 0 1 1-6 0 3 3 0 0 1 6 0ZM9 17a3 3 0 1 1-6 0 3 3 0 0 1 6 0ZM8.5 8.5 21 20M8.5 15.5 21 4",
    "quitar": "M3 6h18M9 6V3h6v3M5 6l1.5 15h11L19 6M10 10v7m4-7v7",
    "acercar": "M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0ZM15 15l6 6M7 10h6M10 7v6",
    "alejar": "M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0ZM15 15l6 6M7 10h6",
    "ajustes": "M6 3v11m0 4v3M12 3v4m0 4v10M18 3v9m0 4v5M4 14h4v4H4zM10 7h4v4h-4zM16 12h4v4h-4z",
}


def icono(nombre, color="#DADEF0", tamano=20):
    relleno = nombre in ("reproducir", "pausar", "detener")
    resultado = QIcon()
    for modo, tinta in ((QIcon.Mode.Normal, color), (QIcon.Mode.Disabled, "#8993AC")):
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
            f'fill="{tinta if relleno else "none"}" stroke="{tinta}" '
            f'stroke-width="{0.8 if relleno else 1.9}" stroke-linecap="round" '
            f'stroke-linejoin="round"><path d="{TRAZOS[nombre]}"/></svg>'
        )
        render = QSvgRenderer(QByteArray(svg.encode("utf-8")))
        for escala in (1, 2, 3):
            imagen = QPixmap(tamano * escala, tamano * escala)
            imagen.fill(Qt.GlobalColor.transparent)
            with QPainter(imagen) as pintor:
                render.render(pintor)
            imagen.setDevicePixelRatio(escala)
            resultado.addPixmap(imagen, modo)
    return resultado
