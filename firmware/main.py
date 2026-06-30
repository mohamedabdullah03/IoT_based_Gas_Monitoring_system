"""
main.py
-------
Main application loop for the IoT Gas Monitoring System.

Responsibilities:
  - own the sensor warm-up gate
  - sample the MQ2 sensor on a fixed interval
  - drive local alarm outputs (buzzer pattern + LED) with hysteresis
  - update the optional OLED display
  - push telemetry to Blynk on a fixed interval and react to alarm
    state transitions with an immediate push + notification event
  - keep Wi-Fi alive via periodic reconnect checks
  - run forever, never crashing on a single bad sensor read or a single
    failed network request (all I/O is wrapped defensively)
"""

import time

import config
from wifi import WiFiManager
from mq2_sensor import MQ2Sensor
from buzzer import Buzzer
from led import LED
from oled_display import OLEDDisplay
from blynk_client import BlynkClient


def _log(*args):
    if config.DEBUG:
        print("[main]", *args)


def _now_ms():
    try:
        return time.ticks_ms()
    except AttributeError:
        return int(time.time() * 1000)


def _elapsed_ms(start_ms):
    try:
        return time.ticks_diff(_now_ms(), start_ms)
    except AttributeError:
        return _now_ms() - start_ms


class GasMonitor:
    def __init__(self):
        self.wifi = WiFiManager()
        self.sensor = MQ2Sensor()
        self.buzzer = Buzzer()
        self.alarm_led = LED(config.PIN_LED)
        self.display = OLEDDisplay()
        self.blynk = BlynkClient()

        self.threshold = config.GAS_THRESHOLD_PPM
        self.alarm_active = False

        self._last_sensor_read_ms = 0
        self._last_telemetry_push_s = 0
        self._last_heartbeat_s = 0
        self._last_threshold_sync_s = 0

        self._latest_reading = {"ppm": 0, "raw": 0, "digital_alarm": False, "ready": False}

    # -- setup -----------------------------------------------------------

    def start(self):
        _log("starting", config.DEVICE_NAME)
        self.wifi.connect()
        self.display.show_message(config.DEVICE_NAME, "Booting...", "Sensor warming up")

    # -- alarm logic -------------------------------------------------------

    def _evaluate_alarm(self, ppm):
        """Apply threshold + hysteresis to decide alarm state transitions."""
        was_active = self.alarm_active

        if not self.alarm_active and ppm >= self.threshold:
            self.alarm_active = True
        elif self.alarm_active and ppm <= (self.threshold - config.GAS_THRESHOLD_HYSTERESIS):
            self.alarm_active = False

        if self.alarm_active != was_active:
            self._on_alarm_transition(self.alarm_active, ppm)

    def _on_alarm_transition(self, active, ppm):
        if active:
            _log("ALARM TRIGGERED — ppm={} >= threshold={}".format(ppm, self.threshold))
            self.buzzer.start_pattern()
            self.alarm_led.on()
            self._push_alarm_event(True, ppm)
        else:
            _log("alarm cleared — ppm={}".format(ppm))
            self.buzzer.stop_pattern()
            self.alarm_led.off()
            self._push_alarm_event(False, ppm)

    def _push_alarm_event(self, active, ppm):
        if not self.wifi.is_connected():
            return
        try:
            self.blynk.update(config.BLYNK_VPIN_ALARM_STATE, 1 if active else 0)
            message = "Gas level {} ({} ppm)".format(
                "HIGH - alarm triggered" if active else "back to normal", ppm
            )
            self.blynk.update(config.BLYNK_VPIN_EVENT_LOG, message)
            if active:
                self.blynk.log_event("gas_alarm", message)
        except Exception as exc:  # noqa: BLE001
            _log("alarm push failed:", exc)

    # -- periodic tasks ------------------------------------------------------

    def _maybe_read_sensor(self):
        now = _now_ms()
        if _elapsed_ms(self._last_sensor_read_ms) < config.SENSOR_READ_INTERVAL_MS:
            return
        self._last_sensor_read_ms = now

        try:
            reading = self.sensor.read()
        except Exception as exc:  # noqa: BLE001
            _log("sensor read failed:", exc)
            return

        self._latest_reading = reading

        if not reading["ready"]:
            return  # still warming up; skip alarm evaluation

        self._evaluate_alarm(reading["ppm"])

    def _maybe_push_telemetry(self):
        now_s = time.time()
        if now_s - self._last_telemetry_push_s < config.TELEMETRY_PUSH_INTERVAL_S:
            return
        self._last_telemetry_push_s = now_s

        if not self.wifi.is_connected():
            return

        try:
            self.blynk.update(config.BLYNK_VPIN_GAS_PPM, self._latest_reading["ppm"])
        except Exception as exc:  # noqa: BLE001
            _log("telemetry push failed:", exc)

    def _maybe_heartbeat(self):
        now_s = time.time()
        if now_s - self._last_heartbeat_s < config.HEARTBEAT_INTERVAL_S:
            return
        self._last_heartbeat_s = now_s

        if not self.wifi.is_connected():
            return

        try:
            self.blynk.update(
                config.BLYNK_VPIN_EVENT_LOG,
                "heartbeat ok ({}s uptime)".format(int(time.time())),
            )
        except Exception as exc:  # noqa: BLE001
            _log("heartbeat failed:", exc)

    def _maybe_sync_threshold(self):
        """Allow the dashboard to remotely adjust the alarm threshold."""
        now_s = time.time()
        if now_s - self._last_threshold_sync_s < config.TELEMETRY_PUSH_INTERVAL_S * 5:
            return
        self._last_threshold_sync_s = now_s

        if not self.wifi.is_connected():
            return

        try:
            value = self.blynk.get(config.BLYNK_VPIN_THRESHOLD)
            if value not in (None, "", "null"):
                new_threshold = float(value)
                if new_threshold > 0 and new_threshold != self.threshold:
                    _log("threshold updated remotely: {} -> {}".format(self.threshold, new_threshold))
                    self.threshold = new_threshold
        except Exception as exc:  # noqa: BLE001
            _log("threshold sync failed:", exc)

    def _update_display(self):
        try:
            self.display.show_status(
                wifi_connected=self.wifi.is_connected(),
                gas_ppm=self._latest_reading.get("ppm", 0),
                alarm_active=self.alarm_active,
                warmup_remaining_s=self.sensor.warmup_remaining_s(),
            )
        except Exception as exc:  # noqa: BLE001
            _log("display update failed:", exc)

    # -- main loop -----------------------------------------------------------

    def run_forever(self):
        self.start()

        while True:
            try:
                self.wifi.ensure_connected()
                self._maybe_read_sensor()
                self._maybe_push_telemetry()
                self._maybe_heartbeat()
                self._maybe_sync_threshold()
                self._update_display()

                # Non-blocking pattern drivers — must be ticked every loop.
                self.buzzer.tick()
                self.alarm_led.tick()

            except Exception as exc:  # noqa: BLE001 - top-level safety net
                _log("unhandled exception in main loop:", exc)
                # Brief pause to avoid a tight crash-loop if something is
                # persistently broken (e.g. sensor unplugged).
                time.sleep(1)

            time.sleep_ms(50) if hasattr(time, "sleep_ms") else time.sleep(0.05)


def main():
    monitor = GasMonitor()
    monitor.run_forever()


if __name__ == "__main__":
    main()
