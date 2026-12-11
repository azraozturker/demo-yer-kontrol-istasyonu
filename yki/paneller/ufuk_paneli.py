"""ufuk_paneli.py: QPainter ile çizilen yapay ufuk (roll, pitch) ve pusula şeridi (yaw).

Not: Bu widget QPainter ile kendi çizimini yaptığı için renkleri QSS'ten alamaz.
Çizim renkleri bu yüzden aşağıdaki sabitlerde durur. Panelin çerçevesi ise stil.qss'ten gelir.
"""
import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import QGroupBox, QSizePolicy, QVBoxLayout, QWidget

# ---------- Çizim ayarları ----------
GOKYUZU = QColor("#2f7fd1")
TOPRAK = QColor("#8a5a2b")
CIZGI = QColor("#ffffff")
UCAK = QColor("#ffd33d")           # sabit sarı uçak sembolü
SERIT_ARKA = QColor(11, 17, 26, 220)
YAZI_SOLUK = QColor("#8fa3bf")

SERIT_YUKSEKLIK = 28               # üstteki pusula şeridinin yüksekliği (piksel)
PUSULA_DERECE_PIKSEL = 4.0         # şeritte 1 derece kaç piksel
PITCH_GORUNEN = 50                 # ekrana sığan pitch aralığı (toplam derece)
PUSULA_ETIKET = {0: "K", 45: "KD", 90: "D", 135: "DG", 180: "G", 225: "GB", 270: "B", 315: "KB"}
ROLL_ISARETLER = [-60, -45, -30, -20, -10, 0, 10, 20, 30, 45, 60]


