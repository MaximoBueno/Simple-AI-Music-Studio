
from uuid import uuid4

import numpy as np

from scipy.io.wavfile import write

from PySide6.QtCore import Qt, QUrl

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
    QFileDialog
)

from engine.config import BASE_DIR, OUTPUT_DIR

from engine.editor_audio import (
    EditorAudio,
    SAMPLE_RATE
)

from ui.editor_audio.timeline import Timeline

from ui.shared.waveform import (
    leer_audio,
    formato_tiempo
)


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

    def crear_interfaz(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            20, 20, 20, 20
        )

        layout.setSpacing(12)

        # Encabezado
        encabezado = QHBoxLayout()

        titulo = QLabel(
            "Editor de composición"
        )

        titulo.setStyleSheet(
            "font-size: 22px;"
            "font-weight: bold;"
        )

        encabezado.addWidget(titulo)
        encabezado.addStretch()

        self.btn_exportar = QPushButton(
            "Exportar WAV"
        )

        encabezado.addWidget(
            self.btn_exportar
        )

        layout.addLayout(encabezado)

        # Controles de reproducción
        controles = QHBoxLayout()

        self.btn_play = QPushButton("▶ Reproducir")
        self.btn_pause = QPushButton("Ⅱ Pausar")
        self.btn_stop = QPushButton("■ Detener")

        controles.addWidget(self.btn_play)
        controles.addWidget(self.btn_pause)
        controles.addWidget(self.btn_stop)

        controles.addStretch()

        self.lbl_tiempo = QLabel(
            "00:00 / 00:00"
        )

        controles.addWidget(self.lbl_tiempo)
        controles.addWidget(QLabel("Zoom"))

        self.zoom = QSlider(
            Qt.Orientation.Horizontal
        )

        self.zoom.setRange(10, 100)
        self.zoom.setValue(30)
        self.zoom.setFixedWidth(120)

        controles.addWidget(self.zoom)

        layout.addLayout(controles)

        # Paneles principales
        splitter = QSplitter(
            Qt.Orientation.Horizontal
        )

        # Biblioteca izquierda
        biblioteca = QWidget()

        biblioteca_layout = QVBoxLayout(
            biblioteca
        )

        biblioteca_layout.setContentsMargins(
            0, 0, 8, 0
        )

        titulo_biblioteca = QLabel(
            "Biblioteca de audio"
        )

        titulo_biblioteca.setStyleSheet(
            "font-size: 16px;"
            "font-weight: bold;"
        )

        biblioteca_layout.addWidget(
            titulo_biblioteca
        )

        self.btn_actualizar = QPushButton(
            "Actualizar biblioteca"
        )

        biblioteca_layout.addWidget(
            self.btn_actualizar
        )

        self.lista = QListWidget()

        biblioteca_layout.addWidget(
            self.lista, 1
        )

        self.btn_agregar = QPushButton(
            "+ Agregar a composición"
        )

        self.btn_importar = QPushButton(
            "Importar WAV"
        )

        biblioteca_layout.addWidget(
            self.btn_agregar
        )

        biblioteca_layout.addWidget(
            self.btn_importar
        )

        biblioteca.setMinimumWidth(230)

        splitter.addWidget(biblioteca)

        # Línea de tiempo
        panel_timeline = QWidget()

        timeline_layout = QVBoxLayout(
            panel_timeline
        )

        timeline_layout.setContentsMargins(
            0, 0, 0, 0
        )

        encabezado_timeline = QHBoxLayout()

        encabezado_timeline.addWidget(
            QLabel("Línea de tiempo")
        )

        encabezado_timeline.addStretch()

        self.btn_nueva_pista = QPushButton(
            "+ Canal"
        )

        encabezado_timeline.addWidget(
            self.btn_nueva_pista
        )

        timeline_layout.addLayout(
            encabezado_timeline
        )

        self.timeline = Timeline(self.motor)

        timeline_layout.addWidget(
            self.timeline, 1
        )

        splitter.addWidget(panel_timeline)

        splitter.setSizes([280, 850])

        layout.addWidget(splitter, 1)

        # Propiedades del clip
        propiedades = QFrame()

        propiedades.setStyleSheet("""
            QFrame {
                background-color: #202530;
                border-radius: 8px;
            }

            QDoubleSpinBox {
                background-color: #11141B;
                border: 1px solid #303645;
                border-radius: 5px;
                padding: 8px;
                color: #E6EAF2;
            }

            QDoubleSpinBox:disabled {
                color: #727B8D;
            }
        """)

        propiedades_layout = QVBoxLayout(
            propiedades
        )

        self.lbl_clip = QLabel(
            "Selecciona un clip para editar"
        )

        self.lbl_clip.setStyleSheet(
            "font-weight: bold;"
            "font-size: 14px;"
        )

        propiedades_layout.addWidget(
            self.lbl_clip
        )

        campos = QHBoxLayout()

        self.posicion = self.crear_spinbox()
        self.recorte_inicio = self.crear_spinbox()
        self.recorte_fin = self.crear_spinbox()

        self.volumen = QDoubleSpinBox()

        self.volumen.setRange(0, 200)
        self.volumen.setValue(100)
        self.volumen.setSuffix(" %")

        for nombre, control in [
            ("Posición", self.posicion),
            ("Recorte inicio", self.recorte_inicio),
            ("Recorte final", self.recorte_fin),
            ("Volumen", self.volumen)
        ]:

            columna = QVBoxLayout()

            columna.addWidget(QLabel(nombre))
            columna.addWidget(control)

            campos.addLayout(columna)

        propiedades_layout.addLayout(campos)

        acciones = QHBoxLayout()

        self.btn_duplicar = QPushButton(
            "Duplicar"
        )

        self.btn_dividir = QPushButton(
            "Dividir en cursor"
        )

        self.btn_quitar = QPushButton(
            "Quitar clip"
        )

        acciones.addWidget(self.btn_duplicar)
        acciones.addWidget(self.btn_dividir)
        acciones.addWidget(self.btn_quitar)

        acciones.addStretch()

        propiedades_layout.addLayout(acciones)

        layout.addWidget(propiedades)

        self.lbl_estado = QLabel(
            "Editor listo"
        )

        layout.addWidget(self.lbl_estado)

        self.habilitar_propiedades(False)

    def crear_spinbox(self):

        control = QDoubleSpinBox()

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

        self.lista.itemDoubleClicked.connect(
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
            self.volumen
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

        self.btn_play.clicked.connect(
            self.reproducir
        )

        self.btn_pause.clicked.connect(
            self.pausar
        )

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

        self.lista.clear()

        if not OUTPUT_DIR.exists():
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

                item = QListWidgetItem(
                    f"♫ {ruta.stem}\n"
                    f"    {duracion} | WAV"
                )

                item.setData(
                    Qt.ItemDataRole.UserRole,
                    str(ruta)
                )

                item.setToolTip(str(ruta))

                self.lista.addItem(item)

            except Exception as error:

                print(
                    f"Error leyendo {ruta.name}: {error}"
                )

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

        for control in [
            self.posicion,
            self.recorte_inicio,
            self.recorte_fin,
            self.volumen,
            self.btn_duplicar,
            self.btn_dividir,
            self.btn_quitar
        ]:

            control.setEnabled(habilitar)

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
                f"{clip.nombre} | "
                f"Pista {clip.pista + 1} | "
                f"{clip.duracion:.2f} s"
            )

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

            self.volumen.setValue(
                clip.volumen * 100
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

            self.timeline.actualizar_clip(
                clip.id
            )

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

        self.refrescar_propiedades()

        self.timeline.set_posicion_reproduccion(
            posicion
        )

        self.actualizar_reproduccion(
            int(posicion * 1000)
        )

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

                self.posicion_pendiente = int(
                    posicion * 1000
                )

                self.mezcla_pendiente = False

                self.reproductor.setSource(
                    QUrl.fromLocalFile(
                        str(archivo)
                    )
                )

            elif self.posicion_pendiente is None:

                self.reproductor.setPosition(
                    int(posicion * 1000)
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

        if self.posicion_pendiente is not None:

            self.posicion_pendiente = int(
                segundos * 1000
            )

        elif not self.mezcla_pendiente:

            self.reproductor.setPosition(
                int(segundos * 1000)
            )

        self.actualizar_reproduccion(
            int(segundos * 1000)
        )

    def actualizar_reproduccion(self, posicion):

        segundos = posicion / 1000

        self.timeline.set_posicion_reproduccion(
            segundos
        )

        actual = formato_tiempo(segundos)

        total = formato_tiempo(
            self.motor.duracion_total
        )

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
