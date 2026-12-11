"""Prueba el reconocimiento completo (huellas + seguidor) sin el juego.

Uso: python programa/probar_reconocimiento.py [ensayos por nivel, por defecto 120]

Simula lo que pasa en el juego: una pista de fondo (música o efectos del propio
juego, de los audios SIN diálogo) suena continua; a los 2 s empieza una línea de
voz. Cada 0,5 s se analizan los últimos 2 s, pasados a 44,1 kHz y de vuelta, como
la captura real. Se mide:
- si llega a mostrar el subtítulo correcto y con cuánto retraso;
- si alguna vez muestra un subtítulo equivocado;
- con solo fondo, si alguna vez muestra algo (falso positivo).
"""
import json
import random
import subprocess
import sys
from pathlib import Path

import numpy as np

from huellas import Indice, a_fs
from seguidor import MANTENER, Seguidor
from subtitulos import NIVEL_ANALISIS, SILENCIO_RMS

RAIZ = Path(__file__).resolve().parent.parent
FS_C = 44100
VENTANA, PASO, PREVIO, DESPUES, MAX_VOZ = 2.0, 0.25, 2.0, 3.0, 10.0
random.seed(11)
np.random.seed(11)

subs = json.loads((RAIZ / "transcripcion" / "final-es.json").read_text(encoding="utf-8"))
indice = Indice.cargar(RAIZ / "programa" / "indice.npz")
dur = dict(zip(indice.nombres, indice.duraciones.tolist()))
n = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 120


def leer(ruta):
    d = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(ruta), "-f", "s16le",
                        "-ac", "1", "-ar", str(FS_C), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(d, np.int16).astype(np.float32) / 32768.0


def rms(x):
    return float(np.sqrt(np.mean(x ** 2)) + 1e-9)


def textos_validos(nombre, pos):
    """Textos aceptables en la posición `pos` (incluye el que se mantiene tras terminar)."""
    return {s["texto"] for s in subs[nombre]["segmentos"]
            if s["inicio"] - 0.3 <= pos <= s["fin"] + MANTENER + 0.3}


voces = {k: leer(RAIZ / "audio-original" / k) for k in subs}
fondos = [x for r in sorted((RAIZ / "audio-original").iterdir()) if r.name not in subs
          for x in [leer(r)] if len(x) > FS_C and rms(x) > 0.01]
print(f"{len(voces)} audios con voz, {len(fondos)} pistas de fondo")


def fondo_continuo(largo):
    x = random.choice(fondos)
    reps = int(np.ceil(largo / len(x))) + 1
    x = np.tile(x, reps)
    i = random.randint(0, len(x) - largo)
    return x[i:i + largo].copy()


def correr(senal):
    """Pasa la señal por el programa; devuelve [(t, texto mostrado)]."""
    seg = Seguidor(subs, dur)
    salida = []
    t = VENTANA
    while t <= len(senal) / FS_C + 1e-9:
        v = senal[int((t - VENTANA) * FS_C):int(t * FS_C)]
        nivel = rms(v)
        silencio = nivel < SILENCIO_RMS
        c = None if silencio else indice.buscar(a_fs(v * (NIVEL_ANALISIS / nivel), FS_C))
        seg.actualizar(c, t, silencio=silencio)
        salida.append((t, seg.texto(t)))
        t += PASO
    return salida


def main():
    print("\n== Línea de voz sobre fondo continuo")
    for snr in [None, 6, 0, -6]:
        mostradas = errores = 0
        retrasos, malos = [], []
        for _ in range(n):
            nombre = random.choice(list(voces))
            v = voces[nombre][:int(MAX_VOZ * FS_C)]
            senal = np.zeros(int((PREVIO + len(v) / FS_C + DESPUES) * FS_C), np.float32)
            i0 = int(PREVIO * FS_C)
            senal[i0:i0 + len(v)] += v
            if snr is not None:
                f = fondo_continuo(len(senal))
                f *= rms(v) / rms(f) / (10 ** (snr / 20))
                senal += f
            senal = np.clip(senal, -1, 1)
            primer_seg = subs[nombre]["segmentos"][0]["inicio"]
            primera = None
            for t, txt in correr(senal):
                if txt is None:
                    continue
                pos = t - PREVIO
                if txt in textos_validos(nombre, pos) or pos > len(v) / FS_C:
                    # tras recortar la voz a MAX_VOZ, el seguidor puede seguir mostrando la línea un rato
                    if primera is None:
                        primera = t
                else:
                    errores += 1
                    if len(malos) < 3:
                        malos.append(f"{nombre} en {pos:.1f} s mostró «{txt[:50]}»")
                    break
            if primera is not None:
                mostradas += 1
                retrasos.append(primera - PREVIO - primer_seg)
        nom = "sin fondo" if snr is None else f"voz {snr:+d} dB sobre el fondo"
        print(f"{nom:27s} mostradas {mostradas}/{n}  con error {errores}  "
              f"retraso mediano {np.median(retrasos):.1f} s (p90 {np.percentile(retrasos, 90):.1f} s)")
        for m in malos:
            print("    error:", m)

    print("\n== Solo fondo, 15 s cada uno (no debe mostrar nada)")
    falsos = 0
    for _ in range(n):
        if any(txt for _, txt in correr(fondo_continuo(int(15 * FS_C)))):
            falsos += 1
    print(f"falsos positivos: {falsos} de {n} pistas ({n * 15 / 60:.0f} minutos de fondo)")


if __name__ == "__main__":
    main()
