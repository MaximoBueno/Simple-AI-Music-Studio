
from uuid import uuid4

import numpy as np

from scipy.io.wavfile import write

from PySide6.QtCore import Qt, QSignalBlocker, QUrl, QSize, QRect
from PySide6.QtGui import QColor, QFont, QPainter

from PySide6.QtMultimedia import (
    QMediaPlayer,
    QAudioOutput
)

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QSlider,
    QDoubleSpinBox,
    QFrame,
    QSplitter,
    QFileDialog,
    QCheckBox,
    QDialog,
    QMenu,
    QSizePolicy,
    QStyledItemDelegate,
    QStyleOptionSpinBox,
    QStyle,
)

from engine.config import BASE_DIR, OUTPUT_DIR
from engine.proyecto import abrir_proyecto, guardar_proyecto

from engine.editor_audio import (
    EditorAudio,
    SAMPLE_RATE
)

from ui.editor_audio.timeline import Timeline

from ui.shared.waveform import (
    leer_audio,
    formato_tiempo
)


from ui.editor_audio.iconos import icono


ESTILO_EDITOR = """
    QPushButton {
        background: #282E3D;
        color: #EBEEF8;
        padding: 7px 12px;
        border: 1px solid #394154;
        border-radius: 7px;
        font-weight: 600;
    }
    QPushButton:hover { background: #373F53; border-color: #525C76; }
    QPushButton:pressed, QPushButton:checked { background: #403B69; border-color: #8D82EA; }
    QPushButton:focus { border-color: #B5ABFF; }
    QPushButton::menu-indicator { width: 0; }
    QPushButton:checked:hover { background: #4C4585; }
    QDialog QCheckBox::indicator:unchecked {
        background: #151A25;
        border: 1px solid #7D89A8;
        border-radius: 3px;
        width: 14px;
        height: 14px;
    }
    QDialog QCheckBox::indicator:checked {
        background: #8275DB;
        border: 1px solid #BDB2FF;
        border-radius: 3px;
        width: 14px;
        height: 14px;
    }
    QPushButton#principal, QPushButton#transporte {
        color: white;
        background: #7165C8;
        border: 1px solid #9185ED;
    }
    QPushButton#transporte { border-radius: 21px; padding: 0; }
    QPushButton#principal:hover, QPushButton#transporte:hover { background: #8679DD; }
    QPushButton#agregar { background: #36315F; color: #EAE7FF; border-color: #554E8C; }
    QPushButton#agregar:hover { background: #47407E; }
    QPushButton#plano, QPushButton#quitar { background: transparent; border: none; padding: 0; }
    QPushButton#plano:hover { background: #30384C; }
    QPushButton#quitar:hover { background: #542D3E; }
    QPushButton:disabled, QPushButton#principal:disabled, QPushButton#agregar:disabled,
    QPushButton#transporte:disabled { background: #222734; border-color: #343C4F; color: #98A3BA; }
    QLabel#tituloPanel { font-size: 16px; font-weight: 700; color: #F0F3FA; }
    QLabel#reloj {
        font-family: Consolas, monospace;
        font-size: 15px;
        color: #D8DEF2;
        padding: 0 6px;
    }
    QLabel#estadoEditor { color: #A5B0C7; font-size: 12px; }
    QFrame#propiedadesClip {
        background: #1D222E;
        border: 1px solid #343B4D;
        border-radius: 9px;
    }
    #propiedadesClip QWidget { background: transparent; }
    #propiedadesClip QLabel { color: #B0BAD0; font-size: 12px; }
    #propiedadesClip QLabel#nombreClip { color: #E8ECF7; font-size: 13px; font-weight: bold; }
    #propiedadesClip QPushButton { background: #303749; border: 1px solid #40485E; }
    #propiedadesClip QPushButton:hover { background: #404A61; }
    #propiedadesClip QPushButton:checked { background: #443D79; border-color: #9387E8; }
    #propiedadesClip QPushButton#quitar { background: transparent; border: none; }
    #propiedadesClip QPushButton#quitar:hover { background: #542D3E; }
    QDialog QDoubleSpinBox, #propiedadesClip QDoubleSpinBox {
        color: #F1F3FC;
        background: #121620;
        border: 1px solid #3A4358;
        border-radius: 5px;
        padding: 6px 4px;
    }
    QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {
        border: none;
        width: 18px;
        background: #262E40;
    }
    QDoubleSpinBox::up-button:hover, QDoubleSpinBox::down-button:hover { background: #444E68; }
    QDoubleSpinBox:focus, #propiedadesClip QDoubleSpinBox:focus { border-color: #A99CFF; }
    QListWidget {
        background: #131720;
        padding: 4px;
        border: 1px solid #303748;
        border-radius: 8px;
        outline: none;
    }
    QListWidget:focus { border-color: #766CC3; }
    QMenu { background: #212735; color: #F0F2FA; border: 1px solid #434B60; padding: 5px; }
    QMenu::item { padding: 9px 18px 9px 32px; border-radius: 4px; }
    QMenu::item:selected { background: #443D79; }
    QSlider::groove:horizontal { background: #383F53; height: 4px; border-radius: 2px; }
    QSlider::sub-page:horizontal { background: #9385ED; border-radius: 2px; }
    QSlider::handle:horizontal {
        background: #D6CEFF;
        margin: -5px 0;
        width: 14px;
        border-radius: 7px;
    }
    QScrollBar:vertical { background: #131720; width: 10px; }
    QScrollBar:horizontal { background: #131720; height: 10px; }
    QScrollBar::handle { background: #434C63; border-radius: 4px; }
    QScrollBar::handle:hover { background: #686F93; }
    QScrollBar::handle:vertical { min-height: 28px; }
    QScrollBar::handle:horizontal { min-width: 28px; }
    QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
    QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }
    QSplitter::handle { background: #151820; }
    QSplitter::handle:hover { background: #343954; }
    QToolTip { background: #292F3F; color: #FFFFFF; border: 1px solid #555E74; padding: 5px; }
"""


