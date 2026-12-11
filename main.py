"""main.py: Programın giriş noktası."""
import sys

from PySide6.QtWidgets import QApplication

from yki.pencere import Pencere


def main():
    app = QApplication(sys.argv)
    pencere = Pencere()
    pencere.show()
    sys.exit(app.exec())       # event loop: pencere kapanana kadar burada döner


if __name__ == "__main__":
    main()