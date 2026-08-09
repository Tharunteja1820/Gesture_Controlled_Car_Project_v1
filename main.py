import cv2
import time
import numpy as np

from hand_detector import HandDetector
from face_detector import FaceSteeringDetector
from command_sender import CommandSender
from car_camera import CarCameraStream
from filter import ExponentialFilter, CommandDebouncer

def main():
    print("==================================================")
    print("  AI GESTURE CONTROLLED CAR - FPV DASHBOARD V2.0  ")
    print("==================================================")
    print("Initializing Vision Modules & Signal Filters...\n")

    # Car Wi-Fi & FPV Camera Configuration
    CAR_IP = "192.168.4.1"
    WIFI_PORT = 8888
    CAR_CAMERA_URL = None  

    # Initialize Modules
    hand_detector = HandDetector(max_hands=1, detection_con=0.7)
    face_detector = FaceSteeringDetector(min_detection_con=0.5)
    comms = CommandSender(host=CAR_IP, port=WIFI_PORT, protocol="UDP")
    car_cam = CarCameraStream(stream_source=CAR_CAMERA_URL)

    # Filters 
    head_offset_filter = ExponentialFilter(alpha=0.35, initial_val=0.0)
    cmd_debouncer = CommandDebouncer(required_consecutive=3, default_cmd='S')

    # Initialize Driver Webcam 
    driver_cap = cv2.VideoCapture(0)
    driver_cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    driver_cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    if not driver_cap.isOpened():
        print("ERROR: Could not open Driver Gesture Webcam!")
        return

    p_time = 0

    print("System Active! View Car FPV View (Left) & Gesture Controller (Right).")
    print("Press 'q' on the dashboard window to exit.")

    while True:
        success, driver_frame = driver_cap.read()
        if not success:
            print("Failed to capture driver webcam frame.")
            break

        driver_frame = cv2.flip(driver_frame, 1)

        # Hand Landmark Tracking & Motion Gesture Classification
        driver_frame = hand_detector.find_hands(driver_frame, draw=True)
        lm_list = hand_detector.find_position(driver_frame)
        fingers = hand_detector.get_finger_status(lm_list)
        hand_gesture = hand_detector.classify_gesture(fingers)

        # Face Tracking & Head Steering Angle Estimation
        raw_head_direction, raw_offset, driver_frame = face_detector.process_face(driver_frame, draw=True)

        # Applying Exponential Smoothing 
        smoothed_offset = head_offset_filter.update(raw_offset)

        # Re-evaluate steering direction
        if smoothed_offset < -0.07:
            head_direction = "LEFT"
        elif smoothed_offset > 0.07:
            head_direction = "RIGHT"
        else:
            head_direction = "CENTER"

        # Multi Input Fusion Logic
        raw_cmd = 'S'
        action_text = "STOP"

        if hand_gesture == "STOP":
            raw_cmd = 'S'
            action_text = "STOPPED (Fist Detected)"
        elif hand_gesture == "FORWARD":
            if head_direction == "LEFT":
                raw_cmd = 'L'
                action_text = "TURNING LEFT"
            elif head_direction == "RIGHT":
                raw_cmd = 'R'
                action_text = "TURNING RIGHT"
            else:
                raw_cmd = 'F'
                action_text = "MOVING FORWARD"
        elif hand_gesture == "BACKWARD":
            raw_cmd = 'B'
            action_text = "MOVING BACKWARD (Thumb Only)"
        else:
            raw_cmd = 'S'
            action_text = "HOLD / IDLE"

        # Applying Debouncing Filter
        final_cmd = cmd_debouncer.update(raw_cmd)

        # Transmit Cmd to Hardware or Simulation
        comms.send_command(final_cmd)

        # Fetch Live Frame from Car Camera
        car_frame = car_cam.get_frame(target_width=640, target_height=480)

        # Draw FPV Overlay on Car Camera Frame
        cv2.rectangle(car_frame, (0, 0), (640, 40), (20, 20, 20), cv2.FILLED)
        cv2.putText(car_frame, "CAR FRONT VIEW (FPV)", (15, 28),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

        # Draw HUD overlays on Driver Camera Frame
        cv2.rectangle(driver_frame, (0, 0), (640, 40), (20, 20, 20), cv2.FILLED)
        cv2.putText(driver_frame, "DRIVER GESTURE CONTROLLER", (15, 28),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)
        if comms.is_connected:
            cv2.putText(driver_frame, "WI-FI: ONLINE", (450, 28),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 2)
        else:
            cv2.putText(driver_frame, "MODE: SIMULATION", (420, 28),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 165, 255), 2)

        # Info Card overlay at bottom of driver frame
        cv2.rectangle(driver_frame, (10, 360), (630, 470), (0, 0, 0), cv2.FILLED)
        cv2.rectangle(driver_frame, (10, 360), (630, 470), (0, 255, 255), 1)

        cv2.putText(driver_frame, f"Hand: {hand_gesture} | Fingers: {fingers}", (20, 385),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1)
        cv2.putText(driver_frame, f"Head Tilt: {head_direction} | Filtered Offset: {smoothed_offset:.3f}", (20, 410),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1)
        cv2.putText(driver_frame, f"ACTION: {action_text}", (20, 440),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 0) if final_cmd != 'S' else (0, 0, 255), 2)
        cv2.putText(driver_frame, f"CMD: '{final_cmd}'", (510, 440),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 0), 2)

        # Calculate FPS
        c_time = time.time()
        fps = 1 / (c_time - p_time + 1e-5)
        p_time = c_time
        cv2.putText(driver_frame, f"FPS: {int(fps)}", (540, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

        # Combine Car FPV and Driver Controller into one dashboard
        dashboard = np.hstack((car_frame, driver_frame))

        cv2.imshow("AI Gesture Controlled Car - Dual FPV Dashboard", dashboard)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    driver_cap.release()
    car_cam.close()
    cv2.destroyAllWindows()
    comms.close()
    print("Application shut down cleanly.")

if __name__ == "__main__":
    main()
