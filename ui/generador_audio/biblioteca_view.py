
from datetime import datetime

from PySide6.QtCore import Qt, Signal, QSize

from PySide6.QtWidgets import (
    QWidget,
    QFrame,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QMessageBox
)

from engine.config import OUTPUT_DIR

from ui.editor_audio.iconos import icono
from ui.shared.waveform import (
    Waveform,
    leer_audio,
    formato_tiempo
)

from ui.generador_audio.reproductor_view import ReproductorView


class NombrePista(QLabel):
    def __init__(self, nombre):
        super().__init__()
        self.nombre = nombre
        self.setObjectName("nombrePista")
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)

    def resizeEvent(self, evento):
        super().resizeEvent(evento)
        self.setText(self.fontMetrics().elidedText(
            self.nombre, Qt.TextElideMode.ElideMiddle, self.contentsRect().width()
        ))


class TarjetaPista(QFrame):

    seleccionada = Signal(str)

    def __init__(self, ruta, info, parent=None):

        super().__init__(parent)

        self.ruta = ruta
        self.info = info

        self.setObjectName("tarjetaPista")

        self.setMinimumHeight(88)

        self.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.crear_interfaz()

    def crear_interfaz(self):

        layout = QHBoxLayout(self)

        layout.setContentsMargins(12, 9, 12, 9)
        layout.setSpacing(10)

        # Icono
        insignia = QLabel()
        insignia.setObjectName("iconoPista")
        insignia.setFixedSize(34, 34)
        insignia.setAlignment(Qt.AlignmentFlag.AlignCenter)
        insignia.setPixmap(icono("audio", "#BEB3FF", 22).pixmap(22, 22))
        layout.addWidget(insignia)

        # Información musical
        informacion = QVBoxLayout()

        informacion.setSpacing(5)

        nombre = NombrePista(self.ruta.stem)

        nombre.setToolTip(self.ruta.name)

        informacion.addWidget(nombre)

        fecha = datetime.fromtimestamp(
            self.ruta.stat().st_mtime
        ).strftime("%d/%m/%Y  %H:%M")

        lbl_fecha = QLabel(fecha)

        lbl_fecha.setObjectName("fechaPista")

        informacion.addWidget(lbl_fecha)

        onda = Waveform(
            self.info["barras"]
        )

        onda.setFixedHeight(26)

        informacion.addWidget(onda)

        layout.addLayout(informacion, 1)

        # Duración y formato
        detalles = QVBoxLayout()

        detalles.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        duracion = QLabel(
            formato_tiempo(
                self.info["duracion"]
            )
        )

        duracion.setObjectName("duracionPista")

        duracion.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        formato = QLabel("WAV")

        formato.setObjectName("formatoPista")

        formato.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        detalles.addWidget(duracion)
        detalles.addWidget(formato)

        layout.addLayout(detalles)

        # Botón de reproducción
        boton = QPushButton()
        boton.setIcon(icono("reproducir", "#FFFFFF", 22))
        boton.setIconSize(QSize(22, 22))
        boton.setAccessibleName(f"Escuchar {self.ruta.stem}")

        boton.setObjectName("reproducirPista")

        boton.setFixedSize(38, 38)

        boton.setToolTip("Escuchar pista")

        boton.clicked.connect(
            lambda: self.seleccionada.emit(
                str(self.ruta)
            )
        )

        layout.addWidget(boton)

    def mouseDoubleClickEvent(self, event):

        if event.button() == Qt.MouseButton.LeftButton:

            self.seleccionada.emit(
                str(self.ruta)
            )

        super().mouseDoubleClickEvent(event)


