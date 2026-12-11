"""telemetri_paneli.py: Uçağın canlı verilerini Grid içinde gösterir."""
from PySide6.QtWidgets import QGridLayout, QGroupBox, QLabel, QVBoxLayout

# (sözlükteki anahtar, ekranda görünen ad, birim, sayı biçimi)
SATIRLAR = [
    ("mod", "Mod", "", ""),
    ("armed", "Arm durumu", "", ""),
    ("irtifa", "İrtifa", "m", "{:.1f}"),
    ("hava_hizi", "Hava hızı", "m/s", "{:.1f}"),
    ("yer_hizi", "Yer hızı", "m/s", "{:.1f}"),
    ("batarya_yuzde", "Batarya", "%", "{:.0f}"),
    ("roll", "Roll", "°", "{:.1f}"),
    ("pitch", "Pitch", "°", "{:.1f}"),
    ("yaw", "Yaw", "°", "{:.0f}"),
    ("enlem", "Enlem", "°", "{:.6f}"),
    ("boylam", "Boylam", "°", "{:.6f}"),
    ("batarya_volt", "Gerilim", "V", "{:.2f}"),
]
SUTUN_SAYISI = 3


class TelemetriPaneli(QGroupBox):
    def __init__(self, parent=None):
        super().__init__("Telemetri", parent)
        izgara = QGridLayout(self)
        self.degerler = {}      # anahtar → değer etiketi

        for i, (anahtar, ad, birim, _) in enumerate(SATIRLAR):
            satir, sutun = divmod(i, SUTUN_SAYISI)   # 0→(0,0), 1→(0,1), 2→(0,2), 3→(1,0)...
            baslik = QLabel(f"{ad} ({birim})" if birim else ad)
            baslik.setObjectName("telemetriBaslik")
            deger = QLabel("—")
            deger.setObjectName("telemetriDeger")

            kutu = QVBoxLayout()                     # başlık üstte, değer altta
            kutu.addWidget(baslik)
            kutu.addWidget(deger)
            izgara.addLayout(kutu, satir, sutun)
            self.degerler[anahtar] = deger

        for sutun in range(SUTUN_SAYISI):            # sütunlar eşit genişlesin
            izgara.setColumnStretch(sutun, 1)

    def guncelle(self, veri):
        """TelemetriThread.telemetri sinyaline bağlanır. Ana thread'de çalışır."""
        for anahtar, ad, birim, bicim in SATIRLAR:
            if anahtar not in veri:
                continue
            deger = veri[anahtar]
            if anahtar == "armed":
                metin = "ARMED" if deger else "DISARMED"
            elif bicim:
                metin = bicim.format(deger)
            else:
                metin = str(deger)
            self.degerler[anahtar].setText(metin)

    def temizle(self):
        """Bağlantı kapanınca bütün değerleri '—' yapar."""
        for etiket in self.degerler.values():
            etiket.setText("—")