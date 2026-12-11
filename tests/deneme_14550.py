"""deneme_14550.py: 14550 portundan uçağın heartbeat'i geliyor mu, dener."""
from pymavlink import mavutil

arac = mavutil.mavlink_connection("udp:127.0.0.1:14550")   # 14550 portunu dinlemeye başla
print("14550 dinleniyor, heartbeat bekleniyor...")

kalp = arac.wait_heartbeat(timeout=10)                     # en fazla 10 sn bekle
if kalp is None:
    print("Heartbeat gelmedi. runsim açık mı, MAVProxy'de 'output add 127.0.0.1:14550' yazıldı mı?")
else:
    print("Heartbeat alındı, sistem", arac.target_system)