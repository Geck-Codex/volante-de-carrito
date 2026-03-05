# input_logic/gesture_mapper.py
#
# Mano IZQUIERDA → pinch (pulgar-índice) = velocidad
# Mano DERECHA   → inclinación de la muñeca = dirección
#   Mano plana/vertical = recto
#   Inclinar izquierda  = gira izquierda
#   Inclinar derecha    = gira derecha
#
# El ángulo se calcula con la línea entre el nudillo del índice (5)
# y el nudillo del meñique (17) — eje natural de la mano.

import math
import config
from utils.filters import make_filter

PINCH_MIN     = 0.04
PINCH_MAX     = 0.28
PINCH_NEUTRAL = 0.06

CALIBRATION_FRAMES = 20

# Nudillos para medir inclinación
INDEX_MCP  = 5
PINKY_MCP  = 17


class GestureMapper:

    def __init__(self):
        self._filter_throttle = make_filter()
        self._filter_steering = make_filter()
        self.throttle = 0.0
        self.steering = 0.0

        # Calibración pinch
        self._pinch_calibrated  = False
        self._pinch_samples     = []
        self._pinch_neutral     = PINCH_NEUTRAL

        # Calibración ángulo neutro muñeca
        self._wrist_calibrated  = False
        self._wrist_samples     = []
        self._wrist_neutral     = 0.0   # ángulo en radianes cuando la mano está "recta"

    @property
    def is_calibrated(self) -> bool:
        return self._pinch_calibrated and self._wrist_calibrated

    @property
    def calibrating(self) -> bool:
        any_seen = len(self._pinch_samples) > 0 or len(self._wrist_samples) > 0
        return any_seen and not self.is_calibrated

    @property
    def calibration_progress(self) -> float:
        l = len(self._pinch_samples)  / CALIBRATION_FRAMES
        r = len(self._wrist_samples)  / CALIBRATION_FRAMES
        return (l + r) / 2.0

    def update(self, hand_data: dict) -> tuple[float, float]:
        left  = hand_data.get("left",  {})
        right = hand_data.get("right", {})

        # ── Calibrar pinch neutro ─────────────────────────────────────────────
        if not self._pinch_calibrated and left.get("detected"):
            self._pinch_samples.append(left.get("pinch", PINCH_NEUTRAL))
            if len(self._pinch_samples) >= CALIBRATION_FRAMES:
                self._pinch_neutral    = sum(self._pinch_samples) / len(self._pinch_samples)
                self._pinch_calibrated = True
                print(f"[GestureMapper] Pinch neutro: {self._pinch_neutral:.3f}")

        # ── Calibrar ángulo neutro muñeca ─────────────────────────────────────
        if not self._wrist_calibrated and right.get("detected"):
            angle = self._wrist_angle(right)
            if angle is not None:
                self._wrist_samples.append(angle)
                if len(self._wrist_samples) >= CALIBRATION_FRAMES:
                    self._wrist_neutral    = sum(self._wrist_samples) / len(self._wrist_samples)
                    self._wrist_calibrated = True
                    print(f"[GestureMapper] Muñeca neutra: {math.degrees(self._wrist_neutral):.1f}°")

        # ── Throttle: pinch ───────────────────────────────────────────────────
        if self._pinch_calibrated and left.get("detected"):
            pinch      = left.get("pinch", self._pinch_neutral)
            range_open = max(PINCH_MAX - self._pinch_neutral, 0.01)
            raw        = (pinch - self._pinch_neutral) / range_open
            throttle_raw = max(0.0, min(1.0, raw))
            if throttle_raw < 0.05:
                throttle_raw = 0.0
        else:
            throttle_raw = 0.0

        # ── Steering: inclinación muñeca ──────────────────────────────────────
        if self._wrist_calibrated and right.get("detected"):
            angle = self._wrist_angle(right)
            if angle is not None:
                delta = angle - self._wrist_neutral
                # ±45° = máximo steering
                steering_raw = delta / (math.pi / 8)
                steering_raw = max(-1.0, min(1.0, steering_raw))

                if abs(steering_raw) < config.DEAD_ZONE:
                    steering_raw = 0.0
                elif config.USE_EXPO_CURVE:
                    sign = 1.0 if steering_raw > 0 else -1.0
                    v    = abs(steering_raw)
                    e    = config.EXPO_FACTOR
                    steering_raw = sign * (e * v**3 + (1.0 - e) * v)

                steering_raw *= config.SENSITIVITY_X
                steering_raw  = max(-1.0, min(1.0, steering_raw))
            else:
                steering_raw = 0.0
        else:
            steering_raw = 0.0

        self.throttle = self._filter_throttle.update(throttle_raw)
        self.steering = self._filter_steering.update(steering_raw)
        return self.throttle, self.steering

    @staticmethod
    def _wrist_angle(hand: dict):
        """Ángulo de inclinación de la mano: línea índice_mcp → meñique_mcp."""
        imcp = hand.get("index_mcp")
        pmcp = hand.get("pinky_mcp")
        if imcp is None or pmcp is None:
            return None
        dx = pmcp[0] - imcp[0]
        dy = pmcp[1] - imcp[1]
        return math.atan2(dy, dx)  # radianes

    def reset(self):
        self._filter_throttle.reset()
        self._filter_steering.reset()
        self.throttle           = 0.0
        self.steering           = 0.0
        self._pinch_calibrated  = False
        self._pinch_samples     = []
        self._pinch_neutral     = PINCH_NEUTRAL
        self._wrist_calibrated  = False
        self._wrist_samples     = []
        self._wrist_neutral     = 0.0
        print("[GestureMapper] Reset.")