"""pencere.py: Ana pencere (5. adım: bağlantı paneli ve thread çalışıyor)."""
from PySide6.QtWidgets import (QGroupBox, QHBoxLayout, QLabel, QMainWindow,
                               QVBoxLayout, QWidget)

from .paneller.baglanti_paneli import BaglantiPaneli
from .telemetri import TelemetriThread


def yer_tutucu(baslik):
    kutu = QGroupBox(baslik)
    QVBoxLayout(kutu).addWidget(QLabel(f"{baslik} paneli buraya gelecek"))
    return kutu


class Pencere(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Demo YKİ")
        self.resize(900, 600)
        self.setMinimumSize(640, 480)
        self.thread = None                     # bağlı değilken thread yok

        self.baglanti_paneli = BaglantiPaneli()            # YENİ: gerçek panel
        self.telemetri_paneli = yer_tutucu("Telemetri")
        self.komut_paneli = yer_tutucu("Komutlar")
        self.log_paneli = yer_tutucu("Olay kaydı")

        orta = QHBoxLayout()
        orta.addWidget(self.telemetri_paneli, stretch=3)
        orta.addWidget(self.komut_paneli, stretch=1)

        ana = QVBoxLayout()
        ana.addWidget(self.baglanti_paneli)
        ana.addLayout(orta, stretch=2)
        ana.addWidget(self.log_paneli, stretch=1)

        kok = QWidget()
        kok.setLayout(ana)
        self.setCentralWidget(kok)

        # YENİ: panelin sinyallerini penceredeki fonksiyonlara bağla
        self.baglanti_paneli.baglan_istendi.connect(self.baglan)
        self.baglanti_paneli.kes_istendi.connect(self.kes)

    def baglan(self, adres):
        if self.thread is not None:            # zaten bir bağlantı varsa ikincisini açma
            return
        self.thread = TelemetriThread(adres)
        self.thread.durum.connect(self.durum_degisti)
        self.thread.olay.connect(print)        # şimdilik terminale (8. adımda log kutusuna)
        self.thread.finished.connect(self.thread_bitti)
        print("Bağlanılıyor:", adres)
        self.thread.start()                    # run() yeni thread'de başlar, arayüz donmaz

    def kes(self):
        if self.thread is not None:
            self.thread.durdur()

    def durum_degisti(self, durum):
        self.baglanti_paneli.durum_goster(durum)

    def thread_bitti(self):
        self.thread.deleteLater()              # Qt thread nesnesini güvenle silsin
        self.thread = None

    def closeEvent(self, olay):
        """Pencere kapanırken thread'i durdur ve bitmesini bekle."""
        if self.thread is not None:
            self.thread.durdur()
            self.thread.wait(3000)
        olay.accept()