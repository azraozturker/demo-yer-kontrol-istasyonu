"""test_baglanti.py: baglanti.py'yi arayüz olmadan dener.

Çalıştırma (proje klasöründe): python3 tests/test_baglanti.py
Başka adres için:               python3 tests/test_baglanti.py udp:127.0.0.1:14551
"""
import sys
from pathlib import Path

# Proje klasörünü Python'un arama yoluna ekle, böylece "yki" paketi bulunur
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from yki.baglanti import BaglantiHatasi, MavlinkBaglanti  # noqa: E402

ADRES = sys.argv[1] if len(sys.argv) > 1 else "udp:127.0.0.1:14550"
ILGILI = ("HEARTBEAT", "ATTITUDE", "GLOBAL_POSITION_INT", "VFR_HUD", "SYS_STATUS")

bag = MavlinkBaglanti()
try:
    sistem = bag.baglan(ADRES, zaman_asimi=10)
except BaglantiHatasi as hata:
    print("Bağlanamadı:", hata)
    sys.exit(1)

print("Bağlandı, sistem", sistem)
print("Modlar:", ", ".join(bag.mod_listesi()))

sayac = 0
while sayac < 10:                       # ilgili türden 10 mesaj yazdır
    msg = bag.mesaj_oku(zaman_asimi=1.0)
    if msg is not None and msg.get_type() in ILGILI:
        print(msg)
        sayac += 1

bag.kes()
print("Bağlantı kapatıldı. bagli_mi =", bag.bagli_mi)