class BibliotecaView(QWidget):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.reproductores = {} #None

        self.cache_audio = {}

        self.crear_interfaz()
        self.aplicar_estilos()
        self.cargar_biblioteca()

    def crear_interfaz(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        encabezado = QHBoxLayout()

        informacion = QVBoxLayout()

        titulo = QLabel("Biblioteca musical")

        titulo.setObjectName("tituloBiblioteca")

        self.lbl_cantidad = QLabel("0 pistas")

        self.lbl_cantidad.setObjectName(
            "cantidadPistas"
        )

        informacion.addWidget(titulo)
        informacion.addWidget(self.lbl_cantidad)

        encabezado.addLayout(informacion)
        encabezado.addStretch()

        self.btn_actualizar = QPushButton(icono("actualizar", "#E6EAF2", 18), "Actualizar")
        self.btn_actualizar.setIconSize(QSize(18, 18))

        self.btn_actualizar.setObjectName(
            "actualizarBiblioteca"
        )

        self.btn_actualizar.clicked.connect(
            self.cargar_biblioteca
        )

        encabezado.addWidget(self.btn_actualizar)

        layout.addLayout(encabezado)

        # Contenedor desplazable
        self.scroll = QScrollArea()

        self.scroll.setWidgetResizable(True)

        self.scroll.setFrameShape(
            QFrame.Shape.NoFrame
        )

        self.scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.contenedor = QWidget()

        self.contenedor.setObjectName(
            "contenedorBiblioteca"
        )

        self.lista_layout = QVBoxLayout(
            self.contenedor
        )

        self.lista_layout.setContentsMargins(
            0, 0, 8, 0
        )

        self.lista_layout.setSpacing(8)

        self.scroll.setWidget(self.contenedor)

        layout.addWidget(self.scroll, 1)

    def limpiar_biblioteca(self):

        while self.lista_layout.count():

            item = self.lista_layout.takeAt(0)

            widget = item.widget()

            if widget is not None:

                widget.deleteLater()

    def cargar_biblioteca(self):

        self.limpiar_biblioteca()

        if OUTPUT_DIR.exists():

            archivos = sorted(
                OUTPUT_DIR.glob("*.wav"),
                key=lambda ruta: ruta.stat().st_mtime,
                reverse=True
            )

        else:

            archivos = []

        cantidad = 0
        errores = 0

        cache_actual = {}

        for ruta in archivos:

            try:

                datos_archivo = ruta.stat()

                clave = (
                    str(ruta),
                    datos_archivo.st_mtime_ns,
                    datos_archivo.st_size
                )

                if clave in self.cache_audio:

                    info = self.cache_audio[clave]

                else:

                    info = leer_audio(
                        ruta,
                        cantidad_barras=100
                    )

                cache_actual[clave] = info

                tarjeta = TarjetaPista(
                    ruta,
                    info
                )

                tarjeta.seleccionada.connect(
                    self.abrir_reproductor
                )

                self.lista_layout.addWidget(
                    tarjeta
                )

                cantidad += 1

            except Exception:

                errores += 1

        self.cache_audio = cache_actual

        texto = "1 pista disponible" if cantidad == 1 else f"{cantidad} pistas disponibles"

        if errores:

            texto += f" | {errores} no legibles"

        self.lbl_cantidad.setText(texto)

        if cantidad == 0:

            mensaje = QLabel(
                "Aquí aparecerán las pistas que generes."
            )

            mensaje.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            mensaje.setStyleSheet(
                "color: #8993A5; padding: 30px;"
            )

            mensaje.setWordWrap(True)
            self.lista_layout.addWidget(mensaje)

        self.lista_layout.addStretch()

    def abrir_reproductor(self, ruta):

        # Si la pista ya tiene un reproductor abierto,
        # mostrar su ventana existente.
        if ruta in self.reproductores:

            ventana = self.reproductores[ruta]

            ventana.showNormal()
            ventana.raise_()
            ventana.activateWindow()

            return

        try:

            ventana = ReproductorView(
                ruta,
                parent=self
            )

            self.reproductores[ruta] = ventana

            ventana.finished.connect(
                lambda resultado, r=ruta:
                    self.reproductor_cerrado(r)
            )

            ventana.show()

        except Exception as error:

            QMessageBox.warning(
                self,
                "Error de reproducción",
                str(error)
            )

    def reproductor_cerrado(self, ruta):

        self.reproductores.pop(ruta, None)

    def aplicar_estilos(self):

        self.setStyleSheet("""
            QLabel#tituloBiblioteca {
                font-size: 19px;
                font-weight: bold;
            }

            QLabel#cantidadPistas {
                color: #8993A5;
                font-size: 12px;
            }

            QFrame#tarjetaPista {
                background-color: #202530;
                border: 1px solid #303645;
                border-radius: 9px;
            }

            QFrame#tarjetaPista:hover {
                background-color: #292D3C;
                border: 1px solid #7165C8;
            }

            QFrame#tarjetaPista QLabel, QFrame#tarjetaPista Waveform {
                background-color: transparent;
            }

            QFrame#tarjetaPista QLabel#iconoPista {
                background-color: #34305C;
                border-radius: 9px;
            }

            QLabel#nombrePista {
                font-size: 13px;
                font-weight: bold;
                color: #E6EAF2;
            }

            QLabel#fechaPista {
                font-size: 11px;
                color: #8993A5;
            }

            QLabel#duracionPista {
                font-size: 16px;
                font-weight: bold;
                color: #E6EAF2;
            }

            QLabel#formatoPista {
                font-size: 10px;
                color: #8993A5;
            }

            QPushButton#reproducirPista {
                background-color: #7165C8;
                border-radius: 19px;
                padding: 0px;
            }

            QPushButton#reproducirPista:hover {
                background-color: #897DDF;
            }

            QPushButton#reproducirPista:pressed { background-color: #554DA2; }
            QPushButton#reproducirPista:focus { border: 2px solid #DFDAFF; }

            QPushButton#actualizarBiblioteca {
                background-color: #303645;
                padding: 9px 15px;
                border-radius: 6px;
            }

            QPushButton#actualizarBiblioteca:hover {
                background-color: #414859;
            }

            QScrollArea {
                background-color: transparent;
                border: none;
            }

            QScrollBar:vertical {
                background-color: #151820;
                width: 8px;
                border: none;
            }

            QScrollBar::handle:vertical {
                background-color: #414859;
                border-radius: 4px;
                min-height: 30px;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0px;
            }

            QScrollBar::add-page:vertical,
            QScrollBar::sub-page:vertical {
                background: none;
            }
        """)