class UfukCizimi(QWidget):
    """Sadece çizim yapan widget. Veriyi (roll, pitch, yaw) saklar, ekrana çizer."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._veri = None                       # None = veri yok; (roll, pitch, yaw) = çiz
        self.setMinimumSize(220, 220)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def veri_ayarla(self, roll, pitch, yaw):
        self._veri = (roll, pitch, yaw)
        self.update()                           # "yeniden çiz" iste; paintEvent'i Qt çağırır

    def veri_sil(self):
        self._veri = None
        self.update()

    # ---------- Çizim ----------

    def paintEvent(self, olay):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()

        kenar = QPainterPath()                  # köşeleri yuvarlak kırpma alanı
        kenar.addRoundedRect(QRectF(0, 0, w, h), 8, 8)
        p.setClipPath(kenar)

        if self._veri is None:
            p.fillRect(0, 0, w, h, QColor("#0b111a"))
            p.setPen(YAZI_SOLUK)
            p.setFont(QFont(self.font().family(), 14))
            p.drawText(QRectF(0, 0, w, h), Qt.AlignmentFlag.AlignCenter, "Veri yok")
            return

        roll, pitch, yaw = self._veri
        cx = w / 2
        cy = SERIT_YUKSEKLIK + (h - SERIT_YUKSEKLIK) / 2     # ufuğun merkezi (şeridin altında)

        self._ufuk_ciz(p, w, h, cx, cy, roll, pitch)
        self._roll_olcegi_ciz(p, w, h, cx, cy, roll)
        self._ucak_ciz(p, cx, cy)
        self._pusula_ciz(p, w, yaw)

    def _ufuk_ciz(self, p, w, h, cx, cy, roll, pitch):
        """Gökyüzü + toprak + pitch merdiveni. Hepsi birlikte döner ve kayar."""
        ppd = (h - SERIT_YUKSEKLIK) / PITCH_GORUNEN         # 1 derece pitch kaç piksel
        buyuk = math.hypot(w, h) * 2                        # döndürünce köşe boşluğu kalmasın

        p.save()
        p.translate(cx, cy)                                 # orijini ekranın ortasına al
        p.rotate(-roll)                                     # sağa yatınca ufuk sola döner
        p.translate(0, pitch * ppd)                         # burun yukarıysa ufuk aşağı kayar

        p.fillRect(QRectF(-buyuk, -buyuk, 2 * buyuk, buyuk), GOKYUZU)
        p.fillRect(QRectF(-buyuk, 0, 2 * buyuk, buyuk), TOPRAK)
        p.setPen(QPen(CIZGI, 2))
        p.drawLine(QPointF(-buyuk, 0), QPointF(buyuk, 0))   # ufuk çizgisi

        p.setFont(QFont(self.font().family(), 9))
        for derece in range(-40, 45, 5):                    # pitch merdiveni
            if derece == 0:
                continue
            y = -derece * ppd                               # yukarı = eksi y
            yari = 30 if derece % 10 == 0 else 14           # 10'lar uzun, 5'ler kısa
            p.setPen(QPen(CIZGI, 1.5))
            p.drawLine(QPointF(-yari, y), QPointF(yari, y))
            if derece % 10 == 0:
                p.drawText(QPointF(yari + 6, y + 4), str(abs(derece)))
                p.drawText(QPointF(-yari - 22, y + 4), str(abs(derece)))
        p.restore()

    def _roll_olcegi_ciz(self, p, w, h, cx, cy, roll):
        """Üstte sabit yay işaretleri + roll açısını gösteren hareketli ok."""
        r = min((h - SERIT_YUKSEKLIK) / 2, w / 2) - 24      # yay yarıçapı (pusula okuna yer kalsın)
        p.save()
        p.translate(cx, cy)
        p.setPen(QPen(CIZGI, 2))
        for aci in ROLL_ISARETLER:
            uzun = 10 if aci % 30 == 0 else 6
            p.save()
            p.rotate(aci)                                   # tepeden aci kadar sağa
            p.drawLine(QPointF(0, -r), QPointF(0, -r - uzun))
            p.restore()

        p.rotate(max(-60, min(60, roll)))                   # ok roll'u izler (60° ile sınırlı)
        ok = QPolygonF([QPointF(0, -r + 1), QPointF(-6, -r + 13), QPointF(6, -r + 13)])
        p.setBrush(CIZGI)
        p.drawPolygon(ok)
        p.restore()

    def _ucak_ciz(self, p, cx, cy):
        """Ortadaki sabit sarı uçak: iki kanat + orta nokta. Ufuk bunun arkasında hareket eder."""
        p.save()
        p.setPen(QPen(UCAK, 5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        for yon in (-1, 1):                                 # sol ve sağ kanat
            p.drawLine(QPointF(cx + yon * 25, cy), QPointF(cx + yon * 70, cy))
            p.drawLine(QPointF(cx + yon * 25, cy), QPointF(cx + yon * 25, cy + 10))
        p.setBrush(UCAK)
        p.drawEllipse(QPointF(cx, cy), 4, 4)
        p.restore()

    def _pusula_ciz(self, p, w, yaw):
        """Üstte kayan şerit. Ortadaki değer uçağın baktığı yön (yaw)."""
        p.save()
        serit = QRectF(0, 0, w, SERIT_YUKSEKLIK)
        p.fillRect(serit, SERIT_ARKA)
        p.setClipRect(serit)                                # şerit dışına taşan çizgiler kesilsin

        cx = w / 2
        yari = cx / PUSULA_DERECE_PIKSEL + 10               # ekrana sığan yarım açı aralığı
        p.setFont(QFont(self.font().family(), 9, QFont.Weight.Bold))
        d = int(math.floor((yaw - yari) / 5)) * 5           # soldaki ilk 5'in katı
        while d <= yaw + yari:
            x = cx + (d - yaw) * PUSULA_DERECE_PIKSEL       # 360→0 geçişinde de süreklidir
            aci = d % 360
            p.setPen(QPen(CIZGI, 1.5))
            if aci in PUSULA_ETIKET or aci % 30 == 0:
                p.drawLine(QPointF(x, SERIT_YUKSEKLIK - 9), QPointF(x, SERIT_YUKSEKLIK))
                metin = PUSULA_ETIKET.get(aci, str(aci))
                p.setPen(UCAK if aci in (0, 90, 180, 270) else CIZGI)
                p.drawText(QRectF(x - 20, 1, 40, 16), Qt.AlignmentFlag.AlignCenter, metin)
            elif aci % 10 == 0:
                p.drawLine(QPointF(x, SERIT_YUKSEKLIK - 6), QPointF(x, SERIT_YUKSEKLIK))
            else:
                p.drawLine(QPointF(x, SERIT_YUKSEKLIK - 3), QPointF(x, SERIT_YUKSEKLIK))
            d += 5
        p.restore()

        # Ortadaki sabit işaretçi: şeridin içinde yaw değeri kutusu, altında aşağı bakan ok
        p.save()
        p.setBrush(UCAK)
        p.setPen(Qt.PenStyle.NoPen)
        p.drawPolygon(QPolygonF([QPointF(cx - 6, SERIT_YUKSEKLIK),
                                 QPointF(cx + 6, SERIT_YUKSEKLIK),
                                 QPointF(cx, SERIT_YUKSEKLIK + 8)]))
        kutu = QRectF(cx - 26, 3, 52, SERIT_YUKSEKLIK - 6)
        p.setBrush(QColor("#0b111a"))
        p.setPen(QPen(UCAK, 1.5))
        p.drawRoundedRect(kutu, 4, 4)                       # kayan çizgilerin üstünü örter
        p.setPen(CIZGI)
        p.setFont(QFont(self.font().family(), 10, QFont.Weight.Bold))
        p.drawText(kutu, Qt.AlignmentFlag.AlignCenter, f"{yaw:.0f}°")
        p.restore()


class UfukPaneli(QGroupBox):
    def __init__(self, parent=None):
        super().__init__("Yapay ufuk", parent)
        self.cizim = UfukCizimi()
        QVBoxLayout(self).addWidget(self.cizim)

    def guncelle(self, veri):
        """TelemetriThread.telemetri sinyaline bağlanır. roll/pitch/yaw henüz gelmediyse çizmez."""
        if all(anahtar in veri for anahtar in ("roll", "pitch", "yaw")):
            self.cizim.veri_ayarla(veri["roll"], veri["pitch"], veri["yaw"])

    def temizle(self):
        """Bağlantı kapanınca 'Veri yok' görünsün."""
        self.cizim.veri_sil()
