# camera/camera_stream.py — Gestión exclusiva de la cámara
# Responsabilidad: abrir, leer y cerrar el stream de video.
# No sabe nada de tracking, física ni renderizado.

import cv2
import config


class CameraStream:
    """
    Encapsula el acceso a la cámara mediante OpenCV.
    Devuelve frames crudos listos para procesamiento externo.
    """

    def __init__(self):
        self._cap = None
        self._initialized = False

    # ── Ciclo de vida ────────────────────────────────────────────────────────

    def start(self) -> bool:
        """
        Abre la cámara. Retorna True si fue exitoso, False si falló.
        """
        self._cap = cv2.VideoCapture(config.CAMERA_INDEX)
        if not self._cap.isOpened():
            print(f"[CameraStream] ERROR: No se pudo abrir la cámara (índice {config.CAMERA_INDEX})")
            return False

        # Configurar resolución sugerida (el driver puede ignorarla)
        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH,  640)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self._cap.set(cv2.CAP_PROP_FPS, config.FPS_TARGET)

        self._initialized = True
        print("[CameraStream] Cámara inicializada correctamente.")
        return True

    def stop(self):
        """Libera los recursos de la cámara."""
        if self._cap and self._cap.isOpened():
            self._cap.release()
            self._initialized = False
            print("[CameraStream] Cámara liberada.")

    # ── Lectura de frame ─────────────────────────────────────────────────────

    def read_frame(self):
        """
        Lee el siguiente frame de la cámara.

        Retorna:
            frame (np.ndarray | None): Frame BGR, o None si falló la lectura.
        """
        if not self._initialized:
            return None

        ret, frame = self._cap.read()
        if not ret:
            return None

        # Espejo horizontal para comportamiento intuitivo
        if config.CAMERA_FLIP:
            frame = cv2.flip(frame, 1)

        return frame

    # ── Estado ───────────────────────────────────────────────────────────────

    @property
    def is_open(self) -> bool:
        return self._initialized and self._cap.isOpened()
