
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QTabWidget
)

from ui.generador_audio.generador_view import GeneradorView

from ui.editor_audio.editor_view import EditorView

from PySide6.QtGui import QIcon

from engine.config import APP_NAME, APP_ICON



class VentanaPrincipal(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(QIcon(str(APP_ICON)))

        self.resize(1200, 800)
        self.setMinimumSize(900, 600)

        self.crear_interfaz()
        self.aplicar_estilos()

    def crear_interfaz(self):

        contenedor = QWidget()
        layout = QVBoxLayout(contenedor)

        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(18)

        # Encabezado
        encabezado = QHBoxLayout()

        titulo = QLabel("AI Music Studio")
        titulo.setObjectName("tituloPrincipal")

        estado = QLabel("MusicGen  |  CPU  |  Local")
        estado.setObjectName("estadoMotor")

        encabezado.addWidget(titulo)
        encabezado.addStretch()
        encabezado.addWidget(estado)

        layout.addLayout(encabezado)

        subtitulo = QLabel(
            "Estudio personal de creacion musical"
        )
        subtitulo.setObjectName("subtitulo")

        layout.addWidget(subtitulo)

        # Pestañas
        self.tabs = QTabWidget()

        self.generador = GeneradorView()
        self.editor = EditorView()

        self.tabs.addTab(
            self.generador,
            "Generador musical"
        )

        self.tabs.addTab(
            self.editor,
            "Editor musical"
        )

        layout.addWidget(self.tabs)

        self.setCentralWidget(contenedor)

        self.statusBar().showMessage(
            "AI Music Studio | Listo"
        )

    def aplicar_estilos(self):

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #151820;
                color: #E6EAF2;
                font-family: Segoe UI;
                font-size: 13px;
            }

            QLabel#tituloPrincipal {
                font-size: 28px;
                font-weight: bold;
                color: #A8A0FF;
            }

            QLabel#subtitulo {
                color: #8993A5;
                font-size: 14px;
            }

            QLabel#estadoMotor {
                color: #5CC9A7;
                font-size: 12px;
            }

            QTabWidget::pane {
                border: 1px solid #303645;
                border-radius: 8px;
                background-color: #1C202A;
            }

            QTabBar::tab {
                background-color: #202530;
                color: #8993A5;
                padding: 14px 28px;
                margin-right: 4px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
            }

            QTabBar::tab:selected {
                background-color: #34305C;
                color: #FFFFFF;
            }

            QTabBar::tab:hover {
                background-color: #303645;
            }

            QPushButton {
                background-color: #7165C8;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 12px 20px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #897DDF;
            }

            QPushButton:disabled {
                background-color: #303645;
                color: #727B8D;
            }

            QTextEdit, QLineEdit, QComboBox, QListWidget {
                background-color: #11141B;
                border: 1px solid #303645;
                border-radius: 6px;
                padding: 10px;
                color: #E6EAF2;
            }

            QProgressBar {
                background-color: #11141B;
                border: none;
                border-radius: 5px;
                text-align: center;
                min-height: 18px;
            }

            QProgressBar::chunk {
                background-color: #7165C8;
                border-radius: 5px;
            }

            QStatusBar {
                background-color: #11141B;
                color: #8993A5;
            }
        """)
