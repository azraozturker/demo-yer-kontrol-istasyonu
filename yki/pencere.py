"""pencere.py: Ana pencere. Panelleri yerleştirir, thread ile paneller arasında köprü kurar."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMainWindow, QSplitter, QVBoxLayout, QWidget

from .paneller.baglanti_paneli import BaglantiPaneli
from .paneller.harita_paneli import HaritaPaneli
from .paneller.komut_paneli import KomutPaneli
from .paneller.log_paneli import LogPaneli
from .paneller.telemetri_paneli import TelemetriPaneli
from .paneller.ufuk_paneli import UfukPaneli
from .telemetri import TelemetriThread

# Bölme çizgilerinin görünümü: koyu, fareyle üstüne gelince açılır
BOLME_STILI = """
QSplitter::handle { background: #0b111a; }
QSplitter::handle:hover { background: #2b3d59; }
"""


class Pencere(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Demo YKİ")
        self.resize(1360, 820)
        self.setMinimumSize(1000, 640)
        self.thread = None                     # bağlı değilken thread yok

        self.baglanti_paneli = BaglantiPaneli()
        self.harita_paneli = HaritaPaneli()
        self.log_paneli = LogPaneli()
        self.ufuk_paneli = UfukPaneli()
        self.telemetri_paneli = TelemetriPaneli()
        self.komut_paneli = KomutPaneli()

        # Sol sütun: harita üstte, log altta (aradaki çizgi sürüklenebilir)
        sol = QSplitter(Qt.Orientation.Vertical)
        sol.addWidget(self.harita_paneli)
        sol.addWidget(self.log_paneli)
        sol.setStretchFactor(0, 4)             # harita log'un 4 katı yer alsın
        sol.setStretchFactor(1, 1)

        # Sağ sütun: ufuk, telemetri, komutlar alt alta
        sag = QWidget()
        sag_duzen = QVBoxLayout(sag)
        sag_duzen.setContentsMargins(0, 0, 0, 0)
        sag_duzen.addWidget(self.ufuk_paneli, stretch=3)
        sag_duzen.addWidget(self.telemetri_paneli, stretch=2)
        sag_duzen.addWidget(self.komut_paneli)
        sag.setMinimumWidth(460)

        # Sol ve sağ sütun yan yana (aradaki çizgi sürüklenebilir)
        govde = QSplitter(Qt.Orientation.Horizontal)
        govde.addWidget(sol)
        govde.addWidget(sag)
        govde.setStretchFactor(0, 3)           # sol sütun sağın 3 katı yer alsın
        govde.setStretchFactor(1, 1)

        for bolme in (sol, govde):
            bolme.setHandleWidth(6)
            bolme.setChildrenCollapsible(False)   # sürüklerken bir panel tamamen kaybolmasın
            bolme.setStyleSheet(BOLME_STILI)

        ana = QVBoxLayout()
        ana.addWidget(self.baglanti_paneli)
        ana.addWidget(govde, stretch=1)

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
        # Bir sinyal birden fazla panele gidebilir
        for panel in (self.telemetri_paneli, self.ufuk_paneli, self.harita_paneli):
            self.thread.telemetri.connect(panel.guncelle)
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
        for panel in (self.telemetri_paneli, self.ufuk_paneli, self.harita_paneli):
            panel.temizle()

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