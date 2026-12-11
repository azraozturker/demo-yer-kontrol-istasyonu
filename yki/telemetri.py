"""telemetri.py: MAVLink mesajlarını ayrı bir thread'de okuyup arayüze sinyalle gönderir.

Kural: Bu dosyadaki kod hiçbir widget'a dokunmaz. Arayüzle sadece sinyallerle konuşur.
"""
import math
import time

from PySide6.QtCore import QMutex, QMutexLocker, QThread, Signal
from pymavlink import mavutil

from .baglanti import BaglantiHatasi, MavlinkBaglanti

M = mavutil.mavlink
KOPMA_SURESI = 3.0     # sn: bu kadar süre heartbeat gelmezse "koptu" sayılır
YAYIN_ARALIGI = 0.1    # sn: arayüze en fazla saniyede 10 kez veri gönder
ACK_SONUC = {0: "KABUL", 1: "GEÇİCİ RED", 2: "RED", 3: "DESTEKLENMİYOR", 4: "BAŞARISIZ", 5: "SÜRÜYOR"}


class TelemetriThread(QThread):
    durum = Signal(str)        # "baglaniyor", "bagli", "koptu", "hata", "kapali"
    telemetri = Signal(dict)   # {"irtifa": 50.2, "roll": 1.3, "mod": "LOITER", ...}
    olay = Signal(str)         # log kutusuna yazılacak cümleler

    def __init__(self, adres, parent=None):
        super().__init__(parent)
        self.adres = adres
        self._calisiyor = True
        self._kilit = QMutex()     # komut kutusunu iki thread aynı anda kullanmasın
        self._komutlar = []

    # ---------- Ana thread'den çağrılan metotlar ----------

    def komut_ekle(self, tur, deger):
        """Arayüzden gelen komutu kutuya atar. tur: "mod" veya "arm"."""
        with QMutexLocker(self._kilit):
            self._komutlar.append((tur, deger))

    def durdur(self):
        """Thread'e "dur" der. Döngü en geç 0,5 sn içinde biter."""
        self._calisiyor = False

    # ---------- Arka plan thread'inde çalışan kısım ----------

    def run(self):
        bag = MavlinkBaglanti()
        self.durum.emit("baglaniyor")
        try:
            sistem = bag.baglan(self.adres, zaman_asimi=10,
                                iptal=lambda: not self._calisiyor)
        except BaglantiHatasi as hata:
            self.olay.emit(f"Bağlanamadı: {hata}")
            self.durum.emit("hata")
            return

        self.olay.emit(f"Bağlandı: {self.adres} (sistem {sistem})")
        self.durum.emit("bagli")

        veri = {}                  # uçağın son bilinen durumu
        son_kalp = time.time()     # son heartbeat zamanı
        son_yayin = 0.0            # son telemetri sinyali zamanı
        kopuk = False
        try:
            while self._calisiyor:
                self._komutlari_gonder(bag)

                msg = bag.mesaj_oku(zaman_asimi=0.2)
                if msg is not None and self._isle(msg, veri, bag.sistem):
                    son_kalp = time.time()
                    if kopuk:
                        kopuk = False
                        self.olay.emit("Bağlantı geri geldi.")
                        self.durum.emit("bagli")

                simdi = time.time()
                if not kopuk and simdi - son_kalp > KOPMA_SURESI:
                    kopuk = True
                    self.olay.emit(f"{KOPMA_SURESI:.0f} sn'dir heartbeat yok, bağlantı koptu.")
                    self.durum.emit("koptu")

                if veri and simdi - son_yayin >= YAYIN_ARALIGI:
                    self.telemetri.emit(dict(veri))   # kopyasını gönder
                    son_yayin = simdi
        except Exception as hata:                     # beklenmeyen hata: thread çökmesin
            self.olay.emit(f"Beklenmeyen hata: {hata}")
        finally:
            bag.kes()
            self.olay.emit("Bağlantı kapatıldı.")
            self.durum.emit("kapali")

    def _komutlari_gonder(self, bag):
        with QMutexLocker(self._kilit):
            bekleyen, self._komutlar = self._komutlar, []   # kutuyu al, yerine boş kutu koy
        for tur, deger in bekleyen:
            try:
                if tur == "mod":
                    bag.mod_degistir(deger)
                elif tur == "arm":
                    bag.arm(deger)
            except ValueError as hata:
                self.olay.emit(f"Komut gönderilemedi: {hata}")

    def _isle(self, msg, veri, sistem):
        """Mesajı veri sözlüğüne işler. Uçağın heartbeat'i ise True döndürür."""
        tur = msg.get_type()

        if tur == "HEARTBEAT":
            if msg.get_srcSystem() != sistem or msg.type == M.MAV_TYPE_GCS:
                return False
            mod = mavutil.mode_string_v10(msg)
            armed = bool(msg.base_mode & M.MAV_MODE_FLAG_SAFETY_ARMED)
            if veri.get("mod") != mod:
                self.olay.emit(f"Mod: {mod}" if "mod" not in veri
                               else f"Mod değişti: {veri['mod']} → {mod}")
                veri["mod"] = mod
            if veri.get("armed") != armed:
                if "armed" in veri:
                    self.olay.emit("ARM edildi." if armed else "DISARM edildi.")
                veri["armed"] = armed
            return True

        if tur == "ATTITUDE":                        # radyan → derece
            veri["roll"] = math.degrees(msg.roll)
            veri["pitch"] = math.degrees(msg.pitch)
            veri["yaw"] = math.degrees(msg.yaw) % 360
        elif tur == "GLOBAL_POSITION_INT":           # 1e7 ile çarpılmış derece, mm
            veri["enlem"] = msg.lat / 1e7
            veri["boylam"] = msg.lon / 1e7
            veri["irtifa"] = msg.relative_alt / 1000
        elif tur == "VFR_HUD":
            veri["hava_hizi"] = msg.airspeed
            veri["yer_hizi"] = msg.groundspeed
        elif tur == "SYS_STATUS":
            if msg.battery_remaining >= 0:           # -1 = bilinmiyor
                veri["batarya_yuzde"] = msg.battery_remaining
            if msg.voltage_battery != 65535:         # 65535 = bilinmiyor, değer mV
                veri["batarya_volt"] = msg.voltage_battery / 1000
        elif tur == "STATUSTEXT":
            self.olay.emit(f"[otopilot] {msg.text}")
        elif tur == "COMMAND_ACK":
            komutlar = M.enums["MAV_CMD"]
            ad = komutlar[msg.command].name if msg.command in komutlar else str(msg.command)
            ad = ad.replace("MAV_CMD_", "")
            self.olay.emit(f"[ACK] {ad}: {ACK_SONUC.get(msg.result, msg.result)}")
        return False