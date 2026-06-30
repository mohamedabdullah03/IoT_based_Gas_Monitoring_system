"""
oled_display.py
----------------
Optional SSD1306 I2C OLED display wrapper for an on-device live readout.

Requires the `ssd1306.py` MicroPython driver to be present on the device
(it is part of the official MicroPython extra drivers and is widely
available — see: https://github.com/micropython/micropython-lib).
If it is not present, this module degrades gracefully to a no-op so the
rest of the firmware keeps working without an OLED attached.
"""

try:
    from machine import Pin, I2C
except ImportError:
    Pin = None
    I2C = None

try:
    import ssd1306
except ImportError:
    ssd1306 = None

import config


def _log(*args):
    if config.DEBUG:
        print("[oled]", *args)


class OLEDDisplay:
    def __init__(self, sda=None, scl=None, addr=None, width=None, height=None):
        self._available = False
        self._oled = None

        if I2C is None or ssd1306 is None:
            _log("ssd1306 driver or I2C unavailable — running headless")
            return

        sda_pin = sda if sda is not None else config.PIN_OLED_SDA
        scl_pin = scl if scl is not None else config.PIN_OLED_SCL
        self._addr = addr if addr is not None else config.OLED_I2C_ADDR
        self._width = width if width is not None else config.OLED_WIDTH
        self._height = height if height is not None else config.OLED_HEIGHT

        try:
            i2c = I2C(0, scl=Pin(scl_pin), sda=Pin(sda_pin), freq=400000)
            devices = i2c.scan()
            if self._addr not in devices:
                _log("no OLED found at 0x{:02X} (devices seen: {})".format(
                    self._addr, [hex(d) for d in devices]))
                return
            self._oled = ssd1306.SSD1306_I2C(self._width, self._height, i2c, addr=self._addr)
            self._available = True
            _log("OLED initialized at 0x{:02X}".format(self._addr))
        except Exception as exc:  # noqa: BLE001 - defensive: display is optional
            _log("OLED init failed:", exc)
            self._available = False

    @property
    def available(self):
        return self._available

    def show_status(self, wifi_connected, gas_ppm, alarm_active, warmup_remaining_s=0):
        if not self._available:
            return
        try:
            self._oled.fill(0)
            self._oled.text("Gas Monitor", 0, 0)
            self._oled.text("-" * 16, 0, 10)

            wifi_line = "WiFi: {}".format("OK" if wifi_connected else "...")
            self._oled.text(wifi_line, 0, 22)

            if warmup_remaining_s > 0:
                self._oled.text("Warming up: {}s".format(warmup_remaining_s), 0, 34)
            else:
                self._oled.text("Gas: {} ".format(gas_ppm), 0, 34)

            status_line = "** ALARM **" if alarm_active else "Status: Normal"
            self._oled.text(status_line, 0, 50)

            self._oled.show()
        except Exception as exc:  # noqa: BLE001 - never let display errors crash main loop
            _log("display update failed:", exc)

    def show_message(self, *lines):
        if not self._available:
            return
        try:
            self._oled.fill(0)
            for i, line in enumerate(lines[:8]):
                self._oled.text(str(line), 0, i * 8)
            self._oled.show()
        except Exception as exc:  # noqa: BLE001
            _log("display message failed:", exc)

    def clear(self):
        if not self._available:
            return
        self._oled.fill(0)
        self._oled.show()
