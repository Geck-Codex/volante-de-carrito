# tracking/hand_tracker.py
# Mano izquierda → pinch distance
# Mano derecha   → posición palma + vector índice (MCP→TIP)

import cv2
import math
import config

_EMPTY_HAND = {
    "x": 0.5, "y": 0.5, "z": 0.0,
    "detected": False,
    "pinch": 0.0,
    "index_mcp": None,
    "index_tip": None,
    "pinky_mcp": None,
}

THUMB_TIP  = 4
INDEX_MCP  = 5
PINKY_MCP  = 17
INDEX_TIP  = 8
PALM_ID    = 9
FINGER_TIPS = [8, 12, 16, 20]
FINGER_PIPS = [6, 10, 14, 18]


def _pinch_distance(lms) -> float:
    t = lms[THUMB_TIP]
    i = lms[INDEX_TIP]
    return math.sqrt((t.x - i.x)**2 + (t.y - i.y)**2)


class HandTracker:

    def __init__(self):
        self._mode = None
        self._hands = None
        self._mp_hands_module = None
        self._mp_draw   = None
        self._mp_styles = None
        self._recognizer = None
        self._frame_ts   = 0
        self._last_result = {
            "left":  dict(_EMPTY_HAND),
            "right": dict(_EMPTY_HAND),
        }

    def start(self):
        try:
            import mediapipe as mp
            _test = mp.solutions.hands
            self._mp_hands_module = mp.solutions.hands
            self._mp_draw   = mp.solutions.drawing_utils
            self._mp_styles = mp.solutions.drawing_styles
            self._hands = self._mp_hands_module.Hands(
                static_image_mode        = False,
                max_num_hands            = 2,
                min_detection_confidence = config.MP_DETECTION_CONF,
                min_tracking_confidence  = config.MP_TRACKING_CONF,
            )
            self._mode = "legacy"
            print("[HandTracker] API legacy cargada.")
            return
        except AttributeError:
            print("[HandTracker] Probando Tasks API...")

        try:
            import mediapipe as mp
            from mediapipe.tasks import python as mp_python
            from mediapipe.tasks.python import vision as mp_vision
            import urllib.request, os

            model_path = "hand_landmarker.task"
            if not os.path.exists(model_path):
                print("[HandTracker] Descargando modelo...")
                url = ("https://storage.googleapis.com/mediapipe-models/"
                       "hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task")
                urllib.request.urlretrieve(url, model_path)

            opts = mp_vision.HandLandmarkerOptions(
                base_options = mp_python.BaseOptions(model_asset_path=model_path),
                num_hands    = 2,
                min_hand_detection_confidence = config.MP_DETECTION_CONF,
                min_tracking_confidence       = config.MP_TRACKING_CONF,
                running_mode = mp_vision.RunningMode.VIDEO,
            )
            self._recognizer = mp_vision.HandLandmarker.create_from_options(opts)
            self._mode = "new"
            print("[HandTracker] Tasks API cargada.")
        except Exception as e:
            raise RuntimeError(f"MediaPipe no disponible: {e}") from e

    def stop(self):
        if self._mode == "legacy" and self._hands:
            self._hands.close()
        elif self._mode == "new" and self._recognizer:
            self._recognizer.close()
        print("[HandTracker] Cerrado.")

    def process(self, frame) -> dict:
        if self._mode == "legacy":
            return self._process_legacy(frame)
        elif self._mode == "new":
            return self._process_new(frame)
        return {k: dict(v) for k, v in self._last_result.items()}

    def _extract_data(self, lms, side) -> dict:
        lm    = lms[PALM_ID]
        pinch = _pinch_distance(lms) if side == "left" else 0.0
        return {
            "x": lm.x, "y": lm.y, "z": lm.z,
            "detected":   True,
            "pinch":      pinch,
            "index_mcp":  (lms[INDEX_MCP].x, lms[INDEX_MCP].y),
            "index_tip":  (lms[INDEX_TIP].x,  lms[INDEX_TIP].y),
            "pinky_mcp":  (lms[PINKY_MCP].x,  lms[PINKY_MCP].y),
        }

    def _real_side(self, label) -> str:
        # Con espejo: "Left" mediapipe = mano derecha real
        return "right" if label == "Left" else "left"

    def _draw_index_arrow(self, frame, lms_px, side, color):
        """Dibuja flecha del índice solo en mano derecha."""
        if side != "right":
            return
        mcp = lms_px[INDEX_MCP]
        tip = lms_px[INDEX_TIP]
        cv2.arrowedLine(frame, mcp, tip, color, 3, tipLength=0.4, line_type=cv2.LINE_AA)
        cv2.circle(frame, tip, 10, color, -1, cv2.LINE_AA)

    def _process_legacy(self, frame) -> dict:
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        results = self._hands.process(rgb)
        rgb.flags.writeable = True

        left  = dict(_EMPTY_HAND)
        right = dict(_EMPTY_HAND)
        h, w  = frame.shape[:2]

        if results.multi_hand_landmarks and results.multi_handedness:
            for hand_lm, handedness in zip(results.multi_hand_landmarks,
                                           results.multi_handedness):
                label = handedness.classification[0].label
                side  = self._real_side(label)
                lms   = hand_lm.landmark
                data  = self._extract_data(lms, side)
                color = (255, 140, 50) if side == "left" else (50, 200, 255)

                if side == "left":
                    left = data
                    # Pinch line en mano izquierda
                    t = (int(lms[THUMB_TIP].x * w), int(lms[THUMB_TIP].y * h))
                    i = (int(lms[INDEX_TIP].x  * w), int(lms[INDEX_TIP].y  * h))
                    cv2.line(frame, t, i, color, 3, cv2.LINE_AA)
                    cv2.circle(frame, t, 8, color, -1)
                    cv2.circle(frame, i, 8, color, -1)
                else:
                    right = data
                    # Línea de inclinación: índice_mcp → meñique_mcp
                    p1 = (int(lms[INDEX_MCP].x * w), int(lms[INDEX_MCP].y * h))
                    p2 = (int(lms[PINKY_MCP].x * w), int(lms[PINKY_MCP].y * h))
                    cv2.line(frame, p1, p2, color, 5, cv2.LINE_AA)
                    cv2.circle(frame, p1, 9, color, -1)
                    cv2.circle(frame, p2, 9, color, -1)

                self._mp_draw.draw_landmarks(
                    frame, hand_lm,
                    self._mp_hands_module.HAND_CONNECTIONS,
                    self._mp_styles.get_default_hand_landmarks_style(),
                    self._mp_styles.get_default_hand_connections_style(),
                )

                # Etiqueta
                cx = int(lms[PALM_ID].x * w)
                cy = int(lms[PALM_ID].y * h) - 30
                tag = "VELOCIDAD" if side == "left" else "DIRECCION"
                cv2.putText(frame, tag, (cx - 40, cy),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.65, color, 2, cv2.LINE_AA)

        self._last_result = {"left": left, "right": right}
        return {"left": left, "right": right}

    def _process_new(self, frame) -> dict:
        import mediapipe as mp
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        self._frame_ts += int(1000 / config.FPS_TARGET)
        results = self._recognizer.detect_for_video(mp_image, self._frame_ts)

        left  = dict(_EMPTY_HAND)
        right = dict(_EMPTY_HAND)

        CONNECTIONS = [
            (0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),
            (5,9),(9,10),(10,11),(11,12),(9,13),(13,14),(14,15),
            (15,16),(13,17),(17,18),(18,19),(19,20),(0,17)
        ]

        if results.hand_landmarks and results.handedness:
            h, w = frame.shape[:2]
            for lms, handedness in zip(results.hand_landmarks, results.handedness):
                label = handedness[0].category_name
                side  = self._real_side(label)
                data  = self._extract_data(lms, side)
                color = (255, 140, 50) if side == "left" else (50, 200, 255)

                if side == "left":
                    left = data
                else:
                    right = data

                pts = [(int(l.x * w), int(l.y * h)) for l in lms]
                for a, b in CONNECTIONS:
                    cv2.line(frame, pts[a], pts[b], color, 2)
                for pt in pts:
                    cv2.circle(frame, pt, 3, (255, 255, 255), -1)

                if side == "left":
                    t, i = pts[THUMB_TIP], pts[INDEX_TIP]
                    cv2.line(frame, t, i, color, 3, cv2.LINE_AA)
                    cv2.circle(frame, t, 8, color, -1)
                    cv2.circle(frame, i, 8, color, -1)
                else:
                    p1, p2 = pts[INDEX_MCP], pts[PINKY_MCP]
                    cv2.line(frame, p1, p2, color, 5, cv2.LINE_AA)
                    cv2.circle(frame, p1, 9, color, -1)
                    cv2.circle(frame, p2, 9, color, -1)

                cx, cy = pts[PALM_ID]
                tag = "VELOCIDAD" if side == "left" else "DIRECCION"
                cv2.putText(frame, tag, (cx - 40, cy - 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.65, color, 2, cv2.LINE_AA)

        self._last_result = {"left": left, "right": right}
        return {"left": left, "right": right}

    @property
    def last_result(self) -> dict:
        return {k: dict(v) for k, v in self._last_result.items()}