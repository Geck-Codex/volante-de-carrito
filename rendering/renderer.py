# rendering/renderer.py — Renderizado visual con pygame
# Responsabilidad: dibujar todos los elementos visuales en pantalla.
# No contiene física, lógica de control ni acceso a cámara.

import math
import pygame
import config


class Renderer:
    """
    Motor de renderizado 2D top-down del simulador.

    Dibuja:
        - Fondo con grid
        - Estela del vehículo
        - Carro con rotación
        - HUD: velocímetro, barra throttle/steering, estado de detección
    """

    # Dimensiones del sprite del carro (en píxeles, antes de escalar/rotar)
    CAR_LENGTH = 44
    CAR_WIDTH  = 24

    def __init__(self):
        self._screen      = None
        self._clock       = None
        self._font_large  = None
        self._font_small  = None
        self._initialized = False

        # Surface del carro pre-dibujada (se recrea solo si cambia el tamaño)
        self._car_surface = None

    # ── Ciclo de vida ────────────────────────────────────────────────────────

    def start(self):
        """Inicializa pygame y crea la ventana."""
        pygame.init()
        pygame.display.set_caption(config.WINDOW_TITLE)
        self._screen = pygame.display.set_mode(
            (config.SCREEN_WIDTH, config.SCREEN_HEIGHT),
            pygame.HWSURFACE | pygame.DOUBLEBUF
        )
        self._clock      = pygame.time.Clock()
        self._font_large = pygame.font.SysFont("monospace", 22, bold=True)
        self._font_small = pygame.font.SysFont("monospace", 14)
        self._car_surface = self._build_car_surface()
        self._initialized = True
        print("[Renderer] pygame inicializado.")

    def stop(self):
        """Cierra pygame."""
        if self._initialized:
            pygame.quit()
            print("[Renderer] pygame cerrado.")

    # ── Renderizado principal ────────────────────────────────────────────────

    def render(self, vehicle, throttle: float, steering: float,
               left_detected: bool, right_detected: bool, fps: float):
        """
        Dibuja un frame completo.

        Args:
            vehicle:   Instancia de VehicleModel
            throttle:  float [-1, 1]
            steering:  float [-1, 1]
            detected:  bool — si la mano está siendo detectada
            fps:       FPS actual
        """
        # ── Fondo y grid ────────────────────────────────────────────────────
        self._screen.fill(config.COLOR_BG)
        self._draw_grid()

        # ── Estela ───────────────────────────────────────────────────────────
        self._draw_trail(vehicle.trail)

        # ── Carro ────────────────────────────────────────────────────────────
        self._draw_car(vehicle.x, vehicle.y, vehicle.angle)

        # ── HUD ──────────────────────────────────────────────────────────────
        self._draw_hud(vehicle, throttle, steering, left_detected, right_detected, fps)

        # ── Flip ─────────────────────────────────────────────────────────────
        pygame.display.flip()

    def render_waiting(self, left_ok: bool = False, right_ok: bool = False):
        """Pantalla de espera — muestra qué manos faltan."""
        self._screen.fill(config.COLOR_BG)
        self._draw_grid()
        cx, cy = config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2

        msg = self._font_large.render("Muestra tus manos a la camara", True, config.COLOR_NO_DETECT)
        self._screen.blit(msg, msg.get_rect(center=(cx, cy - 40)))

        l_color = config.COLOR_DETECT_OK if left_ok  else config.COLOR_NO_DETECT
        r_color = config.COLOR_DETECT_OK if right_ok else config.COLOR_NO_DETECT
        l_txt = self._font_large.render("IZQUIERDA = VELOCIDAD", True, l_color)
        r_txt = self._font_large.render("DERECHA   = DIRECCION", True, r_color)
        self._screen.blit(l_txt, l_txt.get_rect(center=(cx, cy + 10)))
        self._screen.blit(r_txt, r_txt.get_rect(center=(cx, cy + 45)))
        pygame.display.flip()

    def render_calibrating(self, progress: float):
        """Pantalla de calibración con barra de progreso."""
        self._screen.fill(config.COLOR_BG)
        self._draw_grid()
        cx, cy = config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2
        title = self._font_large.render("CALIBRANDO...", True, config.COLOR_CAR_ACCENT)
        self._screen.blit(title, title.get_rect(center=(cx, cy - 60)))
        hint = self._font_small.render(
            "Manten la mano quieta en posicion neutral", True, config.COLOR_HUD_TEXT)
        self._screen.blit(hint, hint.get_rect(center=(cx, cy - 28)))
        bar_w, bar_h = 320, 18
        bx, by = cx - bar_w // 2, cy + 10
        pygame.draw.rect(self._screen, config.COLOR_HUD_BAR_BG,
                         (bx, by, bar_w, bar_h), border_radius=6)
        fill_w = int(bar_w * progress)
        if fill_w > 0:
            pygame.draw.rect(self._screen, config.COLOR_DETECT_OK,
                             (bx, by, fill_w, bar_h), border_radius=6)
        pct = self._font_small.render(f"{int(progress*100)}%", True, config.COLOR_HUD_TEXT)
        self._screen.blit(pct, pct.get_rect(center=(cx, by + bar_h + 16)))
        pygame.display.flip()

    def tick(self) -> float:
        """Limita FPS y retorna delta time en segundos."""
        ms = self._clock.tick(config.FPS_TARGET)
        return ms / 1000.0

    # ── Métodos privados de dibujo ───────────────────────────────────────────

    def _draw_grid(self):
        """Grid de fondo sutil."""
        spacing = 60
        for x in range(0, config.SCREEN_WIDTH, spacing):
            pygame.draw.line(self._screen, config.COLOR_GRID,
                             (x, 0), (x, config.SCREEN_HEIGHT), 1)
        for y in range(0, config.SCREEN_HEIGHT, spacing):
            pygame.draw.line(self._screen, config.COLOR_GRID,
                             (0, y), (config.SCREEN_WIDTH, y), 1)

    def _draw_trail(self, trail: list):
        """Estela con opacidad decreciente."""
        n = len(trail)
        if n < 2:
            return
        for i in range(1, n):
            alpha = int(255 * (i / n) * 0.35)
            r = max(0, min(255, config.COLOR_CAR_BODY[0] - 60))
            g = max(0, min(255, config.COLOR_CAR_BODY[1] - 60))
            b = max(0, min(255, config.COLOR_CAR_BODY[2] - 60))
            color = (r, g, b, alpha)
            pygame.draw.circle(self._screen, (r, g, b),
                               (int(trail[i][0]), int(trail[i][1])),
                               max(1, int(4 * i / n)))

    def _build_car_surface(self) -> pygame.Surface:
        """
        Construye la Surface del carro apuntando hacia la derecha (angle=0).
        """
        L = self.CAR_LENGTH
        W = self.CAR_WIDTH
        surf = pygame.Surface((L + 8, W + 8), pygame.SRCALPHA)

        cx = (L + 8) // 2
        cy = (W + 8) // 2

        # Carrocería principal
        body_rect = pygame.Rect(cx - L // 2, cy - W // 2, L, W)
        pygame.draw.rect(surf, config.COLOR_CAR_BODY, body_rect, border_radius=6)

        # Franja delantera (indica dirección)
        front_rect = pygame.Rect(cx + L // 2 - 8, cy - W // 2, 8, W)
        pygame.draw.rect(surf, config.COLOR_CAR_ACCENT, front_rect, border_radius=3)

        # Ruedas (4 esquinas)
        wheel_w, wheel_h = 6, 10
        wheel_color = config.COLOR_CAR_WHEEL
        offsets = [
            (cx - L // 2 + 4,  cy - W // 2 - 2),   # delantera izquierda
            (cx + L // 2 - 10, cy - W // 2 - 2),   # delantera derecha
            (cx - L // 2 + 4,  cy + W // 2 - 8),   # trasera izquierda
            (cx + L // 2 - 10, cy + W // 2 - 8),   # trasera derecha
        ]
        for (wx, wy) in offsets:
            pygame.draw.rect(surf, wheel_color,
                             pygame.Rect(wx, wy, wheel_w, wheel_h), border_radius=2)

        return surf

    def _draw_car(self, x: float, y: float, angle: float):
        """
        Dibuja el sprite del carro rotado en la posición dada.
        angle en radianes; pygame.transform.rotate usa grados antihorarios.
        """
        # Convertir: radianes → grados, invertir para pygame (y crece hacia abajo)
        deg = -math.degrees(angle)
        rotated = pygame.transform.rotate(self._car_surface, deg)
        rect = rotated.get_rect(center=(int(x), int(y)))
        self._screen.blit(rotated, rect)

    def _draw_hud(self, vehicle, throttle: float, steering: float,
                  left_detected: bool, right_detected: bool, fps: float):
        """Panel HUD en la esquina inferior izquierda."""
        panel_x = 16
        panel_y = config.SCREEN_HEIGHT - 160
        panel_w = 260
        panel_h = 148

        # Fondo semitransparente
        hud_surf = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        hud_surf.fill((20, 24, 32, 180))
        pygame.draw.rect(hud_surf, (60, 70, 90, 220),
                         (0, 0, panel_w, panel_h), 1, border_radius=8)
        self._screen.blit(hud_surf, (panel_x, panel_y))

        py = panel_y + 8
        px = panel_x + 10

        # ── Velocímetro ───────────────────────────────────────────────────────
        speed_pct = vehicle.speed_normalized
        speed_kmh = abs(vehicle.speed) / 1000.0 * 50.0  # 1000 px/s = 50 km/h
        label = self._font_large.render(f"{speed_kmh:5.1f} km/h", True,
                                        config.COLOR_HUD_TEXT)
        self._screen.blit(label, (px, py))
        py += 28

        # Barra de velocidad
        self._draw_bar(px, py, panel_w - 20, 12, speed_pct,
                       config.COLOR_CAR_BODY, "SPD")
        py += 20

        # ── Throttle ─────────────────────────────────────────────────────────
        t_pct = (throttle + 1.0) / 2.0  # [-1,1] → [0,1]
        t_color = config.COLOR_THROTTLE if throttle >= 0 else config.COLOR_BRAKE
        self._draw_bar(px, py, panel_w - 20, 12, t_pct, t_color, "THR")
        py += 20

        # ── Steering ─────────────────────────────────────────────────────────
        s_pct = (steering + 1.0) / 2.0
        self._draw_bar(px, py, panel_w - 20, 12, s_pct,
                       config.COLOR_STEER, "STR", center_marker=True)
        py += 20

        # ── Estado manos ──────────────────────────────────────────────────────
        for label, ok in [("IZQ (SPD)", left_detected), ("DER (STR)", right_detected)]:
            dot_color = config.COLOR_DETECT_OK if ok else config.COLOR_NO_DETECT
            pygame.draw.circle(self._screen, dot_color, (px + 6, py + 7), 6)
            txt = self._font_small.render(label, True, dot_color)
            self._screen.blit(txt, (px + 16, py + 1))
            py += 18

        # ── FPS (esquina superior derecha) ────────────────────────────────────
        fps_txt = self._font_small.render(f"FPS {fps:.0f}", True, (100, 110, 130))
        self._screen.blit(fps_txt, (config.SCREEN_WIDTH - 70, 10))

        # ── Instrucciones (esquina superior) ─────────────────────────────────
        hint = self._font_small.render("ESC = salir  |  R = reset", True, (80, 90, 110))
        self._screen.blit(hint, (config.SCREEN_WIDTH // 2 - hint.get_width() // 2, 10))

    def _draw_bar(self, x: int, y: int, width: int, height: int,
                  fill: float, color: tuple, label: str,
                  center_marker: bool = False):
        """Dibuja una barra de progreso con etiqueta."""
        # Fondo
        pygame.draw.rect(self._screen, config.COLOR_HUD_BAR_BG,
                         (x, y, width, height), border_radius=3)
        # Relleno
        fill_w = int(width * max(0.0, min(1.0, fill)))
        if fill_w > 0:
            pygame.draw.rect(self._screen, color,
                             (x, y, fill_w, height), border_radius=3)
        # Marcador central (para steering)
        if center_marker:
            mid = x + width // 2
            pygame.draw.line(self._screen, (200, 200, 200),
                             (mid, y - 2), (mid, y + height + 2), 1)
        # Etiqueta
        lbl = self._font_small.render(label, True, (140, 155, 175))
        self._screen.blit(lbl, (x + width + 4, y))