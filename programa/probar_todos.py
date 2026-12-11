"""Prueba real de los 115 audios sin jugar: los reproduce por el altavoz y el
programa los reconoce escuchando el sonido del equipo, igual que durante el juego.

Uso: python programa/probar_todos.py [--solo NOMBRE] [--desde N] [--pausa S]
  --solo NOMBRE  prueba solo esos audios, separados por coma (p. ej. --solo Part2A.wav,Shh2.mp3)
  --desde N      empieza desde el audio número N (para retomar)
  --pausa S      segundos de silencio entre audios (por defecto 3)

Muestra la franja de subtítulos mientras tanto. Ctrl+Alt+Q detiene la prueba.
Al final escribe transcripcion/prueba-real.md con el resultado de cada audio.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import threading
import time
from pathlib import Path

import numpy as np
import soundcard as sc

from huellas import Indice
from seguidor import MANTENER, Seguidor
import subtitulos
from subtitulos import FS_CAPTURA, Atajos, Captura, Franja, Reconocedor

subtitulos.cargar_librerias()   # el programa las carga durante su ventana de carga
subtitulos.cargar_soundcard()

RAIZ = Path(__file__).resolve().parent.parent


def leer(ruta: Path) -> np.ndarray:
    d = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(ruta), "-f", "s16le",
                        "-ac", "1", "-ar", str(FS_CAPTURA), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(d, np.int16).astype(np.float32) / 32768.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo")
    ap.add_argument("--desde", type=int, default=1)
    ap.add_argument("--pausa", type=float, default=3.0)
    ap.add_argument("--diagnostico", action="store_true")
    args = ap.parse_args()

    subs = json.loads((RAIZ / "transcripcion" / "final-es.json").read_text(encoding="utf-8"))
    indice = Indice.cargar(RAIZ / "programa" / "indice.npz")
    seguidor = Seguidor(subs, dict(zip(indice.nombres, indice.duraciones.tolist())))
    nombres = args.solo.split(",") if args.solo else sorted(subs)[args.desde - 1:]

    captura = Captura()
    captura.start()
    reconocedor = Reconocedor(captura, indice, seguidor, diagnostico=args.diagnostico)
    reconocedor.start()
    franja = Franja(reconocedor.texto)
    detener = threading.Event()
    Atajos(franja.alternar, lambda: (detener.set(), franja.cerrar())).start()

    registro: list[tuple[float, str | None]] = []   # (momento, texto mostrado)

    def muestrear():
        while not detener.is_set():
            registro.append((time.monotonic(), reconocedor.texto()))
            time.sleep(0.1)

    resultados = []

    def reproducir():
        time.sleep(3)  # que la captura llene su primera ventana
        altavoz = sc.default_speaker()
        total = len(nombres)
        for i, nombre in enumerate(nombres, 1):
            if detener.is_set():
                break
            audio = leer(RAIZ / "audio-original" / nombre)
            print(f"[{i}/{total}] {nombre} ({len(audio) / FS_CAPTURA:.1f} s)", flush=True)
            t0 = time.monotonic()
            altavoz.play(audio, samplerate=FS_CAPTURA)
            t1 = time.monotonic()
            time.sleep(args.pausa)
            resultados.append(evaluar(nombre, t0, t1))
            print("    " + resultados[-1]["resumen"], flush=True)
        detener.set()
        franja.cerrar()

    def evaluar(nombre, t0, t1):
        segs = subs[nombre]["segmentos"]
        validos = {s["texto"] for s in segs}
        vistos = [(t, x) for t, x in registro if t0 <= t <= t1 + MANTENER + 0.5 and x]
        ajenos = sorted({x for _, x in vistos if x not in validos})
        mostrados = {x for _, x in vistos if x in validos}
        retraso = (vistos[0][0] - t0 - segs[0]["inicio"]) if vistos and not ajenos else None
        if ajenos:
            estado = "ERROR"
        elif not mostrados:
            estado = "NO SE MOSTRÓ"
        elif len(mostrados) < len(validos):
            estado = "PARCIAL"
        else:
            estado = "OK"
        resumen = f"{estado}: {len(mostrados)}/{len(validos)} subtítulos"
        if retraso is not None:
            resumen += f", primer subtítulo a {retraso:.1f} s"
        if ajenos:
            resumen += f"; mostró textos de otro audio: {ajenos[:2]}"
        return {"nombre": nombre, "estado": estado, "resumen": resumen,
                "faltan": [s["texto"] for s in segs if s["texto"] not in mostrados]}

    threading.Thread(target=muestrear, daemon=True).start()
    threading.Thread(target=reproducir, daemon=True).start()
    franja.raiz.mainloop()
    detener.set()

    cuenta = {e: sum(r["estado"] == e for r in resultados) for e in ("OK", "PARCIAL", "NO SE MOSTRÓ", "ERROR")}
    lineas = ["# Prueba real (audio por el altavoz)", "",
              f"{time.strftime('%Y-%m-%d %H:%M')}: {len(resultados)} audios. " +
              ", ".join(f"{k}: {v}" for k, v in cuenta.items()), "",
              "PARCIAL suele ser normal en líneas muy cortas seguidas (el subtítulo anterior se mantiene).", ""]
    for r in resultados:
        lineas.append(f"- **{r['nombre']}**: {r['resumen']}")
        if r["estado"] != "OK":
            lineas += [f"  - no se vio: «{t}»" for t in r["faltan"][:5]]
    salida = RAIZ / "transcripcion" / ("prueba-real.md" if not args.solo else "prueba-real-solo.md")
    salida.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print("\n" + lineas[2] + f"\nInforme: {salida}", flush=True)


if __name__ == "__main__":
    main()
