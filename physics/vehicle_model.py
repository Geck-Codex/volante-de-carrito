# physics/vehicle_model.py — Modelo cinemático del vehículo
# Responsabilidad: mantener estado y aplicar física simple basada en tiempo.
# No sabe nada de entrada del usuario ni de renderizado.

import math
import config


class VehicleModel:
    """
    Simula un vehículo 2D con:
        - Aceleración proporcional al throttle
        - Fricción para inercia realista
        - Giro dependiente de la velocidad
        - Rebote en bordes de pantalla

    Estado:
        x, y      → posición en píxeles
        angle     → orientación en radianes (0 = derecha, π/2 = abajo)
        speed     → velocidad escalar en px/s
    """

    def __init__(self):
        self.x     = float(config.VEHICLE_START_X)
        self.y     = float(config.VEHICLE_START_Y)
        self.angle = float(config.VEHICLE_START_ANGLE)
        self.speed = 0.0

        # Historial para efectos visuales (cola de estela)
        self._trail: list[tuple[float, float]] = []
        self._trail_max = 40

    # ── API principal ────────────────────────────────────────────────────────

    def update(self, throttle: float, steering: float, dt: float):
        """
        Avanza la simulación un paso de tiempo.

        Args:
            throttle: [-1, +1]  (-1 reversa, +1 adelante)
            steering: [-1, +1]  (-1 izquierda, +1 derecha)
            dt:       delta time en segundos
        """
        if dt <= 0:
            return

        # ── 1. Actualizar velocidad ───────────────────────────────────────
        accel = throttle * config.VEHICLE_ACCELERATION
        self.speed += accel * dt

        # Clamp a velocidad máxima (adelante y reversa)
        self.speed = max(-config.VEHICLE_MAX_SPEED * 0.5,
                         min(config.VEHICLE_MAX_SPEED, self.speed))

        # ── 2. Aplicar fricción ───────────────────────────────────────────
        # Fricción independiente del dt para consistencia
        friction_per_sec = config.VEHICLE_FRICTION
        self.speed *= (friction_per_sec ** (dt * 60))  # FIXED: parentesis correctos

        # Detener completamente si es muy lento (evita drift infinito)
        if abs(self.speed) < 0.5:
            self.speed = 0.0

        # ── 3. Girar (proporcional a velocidad) ───────────────────────────
        if abs(self.speed) > config.VEHICLE_MIN_SPEED_TURN:
            # El giro es proporcional a la velocidad actual
            speed_factor = self.speed / config.VEHICLE_MAX_SPEED
            self.angle += steering * config.VEHICLE_TURN_RATE * speed_factor * dt

        # ── 4. Mover ──────────────────────────────────────────────────────
        self.x += self.speed * math.cos(self.angle) * dt
        self.y += self.speed * math.sin(self.angle) * dt

        # ── 5. Rebotar en bordes (wrapping) ───────────────────────────────
        margin = 30
        if self.x < -margin:
            self.x = config.SCREEN_WIDTH + margin
        elif self.x > config.SCREEN_WIDTH + margin:
            self.x = -margin

        if self.y < -margin:
            self.y = config.SCREEN_HEIGHT + margin
        elif self.y > config.SCREEN_HEIGHT + margin:
            self.y = -margin

        # ── 6. Registrar estela ───────────────────────────────────────────
        self._trail.append((self.x, self.y))
        if len(self._trail) > self._trail_max:
            self._trail.pop(0)

    # ── Estado público ────────────────────────────────────────────────────────

    @property
    def position(self) -> tuple[float, float]:
        return (self.x, self.y)

    @property
    def speed_normalized(self) -> float:
        """Velocidad en [0, 1] relativa al máximo."""
        return abs(self.speed) / config.VEHICLE_MAX_SPEED

    @property
    def trail(self) -> list[tuple[float, float]]:
        return list(self._trail)

    def reset(self):
        """Volver al estado inicial."""
        self.x     = float(config.VEHICLE_START_X)
        self.y     = float(config.VEHICLE_START_Y)
        self.angle = float(config.VEHICLE_START_ANGLE)
        self.speed = 0.0
        self._trail.clear()