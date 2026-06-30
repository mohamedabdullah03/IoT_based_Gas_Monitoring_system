# Circuit Diagram

A textual/ASCII schematic is provided below for quick reference. For a polished visual diagram, drop a rendered image (e.g. from Fritzing or KiCad) into `images/` and link it here.

## ASCII Schematic (ESP32 default wiring)

```
                                   ESP32 Dev Board
                              ┌───────────────────────┐
                              │                         │
                  5V ─────────┤ VIN                      │
                              │                         │
        ┌─────────────┐      │                         │
        │   MQ2 Sensor  │      │                         │
        │             │      │                         │
        │ VCC ────────┼──────┤ 5V                       │
        │ GND ────────┼──────┤ GND                       │
        │ A0  ────────┼──────┤ GPIO34 (ADC1_CH6)          │
        │ D0  ────────┼──────┤ GPIO32                     │
        └─────────────┘      │                         │
                              │                         │
        ┌─────────────┐      │                         │
        │   Buzzer (+)  ┼──────┤ GPIO25                     │
        │   Buzzer (−)  ┼──────┤ GND                       │
        └─────────────┘      │                         │
                              │                         │
                 220Ω         │                         │
        LED(+) ───/\/\/──────┤ GPIO26                     │
        LED(−) ─────────────┤ GND                       │
                              │                         │
        ┌─────────────┐      │                         │
        │  SSD1306 OLED │      │                         │
        │ VCC ────────┼──────┤ 3V3                       │
        │ GND ────────┼──────┤ GND                       │
        │ SDA ────────┼──────┤ GPIO21                     │
        │ SCL ────────┼──────┤ GPIO22                     │
        └─────────────┘      │                         │
                              └───────────────────────┘
```

## Notes

- The MQ2 module's onboard potentiometer sets the **digital** (`D0`) comparator threshold independently of the software threshold in `config.py`. The firmware primarily relies on the **analog** reading for alarm logic; `D0` is exposed as an auxiliary cross-check (`read_digital_alarm()` in `mq2_sensor.py`).
- Keep sensor and buzzer wiring short and away from the OLED's I2C lines to minimize noise on the data bus.
- Mount the MQ2 sensor with its sensing mesh exposed to open air, away from the board's own heat sources (regulators, ESP32 in heavy Wi-Fi use), since the heating element is itself a heat source. Do not enclose it in a sealed case.
- Suggested enclosure: vented project box with the MQ2 sensor head protruding through a ventilation grille; OLED and LED visible through a front cutout.

## Adding a Rendered Diagram

If you create a Fritzing/KiCad/EasyEDA schematic image, save it as `images/circuit_diagram.png` and reference it here:

```markdown
![Circuit Diagram](../images/circuit_diagram.png)
```
