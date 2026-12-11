"""Muestra por qué regla se aceptó cada subtítulo indebido (diagnóstico).

Uso: python programa/diagnosticar.py [voces_ajenas.wav ...]
Repite la prueba de solo fondo y, si se dan, la de otras voces, e imprime las
ventanas que llevaron a mostrar algo.
"""
import random
import sys
from pathlib import Path

import numpy as np

import probar_reconocimiento as p
import seguidor as sg
from huellas import a_fs


def correr_con_registro(senal):
    s = sg.Seguidor(p.subs, p.dur)
    historia, aceptadas = [], []
    t = p.VENTANA
    while t <= len(senal) / p.FS_C + 1e-9:
        v = senal[int((t - p.VENTANA) * p.FS_C):int(t * p.FS_C)]
        c = p.indice.buscar(a_fs(v, p.FS_C))
        antes = s.actual
        s.actualizar(c, t, silencio=p.rms(v) < 0.003)
        if c:
            historia.append((round(t, 2), c.audio, round(c.posicion, 2), c.votos, c.segundo))
        if s.actual is not None and s.actual is not antes and (antes is None or s.actual.audio != antes.audio):
            aceptadas.append((t, s.actual.audio, historia[-4:]))
        t += p.PASO
    return aceptadas


random.seed(11)
np.random.seed(11)
for i in range(120):
    for t, audio, hist in correr_con_registro(p.fondo_continuo(int(15 * p.FS_C))):
        print(f"FONDO pista {i}: aceptó {audio} en {t:.2f}; últimas ventanas (t, audio, pos, votos, 2.º):")
        for h in hist:
            print("     ", h)
for ruta in sys.argv[1:]:
    v = p.leer(Path(ruta))
    for con_fondo in (False, True):
        senal = np.concatenate([np.zeros(p.FS_C, np.float32), v, np.zeros(2 * p.FS_C, np.float32)])
        if con_fondo:
            f = p.fondo_continuo(len(senal))
            senal = senal + f * (p.rms(v) / p.rms(f) / 2)
        for t, audio, hist in correr_con_registro(np.clip(senal, -1, 1)):
            print(f"VOZ {Path(ruta).name} fondo={con_fondo}: aceptó {audio} en {t:.2f}")
            for h in hist:
                print("     ", h)
