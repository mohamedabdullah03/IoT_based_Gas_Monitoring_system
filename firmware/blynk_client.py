"""
blynk_client.py
----------------
Minimal Blynk Cloud HTTP API client.

Rather than depending on a full Blynk MicroPython library, this module
talks directly to the Blynk Cloud REST API (https://blynk.cloud) over
plain HTTP using `urequests`. This keeps the firmware footprint small and
avoids version-compatibility issues with third-party Blynk libraries.

API reference: https://docs.blynk.io/en/blynk.cloud/device-http-api
"""

try:
    import urequests as requests
except ImportError:
    requests = None  # allows import on non-MicroPython hosts for linting

import config


def _log(*args):
    if config.DEBUG:
        print("[blynk]", *args)


class BlynkClient:
    def __init__(self, auth_token=None, server=None, port=None):
        self.auth_token = auth_token or config.BLYNK_AUTH_TOKEN
        self.server = server or config.BLYNK_SERVER
        self.port = port or config.BLYNK_PORT
        self._base_url = "http://{}:{}/external/api".format(self.server, self.port)

    def _request(self, path, params=None, retries=2):
        if requests is None:
            _log("urequests unavailable (non-MicroPython host); skipping request")
            return None

        url = "{}{}?token={}".format(self._base_url, path, self.auth_token)
        if params:
            for key, value in params.items():
                url += "&{}={}".format(key, value)

        last_exc = None
        for attempt in range(1, retries + 1):
            response = None
            try:
                response = requests.get(url)
                ok = 200 <= response.status_code < 300
                if not ok:
                    _log("request failed (status {}): {}".format(response.status_code, path))
                return response.status_code if ok else None
            except Exception as exc:  # noqa: BLE001 - network errors are expected/transient
                last_exc = exc
                _log("request attempt {}/{} raised: {}".format(attempt, retries, exc))
            finally:
                if response is not None:
                    try:
                        response.close()
                    except Exception:  # noqa: BLE001
                        pass

        _log("request ultimately failed:", last_exc)
        return None

    # -- writes (device -> dashboard) ---------------------------------------

    def update(self, vpin, value):
        """Write a single virtual pin value to the dashboard."""
        return self._request("/update", {"pin": vpin, "value": value})

    def update_many(self, pin_value_map):
        """Write multiple virtual pin values. Best-effort; logs individual failures."""
        results = {}
        for vpin, value in pin_value_map.items():
            results[vpin] = self.update(vpin, value)
        return results

    def log_event(self, code, description=""):
        """Trigger a Blynk Automation event (e.g. for push notifications)."""
        params = {"code": code}
        if description:
            params["description"] = description
        return self._request("/logEvent", params)

    # -- reads (dashboard -> device) -----------------------------------------

    def get(self, vpin):
        """Read the current value of a virtual pin (e.g. a live-editable threshold)."""
        if requests is None:
            return None
        url = "{}/get?token={}&{}".format(self._base_url, self.auth_token, vpin)
        try:
            response = requests.get(url)
            value = response.text
            response.close()
            return value
        except Exception as exc:  # noqa: BLE001
            _log("get({}) failed: {}".format(vpin, exc))
            return None

    # -- connectivity check ---------------------------------------------------

    def is_reachable(self):
        return self.update(config.BLYNK_VPIN_EVENT_LOG, "ping") is not None
