# Simple AI Music Studio

**English** · [Español](README.es.md)

## Project overview

Simple AI Music Studio is a Windows desktop app for generating short musical ideas with MusicGen Small and arranging them into a composition. It runs locally on the CPU and works offline after setup.

## Features

- Generate music from text or continue a track using its ending as a reference.
- Browse and play generated WAV tracks in a local library.
- Import, move, trim, split, and duplicate clips on a multitrack timeline with waveforms.
- Adjust clip volume, preview the mix, and export it as WAV.

## Screenshots

<!-- Add repository screenshots of the music generator and multitrack editor here. -->

## Requirements

| Component | Recommended |
| --- | --- |
| System | 64-bit Windows |
| Python | Python 3.11 (64-bit) |
| CPU and memory | 64-bit processor and 16 GB RAM |
| Storage | About 8 GB free for setup (estimate) |
| GPU | Optional |
| Internet | Required for initial setup |

**Originally tested** on Windows 10 Pro with Python 3.11.4, an AMD Ryzen 5 5600G, 16 GB RAM, and an AMD Radeon RX 6400. Generation ran on the CPU.

## Installation

Install Git and 64-bit Python 3.11, then open PowerShell.

### 1. Clone the repository

```powershell
git clone https://github.com/MaximoBueno/Simple-AI-Music-Studio.git
```

### 2. Enter the project directory

```powershell
Set-Location Simple-AI-Music-Studio
```

### 3. Create the virtual environment

```powershell
py -3.11 -m venv .venv
```

### 4. Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install PyTorch for CPU

```powershell
python -m pip install "torch==2.15.0" --index-url https://download.pytorch.org/whl/cpu
```

### 6. Install dependencies

```powershell
pip install -r requirements.txt
```

### 7. Download MusicGen Small

```powershell
python -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='facebook/musicgen-small', local_dir='models/musicgen-small', allow_patterns=['*.json', 'model.safetensors', 'spiece.model'])"
```

### 8. Start the app

```powershell
python main.py
```
## Quick start

1. Open **Crear música** → **Instrumental**, choose **Nueva pista**, enter a prompt, select a duration, and click **Generar pista**.
2. To extend a track, switch to continuation mode, select a reference from the library, and choose a context length. The new section appears as a separate WAV.
3. Open **Editor musical** and use **Agregar a composición** to add a library track or **Importar WAV** to add an external file. Arrange the clips on the timeline.
4. Click **Exportar WAV** to save the mix in `exports/`.

**Example prompt**

> Dreamy indie pop instrumental with warm electric piano, melodic bass, clean guitar, and a laid-back drum groove.

### Advanced generation and vocals

- In **Por secciones**, enter one description per line. The selected duration applies to each section. Temperature, top-k, guidance, and seed also work for new tracks and continuations.
- Use **Guardar proyecto** and **Abrir proyecto** to keep editable clips and mix settings. Keep the source WAV files alongside the project or at their original paths.
- In **Crear música** → **Voz y melodía**, enter an original refrain or write lyrics, split syllables with hyphens, and match the BPM and key to the instrumental. Export a USTX score, open it in OpenUtau, select a compatible voicebank and phonemizer, and render a WAV. Import the WAV at the desired start time to mix it on its own track. OpenUtau and the voicebank are separate installations. [OpenUtau guide](https://openutau.com/) · [DiffSinger](https://github.com/openvpi/DiffSinger)

## Project structure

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

## Roadmap

- Fades, crossfades, EQ, and other audio effects.
- Integrated neural vocal rendering, automatic vocal alignment, and additional models.
- Windows executable and installer.

## Troubleshooting

- **Missing dependencies.** Activate `.venv`, run `python -m pip check`, and repeat the dependency step if an import fails.
- **Model missing.** Rerun the download command from the project root and check `models/musicgen-small/model.safetensors`.
- **Slow generation or low memory.** Try a 5-second clip and close memory-heavy apps.
- **Virtual environment problems.** Run `python -c "import sys; print(sys.executable)"` to check the interpreter. After moving the project, create a fresh virtual environment in the new location.

## Known limitations

- Generation presets go up to a nominal 20 seconds per clip.
- Performance depends on CPU speed and available RAM.
- Continuation can vary, and exact BPM, key, and structure are not guaranteed.
- MusicGen Small does not reliably generate realistic singing.

## License and acknowledgments

Copyright © 2026 Maximo Bueno.

Free for personal and non-commercial use. For commercial use, contact the author for written permission.

See [LICENSE](LICENSE) for details.

MusicGen Small weights are separately licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).

Thanks to the MusicGen, Hugging Face, PyTorch, and Qt for Python contributors.

## Optional storage settings

Run this from the project root before installing packages or downloading the model if you want local cache and temporary folders for the current PowerShell session.

```powershell
$ProjectRoot = (Get-Location).Path
$env:HF_HOME = Join-Path $ProjectRoot 'models'
$env:PIP_CACHE_DIR = Join-Path $ProjectRoot 'pip-cache'
$env:TEMP = Join-Path $ProjectRoot 'temp'
$env:TMP = $env:TEMP
New-Item -ItemType Directory -Force -Path $env:HF_HOME, $env:PIP_CACHE_DIR, $env:TEMP | Out-Null
```
