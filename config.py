# config.py — Constantes globales del simulador
# Toda configuración centralizada aquí. No hardcodear valores en otros módulos.

# ─── Pantalla ────────────────────────────────────────────────────────────────
SCREEN_WIDTH  = 900
SCREEN_HEIGHT = 700
FPS_TARGET    = 60
WINDOW_TITLE  = "Gesture Car Simulator"

# ─── Cámara ──────────────────────────────────────────────────────────────────
CAMERA_INDEX      = 0        # Índice de la cámara (0 = default)
CAMERA_FLIP       = True     # Voltear horizontalmente (espejo)
SHOW_CAMERA_WINDOW = True    # Mostrar ventana de cámara en vivo

# ─── MediaPipe / Hand Tracking ────────────────────────────────────────────────
MP_MAX_HANDS         = 1     # Detectar solo 1 mano
MP_DETECTION_CONF    = 0.7   # Confianza mínima de detección
MP_TRACKING_CONF     = 0.5   # Confianza mínima de tracking

# ─── Gesture Mapper ──────────────────────────────────────────────────────────
DEAD_ZONE        = 0.18      # Zona muerta más grande → menos drift accidental
SENSITIVITY_X    = 0.85      # Steering suave
SENSITIVITY_Y    = 0.75      # Throttle suave — no explota al detectar la mano
USE_EXPO_CURVE   = True      # Curva expo: movimientos pequeños = respuesta pequeña
EXPO_FACTOR      = 0.65      # Alto = inicio muy suave, solo el extremo es máximo

# ─── Física del Vehículo ─────────────────────────────────────────────────────
VEHICLE_ACCELERATION  = 500.0   # px/s²
VEHICLE_MAX_SPEED     = 2500.0  # px/s interno — 1000 px/s = 50 km/h en HUD
VEHICLE_FRICTION      = 0.97
VEHICLE_TURN_RATE     = 20.0
VEHICLE_MIN_SPEED_TURN = 5.0    # Velocidad mínima para que haya giro

# Posición inicial del vehículo (centro de pantalla)
VEHICLE_START_X = SCREEN_WIDTH  // 2
VEHICLE_START_Y = SCREEN_HEIGHT // 2
VEHICLE_START_ANGLE = 0.0       # radianes (0 = apuntando a la derecha)

# ─── Filtro de Señal ─────────────────────────────────────────────────────────
FILTER_TYPE        = "exponential"
FILTER_ALPHA       = 0.15            # freno responde rápido, aceleración suave
FILTER_WINDOW_SIZE = 8

# ─── Colores (RGB) ───────────────────────────────────────────────────────────
COLOR_BG         = (30,  34,  40)
COLOR_GRID       = (40,  46,  55)
COLOR_CAR_BODY   = (80, 180, 255)
COLOR_CAR_ACCENT = (255, 220,  60)
COLOR_CAR_WHEEL  = (20,  20,  20)
COLOR_HUD_TEXT   = (220, 230, 255)
COLOR_HUD_BAR_BG = (50,  58,  70)
COLOR_THROTTLE   = (80, 220, 120)
COLOR_BRAKE      = (240,  80,  80)
COLOR_STEER      = (255, 180,  40)
COLOR_NO_DETECT  = (200,  60,  60)
COLOR_DETECT_OK  = (60,  200, 120)