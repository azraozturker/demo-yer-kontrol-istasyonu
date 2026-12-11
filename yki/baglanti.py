"""baglanti.py: Qt'den bağımsız MAVLink bağlantı sınıfı.

Bu dosya PySide6'yı hiç kullanmaz. Sadece pymavlink ile uçakla konuşur.
Bu sayede ileride arayüz olmadan da (ör. bir uçuş betiğinde) aynen kullanılabilir.
"""
import time

from pymavlink import mavutil

M = mavutil.mavlink


class BaglantiHatasi(Exception):
    """Bağlantı kurulamadığında fırlatılan, anlaşılır mesajlı hata."""


class MavlinkBaglanti:
    """Uçağa bağlanır, mesaj okur, komut gönderir."""

    def __init__(self):
        self._arac = None      # pymavlink bağlantı nesnesi (bağlı değilken None)
        self.sistem = None     # uçağın sistem numarası (genelde 1)
        self.bilesen = None    # uçağın bileşen numarası (otopilot için 1)

    @property
    def bagli_mi(self):
        """Bağlantı açık mı?"""
        return self._arac is not None

    def baglan(self, adres, zaman_asimi=10.0, iptal=None):
        """Adrese bağlanır ve uçaktan ilk heartbeat'i bekler. Uçağın sistem numarasını döndürür.

        iptal: True döndüren bir fonksiyon verilirse bekleme yarıda kesilir
        (arayüz kapanırken programın takılı kalmaması için).
        """
        if self.bagli_mi:
            self.kes()

        try:
            arac = mavutil.mavlink_connection(adres)
        except Exception as hata:
            raise BaglantiHatasi(f"Adres açılamadı: {adres} ({hata})") from hata

        bitis = time.time() + zaman_asimi
        while time.time() < bitis:
            if iptal is not None and iptal():
                arac.close()
                raise BaglantiHatasi("Bağlanma iptal edildi.")
            kalp = arac.recv_match(type="HEARTBEAT", blocking=True, timeout=0.5)
            # Yer istasyonlarının (GCS) heartbeat'ini değil, uçağınkini arıyoruz
            if kalp is not None and kalp.type != M.MAV_TYPE_GCS:
                self._arac = arac
                self.sistem = kalp.get_srcSystem()
                self.bilesen = kalp.get_srcComponent()
                return self.sistem

        arac.close()
        raise BaglantiHatasi(
            f"{zaman_asimi:.0f} sn içinde heartbeat gelmedi. "
            "Simülasyon açık mı, adres doğru mu, MAVProxy'de 14550 çıkışı ekli mi?"
        )

    def kes(self):
        """Bağlantıyı kapatır. Zaten kapalıysa bir şey yapmaz."""
        if self._arac is not None:
            try:
                self._arac.close()
            finally:
                self._arac = None
                self.sistem = None
                self.bilesen = None

    def mesaj_oku(self, zaman_asimi=0.2):
        """Bir MAVLink mesajı döndürür. Süre içinde mesaj gelmezse None döner."""
        if not self.bagli_mi:
            return None
        return self._arac.recv_match(blocking=True, timeout=zaman_asimi)

    def mod_listesi(self):
        """Uçağın desteklediği mod adlarını döndürür (ör. MANUAL, LOITER, RTL)."""
        return list(self._arac.mode_mapping().keys())

    def mod_degistir(self, mod_adi):
        """Uçağın modunu değiştirme komutu gönderir."""
        modlar = self._arac.mode_mapping()
        if mod_adi not in modlar:
            raise ValueError(f"Bilinmeyen mod: {mod_adi}")
        self._komut(M.MAV_CMD_DO_SET_MODE,
                    M.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED, modlar[mod_adi])

    def arm(self, arm_et=True):
        """arm_et=True ise ARM, False ise DISARM komutu gönderir."""
        self._komut(M.MAV_CMD_COMPONENT_ARM_DISARM, 1 if arm_et else 0)

    def _komut(self, komut, *parametreler):
        """COMMAND_LONG gönderir. MAVLink her komutta 7 parametre ister, eksikleri 0 ile doldurur."""
        if not self.bagli_mi:
            raise ValueError("Bağlı değil, komut gönderilemez.")
        p = list(parametreler) + [0] * (7 - len(parametreler))
        self._arac.mav.command_long_send(self.sistem, self.bilesen, komut, 0, *p)