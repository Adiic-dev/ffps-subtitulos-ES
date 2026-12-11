"""Busca voz en los audios que la primera pasada dejó vacíos, sin el filtro de silencio.

Uso: python scripts/sin_vad.py  -> escribe transcripcion/sin_vad.json
Sirve para detectar voces que el filtro de silencio (VAD) descartó por error.
"""
import json
from pathlib import Path

from faster_whisper import WhisperModel

from transcribir_audio import leer_audio

RAIZ = Path(__file__).resolve().parent.parent
datos = json.loads((RAIZ / "transcripcion" / "transcripcion.json").read_text(encoding="utf-8"))

modelo = WhisperModel("medium.en", device="cpu", compute_type="int8")
salida = {}
for nombre, e in sorted(datos.items()):
    if e["segmentos"]:
        continue
    segs, _ = modelo.transcribe(leer_audio(RAIZ / "audio-original" / nombre), language="en",
                                vad_filter=False, condition_on_previous_text=False)
    lista = [{"inicio": round(s.start, 2), "fin": round(s.end, 2), "texto": s.text.strip(),
              "sin_voz": round(s.no_speech_prob, 3), "confianza": round(s.avg_logprob, 3)}
             for s in segs if s.text.strip()]
    probable = [s for s in lista if s["sin_voz"] < 0.5 and s["confianza"] > -0.8]
    salida[nombre] = lista
    if probable:
        print(f"{nombre}: " + " | ".join(s["texto"] for s in probable), flush=True)

(RAIZ / "transcripcion" / "sin_vad.json").write_text(json.dumps(salida, ensure_ascii=False, indent=2), encoding="utf-8")
print("Listo")
