import sys

from pathlib import Path
from engine.config import BASE_DIR, OUTPUT_DIR

from PySide6.QtCore import QProcess

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QTextEdit,
    QComboBox,
    QPushButton,
    QProgressBar,
    QMessageBox
)

from ui.generador_audio.biblioteca_view import BibliotecaView


class SelectorPistas(QComboBox):

    def __init__(self, actualizar, parent=None):
        super().__init__(parent)
        self.actualizar = actualizar

    def showPopup(self):
        self.actualizar()
        super().showPopup()


class GeneradorView(QWidget):

    def __init__(self):

        super().__init__()

        self.proceso = QProcess(self)

        self.cancelado = False
        self.errores = ""

        self.proceso.setWorkingDirectory(
            str(BASE_DIR)
        )

        self.proceso.readyReadStandardOutput.connect(
            self.leer_salida
        )

        self.proceso.readyReadStandardError.connect(
            self.leer_errores
        )

        self.proceso.finished.connect(
            self.generacion_finalizada
        )

        self.proceso.errorOccurred.connect(
            self.error_proceso
        )

        self.crear_interfaz()

    def crear_interfaz(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        titulo = QLabel(
            "Crear nueva pista musical"
        )

        titulo.setStyleSheet(
            "font-size: 22px; font-weight: bold;"
        )

        layout.addWidget(titulo)

        # Modo de generación
        self.crear_panel_modo(layout)

        # Descripción musical
        layout.addWidget(
            QLabel("Descripción musical")
        )

        self.prompt = QTextEdit()

        self.prompt.setPlaceholderText(
            "Describe el género, instrumentos, "
            "ritmo y ambiente de tu composición..."
        )

        self.prompt.setPlainText(
            "Dreamy alternative indie pop, "
            "warm electric piano, melodic bass, "
            "clean electric guitar, organic drums."
        )

        self.prompt.setFixedHeight(90)

        layout.addWidget(self.prompt)

        # Configuración de duración
        configuracion = QHBoxLayout()

        configuracion.addWidget(
            QLabel("Duración:")
        )

        self.duracion = QComboBox()

        self.duracion.addItem("5 segundos", 256)
        self.duracion.addItem("10 segundos", 512)
        self.duracion.addItem("15 segundos", 768)
        self.duracion.addItem("20 segundos", 1024)

        self.duracion.setCurrentIndex(2)

        self.duracion.view().setMouseTracking(True)
        self.duracion.setMaxVisibleItems(10)

        configuracion.addWidget(self.duracion)
        configuracion.addStretch()

        layout.addLayout(configuracion)

        # Botones
        botones = QHBoxLayout()

        self.btn_generar = QPushButton(
            "Generar pista"
        )

        self.btn_cancelar = QPushButton(
            "Cancelar"
        )

        self.btn_cancelar.setEnabled(False)

        self.btn_generar.clicked.connect(
            self.iniciar_generacion
        )

        self.btn_cancelar.clicked.connect(
            self.cancelar_generacion
        )

        botones.addWidget(self.btn_generar)
        botones.addWidget(self.btn_cancelar)

        layout.addLayout(botones)

        # Progreso
        self.progreso = QProgressBar()

        self.progreso.setValue(0)

        layout.addWidget(self.progreso)

        self.estado = QLabel(
            "Motor listo para generar"
        )

        self.estado.setWordWrap(True)

        layout.addWidget(self.estado)

        layout.addSpacing(5)

        # Biblioteca musical
        self.biblioteca = BibliotecaView()

        layout.addWidget(self.biblioteca, 1)

        # Eventos del modo de generación
        self.modo.currentIndexChanged.connect(
            self.actualizar_modo
        )

        self.cargar_pistas_referencia()
        self.actualizar_modo()

    def crear_panel_modo(self, layout):

        # Selector del modo de generación
        fila_modo = QHBoxLayout()

        fila_modo.addWidget(
            QLabel("Modo de generación:")
        )

        self.modo = QComboBox()

        self.modo.addItem(
            "Nueva pista", "nueva"
        )

        self.modo.addItem(
            "Continuar pista", "continuar"
        )

        self.modo.view().setMouseTracking(True)

        fila_modo.addWidget(self.modo)
        fila_modo.addStretch()

        layout.addLayout(fila_modo)

        # Panel de audio de referencia
        self.panel_referencia = QWidget()

        referencia_layout = QVBoxLayout(
            self.panel_referencia
        )

        referencia_layout.setContentsMargins(
            0, 0, 0, 0
        )

        referencia_layout.setSpacing(10)

        referencia_layout.addWidget(
            QLabel("Audio de referencia")
        )

        # Selector de pistas disponibles en output
        self.archivo_referencia = SelectorPistas(
            self.cargar_pistas_referencia
        )

        self.archivo_referencia.view().setMouseTracking(True)
        self.archivo_referencia.setMaxVisibleItems(10)

        referencia_layout.addWidget(self.archivo_referencia)

        # Configuración del contexto musical
        fila_contexto = QHBoxLayout()

        fila_contexto.addWidget(
            QLabel("Contexto musical:")
        )

        self.contexto = QComboBox()

        self.contexto.addItem("3 segundos", 3)
        self.contexto.addItem("5 segundos", 5)
        self.contexto.addItem("10 segundos", 10)

        self.contexto.setCurrentIndex(1)

        self.contexto.view().setMouseTracking(True)

        fila_contexto.addWidget(self.contexto)

        fila_contexto.addWidget(
            QLabel(
                "Últimos segundos de la pista original."
            )
        )

        fila_contexto.addStretch()

        referencia_layout.addLayout(fila_contexto)

        layout.addWidget(self.panel_referencia)

    def actualizar_modo(self):

        continuar = (
            self.modo.currentData() == "continuar"
        )

        self.panel_referencia.setVisible(
            continuar
        )

        if continuar:
            self.cargar_pistas_referencia()

        self.btn_generar.setText(
            "Generar continuación"
            if continuar
            else "Generar pista"
        )

    def cargar_pistas_referencia(self):

        selector = self.archivo_referencia
        seleccion = selector.currentData()

        archivos = []

        for archivo in OUTPUT_DIR.glob("*.wav"):
            try:
                if archivo.is_file():
                    archivos.append((archivo.stat().st_mtime, archivo))
            except OSError:
                continue

        archivos.sort(key=lambda item: (item[0], item[1].name), reverse=True)

        bloqueado = selector.blockSignals(True)

        try:
            selector.clear()

            selector.addItem(
                "Selecciona una pista musical..." if archivos
                else "No hay pistas WAV disponibles",
                None
            )

            for _, archivo in archivos:
                selector.addItem(archivo.stem, str(archivo))

            indice = selector.findData(seleccion) if seleccion else 0
            selector.setCurrentIndex(indice if indice >= 0 else 0)

        finally:
            selector.blockSignals(bloqueado)

    def iniciar_generacion(self):

        if (
            self.proceso.state()
            != QProcess.ProcessState.NotRunning
        ):

            return

        prompt = self.prompt.toPlainText().strip()

        if not prompt:

            QMessageBox.warning(
                self,
                "Descripción requerida",
                "Escribe una descripción musical."
            )

            return

        tokens = self.duracion.currentData()
        modo = self.modo.currentData()

        # Seleccionar motor de generación
        if modo == "continuar":

            archivo = self.archivo_referencia.currentData()

            if not archivo or not Path(archivo).is_file():

                QMessageBox.warning(
                    self,
                    "Audio requerido",
                    "Selecciona una pista WAV válida."
                )

                return

            contexto = self.contexto.currentData()

            script = (
                BASE_DIR
                / "engine"
                / "extender_musica.py"
            )

            argumentos = [
                "-u",
                str(script),
                "--archivo",
                archivo,
                "--prompt",
                prompt,
                "--tokens",
                str(tokens),
                "--contexto",
                str(contexto)
            ]

        else:

            script = (
                BASE_DIR
                / "engine"
                / "generar_musica.py"
            )

            argumentos = [
                "-u",
                str(script),
                "--prompt",
                prompt,
                "--tokens",
                str(tokens)
            ]

        # Validar existencia del motor
        if not script.is_file():

            QMessageBox.warning(
                self,
                "Motor no encontrado",
                f"No se encontró el archivo:\n{script}"
            )

            return

        self.cancelado = False
        self.errores = ""

        self.btn_generar.setEnabled(False)
        self.btn_cancelar.setEnabled(True)

        self.prompt.setEnabled(False)
        self.duracion.setEnabled(False)

        self.modo.setEnabled(False)
        self.panel_referencia.setEnabled(False)

        self.progreso.setRange(0, 0)

        self.estado.setText(
            "Iniciando motor MusicGen..."
        )

        self.proceso.start(
            sys.executable,
            argumentos
        )

    def leer_salida(self):

        salida = bytes(
            self.proceso.readAllStandardOutput()
        ).decode("utf-8", errors="replace")

        for linea in salida.splitlines():

            linea = linea.strip()

            if linea:

                self.estado.setText(linea)

    def leer_errores(self):

        salida = bytes(
            self.proceso.readAllStandardError()
        ).decode("utf-8", errors="replace")

        self.errores = (
            self.errores + salida
        )[-12000:]

    def cancelar_generacion(self):

        if (
            self.proceso.state()
            == QProcess.ProcessState.NotRunning
        ):

            return

        self.cancelado = True

        self.btn_cancelar.setEnabled(False)

        self.estado.setText(
            "Cancelando generación..."
        )

        self.proceso.kill()

    def restaurar_controles(self):

        self.btn_generar.setEnabled(True)
        self.btn_cancelar.setEnabled(False)

        self.prompt.setEnabled(True)
        self.duracion.setEnabled(True)

        self.modo.setEnabled(True)
        self.panel_referencia.setEnabled(True)

        self.progreso.setRange(0, 100)

    def generacion_finalizada(
        self,
        codigo,
        estado_salida
    ):

        self.leer_salida()
        self.leer_errores()

        self.restaurar_controles()

        if self.cancelado:

            self.progreso.setValue(0)

            self.estado.setText(
                "Generación cancelada."
            )

            return

        if (
            codigo == 0
            and estado_salida
            == QProcess.ExitStatus.NormalExit
        ):

            self.progreso.setValue(100)

            if self.modo.currentData() == "continuar":

                self.estado.setText(
                    "Continuación musical generada correctamente."
                )

            else:

                self.estado.setText(
                    "Pista musical generada correctamente."
                )

            # Actualizar biblioteca musical
            self.biblioteca.cargar_biblioteca()
            self.cargar_pistas_referencia()

        else:

            self.progreso.setValue(0)

            self.estado.setText(
                "Error durante la generación."
            )

            QMessageBox.warning(
                self,
                "Error de generación",
                self.errores
                or f"Código de salida: {codigo}"
            )

    def error_proceso(self, error):

        if error == QProcess.ProcessError.FailedToStart:

            self.restaurar_controles()

            self.progreso.setValue(0)

            self.estado.setText(
                "No se pudo iniciar el motor."
            )

            QMessageBox.warning(
                self,
                "Error",
                self.proceso.errorString()
            )