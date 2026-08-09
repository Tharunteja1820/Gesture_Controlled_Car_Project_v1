import cv2
import mediapipe as mp

class FaceSteeringDetector:
    """
    FaceSteeringDetector module using MediaPipe Face Mesh.
    Tracks face landmarks to estimate head steering direction.
    """
    def __init__(self, min_detection_con=0.5, min_tracking_con=0.5):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=False,
            min_detection_confidence=min_detection_con,
            min_tracking_confidence=min_tracking_con
        )
        self.mp_draw = mp.solutions.drawing_utils

    def process_face(self, img, draw=True):
        """
        Processes frame and determines head orientation.
        """
        h, w, _ = img.shape
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(img_rgb)

        direction = "CENTER"
        offset = 0.0

        if results.multi_face_landmarks:
            face_lms = results.multi_face_landmarks[0]

            nose_x = face_lms.landmark[1].x
            left_x = face_lms.landmark[234].x
            right_x = face_lms.landmark[454].x

            face_center_x = (left_x + right_x) / 2.0
            face_width = max(abs(right_x - left_x), 0.001)

            # Calculate horizontal offset relative to face width
            offset = (nose_x - face_center_x) / face_width

            # Thresholds for steering
            if offset < -0.07:
                direction = "LEFT"
            elif offset > 0.07:
                direction = "RIGHT"
            else:
                direction = "CENTER"

            if draw:
                # Draws key points for visualization
                nose_pixel = (int(nose_x * w), int(face_lms.landmark[1].y * h))
                cv2.circle(img, nose_pixel, 5, (0, 255, 255), -1)

                # Draws center reference line
                center_pixel_x = int(face_center_x * w)
                cv2.line(img, (center_pixel_x, 0), (center_pixel_x, h), (255, 0, 0), 1)

        return direction, round(offset, 3), img
