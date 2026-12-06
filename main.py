from engine.config import BASE_DIR

import sys
from PySide6.QtWidgets import QApplication
from ui.ventana_principal import VentanaPrincipal


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("AI Music Studio")
    app.setStyle("Fusion")

    ventana = VentanaPrincipal()
    ventana.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()