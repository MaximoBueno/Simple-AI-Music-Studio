from PySide6.QtWidgets import (
    QComboBox, QDoubleSpinBox, QFileDialog, QGridLayout, QHBoxLayout, QLabel, QLineEdit,
    QMessageBox, QPushButton, QSizePolicy, QSpinBox, QTextEdit, QVBoxLayout, QWidget,
)

from engine.voces import crear_partitura, guardar_partitura, proponer_letra


class VocesView(QWidget):
    def __init__(self, editor, mostrar_editor):
        super().__init__()
        self.editor = editor
        self.mostrar_editor = mostrar_editor
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 2, 8, 2)
        layout.setSpacing(10)
        layout.addWidget(QLabel("Estribillo"))
        fila = QHBoxLayout()
        self.tema = QLineEdit()
        self.tema.setMinimumWidth(70)
        self.tema.setPlaceholderText("Una frase para tu canción")
        fila.addWidget(self.tema, 1)
        proponer = QPushButton("Proponer letra")
        proponer.setProperty("secundario", True)
        proponer.clicked.connect(self.generar_letra)
        fila.addWidget(proponer)
        layout.addLayout(fila)

        layout.addWidget(QLabel("Letra"))
        self.letra = QTextEdit()
        self.letra.setAcceptRichText(False)
        self.letra.setMinimumHeight(96)
        self.letra.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Ignored)
        self.letra.setPlaceholderText("Una frase por línea. Separa las sílabas con guiones.")
        layout.addWidget(self.letra, 1)

        campos = QGridLayout()
        self.bpm = QSpinBox()
        self.bpm.setRange(40, 240)
        self.bpm.setValue(100)
        self.tonica = QComboBox()
        self.tonica.addItems(["Do", "Do♯", "Re", "Re♯", "Mi", "Fa", "Fa♯", "Sol", "Sol♯", "La", "La♯", "Si"])
        self.modo = QComboBox()
        self.modo.addItems(["Mayor", "Menor"])
        self.semilla = QSpinBox()
        self.semilla.setRange(0, 999999)
        for columna, (nombre, campo) in enumerate((
            ("BPM", self.bpm), ("Tonalidad", self.tonica),
            ("Modo", self.modo), ("Variación", self.semilla),
        )):
            campos.addWidget(QLabel(nombre), 0, columna)
            campos.addWidget(campo, 1, columna)
            campos.setColumnStretch(columna, 1)
        layout.addLayout(campos)
        exportar = QPushButton("Exportar melodía para OpenUtau")
        exportar.clicked.connect(self.exportar)
        layout.addWidget(exportar)

        ayuda = QLabel(
            "Abre la partitura en OpenUtau, elige un banco de voz compatible "
            "y exporta la voz como WAV."
        )
        ayuda.setObjectName("ayuda")
        ayuda.setWordWrap(True)
        layout.addWidget(ayuda)
        importar = QHBoxLayout()
        importar.addWidget(QLabel("Inicio"))
        self.inicio = QDoubleSpinBox()
        self.inicio.setRange(0, 86400)
        self.inicio.setSuffix(" s")
        importar.addWidget(self.inicio)
        boton_voz = QPushButton("Agregar voz WAV al editor")
        boton_voz.setProperty("secundario", True)
        boton_voz.clicked.connect(self.importar)
        importar.addWidget(boton_voz, 1)
        layout.addLayout(importar)

    def generar_letra(self):
        try:
            letra = proponer_letra(self.tema.text(), self.semilla.value())
        except ValueError as error:
            QMessageBox.warning(self, "Letra", str(error))
            return
        self.letra.setPlainText(letra)

    def exportar(self):
        try:
            partitura = crear_partitura(
                self.letra.toPlainText(), self.bpm.value(), 60 + self.tonica.currentIndex(),
                self.modo.currentIndex() == 1, self.semilla.value(),
            )
            ruta, _ = QFileDialog.getSaveFileName(self, "Exportar melodía", "voz.ustx", "OpenUtau (*.ustx)")
            if ruta:
                guardar_partitura(ruta if ruta.lower().endswith(".ustx") else ruta + ".ustx", partitura)
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, "Melodía vocal", str(error))

    def importar(self):
        ruta, _ = QFileDialog.getOpenFileName(self, "Importar voz renderizada", "", "Audio (*.wav)")
        if ruta and self.editor.agregar_voz(ruta, self.inicio.value()):
            self.mostrar_editor()
