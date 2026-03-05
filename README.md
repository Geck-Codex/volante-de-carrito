# 🚗 Gesture Car Simulator

Simulador top-down de un vehículo controlado por **hand tracking** en tiempo real usando la cámara.

## Arquitectura

```
gesture_car_sim/
├── main.py               ← Orquestador del loop principal
├── config.py             ← Todas las constantes y parámetros
├── camera/
│   └── camera_stream.py  ← Captura de video (OpenCV)
├── tracking/
│   └── hand_tracker.py   ← Detección de mano (MediaPipe)
├── input_logic/
│   └── gesture_mapper.py ← Coordenadas → throttle/steering
├── physics/
│   └── vehicle_model.py  ← Física del vehículo
├── rendering/
│   └── renderer.py       ← Renderizado visual (pygame)
└── utils/
    └── filters.py        ← Filtros de señal reutilizables
```

## Flujo de datos

```
CameraStream → HandTracker → GestureMapper → VehicleModel → Renderer
```

## Instalación

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

## Uso

```bash
python main.py
```

| Control | Acción |
|---------|--------|
| **Mano arriba** | Acelerar |
| **Mano abajo** | Frenar / reversa |
| **Mano izquierda** | Girar izquierda |
| **Mano derecha** | Girar derecha |
| **ESC** | Salir |
| **R** | Reiniciar posición |

## Personalización

Todos los parámetros se ajustan en `config.py`:

- `DEAD_ZONE` — zona muerta central (evita drift)
- `SENSITIVITY_X/Y` — sensibilidad de cada eje
- `VEHICLE_FRICTION` — inercia del vehículo
- `FILTER_ALPHA` — suavizado de señal de mano
- `USE_EXPO_CURVE` — curva exponencial de respuesta

## Extensibilidad

El diseño modular permite:
- 🤖 Reemplazar `GestureMapper` por cualquier otra fuente de input
- 🎮 Añadir gamepad o teclado sin tocar la física
- 📡 Enviar `throttle/steering` a hardware real (serial/WiFi)
- 🧠 Conectar una red neuronal como controlador
