"""harita_paneli.py: Leaflet haritasını programın içine gömer ve uçağın konumunu gönderir."""
from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtWebEngineCore import QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QGroupBox, QVBoxLayout

HTML_DOSYASI = Path(__file__).resolve().parent.parent / "harita" / "harita.html"


class HaritaPaneli(QGroupBox):
    def __init__(self, parent=None):
        super().__init__("Harita", parent)
        self.hazir = False                         # sayfa yüklenene kadar JS çağırma

        self.gorunum = QWebEngineView()
        ayarlar = self.gorunum.settings()
        # Yerel HTML dosyası internetten Leaflet ve uydu karolarını çekebilsin
        ayarlar.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
        self.gorunum.loadFinished.connect(self._yuklendi)
        self.gorunum.load(QUrl.fromLocalFile(str(HTML_DOSYASI)))

        duzen = QVBoxLayout(self)
        duzen.setContentsMargins(4, 8, 4, 4)
        duzen.addWidget(self.gorunum)

    def _yuklendi(self, basarili):
        self.hazir = basarili

    def guncelle(self, veri):
        """Telemetri sinyaline bağlanır. Konum varsa haritadaki uçağı taşır."""
        if not self.hazir or "enlem" not in veri or "boylam" not in veri:
            return
        enlem, boylam = veri["enlem"], veri["boylam"]
        if enlem == 0 and boylam == 0:             # GPS henüz konum bulmadı
            return
        yon = veri.get("yaw", 0.0)
        irtifa = veri.get("irtifa", 0.0)
        self.gorunum.page().runJavaScript(
            f"ucakGuncelle({enlem:.7f}, {boylam:.7f}, {yon:.1f}, {irtifa:.1f});")

    def temizle(self):
        if self.hazir:
            self.gorunum.page().runJavaScript("izTemizle();")