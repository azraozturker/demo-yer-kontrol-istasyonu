"""komut_paneli.py: Mod butonları ve ARM / DISARM butonu."""
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QGridLayout, QGroupBox, QMessageBox, QPushButton, QVBoxLayout

from . import yeniden_boya

MODLAR = ["MANUAL", "LOITER", "RTL", "TAKEOFF", "AUTOLAND"]
SUTUN_SAYISI = 3
ARM_ICIN_GEREKEN_MOD = "TAKEOFF"


class KomutPaneli(QGroupBox):
    mod_istendi = Signal(str)    # ör. "LOITER"
    arm_istendi = Signal(bool)   # True = ARM, False = DISARM

    def __init__(self, parent=None):
        super().__init__("Komutlar", parent)
        self._bagli = False      # bağlantı var mı
        self._armed = False      # uçak ARM'lı mı
        self._mod = None         # otopilotun bildirdiği güncel mod

        duzen = QVBoxLayout(self)

        izgara = QGridLayout()
        self.mod_butonlari = {}
        for i, mod in enumerate(MODLAR):
            buton = QPushButton(mod)
            buton.setObjectName("modButonu")
            buton.setProperty("aktif", False)
            # m=mod: her buton kendi modunu hatırlasın (döngüdeki son mod değil)
            buton.clicked.connect(lambda _=False, m=mod: self.mod_istendi.emit(m))
            satir, sutun = divmod(i, SUTUN_SAYISI)
            izgara.addWidget(buton, satir, sutun)
            self.mod_butonlari[mod] = buton
        duzen.addLayout(izgara)

        self.arm_butonu = QPushButton("ARM")
        self.arm_butonu.setObjectName("armButonu")
        self.arm_butonu.setProperty("armed", False)
        self.arm_butonu.clicked.connect(self._arm_tiklandi)
        duzen.addWidget(self.arm_butonu)

        self._arm_butonunu_ayarla()

    # ---------- ARM kuralı ----------

    def _arm_butonunu_ayarla(self):
        """ARM butonu ne zaman basılabilir? Tek yerde karar veriyoruz."""
        if not self._bagli:
            self.arm_butonu.setEnabled(False)
            self.arm_butonu.setToolTip("")
        elif self._armed:
            # DISARM her zaman mümkün olmalı (acil durdurma)
            self.arm_butonu.setEnabled(True)
            self.arm_butonu.setToolTip("Motoru durdurur")
        elif self._mod == ARM_ICIN_GEREKEN_MOD:
            self.arm_butonu.setEnabled(True)
            self.arm_butonu.setToolTip("")
        else:
            self.arm_butonu.setEnabled(False)
            self.arm_butonu.setToolTip(f"ARM için önce {ARM_ICIN_GEREKEN_MOD} moduna geçin")

    def _arm_tiklandi(self):
        if self._armed:                              # DISARM tehlikeli: önce sor
            cevap = QMessageBox.question(
                self, "DISARM",
                "Uçak havadaysa DISARM motoru durdurur. Devam edilsin mi?")
            if cevap != QMessageBox.StandardButton.Yes:
                return
        elif self._mod != ARM_ICIN_GEREKEN_MOD:      # ikinci güvenlik: buton bir şekilde açık kalsa bile
            return
        self.arm_istendi.emit(not self._armed)

    # ---------- Pencereden çağrılanlar ----------

    def aktif_yap(self, aktif):
        """Bağlantı durumuna göre butonları açar/kapatır."""
        self._bagli = aktif
        for buton in self.mod_butonlari.values():
            buton.setEnabled(aktif)
        if not aktif:                                # bağlantı gitti: eski bilgileri unut
            self._mod = None
            self._armed = False
            self.arm_butonu.setText("ARM")
            self.arm_butonu.setProperty("armed", False)
            yeniden_boya(self.arm_butonu)
            for buton in self.mod_butonlari.values():
                buton.setProperty("aktif", False)
                yeniden_boya(buton)
        self._arm_butonunu_ayarla()

    def durum_guncelle(self, veri):
        """Telemetriye göre aktif modu ve ARM butonunu günceller."""
        if "armed" in veri and veri["armed"] != self._armed:
            self._armed = veri["armed"]
            self.arm_butonu.setText("DISARM" if self._armed else "ARM")
            self.arm_butonu.setProperty("armed", self._armed)
            yeniden_boya(self.arm_butonu)

        if "mod" in veri:
            self._mod = veri["mod"]
            for mod, buton in self.mod_butonlari.items():
                aktif = (mod == self._mod)
                if buton.property("aktif") != aktif:
                    buton.setProperty("aktif", aktif)
                    yeniden_boya(buton)

        self._arm_butonunu_ayarla()