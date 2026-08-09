import cv2
import numpy as np

class CarCameraStream:
    """
    Car Front-Facing Camera Stream handler.
    """
    def __init__(self, stream_source=None):
        self.stream_source = stream_source
        self.cap = None
        self.is_live = False

        if stream_source is not None:
            self.connect(stream_source)

    def connect(self, stream_source):
        """Connects to IP camera stream URL or video source."""
        self.stream_source = stream_source
        try:
            self.cap = cv2.VideoCapture(stream_source)
            if self.cap.isOpened():
                self.is_live = True
                print(f"SUCCESS: Connected to Car Front Camera Stream: {stream_source}")
                return True
            else:
                print(f"WARNING: Could not open Car Camera source: {stream_source}")
                self.is_live = False
                return False
        except Exception as e:
            print(f"Car camera connection error: {e}")
            self.is_live = False
            return False

    def get_frame(self, target_width=640, target_height=480):
        """
        Reads and resizes frame from Car Camera.
        If offline, returns a simulated FPV road visualization grid.
        """
        if self.is_live and self.cap is not None:
            success, frame = self.cap.read()
            if success and frame is not None:
                frame = cv2.resize(frame, (target_width, target_height))
                return frame
            else:
                self.is_live = False  # Connection dropped

        # --- SIMULATION FALLBACK VIEW ---
        # Generate a synthetic First-Person View (FPV) road grid when car camera is disconnected
        sim_frame = np.zeros((target_height, target_width, 3), dtype=np.uint8)
        
        # Draws simulated horizon and road lines
        cv2.rectangle(sim_frame, (0, 0), (target_width, int(target_height*0.5)), (60, 40, 20), cv2.FILLED)
        cv2.rectangle(sim_frame, (0, int(target_height*0.5)), (target_width, target_height), (40, 40, 40), cv2.FILLED)
        
        # Road lane guides
        cv2.line(sim_frame, (int(target_width*0.2), target_height), (int(target_width*0.45), int(target_height*0.5)), (255, 255, 255), 2)
        cv2.line(sim_frame, (int(target_width*0.8), target_height), (int(target_width*0.55), int(target_height*0.5)), (255, 255, 255), 2)
        
        # Target HUD Crosshair
        cx, cy = target_width // 2, target_height // 2
        cv2.line(sim_frame, (cx - 20, cy), (cx + 20, cy), (0, 255, 0), 1)
        cv2.line(sim_frame, (cx, cy - 20), (cx, cy + 20), (0, 255, 0), 1)
        cv2.circle(sim_frame, (cx, cy), 35, (0, 255, 0), 1)

        cv2.putText(sim_frame, "CAR FRONT FPV CAMERA (OFFLINE)", (15, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 165, 255), 2)
        cv2.putText(sim_frame, "Connect ESP32-CAM / IP Camera URL in main.py", (15, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)

        return sim_frame

    def close(self):
        """Releases camera stream resources."""
        if self.cap is not None:
            self.cap.release()
            self.is_live = False
