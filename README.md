# IoT-Based Gas Monitoring System

An end-to-end IoT solution for real-time detection and monitoring of combustible/toxic gases (LPG, propane, methane, smoke, carbon monoxide) using an **MQ2 gas sensor**, a **microcontroller** (ESP8266/ESP32, MicroPython), and the **Blynk IoT dashboard** for remote visualization and alerting.

The system continuously samples the MQ2 sensor, raises local alarms (buzzer + LED) when gas concentration crosses a configurable threshold, optionally shows live readings on an OLED display, and pushes telemetry/alerts to the Blynk cloud dashboard and/or a Wi-Fi push notification channel so the condition can be monitored from anywhere.

---

## Features

- 📡 **Real-time gas concentration monitoring** via MQ2 analog sensor
- 🚨 **Local alarm system** — buzzer + LED triggered above a configurable threshold
- 📶 **Wi-Fi connectivity** with automatic reconnect and connection-loss handling
- 📊 **Remote dashboard** via Blynk (live gauge, alert log, push notifications)
- 🖥️ **Optional OLED display** (SSD1306, I2C) for on-device live readout
- ♻️ **Sensor warm-up handling** and exponential-moving-average smoothing
- 🛡️ **Watchdog-friendly main loop** with structured error handling and auto-recovery
- ⚙️ **Centralized configuration** (`config.py`) — no hardcoded secrets in logic files

---

## Repository Structure

```
IoT-Based-Gas-Monitoring-System/
│
├── README.md
├── LICENSE
├── .gitignore
│
├── firmware/
│   ├── main.py            # Main application loop
│   ├── config.py          # User-editable configuration & secrets
│   ├── wifi.py             # Wi-Fi connection manager
│   ├── mq2_sensor.py       # MQ2 sensor driver & smoothing
│   ├── buzzer.py            # Buzzer alarm driver
│   ├── led.py               # Status/alarm LED driver
│   ├── oled_display.py      # Optional SSD1306 OLED driver wrapper
│   └── boot.py               # Runs on device boot (network init)
│
├── docs/
│   ├── circuit_diagram.md
│   ├── architecture.md
│   └── pin_connection.md
│
├── hardware/
│   └── components.md
│
├── dashboard/
│   └── blynk_setup.md
│
└── images/
    └── (project images)
```

---

## Hardware Required

| Component | Qty | Notes |
|---|---|---|
| ESP8266 (NodeMCU) or ESP32 Dev Board | 1 | ESP32 recommended (more ADC pins, faster) |
| MQ2 Gas Sensor module | 1 | Analog + digital output |
| Active Buzzer | 1 | 5V or 3.3V module |
| LED (Red) + 220Ω resistor | 1 | Alarm indicator |
| SSD1306 OLED 0.96" I2C (optional) | 1 | 128x64, address 0x3C |
| Breadboard + jumper wires | — | |
| Micro-USB cable | 1 | Power + programming |

See [`hardware/components.md`](hardware/components.md) for full specs and [`docs/pin_connection.md`](docs/pin_connection.md) for wiring.

---

## Getting Started

### 1. Flash MicroPython

Flash the latest MicroPython firmware to your ESP32/ESP8266 using `esptool`:

```bash
pip install esptool
esptool.py --port /dev/ttyUSB0 erase_flash
esptool.py --port /dev/ttyUSB0 --baud 460800 write_flash 0x1000 esp32-firmware.bin
```

### 2. Configure the project

Edit `firmware/config.py` with your Wi-Fi credentials, Blynk auth token, and alarm threshold:

```python
WIFI_SSID = "your-ssid"
WIFI_PASSWORD = "your-password"
BLYNK_AUTH_TOKEN = "your-blynk-token"
GAS_THRESHOLD_PPM = 300
```

> **Never commit real secrets.** `config.py` is listed in `.gitignore`'s recommended pattern — copy `config.py` to `config.py.local` for personal secrets, or use environment-style overrides in CI.

### 3. Upload files to the device

Using `ampy` or `rshell`:

```bash
pip install adafruit-ampy
ampy --port /dev/ttyUSB0 put firmware/boot.py boot.py
ampy --port /dev/ttyUSB0 put firmware/main.py main.py
ampy --port /dev/ttyUSB0 put firmware/config.py config.py
ampy --port /dev/ttyUSB0 put firmware/wifi.py wifi.py
ampy --port /dev/ttyUSB0 put firmware/mq2_sensor.py mq2_sensor.py
ampy --port /dev/ttyUSB0 put firmware/buzzer.py buzzer.py
ampy --port /dev/ttyUSB0 put firmware/led.py led.py
ampy --port /dev/ttyUSB0 put firmware/oled_display.py oled_display.py
```

### 4. Reset the board

The device will boot, connect to Wi-Fi, connect to Blynk, and begin monitoring automatically.

---

## Dashboard Setup

See [`dashboard/blynk_setup.md`](dashboard/blynk_setup.md) for step-by-step Blynk app/web configuration, including virtual pin mapping and notification setup.

---

## Architecture

See [`docs/architecture.md`](docs/architecture.md) for the full system architecture and data flow diagram.

---

## License

This project is licensed under the MIT License — see [`LICENSE`](LICENSE) for details.

## Contributing

Issues and pull requests are welcome. Please open an issue first to discuss significant changes.
