# System Architecture

## Overview

The IoT Gas Monitoring System follows a simple edge-to-cloud architecture: a microcontroller continuously samples a gas sensor, makes local safety decisions immediately (so alarms never depend on network availability), and asynchronously syncs state to a cloud dashboard for remote visibility.

```
                    ┌─────────────────────────────────────────┐
                    │              ESP32 / ESP8266              │
                    │                                           │
   MQ2 Sensor ───▶  │  mq2_sensor.py ──▶ main.py (alarm logic)  │
  (analog + digital) │                         │                │
                    │                         ├──▶ buzzer.py ──▶ Buzzer
                    │                         ├──▶ led.py ─────▶ LED
                    │                         ├──▶ oled_display.py ──▶ OLED
                    │                         │                │
                    │                    blynk_client.py        │
                    │                         │                │
                    │                      wifi.py               │
                    └───────────────────────┬─────────────────┘
                                            │ Wi-Fi (HTTP/HTTPS)
                                            ▼
                                 ┌─────────────────────┐
                                 │   Blynk Cloud (API)   │
                                 │  - V0: gas ppm gauge   │
                                 │  - V1: alarm state      │
                                 │  - V2: threshold (rw)   │
                                 │  - V3: event log         │
                                 └─────────────────────┘
                                            │
                                            ▼
                                 ┌─────────────────────┐
                                 │ Blynk Mobile/Web App  │
                                 │  - live gauge           │
                                 │  - push notifications    │
                                 │  - remote threshold edit  │
                                 └─────────────────────┘
```

## Design Principles

### 1. Local-first safety
Alarm decisions (buzzer + LED) are made entirely on-device in `main.py` based on the live sensor reading. The system remains fully functional as a standalone gas detector even with no Wi-Fi/Blynk connectivity at all — cloud connectivity is purely additive for remote visibility and notification.

### 2. Non-blocking main loop
`buzzer.py` and `led.py` implement `tick()`-driven, non-blocking pattern state machines instead of using `time.sleep()` inside alarm loops. This keeps the main loop responsive so sensor sampling, Wi-Fi servicing, and dashboard pushes are never delayed by an active alarm beep pattern.

### 3. Defensive I/O boundaries
Every network call (`wifi.py`, `blynk_client.py`) and every display call (`oled_display.py`) is wrapped in `try/except` so a transient Wi-Fi drop or a missing OLED never crashes the firmware. The top-level loop in `main.py` also has a catch-all safety net.

### 4. Hysteresis-based alarm state
To avoid alarm "chattering" when the gas reading hovers near the threshold, the alarm only clears once the reading drops `GAS_THRESHOLD_HYSTERESIS` units below the trip point (see `config.py`).

### 5. Warm-up gating
MQ2 sensors require a burn-in period (~20-60s, configurable via `MQ2_WARMUP_SECONDS`) before readings stabilize. The firmware suppresses alarm evaluation during this window and reflects the countdown on the OLED.

## Data Flow

1. `boot.py` runs on power-up, brings up Wi-Fi (best-effort).
2. `main.py` instantiates `GasMonitor` and enters `run_forever()`.
3. Every `SENSOR_READ_INTERVAL_MS`, the MQ2 sensor is sampled and smoothed (EMA).
4. The smoothed ppm value is compared against the threshold with hysteresis.
5. On a state transition (alarm trips or clears):
   - Buzzer pattern + LED are toggled immediately (local, synchronous).
   - An alarm-state push and an automation event are sent to Blynk (best-effort).
6. Independently, telemetry (current ppm) is pushed to Blynk every `TELEMETRY_PUSH_INTERVAL_S`, and a heartbeat log line is pushed every `HEARTBEAT_INTERVAL_S`.
7. The dashboard's threshold datastream (`V2`) is polled periodically, allowing the trip point to be tuned remotely without reflashing.
8. The OLED (if present) is refreshed every loop iteration with Wi-Fi status, live ppm, and alarm state.

## Failure Modes & Recovery

| Failure | Behavior |
|---|---|
| Wi-Fi drops mid-operation | `wifi.ensure_connected()` retries on a fixed interval; local alarm continues working unaffected. |
| Blynk unreachable | All Blynk calls are wrapped in `try/except` and logged; no impact on sensor/alarm logic. |
| OLED not wired / wrong address | `OLEDDisplay` detects absence at init via I2C scan and silently runs headless. |
| Sensor read raises an exception | Caught in `_maybe_read_sensor`; previous reading is retained until the next successful sample. |
| Unhandled exception anywhere in the loop | Caught by the top-level `try/except` in `run_forever()`, logged, brief backoff, loop continues. |
