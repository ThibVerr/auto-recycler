# Auto Recycler

An automatic recycling bin: a YOLOv8 model on a laptop identifies waste through the
webcam (PMD, paper or residual) and forwards the class to a Raspberry Pi that opens
the right lid — but only if an ultrasonic sensor confirms the bin isn't already full.

Built solo during Project One of the bachelor Creative Technologies & AI at Howest
(May–June 2024).

## How it works

```
 [ webcam ]                              [ Raspberry Pi ]
     |                                          |
     v                                          v
 [ YOLOv8    ]  --TCP socket---> [ python server ] --> HC-SR04 fill check
 [ (laptop)  ]  or BLE (Bleak)                        --> PCA9685 servo (lid)
                                                     --> I2C 16x2 LCD (status)
```

1. The webcam feed is passed through a YOLOv8 detector trained on three Belgian
   recycling classes: **PMD**, **Paper** and **Rest**. Boxes and confidence scores
   are drawn live via OpenCV.
2. The user presses **space** to confirm a detection. The class name is sent to
   the Raspberry Pi over TCP (or BLE via Bleak / Nordic UART service).
3. On the Pi, an HC-SR04 ultrasonic sensor measures how full the corresponding bin
   is. If less than 30 cm of headroom remains, the system refuses to open and
   displays a "Please empty" warning on the LCD.
4. Otherwise, a PCA9685 driver sweeps a servo from 0° to 140° to open the correct
   lid, holds it for three seconds, and closes.

## Repo layout

- `AI/` — laptop-side code: YOLOv8 model, webcam loop, BLE client, TCP client
  - `ai-client.py` — main entry point (webcam + YOLO + TCP send-on-space)
  - `BLE_client.py` — alternative BLE transport (Bleak + Nordic UART GATT)
  - `runs/detect/train5/weights/best.pt` — trained YOLOv8 weights
- `RPi/` — Raspberry Pi code: TCP/BLE server, servo, LCD, sensor
  - `app.py` — TCP server + LCD driver + servo control + ultrasonic fill check
  - `bluetooth_uart_server/` — BLE GATT server implementation
- `Docs/` — kickoff, configuration, production, feedforward notes
- `testsensors.py`, `n.py` — hardware bring-up utilities

## Requirements

- Laptop: Python ≥ 3.10, dependencies in `AI/requirements.txt` (`ultralytics`,
  `opencv-python`, `bleak`)
- Raspberry Pi: Python 3.11, dependencies in `RPi/requirements.txt`
  (`RPi.GPIO`, `smbus`, `adafruit-circuitpython-servokit`)

## Hardware

- Raspberry Pi 4 (any model with GPIO and I2C works)
- HC-SR04 ultrasonic distance sensor (GPIO 23/24)
- PCA9685 16-channel PWM/servo driver over I2C
- One servo per bin lid (channel 0 wired in `RPi/app.py`)
- 16x2 I2C LCD at address `0x27`
- Laptop with a webcam and a Python environment

## Running

**On the Pi:**

```bash
cd RPi
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python app.py    # starts TCP server on :65432
```

**On the laptop:**

```bash
cd AI
python -m venv .venv
# Windows: .venv\Scripts\activate  |  macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python ai-client.py    # update raspberry_pi_ip on line 19 first
```

Point the webcam at a piece of waste, press **space** to send the class to the Pi.
Press **q** to quit.

## About

Solo project. Sparring partner: Lander Vandendriessche.
More on my other work at [github.com/ThibVerr](https://github.com/ThibVerr).
