"""
wifi.py
-------
Wi-Fi connection manager for the IoT Gas Monitoring System.

Provides a small wrapper around `network.WLAN` with:
  - blocking connect-with-timeout
  - non-blocking reconnect-on-loss handling for use inside the main loop
  - simple status logging gated by config.DEBUG
"""

import time

try:
    import network
except ImportError:
    network = None  # allows this module to be imported on non-MicroPython hosts for linting

import config


def _log(*args):
    if config.DEBUG:
        print("[wifi]", *args)


class WiFiManager:
    """Manages a single station-mode Wi-Fi connection with auto-reconnect."""

    def __init__(self, ssid=None, password=None):
        self.ssid = ssid or config.WIFI_SSID
        self.password = password or config.WIFI_PASSWORD
        self._wlan = network.WLAN(network.STA_IF) if network else None
        self._last_reconnect_attempt = 0

    def connect(self, timeout_s=None):
        """
        Block until connected or timeout_s elapses.
        Returns True if connected, False otherwise.
        """
        if self._wlan is None:
            _log("network module unavailable (non-MicroPython host); skipping connect")
            return False

        timeout_s = timeout_s or config.WIFI_CONNECT_TIMEOUT_S

        self._wlan.active(True)
        if self._wlan.isconnected():
            _log("already connected:", self._wlan.ifconfig())
            return True

        _log("connecting to SSID '{}'...".format(self.ssid))
        self._wlan.connect(self.ssid, self.password)

        start = time.time()
        while not self._wlan.isconnected():
            if time.time() - start > timeout_s:
                _log("connection timed out after {}s".format(timeout_s))
                return False
            time.sleep(0.5)

        _log("connected! ifconfig:", self._wlan.ifconfig())
        return True

    def is_connected(self):
        if self._wlan is None:
            return False
        return self._wlan.isconnected()

    def ensure_connected(self):
        """
        Non-blocking-ish check intended to be called periodically from the
        main loop. Attempts a reconnect at most once per
        config.WIFI_RECONNECT_INTERVAL_S when the link is down.
        Returns the current connection state.
        """
        if self.is_connected():
            return True

        now = time.time()
        if now - self._last_reconnect_attempt < config.WIFI_RECONNECT_INTERVAL_S:
            return False

        self._last_reconnect_attempt = now
        _log("link down, attempting reconnect...")
        try:
            return self.connect(timeout_s=5)
        except Exception as exc:  # noqa: BLE001 - defensive: never crash main loop
            _log("reconnect attempt raised:", exc)
            return False

    def ifconfig(self):
        if self._wlan is None:
            return None
        return self._wlan.ifconfig()

    def disconnect(self):
        if self._wlan is not None:
            self._wlan.disconnect()
            self._wlan.active(False)
            _log("disconnected and radio deactivated")
