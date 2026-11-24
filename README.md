# AI-Based Hand and Head Gesture Controlled Car

A real-time computer vision project that uses **hand gestures and head movements** to generate movement commands for a car.

The system uses Python, OpenCV and MediaPipe to detect hand and facial landmarks, classify gestures, estimate head direction, and generate control commands.

The primary focus of this project is the **software implementation of gesture recognition, computer vision, signal filtering and command generation**.

## Project Overview

Traditional remote-controlled cars require physical controllers. This project explores an alternative approach where hand gestures control movement and head movements control steering.

A webcam captures the user's movements. MediaPipe detects hand and face landmarks, and Python-based mathematical logic interprets those landmarks to generate commands.

## Features

- **Hand Gesture Recognition:** Detects 21 hand landmarks using MediaPipe Hands.
- **Finger State Detection:** Identifies whether individual fingers are open or closed.
- **Gesture Classification:** Classifies hand gestures into forward, backward and stop actions.
- **Head Movement Detection:** Uses MediaPipe Face Mesh to estimate horizontal head direction.
- **Gesture Fusion:** Combines hand gestures and head movements to determine the final command.
- **Signal Smoothing:** Uses Exponential Moving Average (EMA) to reduce fluctuations in head movement detection.
- **Command Debouncing:** Requires consecutive matching predictions before accepting a command.
- **Wi-Fi Communication:** Implements software-side UDP, TCP and HTTP command-sending functionality.
- **FPV Camera Interface:** Supports an IP camera stream with a simulated camera-view fallback.
- **Real-Time Dashboard:** Displays gesture detection, head direction, generated commands and FPS.

## Technologies Used

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Computer Vision | OpenCV |
| Hand Tracking | MediaPipe Hands |
| Face Tracking | MediaPipe Face Mesh |
| Numerical Operations | NumPy |
| Mathematical Logic | Landmark geometry, distance calculations, threshold-based classification |
| Signal Processing | Exponential Moving Average |
| Command Stability | Debouncing |
| Communication | Python Socket Programming |
| Camera Processing | OpenCV VideoCapture |

## System Architecture

```text
             USER
              |
              v
       Webcam Input
              |
              v
      OpenCV Frame Capture
              |
       +------+------+
       |             |
       v             v
  Hand Detection  Face Detection
       |             |
       v             v
  21 Landmarks   Face Landmarks
       |             |
       v             v
 Finger Status   Head Direction
 Detection       Estimation
       |             |
       v             v
 Gesture         EMA Smoothing
 Classification      |
       |             |
       +------+------+
              |
              v
       Gesture Fusion
              |
              v
      Command Generation
              |
              v
       Command Debouncing
              |
              v
       Final Control Command
              |
              v
      Wi-Fi Command Sender
              |
              v
     External Control Endpoint
```

## Project Structure

```text
Gesture_Controlled_Car_Project_v1/
│
├── main.py
│
├── hand_detector.py
│
├── face_detector.py
│
├── filter.py
│
├── command_sender.py
│
├── car_camera.py
│
├── requirements.txt
│
└── README.md
```

## How the System Works

### 1. Hand Detection and Gesture Classification

MediaPipe Hands detects 21 landmarks on the user's hand.

The system uses landmark coordinates to determine the status of five fingers.

Finger states are represented using binary values:

- 1 = Finger Open
- 0 = Finger Closed

The resulting finger-status list is used to classify the hand gesture.

### 2. Head Movement Detection

MediaPipe Face Mesh detects facial landmarks.

The system uses the nose landmark and facial reference points to estimate horizontal head movement.

A normalized horizontal offset is calculated:

\[
Offset = \frac{Nose_X-FaceCenter_X}{FaceWidth}
\]

The estimated direction is classified using thresholds:

- Offset below -0.07: LEFT
- Offset above +0.07: RIGHT
- Otherwise: CENTER

### 3. Signal Smoothing

Head movement estimates can fluctuate between consecutive video frames.

To reduce these fluctuations, the system uses an Exponential Moving Average (EMA).

\[
S_t = \alpha X_t+(1-\alpha)S_{t-1}
\]

Where:

- \(X_t\) = Current offset
- \(S_{t-1}\) = Previous smoothed value
- \(\alpha\) = Smoothing factor

The implementation uses an alpha value of 0.35.

### 4. Hand and Head Gesture Fusion

The system combines hand gesture classification and head direction to generate a movement command.

| Hand Gesture | Head Direction | Command | Action |
|---|---|---|---|
| Open Palm | Center | F | Forward |
| Open Palm | Left | L | Turn Left |
| Open Palm | Right | R | Turn Right |
| Fist | Any | S | Stop |
| Thumb Only | Any | B | Backward |

The fist gesture has priority as a stop command.

### 5. Command Debouncing

To avoid unstable commands caused by temporary detection changes, the system uses a command debouncing mechanism.

A command must be detected for three consecutive frames before it is accepted.

### 6. Command Communication

The `command_sender.py` module implements software-side communication using:

- UDP
- TCP
- HTTP

The system generates single-character commands:

| Command | Meaning |
|---|---|
| F | Forward |
| B | Backward |
| L | Left |
| R | Right |
| S | Stop |

If the configured communication endpoint is unreachable, the software enters simulation mode.

## Installation and Execution

### Prerequisites

- Python installed on your computer.
- A working webcam.
- Windows, Linux or macOS.
- Internet connection for initial dependency installation.

### Step 1: Clone the Repository

```bash
git clone https://github.com/Tharunteja1820/Gesture_Controlled_Car_Project_v1.git
```

### Step 2: Navigate to the Project

```bash
cd Gesture_Controlled_Car_Project_v1
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Run the Application

```bash
python main.py
```

Allow webcam access when prompted.

Press `q` to close the application.

## Software Configuration

The following configuration variables are available in `main.py`:

```python
CAR_IP = "192.168.4.1"
WIFI_PORT = 8888
CAR_CAMERA_URL = None
```

- `CAR_IP`: Target communication endpoint IP address.
- `WIFI_PORT`: Communication port.
- `CAR_CAMERA_URL`: Optional IP camera stream URL. When set to `None`, the simulated camera view is used.

These settings configure the software communication and camera interfaces. A compatible external endpoint and camera are required for actual integration.

## Current Implementation Scope

This repository primarily contains the Python-based software implementation.

**Implemented in this repository:**
- Hand and face landmark detection.
- Mathematical gesture classification.
- Head direction estimation.
- Hand and head input fusion.
- EMA-based smoothing.
- Command debouncing.
- Software-side network communication.
- Camera stream handling and simulation fallback.
- Real-time visualization dashboard.

**Not implemented or verified in this repository:**
- Microcontroller firmware for motor control.
- Motor driver programming.
- Physical circuit design and wiring.
- Complete hardware integration and real-world vehicle testing.

The command sender provides a software interface for communicating with an external controller, but this repository does not provide a verified hardware-control implementation.

## Future Improvements

- Implement and integrate microcontroller firmware.
- Complete hardware and motor-control integration.
- Add more hand gestures and control modes.
- Improve head movement estimation and calibration.

## Learning Outcomes

Through this project, I explored and implemented:

- Real-time computer vision using OpenCV.
- MediaPipe hand and face landmark detection.
- Geometric calculations for gesture classification.
- Threshold-based decision-making.
- Exponential Moving Average filtering.
- Command debouncing and temporal stability.
- Multi-input decision logic.
- Python socket programming.
- Real-time video processing and visualization.

**Note:** This project is currently focused on the software and computer vision side. Physical car operation requires additional hardware implementation and integration.
