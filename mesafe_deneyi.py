import csv
import math
import time
from datetime import datetime
from pathlib import Path

import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import JointState
from gazebo_msgs.msg import ModelStates
from geometry_msgs.msg import Twist


class Deney(Node):
    def __init__(self):
        super().__init__("mesafe_deneyi")
        self.set_parameters([Parameter("use_sim_time", value=True)])
        self.teker = None
        self.govde = None
        self.teker_zamani = None
        self.govde_zamani = None

        self.pub = self.create_publisher(Twist, "/cmd_vel", 10)
        self.create_subscription(
            JointState, "/joint_states",
            self.teker_al, qos_profile_sensor_data)
        self.create_subscription(
            ModelStates, "/gazebo/model_states",
            self.govde_al, qos_profile_sensor_data)

    def sim_zamani(self):
        return self.get_clock().now().nanoseconds / 1e9

    def teker_al(self, msg):
        acilar = dict(zip(msg.name, msg.position))
        if not all(k in acilar for k in
                   ("wheel_left_joint", "wheel_right_joint")):
            return
        self.teker = (acilar["wheel_left_joint"],
                      acilar["wheel_right_joint"])
        self.teker_zamani = time.monotonic()

    def govde_al(self, msg):
        if "burger_kaygan" not in msg.name:
            return
        i = msg.name.index("burger_kaygan")
        p = msg.pose[i].position
        v = msg.twist[i].linear
        self.govde = (p.x, p.y, math.hypot(v.x, v.y))
        self.govde_zamani = time.monotonic()

    def veri_taze(self):
        simdi = time.monotonic()
        return (
            self.teker is not None and self.govde is not None
            and simdi - self.teker_zamani < 1.0
            and simdi - self.govde_zamani < 1.0
        )


rclpy.init()
node = Deney()
dosya = None

try:
    print("Sensörler ve simülasyon saati bekleniyor...")
    bekleme_sonu = time.monotonic() + 15.0
    while not (node.veri_taze() and node.sim_zamani() > 0
               and node.pub.get_subscription_count() > 0):
        rclpy.spin_once(node, timeout_sec=0.05)
        if time.monotonic() > bekleme_sonu:
            raise RuntimeError("Gerekli veriler veya hız abonesi bulunamadı.")

    # Robotun yerleşmesi için 2 simülasyon saniyesi sıfır hız gönder.
    basla = node.sim_zamani()
    duvar_sonu = time.monotonic() + 15.0
    while node.sim_zamani() - basla < 2.0:
        node.pub.publish(Twist())
        rclpy.spin_once(node, timeout_sec=0.02)
        if time.monotonic() > duvar_sonu:
            raise RuntimeError("Simülasyon ilerlemiyor.")

    if not node.veri_taze():
        raise RuntimeError("Başlangıçta veri akışı kesildi.")

    ilk_sol, ilk_sag = node.teker
    ilk_x, ilk_y, _ = node.govde
    t0 = node.sim_zamani()

    yol = Path.home() / "ika_patinaj_deneyi" / (
        "kaygan_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".csv"
    )
    dosya = yol.open("w", newline="")
    csv_yaz = csv.writer(dosya)
    csv_yaz.writerow([
        "sim_s", "komut_m_s", "teker_m",
        "gercek_yer_degistirme_m", "fark_m", "govde_hizi_m_s"
    ])

    print("Deney başladı: 5 s sürüş + 3 s durma gözlemi.")
    son_komut = -1.0
    son_kayit = -1.0
    son_ekran = -1.0
    son_saat = t0
    saat_ilerleme = time.monotonic()

    while rclpy.ok():
        rclpy.spin_once(node, timeout_sec=0.01)
        simdi = node.sim_zamani()
        t = simdi - t0

        if simdi > son_saat:
            son_saat = simdi
            saat_ilerleme = time.monotonic()
        elif time.monotonic() - saat_ilerleme > 3.0:
            raise RuntimeError("Simülasyon saati durdu.")

        if t < 0:
            raise RuntimeError("Simülasyon saati sıfırlandı.")
        if not node.veri_taze():
            raise RuntimeError("Ölçüm verisi kesildi.")

        hiz = 0.1 if t < 5.0 else 0.0
        if t - son_komut >= 0.05:
            komut = Twist()
            komut.linear.x = hiz
            node.pub.publish(komut)
            son_komut = t

        sol, sag = node.teker
        x, y, govde_hizi = node.govde
        teker = 0.033 * ((sol - ilk_sol) + (sag - ilk_sag)) / 2
        gercek = math.hypot(x - ilk_x, y - ilk_y)
        fark = teker - gercek

        if t - son_kayit >= 0.05:
            csv_yaz.writerow([t, hiz, teker, gercek, fark, govde_hizi])
            son_kayit = t

        if t - son_ekran >= 1.0:
            print(f"{t:4.1f} s | Tekerlek: {teker:.4f} m | "
                  f"Gerçek: {gercek:.4f} m | Fark: {fark:.4f} m")
            son_ekran = t

        if t >= 8.0:
            print(f"\nSONUÇ: Tekerlek={teker:.4f} m, "
                  f"Gerçek={gercek:.4f} m, Fark={fark:.4f} m")
            print(f"Son gövde hızı: {govde_hizi:.4f} m/s")
            print("CSV kaydedildi:", yol)
            break

except KeyboardInterrupt:
    print("Deney kullanıcı tarafından durduruldu.")
except Exception as hata:
    print("Deney tamamlanamadı:", hata)
finally:
    for _ in range(10):
        node.pub.publish(Twist())
        time.sleep(0.05)
    if dosya:
        dosya.close()
    node.destroy_node()
    rclpy.shutdown()
