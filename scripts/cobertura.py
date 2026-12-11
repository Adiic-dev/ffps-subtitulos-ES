"""Compara dónde hay voz (detector Silero) con lo que transcribieron los modelos.

Uso: python scripts/cobertura.py archivo1 archivo2 ...
Para cada tramo con voz muestra cuántas palabras de cada transcripción caen dentro.
Un tramo con voz y 0 o muy pocas palabras es texto que falta.
"""
import json
import sys
from pathlib import Path

from faster_whisper.vad import VadOptions, get_speech_timestamps

from transcribir_audio import leer_audio

RAIZ = Path(__file__).resolve().parent.parent
DIR = RAIZ / "transcripcion"
fuentes = {
    "medium": json.loads((DIR / "transcripcion.json").read_text(encoding="utf-8")),
    "large": json.loads((DIR / "transcripcion-large-v3.json").read_text(encoding="utf-8")),
}


def palabras_en(segmentos, ini, fin):
    """Reparte las palabras de cada segmento de forma pareja en su duración."""
    total = 0.0
    for s in segmentos:
        n = len(s["texto"].split())
        largo = max(s["fin"] - s["inicio"], 0.01)
        cruce = max(0.0, min(fin, s["fin"]) - max(ini, s["inicio"]))
        total += n * cruce / largo
    return total


for nombre in sys.argv[1:]:
    audio = leer_audio(RAIZ / "audio-original" / nombre)
    tramos = get_speech_timestamps(audio, VadOptions(min_silence_duration_ms=700))
    print(f"== {nombre}")
    for t in tramos:
        ini, fin = t["start"] / 16000, t["end"] / 16000
        cuentas = {k: palabras_en(v.get(nombre, {}).get("segmentos", []), ini, fin) for k, v in fuentes.items()}
        esperadas = (fin - ini) * 2.5
        marca = "  <-- FALTA TEXTO" if max(cuentas.values()) < esperadas * 0.4 else ""
        print(f"  voz {ini:6.1f}-{fin:6.1f} s  esperadas ~{esperadas:4.0f}  "
              + "  ".join(f"{k}={c:4.1f}" for k, c in cuentas.items()) + marca)
