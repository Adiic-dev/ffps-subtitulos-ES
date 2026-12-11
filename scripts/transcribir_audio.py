"""Lectura de audio compartida por los scripts de transcripción."""
import subprocess
from pathlib import Path

import numpy as np


def leer_audio(ruta: Path) -> np.ndarray:
    """Decodifica con ffmpeg a 16 kHz mono (la librería av instalada no es compatible)."""
    salida = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-i", str(ruta),
         "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
        capture_output=True, check=True,
    ).stdout
    return np.frombuffer(salida, np.int16).astype(np.float32) / 32768.0
