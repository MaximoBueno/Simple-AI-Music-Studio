from pathlib import Path
from dotenv import load_dotenv

# Directorio raiz del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent

# Cargar variables de entorno
load_dotenv(BASE_DIR / ".env", override=True)

# Rutas del proyecto
MODEL_DIR = BASE_DIR / "models" / "musicgen-small"
OUTPUT_DIR = BASE_DIR / "output"

#Config App
APP_NAME = "Simple IA Music Studio"
APP_VERSION = "0.1.0"

ASSETS_DIR = BASE_DIR / "assets"
ICONS_DIR = ASSETS_DIR / "icons"
IMAGES_DIR = ASSETS_DIR / "images"

APP_ICON = ICONS_DIR / "app.ico"
