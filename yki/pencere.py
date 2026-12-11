"""pencere.py: Ana pencere (4. adım: sadece iskelet ve yerleşim)."""
from PySide6.QtWidgets import (QGroupBox, QHBoxLayout, QLabel, QMainWindow,
                               QVBoxLayout, QWidget)


def yer_tutucu(baslik):
    """İçi henüz boş, başlıklı bir kutu. Sonraki adımlarda gerçek panellerle değişecek."""
    kutu = QGroupBox(baslik)
    QVBoxLayout(kutu).addWidget(QLabel(f"{baslik} paneli buraya gelecek"))
    return kutu


class Pencere(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Demo YKİ")
        self.resize(900, 600)
        self.setMinimumSize(640, 480)

        self.baglanti_paneli = yer_tutucu("Bağlantı")
        self.telemetri_paneli = yer_tutucu("Telemetri")
        self.komut_paneli = yer_tutucu("Komutlar")
        self.log_paneli = yer_tutucu("Olay kaydı")

        orta = QHBoxLayout()                               # telemetri ve komutlar yan yana
        orta.addWidget(self.telemetri_paneli, stretch=3)   # genişliğin 3/4'ü
        orta.addWidget(self.komut_paneli, stretch=1)       # genişliğin 1/4'ü

        ana = QVBoxLayout()                                # her şey alt alta
        ana.addWidget(self.baglanti_paneli)                # üstte, yüksekliği sabit
        ana.addLayout(orta, stretch=2)                     # kalan yüksekliğin 2/3'ü
        ana.addWidget(self.log_paneli, stretch=1)          # kalan yüksekliğin 1/3'ü

        kok = QWidget()                                    # QMainWindow ortaya tek widget ister
        kok.setLayout(ana)
        self.setCentralWidget(kok)