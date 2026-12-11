"""Transcribe en inglés los audios extraídos del juego.

Uso: python scripts/transcribir.py [modelo]
Lee audio-original/ y escribe transcripcion/transcripcion.json.
Los audios sin voz (música, efectos) quedan con la lista de segmentos vacía.
"""
import json
import sys
import time
from pathlib import Path

from faster_whisper import WhisperModel

from transcribir_audio import leer_audio

RAIZ = Path(__file__).resolve().parent.parent
ENTRADA = RAIZ / "audio-original"
SALIDA = RAIZ / "transcripcion" / "transcripcion.json"

# Argumentos opcionales: modelo, archivo de salida, lista de audios (uno por línea).
modelo_nombre = sys.argv[1] if len(sys.argv) > 1 else "medium.en"
if len(sys.argv) > 2:
    SALIDA = RAIZ / "transcripcion" / sys.argv[2]
modelo = WhisperModel(modelo_nombre, device="cpu", compute_type="int8")

SALIDA.parent.mkdir(exist_ok=True)
resultado = json.loads(SALIDA.read_text(encoding="utf-8")) if SALIDA.exists() else {}

archivos = sorted(p for p in ENTRADA.iterdir() if p.suffix.lower() in (".wav", ".mp3"))
if len(sys.argv) > 3:
    # utf-8-sig: ignora la marca BOM que agrega PowerShell al escribir la lista.
    elegidos = {n.strip() for n in Path(sys.argv[3]).read_text(encoding="utf-8-sig").splitlines()} - {""}
    archivos = [p for p in archivos if p.name in elegidos]
for i, archivo in enumerate(archivos, 1):
    if archivo.name in resultado:
        continue
    inicio = time.time()
    segmentos, info = modelo.transcribe(
        leer_audio(archivo),
        language="en",
        # Con "sin-vad" como cuarto argumento no se aplica el filtro de silencio:
        # sirve para los audios cuya voz el filtro descartó por error.
        vad_filter=not (len(sys.argv) > 4 and sys.argv[4] == "sin-vad"),
        beam_size=5,
        condition_on_previous_text=False,
    )
    lista = [
        {
            "inicio": round(s.start, 2),
            "fin": round(s.end, 2),
            "texto": s.text.strip(),
            "sin_voz": round(s.no_speech_prob, 3),
            "confianza": round(s.avg_logprob, 3),
        }
        for s in segmentos
        if s.text.strip()
    ]
    resultado[archivo.name] = {"duracion": round(info.duration, 2), "segmentos": lista}
    SALIDA.write_text(json.dumps(resultado, ensure_ascii=False, indent=2), encoding="utf-8")
    texto = " ".join(s["texto"] for s in lista)[:70]
    print(f"[{i}/{len(archivos)}] {archivo.name} ({time.time() - inicio:.0f} s): {texto}", flush=True)

print("Listo:", SALIDA)
