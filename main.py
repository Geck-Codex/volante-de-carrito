#!/usr/bin/env python3
import sys
import cv2
import pygame

import config
from camera.camera_stream       import CameraStream
from tracking.hand_tracker      import HandTracker
from input_logic.gesture_mapper import GestureMapper
from physics.vehicle_model      import VehicleModel
from rendering.renderer         import Renderer
from utils.joystick_overlay     import draw_overlay


def main():
    print("=" * 55)
    print("  Mano IZQUIERDA: pinch = velocidad (calibra al inicio)")
    print("  Mano DERECHA:   joystick izq/der = direccion")
    print("  ESC = salir  |  R = reset/recalibrar")
    print("=" * 55)

    camera   = CameraStream()
    tracker  = HandTracker()
    mapper   = GestureMapper()
    vehicle  = VehicleModel()
    renderer = Renderer()

    if not camera.start():
        sys.exit(1)

    tracker.start()
    renderer.start()

    running = True
    dt = 1.0 / config.FPS_TARGET

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    vehicle.reset()
                    mapper.reset()

        frame = camera.read_frame()
        if frame is None:
            continue

        hand_data = tracker.process(frame)
        left_det  = hand_data["left"]["detected"]
        right_det = hand_data["right"]["detected"]

        throttle, steering = mapper.update(hand_data)
        vehicle.update(throttle, steering, dt)

        fps = 1.0 / dt if dt > 0 else 0.0

        # Pygame: calibrando = pantalla de espera, listo = simulador
        if not mapper.is_calibrated:
            if not mapper.calibrating:
                renderer.render_waiting(left_det, right_det)
            else:
                renderer.render_calibrating(mapper.calibration_progress)
        else:
            renderer.render(vehicle, throttle, steering, left_det, right_det, fps)

        # Cámara: joystick SIEMPRE visible, independiente de calibración
        if config.SHOW_CAMERA_WINDOW:
            draw_overlay(frame, hand_data, throttle, steering)
            if not mapper.is_calibrated:
                cv2.putText(frame, "Manten mano IZQ quieta para calibrar pinch",
                            (10, frame.shape[0] - 15),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 150), 2)
            cv2.imshow("Camara - Gesture Car", frame)
            if cv2.waitKey(1) & 0xFF == 27:
                running = False

        dt = renderer.tick()
        dt = max(0.001, min(dt, 0.1))

    cv2.destroyAllWindows()
    tracker.stop()
    camera.stop()
    renderer.stop()
    print("[main] Hasta luego!")


if __name__ == "__main__":
    main()