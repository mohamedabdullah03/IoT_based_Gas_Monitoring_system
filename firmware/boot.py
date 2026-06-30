"""
boot.py
-------
Runs automatically on every device boot/reset, before main.py.

Responsibilities kept deliberately minimal here:
  - disable the REPL-friendly debug output that MicroPython prints by default
    (optional, commented out below)
  - bring up Wi-Fi early so main.py can assume a (best-effort) connection
  - never raise — a failure here must not brick the device; main.py has its
    own retry/recovery logic for connectivity.
"""

import time

import config
from wifi import WiFiManager

print("=" * 40)
print(config.DEVICE_NAME, "booting...")
print("=" * 40)

# Give the power rail a moment to stabilize before touching radios/sensors.
time.sleep(1)

try:
    wifi = WiFiManager()
    connected = wifi.connect(timeout_s=config.WIFI_CONNECT_TIMEOUT_S)
    if connected:
        print("[boot] Wi-Fi connected:", wifi.ifconfig())
    else:
        print("[boot] Wi-Fi not connected at boot; main.py will keep retrying")
except Exception as exc:  # noqa: BLE001 - boot.py must never crash the device
    print("[boot] Wi-Fi init raised an exception:", exc)

print("[boot] handing off to main.py")
