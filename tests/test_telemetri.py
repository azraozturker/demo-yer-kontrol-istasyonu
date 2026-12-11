"""test_telemetri.py: TelemetriThread'i pencere olmadan 15 saniye çalıştırır.

Çalıştırma (proje klasöründe): python3 tests/test_telemetri.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PySide6.QtCore import QCoreApplication, QTimer  # noqa: E402

from yki.telemetri import TelemetriThread  # noqa: E402

ADRES = sys.argv[1] if len(sys.argv) > 1 else "udp:127.0.0.1:14550"

app = QCoreApplication(sys.argv)          # pencere yok ama event loop lazım
thread = TelemetriThread(ADRES)

sayac = {"n": 0}


def telemetri_geldi(veri):
    sayac["n"] += 1
    if sayac["n"] % 10 == 0:              # her 10 sinyalden birini yazdır (~1 sn'de bir)
        ozet = {k: round(v, 2) if isinstance(v, float) else v for k, v in veri.items()}
        print("TELEMETRİ:", ozet)


thread.durum.connect(lambda d: print("DURUM:", d))
thread.olay.connect(lambda m: print("OLAY:", m))
thread.telemetri.connect(telemetri_geldi)
thread.finished.connect(app.quit)         # thread bitince programı bitir

thread.start()
QTimer.singleShot(15000, thread.durdur)   # 15 sn sonra durdur
sys.exit(app.exec())