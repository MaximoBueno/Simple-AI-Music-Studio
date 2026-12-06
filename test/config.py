from pathlib import Path
from dotenv import load_dotenv

# Directorio raiz del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent

# Cargar variables de entorno
load_dotenv(BASE_DIR / ".env", override=True)

# Rutas del proyecto
MODEL_DIR = BASE_DIR / "models" / "musicgen-small"
OUTPUT_DIR = BASE_DIR / "output"