"""
config.py
---------
Centralized configuration for the IoT Gas Monitoring System.

Edit the values below before flashing to your device. Do NOT commit
real Wi-Fi/Blynk credentials to a public repository — copy this file
to `config.py.local`, fill in secrets, and load that instead, or use
a `.gitignore`-excluded secrets file.
"""

# ---------------------------------------------------------------------------
# Wi-Fi
# ---------------------------------------------------------------------------
WIFI_SSID = "your-ssid"
WIFI_PASSWORD = "your-password"
WIFI_CONNECT_TIMEOUT_S = 20          # max seconds to wait for a connection
WIFI_RECONNECT_INTERVAL_S = 10       # seconds between reconnect attempts

# ---------------------------------------------------------------------------
# Blynk Cloud Dashboard
# ---------------------------------------------------------------------------
BLYNK_AUTH_TOKEN = "your-blynk-auth-token"
BLYNK_SERVER = "blynk.cloud"
BLYNK_PORT = 80

# Virtual pin mapping (must match the Blynk app/web dashboard datastreams)
BLYNK_VPIN_GAS_PPM = "V0"            # numeric gauge: raw/derived gas value
BLYNK_VPIN_ALARM_STATE = "V1"        # 0/1: alarm active flag
BLYNK_VPIN_THRESHOLD = "V2"          # numeric: live-editable alarm threshold
BLYNK_VPIN_EVENT_LOG = "V3"          # string: human-readable log line

# ---------------------------------------------------------------------------
# Hardware pin assignments
# (Defaults below target an ESP32 Dev Board. Adjust for ESP8266 — see
#  docs/pin_connection.md for the full mapping table.)
# ---------------------------------------------------------------------------
PIN_MQ2_ANALOG = 34         # ADC1_CH6 on ESP32 (input-only pin)
PIN_MQ2_DIGITAL = 32        # optional digital threshold output from MQ2 module
PIN_BUZZER = 25
PIN_LED = 26
PIN_OLED_SDA = 21
PIN_OLED_SCL = 22
OLED_I2C_ADDR = 0x3C
OLED_WIDTH = 128
OLED_HEIGHT = 64

# ---------------------------------------------------------------------------
# Sensor behavior
# ---------------------------------------------------------------------------
MQ2_WARMUP_SECONDS = 30              # MQ2 needs a burn-in period after power-up
MQ2_ADC_MAX = 4095                   # 12-bit ADC on ESP32 (use 1023 for ESP8266)
MQ2_SMOOTHING_ALPHA = 0.3            # exponential moving average factor (0-1)
SENSOR_READ_INTERVAL_MS = 1000       # how often to sample the sensor

# Approximate conversion from raw ADC reading to a "ppm-like" relative scale.
# MQ2 requires per-gas calibration curves for true ppm accuracy; this linear
# mapping is a practical approximation suitable for threshold-based alarms.
MQ2_PPM_SCALE_FACTOR = 1.0

# ---------------------------------------------------------------------------
# Alarm logic
# ---------------------------------------------------------------------------
GAS_THRESHOLD_PPM = 300              # alarm trip point (relative units)
GAS_THRESHOLD_HYSTERESIS = 20        # must drop below (threshold - hysteresis) to clear
ALARM_BUZZER_PATTERN_MS = (200, 200)  # (on_ms, off_ms) beep pattern while alarmed

# ---------------------------------------------------------------------------
# Cloud push cadence
# ---------------------------------------------------------------------------
TELEMETRY_PUSH_INTERVAL_S = 2        # how often to push readings to Blynk
HEARTBEAT_INTERVAL_S = 30            # keep-alive ping interval

# ---------------------------------------------------------------------------
# Misc
# ---------------------------------------------------------------------------
DEVICE_NAME = "gas-monitor-01"
DEBUG = True                         # verbose print() logging to REPL/UART
