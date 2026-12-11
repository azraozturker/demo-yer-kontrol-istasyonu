"""komut_paneli.py: Mod butonları ve ARM / DISARM butonu."""
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QGroupBox, QMessageBox, QPushButton, QVBoxLayout

from . import yeniden_boya

MODLAR = ["MANUAL", "LOITER", "RTL", "TAKEOFF", "AUTOLAND"]


class KomutPaneli(QGroupBox):
    mod_istendi = Signal(str)    # ör. "LOITER"
    arm_istendi = Signal(bool)   # True = ARM, False = DISARM

    def __init__(self, parent=None):
        super().__init__("Komutlar", parent)
        self._armed = False
        duzen = QVBoxLayout(self)

        self.mod_butonlari = {}
        for mod in MODLAR:
            buton = QPushButton(mod)
            buton.setObjectName("modButonu")
            buton.setProperty("aktif", False)
            # m=mod: her buton kendi modunu hatırlasın (döngüdeki son mod değil)
            buton.clicked.connect(lambda _=False, m=mod: self.mod_istendi.emit(m))
            duzen.addWidget(buton)
            self.mod_butonlari[mod] = buton

        duzen.addStretch()                           # ARM butonunu en alta it

        self.arm_butonu = QPushButton("ARM")
        self.arm_butonu.setObjectName("armButonu")
        self.arm_butonu.setProperty("armed", False)
        self.arm_butonu.clicked.connect(self._arm_tiklandi)
        duzen.addWidget(self.arm_butonu)

    def _arm_tiklandi(self):
        if self._armed:                              # DISARM tehlikeli: önce sor
            cevap = QMessageBox.question(
                self, "DISARM",
                "Uçak havadaysa DISARM motoru durdurur. Devam edilsin mi?")
            if cevap != QMessageBox.StandardButton.Yes:
                return
        self.arm_istendi.emit(not self._armed)

    def aktif_yap(self, aktif):
        """Bağlı değilken butonlara basılamasın."""
        for buton in self.mod_butonlari.values():
            buton.setEnabled(aktif)
        self.arm_butonu.setEnabled(aktif)

    def durum_guncelle(self, veri):
        """Telemetriye göre aktif modu ve ARM butonunu günceller."""
        if "armed" in veri and veri["armed"] != self._armed:
            self._armed = veri["armed"]
            self.arm_butonu.setText("DISARM" if self._armed else "ARM")
            self.arm_butonu.setProperty("armed", self._armed)
            yeniden_boya(self.arm_butonu)

        if "mod" in veri:
            for mod, buton in self.mod_butonlari.items():
                aktif = (mod == veri["mod"])
                if buton.property("aktif") != aktif:
                    buton.setProperty("aktif", aktif)
                    yeniden_boya(buton)