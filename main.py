"""main.py: Programın giriş noktası."""
import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from yki.pencere import Pencere

KLASOR = Path(__file__).resolve().parent    # main.py'nin bulunduğu klasör


def main():
    app = QApplication(sys.argv)

    stil = KLASOR / "yki" / "stil.qss"       # program hangi klasörden çalıştırılırsa çalıştırılsın bulunur
    if stil.exists():
        app.setStyleSheet(stil.read_text(encoding="utf-8"))

    pencere = Pencere()
    pencere.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()