import time
from dronekit import connect

# F450 は COM3 で Mission Planner が占有しているため、COM3 を直接開くことはできない。
# Mission Planner の MAVLink 転送 (Ctrl+F → "Mavlink" → "UDP Client") で
# このWSLのIP (例: 172.26.115.34) のポート 14550 に送ってもらい、ここで受信する。
# vehicle = connect('127.0.0.1:14551', wait_ready=True, timeout=60)
# vehicle = connect('tcp:10.40.242.238:5762', wait_ready=True, timeout=60)
# wait_ready=True だと全パラメータ(千数百個)のダウンロード完了を待つため、
# 低速なテレメトリ経由では60秒以内に終わらずタイムアウトする。
# このスクリプトで使う項目だけを待つ。
print("Connecting...")
vehicle = connect('udp:0.0.0.0:14550',
                  wait_ready=['gps_0', 'armed', 'mode', 'attitude'],
                  timeout=60)
print("Connected")

while True:
    print ("====================================")
    print ("home_location: %s" % vehicle.home_location )
    print ("heading: %s" % vehicle.heading )
    print ("gimbal: %s" % vehicle.gimbal )
    print ("airspeed: %s" % vehicle.airspeed )
    print ("groundspeed: %s" % vehicle.groundspeed )
    print ("mode: %s" % vehicle.mode )
    print ("armed: %s" % vehicle.armed )
    time.sleep(1)
