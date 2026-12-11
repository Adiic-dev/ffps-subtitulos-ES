"""Mide cuántos votos logra la música/efectos sola y cuántos una voz real en su
primera ventana, para fijar el umbral de aceptación inmediata (seguidor.VOTOS_DIRECTO).

Uso: python programa/medir_umbral.py
"""
import random

import numpy as np

import probar_reconocimiento as p
from huellas import a_fs

random.seed(5)
L = int(p.VENTANA * p.FS_C)

fondo = []
for _ in range(3000):
    c = p.indice.buscar(a_fs(p.fondo_continuo(L), p.FS_C))
    fondo.append(c.votos if c else 0)
fondo = np.array(fondo)
print(f"Solo fondo (3000 ventanas): máximo {fondo.max()}, p99.9 {np.percentile(fondo, 99.9):.0f}, "
      f"p99 {np.percentile(fondo, 99):.0f}")

# voz: ventanas que terminan 1,0 s después del inicio de la primera línea, con fondo a 0 dB
voz = []
for nombre, v in p.voces.items():
    ini = int((p.subs[nombre]["segmentos"][0]["inicio"]) * p.FS_C)
    fin = ini + int(1.0 * p.FS_C)
    trozo = np.zeros(L, np.float32)
    seg = v[max(0, fin - L):fin]
    trozo[L - len(seg):] = seg
    f = p.fondo_continuo(L)
    f *= p.rms(seg) / p.rms(f)
    c = p.indice.buscar(a_fs(np.clip(trozo + f, -1, 1), p.FS_C))
    voz.append(c.votos if c and c.audio == nombre else 0)
voz = np.array(voz)
for u in (8, 10, 12, 15, 20):
    print(f"umbral {u:2d}: voz reconocida de inmediato en {np.mean(voz >= u) * 100:.0f} % de las líneas")