def boton(nombre, texto, ayuda, estilo=""):
    color = {
        "quitar": "#FFA9B4", "principal": "#FFFFFF", "agregar": "#C8C0FF",
    }.get(estilo, "#DADFF1")
    control = QPushButton(icono(nombre, color), texto)
    control.setObjectName(estilo)
    control.setAccessibleName(texto or ayuda)
    control.setToolTip(ayuda)
    control.setIconSize(QSize(20, 20))
    if texto:
        control.setMinimumHeight(36)
    else:
        control.setFixedSize(36, 36)
    return control


def titulo_panel(texto):
    titulo = QLabel(texto)
    titulo.setObjectName("tituloPanel")
    return titulo


def agregar_campo(fila, nombre, control):
    columna = QVBoxLayout()
    columna.setSpacing(4)
    etiqueta = QLabel(nombre)
    etiqueta.setBuddy(control)
    control.setAccessibleName(nombre)
    columna.addWidget(etiqueta)
    columna.addWidget(control)
    fila.addLayout(columna, 1)


class ControlNumerico(QDoubleSpinBox):
    def __init__(self):
        super().__init__()
        self.flechas = (
            (QStyle.SubControl.SC_SpinBoxUp, icono("subir", "#EBEFFF", 14)),
            (QStyle.SubControl.SC_SpinBoxDown, icono("bajar", "#EBEFFF", 14)),
        )

    def paintEvent(self, evento):
        super().paintEvent(evento)
        opciones = QStyleOptionSpinBox()
        self.initStyleOption(opciones)
        with QPainter(self) as pintor:
            for parte, flecha in self.flechas:
                area = self.style().subControlRect(
                    QStyle.ComplexControl.CC_SpinBox, opciones, parte, self
                )
                flecha.paint(pintor, area)


