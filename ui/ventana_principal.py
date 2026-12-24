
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

        layout.setContentsMargins(20, 14, 20, 18)
        layout.setSpacing(12)

        encabezado = QHBoxLayout()
        titulo = QLabel("AI Music Studio")
        titulo.setObjectName("tituloPrincipal")
        estado = QLabel("●   MusicGen   ·   CPU local")
        estado.setObjectName("estadoMotor")
        encabezado.addWidget(titulo)
        encabezado.addStretch()
        encabezado.addWidget(estado)
        layout.addLayout(encabezado)

        self.tabs = QTabWidget()
        self.editor = EditorView()
        self.generador = GeneradorView(
            self.editor, lambda: self.tabs.setCurrentWidget(self.editor)
        )
        self.tabs.addTab(self.generador, "Crear música")
        self.tabs.addTab(self.editor, "Editor musical")
        layout.addWidget(self.tabs)
        self.setCentralWidget(contenedor)

    def aplicar_estilos(self):

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #151820;
                color: #E6EAF2;
                font-family: Segoe UI;
                font-size: 13px;
            }

            QLabel#tituloPrincipal {
                font-size: 24px;
                font-weight: bold;
                color: #A8A0FF;
            }

            QLabel#estadoMotor {
                color: #5CC9A7;
                font-size: 12px;
            }

            QTabWidget::pane {
                border: 1px solid #303645;
                border-radius: 8px;
                background-color: #151820;
            }

            QTabBar::tab {
                background-color: #202530;
                color: #8993A5;
                padding: 11px 24px;
                margin-right: 4px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
            }

            QTabBar::tab:selected {
                background-color: #34305C;
                color: #FFFFFF;
            }

            QTabBar::tab:!selected:hover {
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

            QFrame#panelCreacion {
                background: #1D222E;
                border: 1px solid #303747;
                border-radius: 12px;
            }
            #panelCreacion QWidget {
                background: transparent;
            }
            #panelCreacion QLabel {
                color: #C9D1E2;
                font-weight: 600;
            }
            #panelCreacion QLabel#ayuda {
                color: #A3AFC5;
                font-size: 12px;
                font-weight: normal;
            }
            #panelCreacion QComboBox, #panelCreacion QTextEdit,
            #panelCreacion QLineEdit, #panelCreacion QAbstractSpinBox {
                background: #121620;
                color: #F1F3FA;
                padding: 7px 9px;
                border: 1px solid #384055;
                border-radius: 6px;
                selection-background-color: #554C98;
            }
            #panelCreacion QComboBox, #panelCreacion QAbstractSpinBox {
                padding: 7px 5px;
            }
            #panelCreacion QComboBox QAbstractItemView {
                background: #202633;
                color: #F1F3FA;
                selection-background-color: #463E80;
            }
            #panelCreacion QComboBox:focus, #panelCreacion QTextEdit:focus,
            #panelCreacion QLineEdit:focus, #panelCreacion QAbstractSpinBox:focus {
                border: 1px solid #A59AFF;
            }
            #panelCreacion QPushButton {
                background: #7165C8;
                padding: 10px 12px;
                border-radius: 7px;
            }
            #panelCreacion QPushButton:hover { background: #8275DB; }
            #panelCreacion QPushButton:disabled { background: #343949; color: #A2ABBE; }
            #panelCreacion QPushButton[secundario="true"] {
                background: #30384B;
                color: #E2E6FA;
            }
            #panelCreacion QPushButton[secundario="true"]:hover { background: #414C66; }
            #panelCreacion QWidget#selectorCreacion {
                background: #111520;
                border-radius: 9px;
            }
            #selectorCreacion QPushButton[modo="true"] {
                background: transparent;
                color: #AEB8CC;
                padding: 9px 8px;
            }
            #selectorCreacion QPushButton[modo="true"]:hover { background: #272D40; }
            #selectorCreacion QPushButton[modo="true"]:checked {
                background: #413B76;
                color: #FFFFFF;
            }
            #panelCreacion QPushButton#avanzado {
                text-align: left;
                padding: 5px 0;
                background: transparent;
                color: #B6ABFF;
            }
            #panelCreacion QPushButton#avanzado:hover { color: #E1DCFF; }
            #panelCreacion QScrollArea { border: none; }
            #panelCreacion QProgressBar { background: #11141B; min-height: 5px; }
            #panelCreacion QProgressBar::chunk { background: #A8A0FF; }
            #panelCreacion QScrollBar:vertical {
                background: transparent;
                width: 7px;
            }
            #panelCreacion QScrollBar::handle:vertical {
                background: #4D566E;
                min-height: 28px;
                border-radius: 3px;
            }
            #panelCreacion QScrollBar::add-line:vertical,
            #panelCreacion QScrollBar::sub-line:vertical { height: 0; }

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
