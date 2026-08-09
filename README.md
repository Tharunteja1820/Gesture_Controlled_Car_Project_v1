<<<<<<< HEAD
# AI Gesture Controlled Car (Wi-Fi Enabled)

## Project Architecture

```
gesture_car/
├── hand_detector.py      # MediaPipe Hand Tracking & Finger Counting
├── face_detector.py      # MediaPipe Face Mesh & Head Steering (Left/Right)
├── filter.py             # Exponential Moving Average & Command Debouncing Filters
├── command_sender.py     # Wi-Fi Socket Communication (UDP/TCP/HTTP with Simulation fallback)
├── car_camera.py         # Car Front FPV Camera Stream (ESP32-CAM / IP Camera / Simulation Road Grid)
├── main.py               # Main pipeline, command fusion & Side-by-Side Dual HUD
├── requirements.txt      # Python dependencies
├── hardware/
│   ├── esp32_wifi_car.ino # C++ Wi-Fi Access Point firmware for ESP32 & L298N Motor Driver
└── README.md             # Project documentation
```

---

## How to Run (Software Side)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Wi-Fi & FPV Camera IP (Optional)
In `main.py`:
```python
CAR_IP = "192.168.4.1"   # Default IP for ESP32 Access Point mode
WIFI_PORT = 8888         # UDP Port
CAR_CAMERA_URL = None    # Set to e.g. "http://192.168.4.1:81/stream" or None for Simulation
```

### 3. Launch Main Dashboard
```bash
python main.py
```

---

## Gesture Control Mapping

| Hand Gesture (Throttle) | Head Steering | Sent Byte | Car Action |
| :--- | :--- | :--- | :--- |
| **All Fingers Closed (Fist)** | *Any* | `'S'` | **STOP** (Safety Override) |
| **All 5 Fingers Open (Palm)** | Center | `'F'` | **MOVE FORWARD** |
| **All 5 Fingers Open (Palm)** | Head Left | `'L'` | **TURN LEFT** |
| **All 5 Fingers Open (Palm)** | Head Right | `'R'` | **TURN RIGHT** |
| **Only Thumb Open** | *Any* | `'B'` | **MOVE BACKWARD** |

---

## Hardware Connections (ESP32 + L298N Motor Driver)

### Components Needed:
1. ESP32 Development Board
2. L298N Motor Driver Module
3. 2WD or 4WD Robot Car Chassis (with DC Motors)
4. 7.4V - 12V Li-ion Battery pack

### Wiring Table:
| ESP32 GPIO Pin | L298N Pin | Function |
| :--- | :--- | :--- |
| **GPIO 25** | ENA | Left Motor Speed (PWM) |
| **GPIO 16** | IN1 | Left Motor Dir A |
| **GPIO 17** | IN2 | Left Motor Dir B |
| **GPIO 18** | IN3 | Right Motor Dir A |
| **GPIO 19** | IN4 | Right Motor Dir B |
| **GPIO 26** | ENB | Right Motor Speed (PWM) |
| **GND** | GND | Common Ground |

### Setup Instructions for Hardware :
1. Upload `hardware/esp32_wifi_car.ino` to the ESP32 using the Arduino IDE.
2. The ESP32 creates a Wi-Fi network named **`GestureCar_WiFi`** (Password: `12345678`).
3. Connect your PC Wi-Fi to **`GestureCar_WiFi`** and run `python main.py` on your PC.
=======
