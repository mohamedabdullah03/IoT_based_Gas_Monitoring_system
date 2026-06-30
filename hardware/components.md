# Hardware Components

## Bill of Materials

| # | Component | Specification | Approx. Cost (USD) | Purpose |
|---|---|---|---|---|
| 1 | ESP32 Dev Board (or ESP8266 NodeMCU) | 32-bit, Wi-Fi, multiple ADC channels | $5–10 | Main controller; runs MicroPython firmware |
| 2 | MQ2 Gas Sensor module | Analog + digital out, onboard comparator + pot | $2–4 | Detects LPG, propane, methane, smoke, CO (combustible gases) |
| 3 | Active Buzzer module | 3.3V/5V, ~85dB | $0.50–1 | Audible local alarm |
| 4 | LED (5mm, red) + 220Ω resistor | Standard through-hole | $0.10 | Visual alarm indicator |
| 5 | SSD1306 OLED display | 0.96", 128×64, I2C, addr 0x3C | $2–4 | Optional live on-device readout |
| 6 | Breadboard (half/full size) | — | $2–3 | Prototyping |
| 7 | Jumper wires (M-M, M-F) | Assorted | $2 | Wiring |
| 8 | Micro-USB / USB-C cable | Data-capable | $2 | Power + programming |
| 9 | 5V power supply (optional) | 1A+, USB or barrel jack | $3–5 | Standalone operation away from a PC |
| 10 | Project enclosure (optional) | Vented plastic box | $3–6 | Final mounting/housing |

**Estimated total: ~$20–35** depending on sourcing and whether the OLED/enclosure are included.

---

## MQ2 Gas Sensor — Detail

- **Detects:** LPG, butane, propane, methane, alcohol, hydrogen, smoke. Less sensitive to pure CO than an MQ-7, but commonly used as a general combustible-gas/smoke detector in hobbyist projects.
- **Operating voltage:** 5V (heater + sensing circuit)
- **Output:** Analog (proportional to concentration) and digital (TTL, comparator-based, threshold set via onboard potentiometer)
- **Preheat time:** 20–60 seconds for stable readings after power-up (handled by `MQ2_WARMUP_SECONDS` in firmware)
- **Calibration:** For approximate threshold-based alarming (this project's default use case), factory calibration is sufficient. For scientific ppm accuracy, a clean-air baseline resistance (Ro) calibration and gas-specific Rs/Ro–ppm curve are required — see the MQ2 datasheet.

## Microcontroller Choice: ESP32 vs ESP8266

| | ESP32 | ESP8266 |
|---|---|---|
| ADC channels | Multiple (ADC1: GPIO32-39) | 1 (A0 only) |
| Usable GPIOs | ~25 | ~9 |
| Clock speed | 240MHz (dual-core) | 80/160MHz (single-core) |
| Wi-Fi + BLE | Both | Wi-Fi only |
| Recommended for this project | ✅ Yes (more headroom for sensor + buzzer + LED + OLED simultaneously) | ⚠️ Workable but pin-constrained |

Default pin assignments in `config.py` target ESP32. See `docs/pin_connection.md` for the ESP8266 alternative mapping.

## Sourcing Notes

- Prefer MQ2 modules that break out both `A0` and `D0` (most do) — `D0` provides a useful hardware-level cross-check independent of the firmware's software threshold.
- Any active buzzer in the 3.3-5V range works; passive (piezo) buzzers requiring a PWM tone signal are **not** directly compatible with this firmware's simple digital on/off driver without modification to `buzzer.py`.
- SSD1306 OLEDs are sold in both 0.91" (128×32) and 0.96" (128×64) variants — update `OLED_HEIGHT` in `config.py` if using the 128×32 version.
