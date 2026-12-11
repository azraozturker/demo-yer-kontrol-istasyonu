"""log_paneli.py: Olayları saatle yazan kutu."""
from datetime import datetime

from PySide6.QtWidgets import QGroupBox, QPlainTextEdit, QVBoxLayout

EN_FAZLA_SATIR = 500


class LogPaneli(QGroupBox):
    def __init__(self, parent=None):
        super().__init__("Olay kaydı", parent)
        self.kutu = QPlainTextEdit()
        self.kutu.setObjectName("logKutusu")
        self.kutu.setReadOnly(True)                       # kullanıcı yazamaz
        self.kutu.setMaximumBlockCount(EN_FAZLA_SATIR)    # eski satırlar kendiliğinden silinir
        QVBoxLayout(self).addWidget(self.kutu)

    def yaz(self, mesaj):
        """Satırın başına saati ekleyip yazar. En alttaysa kutu kendiliğinden aşağı kayar."""
        saat = datetime.now().strftime("%H:%M:%S")
        self.kutu.appendPlainText(f"[{saat}] {mesaj}")