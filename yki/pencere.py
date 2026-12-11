"""pencere.py: Ana pencere. Panelleri yerleştirir, thread ile paneller arasında köprü kurar."""
from PySide6.QtWidgets import QHBoxLayout, QMainWindow, QVBoxLayout, QWidget

from .paneller.baglanti_paneli import BaglantiPaneli
from .paneller.komut_paneli import KomutPaneli
from .paneller.log_paneli import LogPaneli
from .paneller.telemetri_paneli import TelemetriPaneli
from .paneller.ufuk_paneli import UfukPaneli
from .telemetri import TelemetriThread


class Pencere(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Demo YKİ")
        self.resize(1150, 700)
        self.setMinimumSize(900, 560)
        self.thread = None                     # bağlı değilken thread yok

        self.baglanti_paneli = BaglantiPaneli()
        self.ufuk_paneli = UfukPaneli()
        self.telemetri_paneli = TelemetriPaneli()
        self.komut_paneli = KomutPaneli()
        self.log_paneli = LogPaneli()

        orta = QHBoxLayout()
        orta.addWidget(self.ufuk_paneli, stretch=3)      # geçici yerleşim, 3. adımda düzenlenecek
        orta.addWidget(self.telemetri_paneli, stretch=3)
        orta.addWidget(self.komut_paneli, stretch=1)

        ana = QVBoxLayout()
        ana.addWidget(self.baglanti_paneli)
        ana.addLayout(orta, stretch=2)
        ana.addWidget(self.log_paneli, stretch=1)

        kok = QWidget()
        kok.setLayout(ana)
        self.setCentralWidget(kok)

        # Panellerden gelen istekler
        self.baglanti_paneli.baglan_istendi.connect(self.baglan)
        self.baglanti_paneli.kes_istendi.connect(self.kes)
        self.komut_paneli.mod_istendi.connect(self.mod_gonder)
        self.komut_paneli.arm_istendi.connect(self.arm_gonder)

        self.komut_paneli.aktif_yap(False)
        self.log_paneli.yaz("Program başladı. Adresi kontrol edip Bağlan'a basın.")

    # ---------- Bağlantı ----------

    def baglan(self, adres):
        if self.thread is not None:            # zaten bir bağlantı varsa ikincisini açma
            return
        self.thread = TelemetriThread(adres)
        self.thread.durum.connect(self.durum_degisti)
        self.thread.telemetri.connect(self.telemetri_paneli.guncelle)
        self.thread.telemetri.connect(self.ufuk_paneli.guncelle)
        self.thread.telemetri.connect(self.komut_paneli.durum_guncelle)
        self.thread.olay.connect(self.log_paneli.yaz)
        self.thread.finished.connect(self.thread_bitti)
        self.log_paneli.yaz(f"Bağlanılıyor: {adres}")
        self.thread.start()                    # run() yeni thread'de başlar, arayüz donmaz

    def kes(self):
        if self.thread is not None:
            self.log_paneli.yaz("Bağlantı kesiliyor...")
            self.thread.durdur()

    def durum_degisti(self, durum):
        self.baglanti_paneli.durum_goster(durum)
        self.komut_paneli.aktif_yap(durum == "bagli")

    def thread_bitti(self):
        self.thread.deleteLater()              # Qt thread nesnesini güvenle silsin
        self.thread = None
        self.komut_paneli.aktif_yap(False)
        self.telemetri_paneli.temizle()
        self.ufuk_paneli.temizle()

    # ---------- Komutlar ----------

    def mod_gonder(self, mod):
        if self.thread is not None:
            self.thread.komut_ekle("mod", mod)
            self.log_paneli.yaz(f"Gönderildi: mod {mod}")

    def arm_gonder(self, arm_et):
        if self.thread is not None:
            self.thread.komut_ekle("arm", arm_et)
            self.log_paneli.yaz("Gönderildi: ARM" if arm_et else "Gönderildi: DISARM")

    # ---------- Kapanış ----------

    def closeEvent(self, olay):
        """Pencere kapanırken thread'i durdur ve bitmesini bekle, yoksa program takılır."""
        if self.thread is not None:
            self.thread.durdur()
            self.thread.wait(3000)
        olay.accept()