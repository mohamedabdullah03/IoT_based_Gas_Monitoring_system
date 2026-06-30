# Blynk Dashboard Setup

This project pushes telemetry and alarm state to [Blynk Cloud](https://blynk.cloud) via its HTTP API (see `firmware/blynk_client.py`). No third-party Blynk MicroPython library is required.

## 1. Create a Blynk Account & Template

1. Sign up / log in at [blynk.cloud](https://blynk.cloud) (or via the Blynk IoT mobile app).
2. Create a new **Template** (e.g. "Gas Monitor").
3. Under the template, define the following **Datastreams**:

| Datastream | Virtual Pin | Type | Min | Max | Notes |
|---|---|---|---|---|---|
| Gas Level | V0 | Double/Integer | 0 | 100 | Live gas concentration (relative scale) |
| Alarm State | V1 | Integer | 0 | 1 | 0 = normal, 1 = alarm active |
| Alarm Threshold | V2 | Double/Integer | 0 | 100 | Remotely adjustable trip point (default 300 — adjust min/max to match your `config.py` scale) |
| Event Log | V3 | String | — | — | Human-readable status/event messages |

> The default `GAS_THRESHOLD_PPM` in `config.py` is `300`, but `read_ppm()` in `mq2_sensor.py` returns a 0–100 normalized scale by default. Either align `MQ2_PPM_SCALE_FACTOR`/threshold to the same units, or widen the V0/V2 datastream ranges to match — just ensure both sides agree on the unit scale before relying on remote threshold edits.

4. Create a **Device** from this template and copy its **Auth Token**.

## 2. Configure the Firmware

In `firmware/config.py`, set:

```python
BLYNK_AUTH_TOKEN = "paste-your-device-auth-token-here"
BLYNK_SERVER = "blynk.cloud"
BLYNK_PORT = 80

BLYNK_VPIN_GAS_PPM = "V0"
BLYNK_VPIN_ALARM_STATE = "V1"
BLYNK_VPIN_THRESHOLD = "V2"
BLYNK_VPIN_EVENT_LOG = "V3"
```

## 3. Build the Dashboard (Web or Mobile App)

Add the following widgets, each bound to its corresponding virtual pin:

- **Gauge** → `V0` (Gas Level) — set range to match your datastream min/max.
- **LED widget** → `V1` (Alarm State) — turns on when alarm is active.
- **Slider or Numeric Input** → `V2` (Alarm Threshold) — lets you tune sensitivity remotely without reflashing.
- **Labeled Value / Terminal widget** → `V3` (Event Log) — shows the latest status message.
- **(Optional) Chart/SuperChart** → `V0` over time, for historical trend visualization.

## 4. Set Up Push Notifications

1. In the Template, go to **Automations**.
2. Create a new automation: **Trigger** = "Event" → choose/create the event code `gas_alarm` (this matches `blynk.log_event("gas_alarm", ...)` in `blynk_client.py`).
3. **Action** = Send Push Notification, with a message such as: `⚠️ Gas alarm triggered on {DEVICE_NAME}!`
4. Save and enable the automation.
5. Ensure push notifications are enabled for your account in the Blynk mobile app to receive them on your phone.

## 5. Verify End-to-End

1. Flash and run the firmware (see main `README.md`).
2. Watch the device's serial output (e.g. `screen /dev/ttyUSB0 115200` or `mpremote`) for `[blynk]` log lines confirming successful pushes.
3. Open the Blynk dashboard and confirm the Gas Level gauge updates roughly every `TELEMETRY_PUSH_INTERVAL_S` seconds (default: 2s).
4. Trigger a test alarm (e.g. briefly expose the MQ2 sensor to a lighter's unlit gas stream or a bit of rubbing alcohol vapor from a safe distance) and confirm:
   - The local buzzer/LED activate immediately.
   - `V1` flips to `1` on the dashboard.
   - A push notification arrives.
5. Try adjusting the `V2` threshold slider remotely and confirm the device picks up the new value within `TELEMETRY_PUSH_INTERVAL_S * 5` seconds (see `_maybe_sync_threshold` in `main.py`).

## Troubleshooting

| Symptom | Likely Cause |
|---|---|
| No data on dashboard at all | Wrong auth token, or device not connecting to Wi-Fi — check serial logs for `[wifi]`/`[blynk]` errors |
| Gauge updates but alarm never fires | Threshold/scale mismatch between `config.py` units and the sensor's `read_ppm()` output — see note above |
| Notifications not arriving | Automation not enabled, or device/account push permissions disabled in the Blynk app |
| Intermittent dropouts | Check `WIFI_RECONNECT_INTERVAL_S`; weak Wi-Fi signal at the sensor's installation location |
