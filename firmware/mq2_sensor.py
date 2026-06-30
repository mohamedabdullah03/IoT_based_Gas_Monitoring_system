"""
mq2_sensor.py
-------------
Driver for the MQ2 combustible-gas/smoke sensor.

Handles:
  - ADC sampling (analog output, ratiometric to supply voltage)
  - optional digital threshold pin (comparator output on most MQ2 modules)
  - sensor warm-up gating (MQ2 needs ~20-60s to stabilize after power-up)
  - exponential moving average smoothing to reduce reading noise
  - conversion of raw ADC counts to a relative "ppm-like" unit

Note: True ppm accuracy requires per-gas calibration curves (Rs/Ro vs ppm,
log-log) using a clean-air baseline resistance (Ro) specific to your unit.
This driver exposes both the raw/smoothed ADC value and a linearly-scaled
approximation suitable for threshold-based alarming, which is sufficient
for most hobbyist/safety-trigger use cases.
"""

import time

try:
    from machine import ADC, Pin
except ImportError:
    ADC = None
    Pin = None

import config


def _log(*args):
    if config.DEBUG:
        print("[mq2]", *args)


class MQ2Sensor:
    def __init__(self, analog_pin=None, digital_pin=None):
        self._analog_pin_num = analog_pin if analog_pin is not None else config.PIN_MQ2_ANALOG
        self._digital_pin_num = digital_pin if digital_pin is not None else config.PIN_MQ2_DIGITAL

        self._adc = None
        self._digital = None
        if ADC is not None:
            self._adc = ADC(Pin(self._analog_pin_num))
            # ESP32 ADC: 0-3.3V range, 12-bit. Widest attenuation for full range.
            if hasattr(self._adc, "atten") and hasattr(ADC, "ATTN_11DB"):
                self._adc.atten(ADC.ATTN_11DB)
            if hasattr(self._adc, "width") and hasattr(ADC, "WIDTH_12BIT"):
                self._adc.width(ADC.WIDTH_12BIT)

        if Pin is not None and self._digital_pin_num is not None:
            self._digital = Pin(self._digital_pin_num, Pin.IN)

        self._smoothed_value = None
        self._ready = False
        self._boot_time = time.time()

    # -- warm-up -----------------------------------------------------------

    def warmup_remaining_s(self):
        elapsed = time.time() - self._boot_time
        remaining = config.MQ2_WARMUP_SECONDS - elapsed
        return max(0, int(remaining))

    def is_ready(self):
        if self._ready:
            return True
        if self.warmup_remaining_s() == 0:
            self._ready = True
            _log("sensor warm-up complete")
        return self._ready

    # -- raw sampling --------------------------------------------------------

    def read_raw(self):
        """Return the raw ADC count (0..MQ2_ADC_MAX)."""
        if self._adc is None:
            return 0
        try:
            return self._adc.read()
        except AttributeError:
            # Some ports expose read_u16() instead of read()
            return self._adc.read_u16() >> 4  # scale 16-bit down to ~12-bit

    def read_digital_alarm(self):
        """Return True if the module's onboard comparator flags high gas level."""
        if self._digital is None:
            return False
        # Most MQ2 breakout boards pull this LOW when gas exceeds the
        # potentiometer-set threshold.
        return self._digital.value() == 0

    # -- smoothed / scaled readings -----------------------------------------

    def read_smoothed(self):
        """Return an exponentially-smoothed raw ADC value."""
        raw = self.read_raw()
        if self._smoothed_value is None:
            self._smoothed_value = raw
        else:
            alpha = config.MQ2_SMOOTHING_ALPHA
            self._smoothed_value = (alpha * raw) + ((1 - alpha) * self._smoothed_value)
        return self._smoothed_value

    def read_ppm(self):
        """
        Return a relative "ppm-like" reading derived from the smoothed ADC
        value. Suitable for threshold comparisons; not a calibrated
        scientific ppm measurement.
        """
        smoothed = self.read_smoothed()
        normalized = (smoothed / config.MQ2_ADC_MAX) * 100.0
        return round(normalized * config.MQ2_PPM_SCALE_FACTOR, 2)

    def read(self):
        """
        Convenience method returning a dict snapshot of the sensor state,
        ready to be logged or pushed to the dashboard.
        """
        return {
            "raw": self.read_raw(),
            "smoothed": round(self._smoothed_value, 2) if self._smoothed_value is not None else None,
            "ppm": self.read_ppm(),
            "digital_alarm": self.read_digital_alarm(),
            "ready": self.is_ready(),
        }
