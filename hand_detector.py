import cv2
import mediapipe as mp

class HandDetector:
    """
    HandDetector module using MediaPipe Hands solution.
    Detects 21 hand landmarks and calculates finger extension states.
    """
    def __init__(self, mode=False, max_hands=1, detection_con=0.7, track_con=0.7):
        self.mode = mode
        self.max_hands = max_hands
        self.detection_con = detection_con
        self.track_con = track_con

        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=self.mode,
            max_num_hands=self.max_hands,
            min_detection_confidence=self.detection_con,
            min_tracking_confidence=self.track_con
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.tip_ids = [4, 8, 12, 16, 20]  # Thumb, Index, Middle, Ring, Pinky

    def find_hands(self, img, draw=True):
        """Processes RGB image and optionally draws hand landmarks."""
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(img_rgb)

        if self.results.multi_hand_landmarks:
            for hand_lms in self.results.multi_hand_landmarks:
                if draw:
                    self.mp_draw.draw_landmarks(
                        img, hand_lms, self.mp_hands.HAND_CONNECTIONS
                    )
        return img

    def find_position(self, img, hand_no=0):
        """Returns pixel coordinates for all 21 landmarks of the specified hand."""
        lm_list = []
        if self.results.multi_hand_landmarks:
            if hand_no < len(self.results.multi_hand_landmarks):
                my_hand = self.results.multi_hand_landmarks[hand_no]
                h, w, c = img.shape
                for id, lm in enumerate(my_hand.landmark):
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    lm_list.append([id, cx, cy])
        return lm_list

    def get_finger_status(self, lm_list):
        """
        Determines which fingers are open (1) or closed (0).
        Returns a list of 5 binary values: [Thumb, Index, Middle, Ring, Pinky].
        """
        if len(lm_list) == 0:
            return [0, 0, 0, 0, 0]

        fingers = []

        # Thumb: Compare distance of Thumb Tip (4) to Index MCP (5) vs Thumb MCP (2) to Index MCP (5)
        import math
        dist_tip = math.hypot(lm_list[4][1] - lm_list[5][1], lm_list[4][2] - lm_list[5][2])
        dist_mcp = math.hypot(lm_list[2][1] - lm_list[5][1], lm_list[2][2] - lm_list[5][2])

        if dist_tip > dist_mcp * 1.05:
            fingers.append(1)
        else:
            fingers.append(0)

        # 4 Fingers (Vertical Y comparison: Tip Y < PIP Y means open)
        for id in range(1, 5):
            if lm_list[self.tip_ids[id]][2] < lm_list[self.tip_ids[id] - 2][2]:
                fingers.append(1)
            else:
                fingers.append(0)

        return fingers

    def classify_gesture(self, fingers):
        """
        Maps finger statuses to high-level motion gestures:
        - All fingers open [1, 1, 1, 1, 1]  -> FORWARD
        - All fingers closed [0, 0, 0, 0, 0] -> STOP
        - Only thumb open [1, 0, 0, 0, 0]    -> BACKWARD
        """
        total_open = sum(fingers)

        if total_open == 5:
            return "FORWARD"
        elif total_open == 0:
            return "STOP"
        elif fingers[0] == 1 and sum(fingers[1:]) == 0:
            return "BACKWARD"
        else:
            return "HOLD"

