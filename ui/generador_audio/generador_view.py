import sys

from pathlib import Path
from engine.config import BASE_DIR, OUTPUT_DIR

from PySide6.QtCore import QProcess, QSize, Qt
from ui.editor_audio.iconos import icono

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QTextEdit,
    QComboBox,
    QPushButton,
    QProgressBar,
    QMessageBox,
    QDoubleSpinBox,
    QSpinBox,
    QFrame,
    QButtonGroup,
    QGridLayout,
    QScrollArea,
    QStackedWidget,
    QSizePolicy,
)

from ui.generador_audio.biblioteca_view import BibliotecaView
from ui.voces_view import VocesView


class SelectorPistas(QComboBox):

    def __init__(self, actualizar, parent=None):
        super().__init__(parent)
        self.actualizar = actualizar

    def showPopup(self):
        self.actualizar()
        super().showPopup()


class GeneradorView(QWidget):

    def __init__(self, editor, mostrar_editor):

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

        self.crear_interfaz(editor, mostrar_editor)

    def crear_interfaz(self, editor, mostrar_editor):
        fila = QHBoxLayout(self)
        fila.setContentsMargins(16, 18, 16, 16)
        fila.setSpacing(22)

        panel = QFrame()
        panel.setObjectName("panelCreacion")
        columna = QVBoxLayout(panel)
        columna.setContentsMargins(16, 16, 16, 16)
        columna.setSpacing(12)
        selector = QWidget()
        selector.setObjectName("selectorCreacion")
        opciones = QHBoxLayout(selector)
        opciones.setContentsMargins(4, 4, 4, 4)
        opciones.setSpacing(4)
        self.selector = QButtonGroup(self)
        self.paginas = QStackedWidget()
        self.voces = VocesView(editor, mostrar_editor)
        instrumental = QWidget()
        self.crear_instrumental(instrumental)

        for indice, (nombre, pagina) in enumerate((
            ("Instrumental", instrumental),
            ("Voz y melodía", self.voces),
        )):
            boton = QPushButton(nombre)
            boton.setProperty("modo", True)
            boton.setCheckable(True)
            boton.setChecked(indice == 0)
            self.selector.addButton(boton, indice)
            opciones.addWidget(boton, 1)
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            scroll.setWidget(pagina)
            self.paginas.addWidget(scroll)

        self.selector.idClicked.connect(self.paginas.setCurrentIndex)
        columna.addWidget(selector)
        columna.addWidget(self.paginas, 1)

        # Mantener la cancelación accesible mientras se edita la letra.
        self.progreso = QProgressBar()
        self.progreso.setFixedHeight(5)
        self.progreso.setTextVisible(False)
        self.progreso.hide()
        columna.addWidget(self.progreso)
        pie = QHBoxLayout()
        self.estado = QLabel()
        self.estado.setObjectName("ayuda")
        self.estado.setWordWrap(True)
        self.estado.setTextFormat(Qt.TextFormat.PlainText)
        self.estado.hide()
        pie.addWidget(self.estado, 1)
        self.btn_cancelar = QPushButton("Cancelar")
        self.btn_cancelar.setProperty("secundario", True)
        self.btn_cancelar.clicked.connect(self.cancelar_generacion)
        self.btn_cancelar.hide()
        pie.addWidget(self.btn_cancelar)
        columna.addLayout(pie)

        self.biblioteca = BibliotecaView()
        fila.addWidget(panel, 10)
        fila.addWidget(self.biblioteca, 10)
        self.modo.currentIndexChanged.connect(self.actualizar_modo)
        self.cargar_pistas_referencia()
        self.actualizar_modo()

    def crear_instrumental(self, pagina):
        layout = QVBoxLayout(pagina)
        layout.setContentsMargins(0, 2, 8, 2)
        layout.setSpacing(10)
        campos = QGridLayout()
        self.modo = QComboBox()
        self.modo.addItem("Nueva pista", "nueva")
        self.modo.addItem("Continuar pista", "continuar")
        self.modo.addItem("Por secciones", "secciones")
        self.duracion = QComboBox()
        for segundos in (5, 10, 15, 20):
            self.duracion.addItem(f"{segundos} s", segundos * 256 // 5)
        self.duracion.setCurrentIndex(2)
        campos.addWidget(QLabel("Modo"), 0, 0)
        campos.addWidget(self.modo, 1, 0)
        self.etiqueta_duracion = QLabel("Duración")
        campos.addWidget(self.etiqueta_duracion, 0, 1)
        campos.addWidget(self.duracion, 1, 1)
        campos.setColumnStretch(0, 3)
        campos.setColumnStretch(1, 2)
        layout.addLayout(campos)

        self.panel_referencia = QWidget()
        referencia = QVBoxLayout(self.panel_referencia)
        referencia.setContentsMargins(0, 0, 0, 0)
        referencia.addWidget(QLabel("Pista de referencia"))
        self.archivo_referencia = SelectorPistas(self.cargar_pistas_referencia)
        self.archivo_referencia.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.archivo_referencia.setMinimumContentsLength(12)
        referencia.addWidget(self.archivo_referencia)
        contexto = QHBoxLayout()
        contexto.addWidget(QLabel("Usar los últimos"))
        self.contexto = QComboBox()
        for segundos in (3, 5, 10):
            self.contexto.addItem(f"{segundos} s", segundos)
        self.contexto.setCurrentIndex(1)
        contexto.addWidget(self.contexto)
        contexto.addStretch()
        referencia.addLayout(contexto)
        layout.addWidget(self.panel_referencia)

        self.etiqueta_prompt = QLabel("Descripción musical")
        self.etiqueta_prompt.setWordWrap(True)
        layout.addWidget(self.etiqueta_prompt)
        self.prompt = QTextEdit()
        self.prompt.setAcceptRichText(False)
        self.prompt.setMinimumHeight(112)
        self.prompt.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Ignored)
        self.prompt.setPlainText(
            "Dreamy alternative indie pop, warm electric piano, melodic bass, "
            "clean electric guitar, organic drums."
        )
        layout.addWidget(self.prompt, 1)

        self.avanzado = QPushButton("Ajustes avanzados")
        self.avanzado.setIconSize(QSize(18, 18))
        self.actualizar_etiqueta_ajustes(False)
        self.avanzado.setObjectName("avanzado")
        self.avanzado.setCheckable(True)
        layout.addWidget(self.avanzado)
        self.panel_ajustes = QWidget()
        ajustes = QGridLayout(self.panel_ajustes)
        ajustes.setContentsMargins(0, 0, 0, 0)
        self.ajustes = []
        for indice, (etiqueta, opcion, minimo, maximo, valor) in enumerate((
            ("Temperatura", "--temperatura", 0.1, 2.0, 1.0),
            ("Top-k", "--top-k", 0, 2048, 250),
            ("Guía", "--guia", 1.0, 10.0, 3.0),
            ("Semilla", "--semilla", -1, 2147483647, -1),
        )):
            control = QSpinBox() if isinstance(valor, int) else QDoubleSpinBox()
            control.setRange(minimo, maximo)
            control.setValue(valor)
            if opcion == "--semilla":
                control.setSpecialValueText("Aleatoria")
            fila, columna = divmod(indice, 2)
            ajustes.addWidget(QLabel(etiqueta), fila * 2, columna)
            ajustes.addWidget(control, fila * 2 + 1, columna)
            ajustes.setColumnStretch(columna, 1)
            self.ajustes.append((opcion, control))
        self.panel_ajustes.hide()
        self.avanzado.toggled.connect(self.panel_ajustes.setVisible)
        self.avanzado.toggled.connect(self.actualizar_etiqueta_ajustes)
        layout.addWidget(self.panel_ajustes)

        self.btn_generar = QPushButton("Generar pista")
        self.btn_generar.clicked.connect(self.iniciar_generacion)
        layout.addWidget(self.btn_generar)

    def actualizar_etiqueta_ajustes(self, abierto):
        self.avanzado.setIcon(icono("subir" if abierto else "bajar", "#B6ABFF", 18))
        if abierto:
            self.paginas.currentWidget().ensureWidgetVisible(self.btn_generar)

    def actualizar_modo(self):
        modo = self.modo.currentData()
        self.panel_referencia.setVisible(modo == "continuar")
        if modo == "continuar":
            self.cargar_pistas_referencia()
        self.btn_generar.setText({
            "continuar": "Generar continuación",
            "nueva": "Generar pista",
            "secciones": "Generar secciones",
        }[modo])
        self.etiqueta_duracion.setText("Por sección" if modo == "secciones" else "Duración")
        self.etiqueta_prompt.setText(
            "Descripción por sección · Una por línea, hasta 12"
            if modo == "secciones" else "Descripción musical"
        )
        self.prompt.setPlaceholderText("Describe el género, la instrumentación y el ritmo.")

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

        if modo == "secciones":
            argumentos.append("--secciones")
        for opcion, control in self.ajustes:
            if opcion != "--semilla" or control.value() >= 0:
                argumentos.extend((opcion, str(control.value())))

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
        self.btn_cancelar.show()
        self.estado.show()
        self.progreso.show()

        self.prompt.setEnabled(False)
        self.duracion.setEnabled(False)
        for _, control in self.ajustes:
            control.setEnabled(False)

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
        self.btn_cancelar.hide()
        self.progreso.hide()

        self.prompt.setEnabled(True)
        self.duracion.setEnabled(True)
        for _, control in self.ajustes:
            control.setEnabled(True)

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