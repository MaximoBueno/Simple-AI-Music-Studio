# Simple AI Music Studio

[English](README.md) · **Español**

## Descripción del proyecto

Simple AI Music Studio es una aplicación de escritorio para Windows que permite generar ideas musicales cortas con MusicGen Small y organizarlas en una composición. Se ejecuta localmente en la CPU y funciona sin conexión después de la instalación.

## Funcionalidades

- Genera música a partir de texto o continúa una pista usando su final como referencia.
- Explora y reproduce las pistas WAV generadas en una biblioteca local.
- Importa, mueve, recorta, divide y duplica clips en una línea de tiempo multipista con formas de onda.
- Ajusta el volumen de los clips, previsualiza la mezcla y expórtala en WAV.

## Capturas de pantalla

<!-- Agrega aquí las capturas del generador musical y del editor multipista cuando estén en el repositorio. -->

## Requisitos

| Componente | Recomendado |
| --- | --- |
| Sistema | Windows de 64 bits |
| Python | Python 3.11 de 64 bits |
| CPU y memoria | Procesador de 64 bits y 16 GB de RAM |
| Almacenamiento | Aproximadamente 8 GB libres para la instalación (estimación) |
| GPU | Opcional |
| Internet | Necesario para la instalación inicial |

**Probado originalmente** en Windows 10 Pro con Python 3.11.4, un AMD Ryzen 5 5600G, 16 GB de RAM y una AMD Radeon RX 6400. La generación se ejecutó en la CPU.

## Instalación

Instala Git y Python 3.11 de 64 bits y abre PowerShell.

### 1. Clona el repositorio

```powershell
git clone https://github.com/MaximoBueno/Simple-AI-Music-Studio.git
```

### 2. Entra al directorio del proyecto

```powershell
Set-Location Simple-AI-Music-Studio
```

### 3. Crea el entorno virtual

```powershell
py -3.11 -m venv .venv
```

### 4. Activa el entorno virtual

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Instala PyTorch para CPU

```powershell
python -m pip install "torch==2.15.0" --index-url https://download.pytorch.org/whl/cpu
```

### 6. Instala las dependencias

```powershell
pip install -r requirements.txt
```

### 7. Descarga MusicGen Small

```powershell
python -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='facebook/musicgen-small', local_dir='models/musicgen-small', allow_patterns=['*.json', 'model.safetensors', 'spiece.model'])"
```

### 8. Inicia la aplicación

```powershell
python main.py
```
## Inicio rápido

1. Abre **Crear música** → **Instrumental**, elige **Nueva pista**, escribe una descripción, selecciona la duración y pulsa **Generar pista**.
2. Para extender una pista, cambia al modo de continuación, selecciona una referencia de la biblioteca y elige la duración del contexto. El nuevo tramo aparece como un WAV independiente.
3. Abre **Editor musical** y usa **Agregar a composición** para incorporar una pista de la biblioteca o **Importar WAV** para añadir un archivo externo. Organiza los clips en la línea de tiempo.
4. Pulsa **Exportar WAV** para guardar la mezcla en `exports/`.

**Ejemplo de prompt**

> Dreamy indie pop instrumental with warm electric piano, melodic bass, clean guitar, and a laid-back drum groove.

### Generación avanzada y voces

- En **Por secciones**, escribe una descripción por línea. La duración seleccionada se aplica a cada sección. La temperatura, top-k, la guía y la semilla también funcionan con pistas nuevas y continuaciones.
- Usa **Guardar proyecto** y **Abrir proyecto** para conservar los clips editables y los ajustes de mezcla. Conserva los WAV de origen junto al proyecto o en sus rutas originales.
- En **Crear música** → **Voz y melodía**, propón un estribillo original o escribe tu letra, separa las sílabas con guiones y ajusta el BPM y la tonalidad al instrumental. Exporta la partitura USTX, ábrela en OpenUtau, selecciona un banco de voz y un fonemizador compatibles y renderiza un WAV. Importa el WAV en el punto de inicio que quieras para mezclarlo en su propia pista. OpenUtau y el banco de voz se instalan por separado. [Guía de OpenUtau](https://openutau.com/) · [DiffSinger](https://github.com/openvpi/DiffSinger)

## Estructura del proyecto

```text
Simple-AI-Music-Studio/
├── main.py
├── requirements.txt
├── assets/
├── engine/
└── ui/
    ├── generador_audio/
    ├── editor_audio/
    └── shared/
```

## Próximas mejoras

- Fundidos, transiciones entre clips, ecualización y otros efectos de audio.
- Renderizado vocal neuronal integrado, alineación vocal automática y modelos adicionales.
- Ejecutable e instalador para Windows.

## Solución de problemas

- **Faltan dependencias.** Activa `.venv`, ejecuta `python -m pip check` y repite el paso de dependencias si falla alguna importación.
- **No se encuentra el modelo.** Repite la descarga desde la raíz del proyecto y verifica `models/musicgen-small/model.safetensors`.
- **Generación lenta o poca memoria.** Prueba con un fragmento de 5 segundos y cierra las aplicaciones que consuman mucha memoria.
- **Problemas con el entorno virtual.** Ejecuta `python -c "import sys; print(sys.executable)"` para comprobar el intérprete. Si moviste el proyecto, crea un entorno virtual nuevo en la nueva ubicación.

## Limitaciones conocidas

- Las opciones de generación llegan hasta 20 segundos nominales por clip.
- El rendimiento depende de la velocidad de la CPU y de la RAM disponible.
- La continuidad puede variar y el BPM, la tonalidad y la estructura exactos no están garantizados.
- MusicGen Small tiene dificultades para generar voces cantadas realistas.

## Licencia y agradecimientos

Copyright © 2026 Maximo Bueno.

Gratuito para uso personal y no comercial. Para uso comercial, contactar con el autor y obtener su autorización por escrito.

Consulta [LICENSE](LICENSE) para más detalles.

Los pesos de MusicGen Small están sujetos a su propia licencia [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).

Gracias a los colaboradores de MusicGen, Hugging Face, PyTorch y Qt for Python.

## Configuración opcional de almacenamiento

Ejecuta este bloque desde la raíz del proyecto antes de instalar las dependencias o descargar el modelo si quieres usar carpetas locales de caché y archivos temporales en la sesión de PowerShell.

```powershell
$ProjectRoot = (Get-Location).Path
$env:HF_HOME = Join-Path $ProjectRoot 'models'
$env:PIP_CACHE_DIR = Join-Path $ProjectRoot 'pip-cache'
$env:TEMP = Join-Path $ProjectRoot 'temp'
$env:TMP = $env:TEMP
New-Item -ItemType Directory -Force -Path $env:HF_HOME, $env:PIP_CACHE_DIR, $env:TEMP | Out-Null
```
