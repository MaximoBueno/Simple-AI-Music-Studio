
from pathlib import Path

from PySide6.QtCore import Qt, QUrl

from PySide6.QtMultimedia import (
    QMediaPlayer,
    QAudioOutput
)

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QFrame
)

from ui.shared.waveform import (
    Waveform,
    leer_audio,
    formato_tiempo
)

from PySide6.QtGui import QIcon

from engine.config import APP_NAME, APP_ICON

class ReproductorView(QDialog):

    def __init__(self, ruta, parent=None):

        super().__init__(parent)

        self.ruta = Path(ruta)

        self.info = leer_audio(
            self.ruta,
            cantidad_barras=180
        )

        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(QIcon(str(APP_ICON)))

        self.resize(650, 450)
        self.setMinimumSize(550, 420)

        self.setAttribute(
            Qt.WidgetAttribute.WA_DeleteOnClose
        )

        # Motor de reproducción
        self.reproductor = QMediaPlayer(self)

        self.salida_audio = QAudioOutput(self)

        self.salida_audio.setVolume(0.7)

        self.reproductor.setAudioOutput(
            self.salida_audio
        )

        self.crear_interfaz()
        self.aplicar_estilos()
        self.conectar_eventos()

        self.reproductor.setSource(
            QUrl.fromLocalFile(str(self.ruta))
        )

        # Reproducción automática
        self.reproductor.play()

    def crear_interfaz(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(16)

        # Encabezado
        icono = QLabel("♫")

        icono.setObjectName("iconoMusical")

        icono.setFixedSize(75, 75)

        icono.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(
            icono,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        titulo = QLabel(self.ruta.stem)

        titulo.setObjectName("tituloPista")

        titulo.setWordWrap(True)

        titulo.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(titulo)

        canales = (
            "Mono"
            if self.info["canales"] == 1
            else f'{self.info["canales"]} canales'
        )

        frecuencia = self.info["frecuencia"] / 1000

        detalle = QLabel(
            f"WAV  |  {canales}  |  "
            f"{frecuencia:g} kHz"
        )

        detalle.setObjectName("detallePista")

        detalle.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(detalle)

        # Onda de audio
        panel_onda = QFrame()

        panel_onda.setObjectName("panelOnda")

        onda_layout = QVBoxLayout(panel_onda)

        onda_layout.setContentsMargins(12, 12, 12, 12)

        self.onda = Waveform(
            self.info["barras"],
            interactivo=True
        )

        self.onda.setMinimumHeight(100)

        onda_layout.addWidget(self.onda)

        layout.addWidget(panel_onda)

        # Barra de reproducción
        self.slider_posicion = QSlider(
            Qt.Orientation.Horizontal
        )

        self.slider_posicion.setRange(
            0,
            int(self.info["duracion"] * 1000)
        )

        layout.addWidget(self.slider_posicion)

        tiempos = QHBoxLayout()

        self.lbl_actual = QLabel("00:00")

        self.lbl_total = QLabel(
            formato_tiempo(self.info["duracion"])
        )

        tiempos.addWidget(self.lbl_actual)
        tiempos.addStretch()
        tiempos.addWidget(self.lbl_total)

        layout.addLayout(tiempos)

        # Controles
        controles = QHBoxLayout()

        controles.setSpacing(12)

        self.btn_reiniciar = QPushButton("↺")

        self.btn_reproducir = QPushButton("▶")

        self.btn_pausar = QPushButton("Ⅱ")

        self.btn_detener = QPushButton("■")

        botones = [
            (self.btn_reiniciar, "Reiniciar"),
            (self.btn_reproducir, "Reproducir"),
            (self.btn_pausar, "Pausar"),
            (self.btn_detener, "Detener")
        ]

        controles.addStretch()

        for boton, tooltip in botones:

            boton.setFixedSize(48, 48)
            boton.setToolTip(tooltip)

            boton.setObjectName("controlAudio")

            controles.addWidget(boton)

        controles.addStretch()

        layout.addLayout(controles)

        # Volumen
        volumen_layout = QHBoxLayout()

        volumen_layout.addWidget(QLabel("Volumen"))

        self.slider_volumen = QSlider(
            Qt.Orientation.Horizontal
        )

        self.slider_volumen.setRange(0, 100)
        self.slider_volumen.setValue(70)

        self.lbl_volumen = QLabel("70%")

        volumen_layout.addWidget(
            self.slider_volumen, 1
        )

        volumen_layout.addWidget(
            self.lbl_volumen
        )

        layout.addLayout(volumen_layout)

        self.lbl_estado = QLabel("Reproduciendo...")

        self.lbl_estado.setObjectName("estadoAudio")

        self.lbl_estado.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(self.lbl_estado)

        self.btn_cerrar = QPushButton("Cerrar reproductor")

        self.btn_cerrar.setObjectName("botonCerrar")

        layout.addWidget(self.btn_cerrar)

    def conectar_eventos(self):

        self.btn_reproducir.clicked.connect(
            self.reproductor.play
        )

        self.btn_pausar.clicked.connect(
            self.reproductor.pause
        )

        self.btn_detener.clicked.connect(
            self.detener
        )

        self.btn_reiniciar.clicked.connect(
            self.reiniciar
        )

        self.btn_cerrar.clicked.connect(
            self.close
        )

        self.slider_posicion.sliderMoved.connect(
            self.reproductor.setPosition
        )

        self.slider_posicion.sliderReleased.connect(
            lambda: self.reproductor.setPosition(
                self.slider_posicion.value()
            )
        )

        self.slider_volumen.valueChanged.connect(
            self.cambiar_volumen
        )

        self.onda.posicion_solicitada.connect(
            self.mover_posicion
        )

        self.reproductor.positionChanged.connect(
            self.actualizar_posicion
        )

        self.reproductor.durationChanged.connect(
            self.actualizar_duracion
        )

        self.reproductor.playbackStateChanged.connect(
            self.actualizar_estado
        )

        self.reproductor.errorOccurred.connect(
            self.error_audio
        )

    def actualizar_posicion(self, posicion):

        if not self.slider_posicion.isSliderDown():

            self.slider_posicion.setValue(posicion)

        self.lbl_actual.setText(
            formato_tiempo(posicion / 1000)
        )

        duracion = self.reproductor.duration()

        if duracion > 0:

            self.onda.set_progreso(
                posicion / duracion
            )

    def actualizar_duracion(self, duracion):

        if duracion > 0:

            self.slider_posicion.setRange(
                0, duracion
            )

            self.lbl_total.setText(
                formato_tiempo(duracion / 1000)
            )

    def mover_posicion(self, proporcion):

        duracion = self.reproductor.duration()

        if duracion > 0:

            posicion = int(
                duracion * proporcion
            )

            self.reproductor.setPosition(posicion)

    def cambiar_volumen(self, valor):

        self.salida_audio.setVolume(valor / 100)

        self.lbl_volumen.setText(f"{valor}%")

    def reiniciar(self):

        self.reproductor.setPosition(0)
        self.reproductor.play()

    def detener(self):

        self.reproductor.stop()
        self.reproductor.setPosition(0)

        self.slider_posicion.setValue(0)
        self.onda.set_progreso(0)

        self.lbl_actual.setText("00:00")

    def actualizar_estado(self, estado):

        estados = QMediaPlayer.PlaybackState

        reproduciendo = (
            estado == estados.PlayingState
        )

        self.btn_reproducir.setEnabled(
            not reproduciendo
        )

        self.btn_pausar.setEnabled(
            reproduciendo
        )

        if reproduciendo:

            self.lbl_estado.setText(
                "Reproduciendo..."
            )

        elif estado == estados.PausedState:

            self.lbl_estado.setText(
                "Reproducción en pausa"
            )

        else:

            self.lbl_estado.setText(
                "Reproducción detenida"
            )

    def error_audio(self, error, mensaje):

        self.lbl_estado.setText(
            f"Error de audio: {mensaje}"
        )

    def closeEvent(self, event):

        self.reproductor.stop()

        self.reproductor.setSource(QUrl())

        super().closeEvent(event)

    def aplicar_estilos(self):

        self.setStyleSheet("""
            QDialog {
                background-color: #151820;
                color: #E6EAF2;
            }

            QLabel#iconoMusical {
                background-color: #34305C;
                color: #A89AFF;
                border-radius: 18px;
                font-size: 42px;
            }

            QLabel#tituloPista {
                font-size: 18px;
                font-weight: bold;
                color: #E6EAF2;
            }

            QLabel#detallePista {
                color: #8993A5;
                font-size: 12px;
            }

            QLabel#estadoAudio {
                color: #5CC9A7;
                font-size: 12px;
            }

            QFrame#panelOnda {
                background-color: #11141B;
                border: 1px solid #303645;
                border-radius: 8px;
            }

            QPushButton#controlAudio {
                background-color: #7165C8;
                color: white;
                border-radius: 24px;
                font-size: 20px;
                padding: 0px;
            }

            QPushButton#controlAudio:hover {
                background-color: #897DDF;
            }

            QPushButton#controlAudio:disabled {
                background-color: #303645;
                color: #727B8D;
            }

            QPushButton#botonCerrar {
                background-color: #303645;
                color: #E6EAF2;
                border-radius: 6px;
                padding: 10px;
            }

            QPushButton#botonCerrar:hover {
                background-color: #414859;
            }

            QSlider::groove:horizontal {
                height: 6px;
                background-color: #303645;
                border-radius: 3px;
            }

            QSlider::sub-page:horizontal {
                background-color: #8173D5;
                border-radius: 3px;
            }

            QSlider::handle:horizontal {
                background-color: #A89AFF;
                width: 14px;
                margin: -4px 0;
                border-radius: 7px;
            }
        """)
