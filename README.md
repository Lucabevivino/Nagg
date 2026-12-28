<img src="docs/nagg-logo.png" alt="Nagg logo" height="70" align="left" hspace="10" />

# Nagg: a smart pill reminder

<br clear="left" />

A smart pill dispenser that reminds patients to take their medication and records whether they actually did. It is a two-device ESP32 system plus a Python web server and dashboard: a **Hub** next to the pills, a **Clip** mounted on each pill box, and a **dashboard** that shows adherence. The name comes from *nagging* — the box nags you until you take your pill.

Built for the **Digital System Design** course at **Politecnico di Milano**, taught by **Prof. Fabio Salice**.

**Students**

| Name | Programme |
| :--- | :--- |
| Mishba Ali | MSc Computer Science and Engineering |
| Luca Bevivino | MSc Computer Science and Engineering |
| Shashi Bhushan | MSc Computer Science and Engineering |
| Beatrice Rossi | MSc Physics Engineering |

![The two Nagg devices: the Hub (controller with LCD) and the Clip (pill-box sensor).](docs/nagg-devices.jpeg)

---

## What the system does

A patient sets up a medication with a daily schedule. When a dose is due, the Clip on that pill box sounds an alarm and flashes its LED. Opening the box is detected by a reflective IR sensor and recorded as *taken*; if the box is never opened within the intake window, the dose is recorded as *missed*. Both outcomes travel to the Hub and then to the web dashboard, which shows adherence per medication.

Two devices, one server:

| Component | Hardware | Role |
| :--- | :--- | :--- |
| **Hub** | ESP32 (WROOM DevKit) | Controller. 16×2 LCD + three buttons, WiFi + NTP, discovers clips over ESP-NOW, assigns each pill its schedule and time, forwards adherence events to the server over HTTP. |
| **Clip** | ESP32-C3 (DFRobot Beetle) | Pill-box companion. IR sensor, RGB LED, passive buzzer, deep sleep. Alarms at intake time, detects box open/closed, reports taken/missed/box-open. |
| **Server + dashboard** | Python (stdlib) + Firestore + vanilla JS | Receives events, matches them to scheduled doses, tracks stock, serves the web dashboard. |

Communication: Hub ↔ Clip over **ESP-NOW** (no router needed); Hub → server over **Wi-Fi HTTP**; server → dashboard over HTTP; state persisted in **Cloud Firestore**.

```
Clip (pill box)  --ESP-NOW-->  Hub (controller)  --HTTP-->  Server  --Firestore
                                                                      |
                                                                      v
                                                              Dashboard (browser)
```

## How to run it

### 1. Firmware (Hub and Clip)