class FilaAudio(QStyledItemDelegate):
    def __init__(self, parent):
        super().__init__(parent)
        self.onda = icono("audio", "#B9ACFF", 22)

    def sizeHint(self, option, index):
        return QSize(0, max(60, option.fontMetrics.height() * 2 + 20))

    def paint(self, painter, option, index):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = option.rect.adjusted(2, 2, -2, -2)
        seleccionado = option.state & QStyle.StateFlag.State_Selected
        sobre = option.state & QStyle.StateFlag.State_MouseOver
        fondo = "#373363" if seleccionado else "#262D3C" if sobre else "#1C212D"
        painter.setBrush(QColor(fondo))
        painter.setPen(QColor("#9487EF") if seleccionado else Qt.PenStyle.NoPen)
        painter.drawRoundedRect(rect, 6, 6)
        centro = rect.center().y()
        self.onda.paint(painter, rect.left() + 10, centro - 11, 22, 22)
        izquierda = rect.left() + 42
        ancho = max(0, rect.width() - 50)
        fuente = option.font
        fuente.setWeight(QFont.Weight.DemiBold)
        painter.setFont(fuente)
        pintado = painter.fontMetrics().elidedText(
            index.data(), Qt.TextElideMode.ElideMiddle, ancho
        )
        painter.setPen(QColor("#F1F3FB"))
        painter.drawText(QRect(izquierda, rect.top(), ancho, rect.height() // 2),
                         Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom, pintado)
        fuente.setWeight(QFont.Weight.Normal)
        fuente.setPixelSize(12)
        painter.setFont(fuente)
        painter.setPen(QColor("#C5C9DF" if seleccionado else "#A4AEC5"))
        painter.drawText(QRect(izquierda, centro + 2, ancho, rect.height() // 2),
                         Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop,
                         index.data(Qt.ItemDataRole.UserRole + 1))
        painter.restore()


class EditorView(QWidget):

    def __init__(self):

        super().__init__()

        self.motor = EditorAudio()

        self.clip_actual = None
        self.actualizando = False
        self.mezcla_pendiente = True
        self.posicion_pendiente = None
        self.archivo_preview = None

        self.reproductor = QMediaPlayer(self)

        self.salida_audio = QAudioOutput(self)

        self.salida_audio.setVolume(0.7)

        self.reproductor.setAudioOutput(
            self.salida_audio
        )

        self.crear_interfaz()
        self.conectar_eventos()
        self.cargar_biblioteca()

    def guardar_archivo_proyecto(self):
        ruta, _ = QFileDialog.getSaveFileName(
            self, "Guardar composición", "composicion.aimusic", "Proyecto (*.aimusic)"
        )
        if not ruta:
            return
        try:
            if not ruta.lower().endswith(".aimusic"):
                ruta += ".aimusic"
            guardar_proyecto(ruta, self.motor, self.timeline.cantidad_pistas)
            self.lbl_estado.setText("Proyecto guardado.")
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, "Guardar proyecto", str(error))

    def abrir_archivo_proyecto(self):
        ruta, _ = QFileDialog.getOpenFileName(self, "Abrir composición", "", "Proyecto (*.aimusic)")
        if not ruta:
            return
        if self.motor.clips and QMessageBox.question(
            self, "Abrir proyecto", "¿Reemplazar la composición abierta?"
        ) != QMessageBox.StandardButton.Yes:
            return
        try:
            motor, pistas = abrir_proyecto(ruta)
        except (OSError, ValueError, KeyError, TypeError) as error:
            QMessageBox.warning(self, "Abrir proyecto", str(error))
            return

        self.detener()
        with QSignalBlocker(self.timeline):
            for clip_id in list(self.timeline.items_audio):
                self.timeline.quitar_clip(clip_id)
            self.motor = self.timeline.motor = motor
            self.timeline.cantidad_pistas = pistas
            for clip in motor.clips:
                self.timeline.agregar_clip(clip)
            self.timeline.actualizar_extension()

        for control, valor in (
            (self.graves, motor.ecualizacion[0]), (self.medios, motor.ecualizacion[1]),
            (self.agudos, motor.ecualizacion[2]), (self.reverberacion, motor.reverberacion * 100),
            (self.delay, motor.delay * 100), (self.tempo, motor.tempo),
        ):
            with QSignalBlocker(control):
                control.setValue(valor)
        for control, valor in ((self.crossfade, motor.crossfade), (self.normalizar, motor.normalizar)):
            with QSignalBlocker(control):
                control.setChecked(valor)
        self.seleccionar_clip(self.timeline.obtener_seleccionado())
        self.composicion_modificada()
        self.lbl_estado.setText("Proyecto abierto.")

    def agregar_voz(self, ruta, posicion):
        try:
            clip = self.motor.agregar_clip(ruta, posicion, self.timeline.cantidad_pistas)
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, "Importar voz", str(error))
            return False
        self.timeline.agregar_pista()
        self.timeline.agregar_clip(clip)
        self.lbl_estado.setText(f"Voz agregada: {clip.nombre}")
        return True

    def crear_interfaz(self):
        self.setStyleSheet(ESTILO_EDITOR)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 12)
        layout.setSpacing(12)
        layout.addLayout(self.crear_barra())

        paneles = QSplitter(Qt.Orientation.Horizontal)
        paneles.setChildrenCollapsible(False)
        paneles.setHandleWidth(12)
        paneles.addWidget(self.crear_biblioteca())
        paneles.addWidget(self.crear_linea_tiempo())
        paneles.setStretchFactor(0, 0)
        paneles.setStretchFactor(1, 1)
        paneles.setSizes([300, 820])
        layout.addWidget(paneles, 1)

        self.propiedades = self.crear_propiedades()
        layout.addWidget(self.propiedades)
        self.crear_mezcla()
        self.lbl_estado = QLabel("Selecciona un audio de la biblioteca o importa un WAV.")
        self.lbl_estado.setObjectName("estadoEditor")
        self.lbl_estado.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        layout.addWidget(self.lbl_estado)
        self.habilitar_propiedades(False)
        self.actualizar_transporte()

    def crear_barra(self):
        barra = QHBoxLayout()
        barra.setSpacing(8)
        proyecto = boton("proyecto", "Proyecto", "Abrir o guardar la composición")
        menu = QMenu(proyecto)
        menu.addAction(icono("proyecto"), "Abrir proyecto…", self.abrir_archivo_proyecto)
        menu.addAction(icono("guardar"), "Guardar proyecto…", self.guardar_archivo_proyecto)
        proyecto.setMenu(menu)
        barra.addWidget(proyecto)
        barra.addStretch()

        self.btn_play = boton("reproducir", "", "Reproducir", "transporte")
        self.icono_play = icono("reproducir", "#FFFFFF", 24)
        self.icono_pausa = icono("pausar", "#FFFFFF", 24)
        self.btn_play.setFixedSize(42, 42)
        self.btn_play.setIconSize(QSize(24, 24))
        self.btn_stop = boton("detener", "", "Detener y volver al inicio")
        self.btn_stop.setFixedSize(36, 36)
        self.lbl_tiempo = QLabel("00:00 / 00:00")
        self.lbl_tiempo.setObjectName("reloj")
        barra.addWidget(self.btn_play)
        barra.addWidget(self.btn_stop)
        barra.addWidget(self.lbl_tiempo)
        barra.addStretch()

        self.btn_mezcla = boton("mezcla", "Mezcla", "Ajustar ecualización, efectos y tempo")
        self.btn_exportar = boton("exportar", "Exportar WAV", "Guardar la mezcla en WAV", "principal")
        barra.addWidget(self.btn_mezcla)
        barra.addWidget(self.btn_exportar)
        return barra

    def crear_biblioteca(self):
        panel = QWidget()
        panel.setMinimumWidth(228)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        fila = QHBoxLayout()
        fila.addWidget(titulo_panel("Biblioteca"))
        fila.addStretch()
        self.btn_actualizar = boton("actualizar", "", "Actualizar biblioteca", "plano")
        fila.addWidget(self.btn_actualizar)
        layout.addLayout(fila)
        self.lista = QListWidget()
        self.lista.setItemDelegate(FilaAudio(self.lista))
        self.lista.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.lista.setUniformItemSizes(True)
        self.lista.setMouseTracking(True)
        self.lista.setAccessibleName("Biblioteca de audio")
        self.lista.setToolTip("Haz doble clic para agregar el audio a la primera pista.")
        layout.addWidget(self.lista, 1)

        self.btn_agregar = boton("agregar", "Agregar a composición", "Agregar al final de la primera pista", "agregar")
        self.btn_agregar.setEnabled(False)
        self.lista.setMouseTracking(True)
        self.lista.itemSelectionChanged.connect(self.actualizar_seleccion_biblioteca)
        self.btn_importar = boton("importar", "Importar WAV", "Agregar un WAV de tu equipo a la composición")
        layout.addWidget(self.btn_agregar)
        layout.addWidget(self.btn_importar)
        return panel

    def crear_linea_tiempo(self):
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        fila = QHBoxLayout()
        fila.setSpacing(6)
        fila.addWidget(titulo_panel("Línea de tiempo"))
        fila.addStretch()
        self.zoom = QSlider(Qt.Orientation.Horizontal)
        self.zoom.setRange(10, 100)
        self.zoom.setValue(30)
        self.zoom.setFixedWidth(92)
        self.zoom.setAccessibleName("Zoom de la línea de tiempo")
        self.zoom.setToolTip("Zoom de la línea de tiempo")
        alejar = boton("alejar", "", "Alejar", "plano")
        acercar = boton("acercar", "", "Acercar", "plano")
        alejar.clicked.connect(lambda: self.zoom.setValue(self.zoom.value() - 10))
        acercar.clicked.connect(lambda: self.zoom.setValue(self.zoom.value() + 10))
        fila.addWidget(alejar)
        fila.addWidget(self.zoom)
        fila.addWidget(acercar)
        fila.addSpacing(8)
        self.btn_nueva_pista = boton("agregar", "Nueva pista", "Añadir una pista vacía a la línea de tiempo")
        fila.addWidget(self.btn_nueva_pista)
        layout.addLayout(fila)
        self.timeline = Timeline(self.motor)
        layout.addWidget(self.timeline, 1)
        return panel

    def crear_propiedades(self):
        panel = QFrame()
        panel.setObjectName("propiedadesClip")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(8)
        fila = QHBoxLayout()
        self.lbl_clip = QLabel()
        self.lbl_clip.setObjectName("nombreClip")
        self.lbl_clip.setTextFormat(Qt.TextFormat.PlainText)
        self.lbl_clip.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        fila.addWidget(self.lbl_clip, 1)
        self.btn_duplicar = boton("duplicar", "Duplicar", "Duplicar el clip seleccionado")
        self.btn_dividir = boton("dividir", "Dividir", "Dividir el clip en el cursor de reproducción")
        self.btn_quitar = boton("quitar", "", "Quitar clip de la composición", "quitar")
        self.btn_ajustes = boton("ajustes", "Ajustes del clip", "Mostrar u ocultar recortes, fundidos y volumen")
        self.btn_ajustes.setCheckable(True)
        self.btn_duplicar.setToolTip("Crea una copia al final del clip seleccionado.")
        self.btn_dividir.setToolTip("Haz clic en la regla de tiempo y divide el clip en ese punto.")
        for accion in (self.btn_duplicar, self.btn_dividir, self.btn_quitar, self.btn_ajustes):
            fila.addWidget(accion)
        layout.addLayout(fila)

        self.campos_clip = QWidget()
        campos = QHBoxLayout(self.campos_clip)
        campos.setContentsMargins(0, 0, 0, 0)
        self.posicion = self.crear_spinbox()
        self.recorte_inicio = self.crear_spinbox()
        self.recorte_fin = self.crear_spinbox()
        self.fade_in = self.crear_spinbox()
        self.fade_out = self.crear_spinbox()
        self.volumen = ControlNumerico()
        self.volumen_pista = ControlNumerico()
        for volumen in (self.volumen, self.volumen_pista):
            volumen.setRange(0, 200)
            volumen.setValue(100)
            volumen.setSuffix(" %")
            volumen.setKeyboardTracking(False)
        for nombre, control in (
            ("Posición", self.posicion), ("Recorte inicial", self.recorte_inicio),
            ("Recorte final", self.recorte_fin), ("Vol. del clip", self.volumen),
            ("Fundido inicial", self.fade_in), ("Fundido final", self.fade_out),
            ("Vol. de pista", self.volumen_pista),
        ):
            agregar_campo(campos, nombre, control)
        self.campos_clip.hide()
        self.btn_ajustes.toggled.connect(self.campos_clip.setVisible)
        layout.addWidget(self.campos_clip)
        return panel

    def crear_mezcla(self):
        self.mezclador = QDialog(self)
        self.mezclador.setWindowTitle("Mezcla de la composición")
        self.mezclador.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)
        self.mezclador.setMinimumWidth(440)
        layout = QVBoxLayout(self.mezclador)
        layout.setSpacing(14)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.addWidget(titulo_panel("Ecualizador"))
        eq = QHBoxLayout()
        self.graves = self.agregar_ajuste(eq, "Graves", -12, 12, 0, " dB")
        self.medios = self.agregar_ajuste(eq, "Medios", -12, 12, 0, " dB")
        self.agudos = self.agregar_ajuste(eq, "Agudos", -12, 12, 0, " dB")
        layout.addLayout(eq)
        layout.addWidget(titulo_panel("Efectos y velocidad"))
        efectos = QHBoxLayout()
        self.reverberacion = self.agregar_ajuste(efectos, "Reverberación", 0, 100, 0, " %")
        self.delay = self.agregar_ajuste(efectos, "Delay", 0, 100, 0, " %")
        self.tempo = self.agregar_ajuste(efectos, "Tempo", 50, 200, 100, " %")
        self.tempo.setToolTip("Cambia la velocidad y la tonalidad de la mezcla.")
        layout.addLayout(efectos)
        opciones = QHBoxLayout()
        self.crossfade = QCheckBox("Crossfade")
        self.crossfade.setToolTip("Funde clips consecutivos que se solapan en la misma pista.")
        self.normalizar = QCheckBox("Normalizar")
        for opcion in (self.crossfade, self.normalizar):
            opcion.toggled.connect(self.actualizar_mezcla)
            opciones.addWidget(opcion)
        layout.addLayout(opciones)
        listo = QPushButton("Listo")
        listo.setObjectName("principal")
        listo.clicked.connect(self.mezclador.accept)
        layout.addWidget(listo)
        self.btn_mezcla.clicked.connect(self.mezclador.open)

    def agregar_ajuste(self, fila, nombre, minimo, maximo, valor, sufijo):
        control = ControlNumerico()
        control.setDecimals(0)
        control.setRange(minimo, maximo)
        control.setValue(valor)
        control.setSuffix(sufijo)
        control.valueChanged.connect(self.actualizar_mezcla)
        agregar_campo(fila, nombre, control)
        return control

    def alternar_reproduccion(self):
        if self.reproductor.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.pausar()
        else:
            self.reproducir()

    def actualizar_transporte(self):
        reproduciendo = self.reproductor.playbackState() == QMediaPlayer.PlaybackState.PlayingState
        accion = "Pausar" if reproduciendo else "Reproducir"
        self.btn_play.setIcon(self.icono_pausa if reproduciendo else self.icono_play)
        self.btn_play.setAccessibleName(accion)
        self.btn_play.setToolTip(accion)
        self.btn_play.setEnabled(bool(self.motor.clips))
        self.btn_exportar.setEnabled(bool(self.motor.clips))
        self.btn_stop.setEnabled(bool(self.motor.clips))

    def actualizar_mezcla(self):
        self.motor.ecualizacion = (
            self.graves.value(), self.medios.value(), self.agudos.value()
        )
        self.motor.reverberacion = self.reverberacion.value() / 100
        self.motor.delay = self.delay.value() / 100
        self.motor.tempo = int(self.tempo.value())
        self.motor.crossfade = self.crossfade.isChecked()
        self.motor.normalizar = self.normalizar.isChecked()
        self.composicion_modificada()

    def crear_spinbox(self):

        control = ControlNumerico()

        control.setRange(0, 3600)
        control.setDecimals(2)
        control.setSingleStep(0.1)
        control.setSuffix(" s")
        control.setKeyboardTracking(False)

        return control

    def conectar_eventos(self):

        self.btn_actualizar.clicked.connect(
            self.cargar_biblioteca
        )

        self.btn_agregar.clicked.connect(
            self.agregar_seleccionado
        )

        self.lista.itemActivated.connect(
            self.agregar_seleccionado
        )

        self.btn_importar.clicked.connect(
            self.importar_audio
        )

        self.btn_nueva_pista.clicked.connect(
            self.timeline.agregar_pista
        )

        self.zoom.valueChanged.connect(
            self.timeline.cambiar_zoom
        )

        self.timeline.clip_seleccionado.connect(
            self.seleccionar_clip
        )

        self.timeline.composicion_modificada.connect(
            self.composicion_modificada
        )

        self.timeline.posicion_solicitada.connect(
            self.mover_reproduccion
        )

        for control in [
            self.posicion,
            self.recorte_inicio,
            self.recorte_fin,
            self.volumen,
            self.fade_in,
            self.fade_out,
            self.volumen_pista
        ]:

            control.valueChanged.connect(
                self.actualizar_propiedades
            )

        self.btn_duplicar.clicked.connect(
            self.duplicar_clip
        )

        self.btn_dividir.clicked.connect(
            self.dividir_clip
        )

        self.btn_quitar.clicked.connect(
            self.quitar_clip
        )

        self.btn_play.clicked.connect(self.alternar_reproduccion)
        self.reproductor.playbackStateChanged.connect(self.actualizar_transporte)

        self.btn_stop.clicked.connect(
            self.detener
        )

        self.btn_exportar.clicked.connect(
            self.exportar
        )

        self.reproductor.positionChanged.connect(
            self.actualizar_reproduccion
        )

        self.reproductor.mediaStatusChanged.connect(
            self.estado_multimedia
        )

        self.reproductor.errorOccurred.connect(
            self.error_reproduccion
        )

    def showEvent(self, event):

        super().showEvent(event)

        self.cargar_biblioteca()

    def cargar_biblioteca(self):

        actual = self.lista.currentItem()
        seleccion = actual.data(Qt.ItemDataRole.UserRole) if actual else None
        self.lista.clear()
        self.btn_agregar.setEnabled(False)

        if not OUTPUT_DIR.exists():
            self.btn_agregar.setEnabled(False)
            return

        archivos = sorted(
            OUTPUT_DIR.glob("*.wav"),
            key=lambda ruta: ruta.stat().st_mtime,
            reverse=True
        )

        for ruta in archivos:

            try:

                info = leer_audio(
                    ruta,
                    cantidad_barras=1
                )

                duracion = formato_tiempo(
                    info["duracion"]
                )

                item = QListWidgetItem(ruta.stem)
                item.setData(Qt.ItemDataRole.AccessibleTextRole, f"{ruta.stem}, WAV, {duracion}")
                item.setData(Qt.ItemDataRole.UserRole + 1, f"{duracion}   ·   WAV")

                item.setData(
                    Qt.ItemDataRole.UserRole,
                    str(ruta)
                )

                item.setToolTip(str(ruta))

                self.lista.addItem(item)
                if str(ruta) == seleccion:
                    self.lista.setCurrentItem(item)

            except Exception as error:

                print(
                    f"Error leyendo {ruta.name}: {error}"
                )

    def actualizar_seleccion_biblioteca(self):
        self.btn_agregar.setEnabled(bool(self.lista.selectedItems()))

    def agregar_seleccionado(self, item=None):

        if not isinstance(item, QListWidgetItem):

            item = self.lista.currentItem()

        if item is None:

            self.lbl_estado.setText(
                "Selecciona un archivo de audio."
            )

            return

        ruta = item.data(
            Qt.ItemDataRole.UserRole
        )

        self.agregar_audio(ruta)

    def importar_audio(self):

        ruta, _ = QFileDialog.getOpenFileName(
            self,
            "Importar archivo WAV",
            str(OUTPUT_DIR),
            "Archivos WAV (*.wav)"
        )

        if ruta:

            self.agregar_audio(ruta)

    def agregar_audio(self, ruta):

        try:

            # Agregar al final del primer canal
            posicion = max(
                (
                    clip.posicion_final
                    for clip in self.motor.clips
                    if clip.pista == 0
                ),
                default=0.0
            )

            clip = self.motor.agregar_clip(
                ruta,
                posicion=posicion,
                pista=0
            )

            self.timeline.agregar_clip(clip)

            self.lbl_estado.setText(
                f"Clip agregado: {clip.nombre}"
            )

        except Exception as error:

            QMessageBox.warning(
                self,
                "Error al agregar audio",
                str(error)
            )

    def habilitar_propiedades(self, habilitar):
        if not habilitar:
            self.btn_ajustes.setChecked(False)
        self.propiedades.setVisible(habilitar)

    def seleccionar_clip(self, clip):

        self.clip_actual = clip

        self.habilitar_propiedades(
            clip is not None
        )

        if clip is None:

            self.lbl_clip.setText(
                "Selecciona un clip para editar"
            )

            return

        self.refrescar_propiedades()

    def refrescar_propiedades(self):

        clip = self.clip_actual

        if clip is None:
            return

        self.actualizando = True

        try:

            self.lbl_clip.setText(
                f"Pista {clip.pista + 1}   ·   {clip.duracion:.2f} s   ·   {clip.nombre}"
            )
            self.lbl_clip.setToolTip(clip.nombre)

            minimo = min(
                0.1,
                clip.duracion_original
            )

            self.posicion.setValue(
                clip.posicion
            )

            self.recorte_inicio.setMaximum(
                max(
                    0,
                    clip.duracion_original
                    - clip.recorte_fin
                    - minimo
                )
            )

            self.recorte_fin.setMaximum(
                max(
                    0,
                    clip.duracion_original
                    - clip.recorte_inicio
                    - minimo
                )
            )

            self.recorte_inicio.setValue(
                clip.recorte_inicio
            )

            self.recorte_fin.setValue(
                clip.recorte_fin
            )

            self.volumen.setValue(clip.volumen * 100)
            self.fade_in.setMaximum(clip.duracion)
            self.fade_out.setMaximum(clip.duracion)
            self.fade_in.setValue(clip.fade_in)
            self.fade_out.setValue(clip.fade_out)
            self.volumen_pista.setValue(
                self.motor.volumen_pistas.get(clip.pista, 1.0) * 100
            )

        finally:

            self.actualizando = False

    def actualizar_propiedades(self, valor):

        if self.actualizando:
            return

        clip = self.clip_actual

        if clip is None:
            return

        try:

            control = self.sender()

            if control == self.recorte_inicio:

                clip.recortar(
                    self.recorte_inicio.value(),
                    clip.recorte_fin
                )

            elif control == self.recorte_fin:

                clip.recortar(
                    clip.recorte_inicio,
                    self.recorte_fin.value()
                )

            elif control == self.posicion:

                clip.mover(
                    self.posicion.value()
                )

            elif control == self.volumen:

                clip.volumen = (
                    self.volumen.value() / 100
                )

            elif control == self.fade_in:
                clip.fade_in = self.fade_in.value()

            elif control == self.fade_out:
                clip.fade_out = self.fade_out.value()

            elif control == self.volumen_pista:
                self.motor.volumen_pistas[clip.pista] = self.volumen_pista.value() / 100

            self.timeline.actualizar_clip(clip.id)

        except ValueError as error:

            self.lbl_estado.setText(str(error))

            self.refrescar_propiedades()

    def composicion_modificada(self):

        posicion = min(
            self.timeline.posicion_reproduccion,
            self.motor.duracion_total
        )

        self.posicion_pendiente = None

        if not self.mezcla_pendiente:

            self.mezcla_pendiente = True

            self.reproductor.stop()

        self.mezcla_pendiente = True
        self.actualizar_transporte()

        self.refrescar_propiedades()

        self.timeline.set_posicion_reproduccion(
            posicion
        )

        self.actualizar_reproduccion(self.posicion_renderizada(posicion))

        self.lbl_estado.setText(
            "Composición modificada."
        )

    def duplicar_clip(self):

        if self.clip_actual is None:
            return

        nuevo = self.motor.duplicar_clip(
            self.clip_actual.id
        )

        if nuevo is not None:

            self.timeline.agregar_clip(nuevo)

            self.lbl_estado.setText(
                "Clip duplicado correctamente."
            )

    def dividir_clip(self):

        clip = self.clip_actual

        if clip is None:
            return

        cursor = (
            self.timeline.posicion_reproduccion
        )

        corte = cursor - clip.posicion

        if not 0.1 < corte < clip.duracion - 0.1:

            self.lbl_estado.setText(
                "Coloca el cursor dentro del clip."
            )

            return

        nuevo = clip.duplicar()

        nuevo.posicion = cursor

        nuevo.recorte_inicio = (
            clip.recorte_inicio + corte
        )

        clip.recorte_fin += (
            clip.duracion - corte
        )
        clip.fade_out = 0
        nuevo.fade_in = 0

        self.motor.clips.append(nuevo)

        self.timeline.actualizar_clip(clip.id)

        self.timeline.agregar_clip(nuevo)

        self.lbl_estado.setText(
            "Clip dividido correctamente."
        )

    def quitar_clip(self):

        if self.clip_actual is None:
            return

        clip_id = self.clip_actual.id

        self.clip_actual = None

        self.motor.quitar_clip(clip_id)

        self.timeline.quitar_clip(clip_id)

        self.seleccionar_clip(None)

        self.lbl_estado.setText(
            "Clip retirado de la composición."
        )

    def reproducir(self):

        if not self.motor.clips:

            self.lbl_estado.setText(
                "Agrega pistas para reproducir."
            )

            return

        try:

            posicion = (
                self.timeline.posicion_reproduccion
            )

            if posicion >= self.motor.duracion_total:

                posicion = 0

            if self.mezcla_pendiente:

                self.lbl_estado.setText(
                    "Preparando composición..."
                )

                mezcla = self.motor.mezclar()

                carpeta = (
                    BASE_DIR / "temp" / "preview"
                )

                carpeta.mkdir(
                    parents=True,
                    exist_ok=True
                )

                archivo = carpeta / (
                    f"preview_{uuid4().hex}.wav"
                )

                audio_pcm = (
                    np.clip(mezcla, -1, 1)
                    * 32767
                ).astype(np.int16)

                write(
                    str(archivo),
                    SAMPLE_RATE,
                    audio_pcm
                )

                self.archivo_preview = archivo

                self.reproductor.stop()

                self.posicion_pendiente = self.posicion_renderizada(posicion)

                self.mezcla_pendiente = False

                self.reproductor.setSource(
                    QUrl.fromLocalFile(
                        str(archivo)
                    )
                )

            elif self.posicion_pendiente is None:

                self.reproductor.setPosition(
                    self.posicion_renderizada(posicion)
                )

                self.reproductor.play()

            self.lbl_estado.setText(
                "Reproduciendo composición..."
            )

        except Exception as error:

            self.mezcla_pendiente = True

            QMessageBox.warning(
                self,
                "Error de reproducción",
                str(error)
            )

    def pausar(self):

        self.posicion_pendiente = None

        self.reproductor.pause()

        self.lbl_estado.setText(
            "Reproducción pausada."
        )

    def estado_multimedia(self, estado):

        estados = QMediaPlayer.MediaStatus

        if (
            estado in [
                estados.LoadedMedia,
                estados.BufferedMedia
            ]
            and self.posicion_pendiente is not None
            and not self.mezcla_pendiente
        ):

            posicion = self.posicion_pendiente

            self.posicion_pendiente = None

            self.reproductor.setPosition(
                posicion
            )

            self.reproductor.play()

        elif estado == estados.EndOfMedia:

            self.lbl_estado.setText(
                "Reproducción finalizada."
            )

    def error_reproduccion(self, error, mensaje):

        self.posicion_pendiente = None
        self.mezcla_pendiente = True

        self.lbl_estado.setText(
            f"Error de audio: {mensaje}"
        )

    def detener(self):

        self.posicion_pendiente = None

        self.reproductor.stop()

        self.timeline.set_posicion_reproduccion(0)

        self.actualizar_reproduccion(0)

        self.lbl_estado.setText(
            "Reproducción detenida."
        )

    def mover_reproduccion(self, segundos):

        segundos = min(
            segundos,
            self.motor.duracion_total
        )

        self.timeline.set_posicion_reproduccion(
            segundos
        )

        posicion = self.posicion_renderizada(segundos)
        if self.posicion_pendiente is not None:
            self.posicion_pendiente = posicion
        elif not self.mezcla_pendiente:
            self.reproductor.setPosition(posicion)

        self.actualizar_reproduccion(posicion)

    def posicion_renderizada(self, segundos):
        return round(segundos * 100000 / self.motor.tempo)

    def actualizar_reproduccion(self, posicion):

        segundos = posicion / 1000

        self.timeline.set_posicion_reproduccion(
            min(segundos * self.motor.tempo / 100, self.motor.duracion_total)
        )

        actual = formato_tiempo(segundos)
        total = formato_tiempo(self.motor.duracion_renderizada)

        self.lbl_tiempo.setText(
            f"{actual} / {total}"
        )

    def exportar(self):

        try:

            archivo = self.motor.exportar()

            self.lbl_estado.setText(
                "Composición exportada correctamente."
            )

            QMessageBox.information(
                self,
                "Exportación completada",
                f"Archivo guardado en:\n{archivo}"
            )

        except Exception as error:

            QMessageBox.warning(
                self,
                "Error de exportación",
                str(error)
            )
