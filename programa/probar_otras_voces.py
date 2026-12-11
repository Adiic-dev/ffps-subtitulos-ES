"""Comprueba que otras voces (un video, otra persona) no disparan subtítulos,
aunque digan las mismas palabras que el juego.

Uso: python programa/probar_otras_voces.py archivo1.wav [archivo2.wav ...]
Cada archivo se pasa solo y mezclado con música del juego.
"""
import random
import sys
from pathlib import Path

import numpy as np

import probar_reconocimiento as p  # reutiliza índice, lectura y simulación (corre sus pruebas al importar)

random.seed(3)
print("\n== Otras voces")
fallas = 0
for ruta in sys.argv[1:]:
    v = p.leer(Path(ruta))
    for con_fondo in (False, True):
        senal = np.concatenate([np.zeros(p.FS_C, np.float32), v, np.zeros(2 * p.FS_C, np.float32)])
        if con_fondo:
            f = p.fondo_continuo(len(senal))
            senal = senal + f * (p.rms(v) / p.rms(f) / 2)
        mostrados = {txt for _, txt in p.correr(np.clip(senal, -1, 1)) if txt}
        if mostrados:
            fallas += 1
        print(f"{Path(ruta).name:10s} {'con música' if con_fondo else 'sola      '}: "
              f"{'mostró ' + str(mostrados) if mostrados else 'no mostró nada'}")
print(f"\n{fallas} casos con subtítulo indebido")