Build and flash with [PlatformIO](https://platformio.org/):

```sh
pio run -e esp32-wroom-devkitm-1 -t upload   # Hub
pio run -e esp32-c3-devkitm-1 -t upload      # Clip
pio run -e esp32-wroom-devkitm-1 -t monitor  # serial log, 115200 baud
```

Before flashing the Hub, set your Wi-Fi credentials in `include/wifi_config.h` (gitignored — 2.4 GHz only) and, if you want events forwarded to the server, set `HUB_SERVER_URL` in `src/Hub/main.cpp` to the server machine's LAN IP on port 8000.

Wiring and pins are documented in a comment block at the top of each `main.cpp`.

#### Modes

Both devices have a compile-time mode switch. Set it before flashing.

**Hub — `DEMO` in `src/Hub/main.cpp`:**
- `DEMO 0` — production: forwards clip events to the web server over HTTP.
- `DEMO 1` — no server: skips the HTTP forward and logs over serial; pairing, schedules and the box-open cycle stay manual. *(current)*

**Clip — `CLIP_MODE` in `lib/clip_comms/clip_comms.h`:**
- `CLIP_MODE_REAL` (0) — production: real schedule + clock, deep sleep, hourly re-sync.
- `CLIP_MODE_TEST` (1) — full features but shortened intervals so they can be observed in minutes. *(current)*
- `CLIP_MODE_DEMO` (2) — joint demo with the Hub's `DEMO` flag: real schedule + clock + deep sleep, compressed timers.

### 2. Server and dashboard

```sh
pip install firebase-admin requests
cd web/server
python3 server.py --seed      # or ./run_dev.sh / .\run_dev.ps1
```

Open `http://localhost:8000` and sign in with `patient@medclip.local` / `medclip123`. The server needs a Firebase Admin SDK service-account `*.json` key (gitignored); it is auto-discovered from `flask_backend/`, the repo root, `web/`, or `web/server/`.

`simulate_clip.py` (in `web/server/`) drives the API without hardware:

```sh
python3 simulate_clip.py on F00D01 --name "Clip 2"
python3 simulate_clip.py taken A1F3B2
python3 simulate_clip.py close A1F3B2 --slot 1
```

## How the pieces fit together

1. **Pair a pill.** In the Hub's button menu (or the dashboard's Setup tab), add a medication with a weekly schedule. The Hub assigns it to a Clip, sending the schedule and the current time over ESP-NOW.
2. **Intake.** At the scheduled time the Clip alarms (LED + buzzer). Opening the box drops the IR reading below a threshold and sends `MSG_TAKEN` to the Hub, which updates its counters and (in production) posts the event to the server. The server matches the signal to a scheduled dose, marks it taken, and decrements stock.
3. **Missed.** If the box stays closed past the intake window, the Clip reports `MSG_MISSED`; the server records the dose as missed.
4. **Between intakes** the Clip deep-sleeps and wakes on a timer for the next intake or the next time re-sync.

## Repository layout

```
src/Hub/main.cpp             Hub firmware (LCD + button menu, NVS pill list, HTTP forward)
src/Clip/main.cpp            Clip firmware (sensor/buzzer/LED pins, deep-sleep scheduling)
src/BenchIR/                 standalone reflective-IR sensor bench
lib/                         shared embedded libraries
  clip_adherence/            box + intake state machines (open/closed, taken/missed)
  clip_comms/                clip-side ESP-NOW + RTC persistence
  hub_comms/                 hub-side ESP-NOW + WiFi/NTP + HTTP forward
  protocol/                  shared Hub<->Clip wire types
  clip_alarm/                LED + buzzer output driver
  reliable_tx/               queued retransmit-until-ACK delivery
  comms_ring/                inbound ESP-NOW ring buffer
  node_management/           hub clip registry (persisted to NVS)
  view_management/           menu/view library
include/wifi_config.h        gitignored Wi-Fi credentials
web/server/                  Python server + API + simulate_clip.py
web/frontend/                dashboard SPA (vanilla JS)
flask_backend/               legacy standalone Flask logger (superseded)
IR_Sensor_Experimental_Data/ IR sensor experiments
platformio.ini               the three build environments
```

## Known limitations

- **IR sensor vs deep sleep.** The reflective-IR receiver's bias resistor is not sized to hold the pin at a solid digital HIGH once the ADC powers down in deep sleep. Wake-on-box-open (`CLIP_WAKE_ON_BOX_OPEN`) is therefore disabled: the clip only wakes on its timer, and an out-of-window box opening is caught on the next wake, not instantly. Fixing this needs a smaller pulldown, a brighter emitter, or a dedicated pull-up on the sensor line.
- **Fixed sensor threshold.** Open/closed is decided by a single hardcoded threshold (`CLIP_SENSOR_REFLECT_THRESHOLD`, 3443) with no per-unit auto-calibration. Set `CLIP_SENSOR_DEBUG` to 1 to stream the raw ADC and re-tune it per device.
- **Demo/test build.** The Hub builds with `DEMO = 1` (events logged over serial, not forwarded to the server) and the Clip with `CLIP_MODE = CLIP_MODE_TEST` (shortened intervals). Battery sensing is disabled (`CLIP_BATTERY_PIN = 0xFF`). Flip these before shipping.
- **No security.** ESP-NOW runs unencrypted with no pairing/auth, so any peer on the channel can register. The web server ships with default credentials, in-memory sessions, no TLS, and unauthenticated `/log_pill`/`/api/clip-events` endpoints.
