# utils/joystick_overlay.py
import cv2
import math


def draw_overlay(frame, hand_data: dict, throttle: float, steering: float):
    h, w = frame.shape[:2]
    color_l = (255, 140, 50)
    color_r = (50, 200, 255)

    # ── Barra vertical velocidad (izquierda) ──────────────────────────────────
    bx, by = 28, int(h * 0.18)
    bw, bh = 32, int(h * 0.64)
    cv2.rectangle(frame, (bx, by), (bx + bw, by + bh), (40, 40, 40), -1)
    cv2.rectangle(frame, (bx, by), (bx + bw, by + bh), color_l, 2)
    fill_h = int(bh * max(0.0, min(1.0, throttle)))
    if fill_h > 0:
        cv2.rectangle(frame, (bx+3, by+bh-fill_h), (bx+bw-3, by+bh), color_l, -1)
    cv2.putText(frame, "VEL", (bx, by-12),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, color_l, 2, cv2.LINE_AA)
    cv2.putText(frame, f"{throttle:.2f}", (bx-5, by+bh+22),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, color_l, 1, cv2.LINE_AA)

    # ── Indicador de volante (derecha) ────────────────────────────────────────
    cx = w - 80
    cy = 80
    r  = 55

    # Círculo del volante
    cv2.circle(frame, (cx, cy), r, color_r, 2, cv2.LINE_AA)
    cv2.circle(frame, (cx, cy), 6, color_r, -1)

    # Línea de referencia (neutro = horizontal)
    cv2.line(frame, (cx-r, cy), (cx+r, cy), (70, 70, 70), 1)

    # Línea inclinada según steering
    angle = steering * (math.pi / 3)  # ±60° máximo visual
    x1 = int(cx - math.cos(angle) * r)
    y1 = int(cy - math.sin(angle) * r)
    x2 = int(cx + math.cos(angle) * r)
    y2 = int(cy + math.sin(angle) * r)
    cv2.line(frame, (x1, y1), (x2, y2), color_r, 3, cv2.LINE_AA)
    cv2.circle(frame, (x1, y1), 7, color_r, -1)
    cv2.circle(frame, (x2, y2), 7, color_r, -1)

    cv2.putText(frame, "DIR", (cx-18, cy+r+18),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, color_r, 2, cv2.LINE_AA)
    cv2.putText(frame, f"{steering:+.2f}", (cx-22, cy+r+36),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, color_r, 1, cv2.LINE_AA)