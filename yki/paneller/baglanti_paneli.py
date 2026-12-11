"""baglanti_paneli.py: Adres kutusu, Bağlan / Kes butonları ve durum etiketi."""
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QGroupBox, QHBoxLayout, QLabel, QLineEdit, QPushButton

from . import yeniden_boya

VARSAYILAN_ADRES = "udp:127.0.0.1:14550"
DURUM_YAZISI = {
    "kapali": "Bağlı değil",
    "baglaniyor": "Bağlanıyor...",
    "bagli": "Bağlı",
    "koptu": "Bağlantı koptu",
    "hata": "Bağlanamadı",
}


class BaglantiPaneli(QGroupBox):
    baglan_istendi = Signal(str)   # kullanıcı Bağlan'a bastı, adres bu
    kes_istendi = Signal()         # kullanıcı Kes'e bastı

    def __init__(self, parent=None):
        super().__init__("Bağlantı", parent)

        self.adres = QLineEdit(VARSAYILAN_ADRES)
        self.adres.setPlaceholderText("ör. udp:127.0.0.1:14550")
        self.baglan_butonu = QPushButton("Bağlan")
        self.kes_butonu = QPushButton("Kes")
        self.durum = QLabel()
        self.durum.setObjectName("durumEtiketi")
        self.durum.setMinimumWidth(130)

        duzen = QHBoxLayout(self)                 # hepsi yan yana
        duzen.addWidget(QLabel("Adres:"))
        duzen.addWidget(self.adres, stretch=1)    # pencere genişleyince adres kutusu uzasın
        duzen.addWidget(self.baglan_butonu)
        duzen.addWidget(self.kes_butonu)
        duzen.addWidget(self.durum)

        self.baglan_butonu.clicked.connect(self._baglan_tiklandi)
        self.adres.returnPressed.connect(self._baglan_tiklandi)   # Enter da Bağlan gibi
        self.kes_butonu.clicked.connect(lambda: self.kes_istendi.emit())

        self.durum_goster("kapali")

    def _baglan_tiklandi(self):
        adres = self.adres.text().strip()
        if not adres:
            self.adres.setFocus()
            return
        self.baglan_istendi.emit(adres)

    def durum_goster(self, durum):
        """Durum etiketini ve butonların aktifliğini duruma göre ayarlar."""
        self.durum.setText(DURUM_YAZISI.get(durum, durum))
        self.durum.setProperty("durum", durum)     # QSS rengi buna göre seçer (9. adım)
        yeniden_boya(self.durum)

        calisiyor = durum in ("baglaniyor", "bagli", "koptu")
        self.adres.setEnabled(not calisiyor)
        self.baglan_butonu.setEnabled(not calisiyor)
        self.kes_butonu.setEnabled(calisiyor)