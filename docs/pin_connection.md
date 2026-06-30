# Pin Connection Guide

Default pin assignments are defined in `firmware/config.py`. Two reference wiring tables are provided below — pick the one matching your board. Adjust `config.py` if you wire to different GPIOs.

## ESP32 Dev Board (recommended — default in `config.py`)

| Component | Component Pin | ESP32 GPIO | Notes |
|---|---|---|---|
| MQ2 Sensor | VCC | 5V (VIN) | MQ2 heater requires 5V |
| MQ2 Sensor | GND | GND | |
| MQ2 Sensor | A0 (analog out) | GPIO 34 | ADC1_CH6, input-only pin |
| MQ2 Sensor | D0 (digital out) | GPIO 32 | optional, comparator threshold output |
| Buzzer | + (signal) | GPIO 25 | active buzzer module |
| Buzzer | GND | GND | |
| LED | Anode (+, via 220Ω resistor) | GPIO 26 | |
| LED | Cathode (−) | GND | |
| OLED (SSD1306) | VCC | 3.3V | |
| OLED (SSD1306) | GND | GND | |
| OLED (SSD1306) | SDA | GPIO 21 | I2C data |
| OLED (SSD1306) | SCL | GPIO 22 | I2C clock |

> ESP32 ADC1 pins (32-39) are usable with Wi-Fi active; ADC2 pins are not. GPIO 34 is ADC1 and input-only (no internal pull-up/down, no output capability) — correct for an analog sensor input.

## ESP8266 (NodeMCU) — alternative

ESP8266 has a single analog input (`A0`, 0-1.0V range with onboard NodeMCU divider to ~3.3V) and far fewer usable GPIOs. Update `config.py` accordingly:

```python
PIN_MQ2_ANALOG = 0      # NodeMCU "A0" — handled specially, see note below
PIN_MQ2_DIGITAL = 5     # D1
PIN_BUZZER = 4          # D2
PIN_LED = 14            # D5
PIN_OLED_SDA = 2        # D4
PIN_OLED_SCL = 0        # D3
MQ2_ADC_MAX = 1023      # ESP8266 ADC is 10-bit
```

| Component | Component Pin | NodeMCU Pin | GPIO |
|---|---|---|---|
| MQ2 Sensor | VCC | VIN (5V) | — |
| MQ2 Sensor | GND | GND | — |
| MQ2 Sensor | A0 | A0 | ADC0 (0-1.0V) |
| MQ2 Sensor | D0 | D1 | GPIO5 |
| Buzzer | + | D2 | GPIO4 |
| Buzzer | GND | GND | — |
| LED | Anode (+, via resistor) | D5 | GPIO14 |
| LED | Cathode (−) | GND | — |
| OLED | VCC | 3V3 | — |
| OLED | GND | GND | — |
| OLED | SDA | D4 | GPIO2 |
| OLED | SCL | D3 | GPIO0 |

> ⚠️ On MicroPython for ESP8266, `machine.ADC(0)` always refers to the single `A0` pin — the `PIN_MQ2_ANALOG` value isn't a GPIO number, it's a placeholder. No code changes are needed beyond setting `MQ2_ADC_MAX = 1023`; `mq2_sensor.py` works as-is since `ADC(Pin(0))`-style construction still resolves correctly on most ports, but consult your specific MicroPython port's `ADC` docs if you hit an exception on init.

## Power Notes

- The MQ2 heating element draws ~150mA at 5V; do **not** power it directly from the microcontroller's 3.3V regulator. Use the board's VIN/5V rail or an external 5V supply with a shared ground.
- An active buzzer can draw 20-30mA; driving it directly from a GPIO is fine, but for piezo/passive buzzers needing higher current, use a transistor driver stage.
- Always share a common ground between the microcontroller, sensor module, buzzer, and OLED.

See [`circuit_diagram.md`](circuit_diagram.md) for a visual schematic and [`hardware/components.md`](../hardware/components.md) for full component specifications.
