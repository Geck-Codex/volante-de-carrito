# utils/filters.py — Filtros de señal reutilizables
# Responsabilidad: suavizar señales ruidosas (ej: coordenadas de mano).
# Completamente independiente del resto del proyecto.

from collections import deque
import config


class ExponentialFilter:
    """
    Filtro de suavizado exponencial (EMA - Exponential Moving Average).

    formula: y[t] = alpha * x[t] + (1 - alpha) * y[t-1]

    - alpha cercano a 1 → sigue la señal de cerca (poco suavizado)
    - alpha cercano a 0 → suavizado fuerte (respuesta lenta)
    """

    def __init__(self, alpha: float = None, initial_value: float = 0.0):
        self._alpha = alpha if alpha is not None else config.FILTER_ALPHA
        self._value = initial_value

    def update(self, new_value: float) -> float:
        self._value = self._alpha * new_value + (1.0 - self._alpha) * self._value
        return self._value

    def reset(self, value: float = 0.0):
        self._value = value

    @property
    def value(self) -> float:
        return self._value


class MovingAverageFilter:
    """
    Filtro de media móvil simple.
    Promedia los últimos N valores recibidos.
    """

    def __init__(self, window_size: int = None):
        size = window_size if window_size is not None else config.FILTER_WINDOW_SIZE
        self._buffer = deque(maxlen=size)

    def update(self, new_value: float) -> float:
        self._buffer.append(new_value)
        return sum(self._buffer) / len(self._buffer)

    def reset(self):
        self._buffer.clear()

    @property
    def value(self) -> float:
        if not self._buffer:
            return 0.0
        return sum(self._buffer) / len(self._buffer)


def make_filter(filter_type: str = None):
    """
    Factory: crea el filtro según config.FILTER_TYPE.

    Args:
        filter_type: "exponential" | "moving_average" | None (usa config)

    Returns:
        Instancia de ExponentialFilter o MovingAverageFilter.
    """
    ft = filter_type or config.FILTER_TYPE
    if ft == "moving_average":
        return MovingAverageFilter()
    return ExponentialFilter()
