"""
buzzer.py
---------
Driver for the alarm buzzer. Supports both simple on/off control and a
non-blocking timed beep pattern that can be "ticked" from the main loop
without using time.sleep() (so it never blocks sensor reads or Wi-Fi
servicing).
"""

import time

try:
    from machine import Pin
except ImportError:
    Pin = None

import config


class Buzzer:
    def __init__(self, pin=None, pattern_ms=None):
        pin_num = pin if pin is not None else config.PIN_BUZZER
        self._pin = Pin(pin_num, Pin.OUT) if Pin is not None else None
        self._pattern_on_ms, self._pattern_off_ms = pattern_ms or config.ALARM_BUZZER_PATTERN_MS

        self._active = False          # alarm armed (pattern should be playing)
        self._state = False           # current physical pin state (on/off)
        self._last_toggle_ms = 0

    def _set(self, on: bool):
        self._state = on
        if self._pin is not None:
            self._pin.value(1 if on else 0)

    def on(self):
        """Continuous tone (no pattern)."""
        self._active = False
        self._set(True)

    def off(self):
        """Silence the buzzer and disarm any pattern."""
        self._active = False
        self._set(False)

    def start_pattern(self):
        """Arm the non-blocking beep pattern; call tick() repeatedly to drive it."""
        self._active = True
        self._last_toggle_ms = self._now_ms()
        self._set(True)

    def stop_pattern(self):
        self.off()

    def tick(self):
        """
        Must be called frequently (e.g. every main-loop iteration) while a
        pattern is active. Advances the on/off cycle based on elapsed time.
        """
        if not self._active:
            return

        now = self._now_ms()
        elapsed = now - self._last_toggle_ms
        threshold = self._pattern_on_ms if self._state else self._pattern_off_ms

        if elapsed >= threshold:
            self._set(not self._state)
            self._last_toggle_ms = now

    @staticmethod
    def _now_ms():
        try:
            return time.ticks_ms()
        except AttributeError:
            return int(time.time() * 1000)

    @property
    def is_active(self):
        return self._active
