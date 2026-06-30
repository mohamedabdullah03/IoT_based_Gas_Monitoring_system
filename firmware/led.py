"""
led.py
------
Driver for the status/alarm LED.

Two modes:
  - solid on/off, used for a simple "alarm active" indicator
  - blink pattern, driven non-blockingly via tick(), useful for a
    "Wi-Fi connecting" or "warming up" heartbeat indicator
"""

import time

try:
    from machine import Pin
except ImportError:
    Pin = None


class LED:
    def __init__(self, pin, active_high=True):
        self._pin = Pin(pin, Pin.OUT) if Pin is not None else None
        self._active_high = active_high
        self._state = False
        self._blinking = False
        self._blink_interval_ms = 500
        self._last_toggle_ms = 0

    def _set(self, on: bool):
        self._state = on
        if self._pin is not None:
            level = on if self._active_high else not on
            self._pin.value(1 if level else 0)

    def on(self):
        self._blinking = False
        self._set(True)

    def off(self):
        self._blinking = False
        self._set(False)

    def toggle(self):
        self._set(not self._state)

    def start_blink(self, interval_ms=500):
        self._blinking = True
        self._blink_interval_ms = interval_ms
        self._last_toggle_ms = self._now_ms()

    def stop_blink(self):
        self._blinking = False

    def tick(self):
        if not self._blinking:
            return
        now = self._now_ms()
        if now - self._last_toggle_ms >= self._blink_interval_ms:
            self.toggle()
            self._last_toggle_ms = now

    @staticmethod
    def _now_ms():
        try:
            return time.ticks_ms()
        except AttributeError:
            return int(time.time() * 1000)

    @property
    def is_on(self):
        return self._state
