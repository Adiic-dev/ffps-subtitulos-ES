"""Traduce la interfaz del juego: aplica el parche al ejecutable original de Steam.

El parche trae solo lo hecho para la traducción: los textos en español y, de cada imagen, los
píxeles que cambian. Las imágenes originales se leen del ejecutable de cada persona.
El resultado se compara con la huella del ejecutable que se probó; si no coincide, no se usa.
"""
from __future__ import annotations

import hashlib
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ffps_eventos as fe  # noqa: E402
import ffps_imagenes as fi  # noqa: E402
import ffps_objetos_texto as fot  # noqa: E402
import ffps_textos_eventos as fte  # noqa: E402
import leer_pantalla as lp  # noqa: E402
import traducciones_texto as tt  # noqa: E402

# Versión de Steam para la que se hizo la traducción (build 2362257) y el resultado probado.
HUELLA_ORIGINAL = "da47f0fe356d4a3f15cab9641d17beb80d490f26c7741c1ecc3ccc46e9efbf75"
HUELLA_TRADUCIDO = "92d9fa34b3f074180ade2c61db8095928cfe17308ad0d977243644b805ebba88"
# Traducciones de versiones anteriores del programa: se reconocen para poder actualizarlas.
HUELLAS_ANTERIORES = ("647ff5d2eced9c0bead3193bcbef084e9ae87c07e1ab674e12919fb8352c83b3",  # v2.0
                      "148cc40594a90b36b7895f562d0a994e3e3414c7104a84f48a5f13d403cc47e3")  # v2.0.1

# Pantalla 0 (advertencia): separación del secreto "mucha diversión"
NUMEROS_PANTALLA0 = [(2612, "<h", 74, 150), (2888, "<h", -654, -888), (2858, "<i", 8, 5)]


def huella(datos: bytes) -> str:
    return hashlib.sha256(datos).hexdigest()


def _traducir_eventos(ev):
    cambios = {}
    for s in fte.leer_cadenas(ev):
        a, tipo, num, obj, cod = s.contexto
        if a and (tipo, num) == (3, 88) and s.texto in tt.EVENTOS:
            cambios[s.pos] = tt.EVENTOS[s.texto]
    return fte.reemplazar(ev, cambios) if cambios else None


def _a16(img):
    """(valor de 16 bits, alfa) de cada píxel, en el formato en que se guardan las imágenes traducidas."""
    rgba = img.a_rgba()
    r = rgba[..., 0].astype(np.uint16) >> 3
    g = rgba[..., 1].astype(np.uint16) >> 2
    b = rgba[..., 2].astype(np.uint16) >> 3
    return ((r << 11) | (g << 5) | b).astype(np.uint16), rgba[..., 3].copy()


def _construir(o, v, a, meta):
    w, h, hsx, hsy, ax, ay = (int(x) for x in meta)
    apad = fi._pad_px(w, 1, 4)
    pix = v.astype("<u2").tobytes() + b"".join(a[y].tobytes() + b"\0" * apad for y in range(h))
    flags = (o.flags | fi.F_ALPHA) & ~fi.F_LZX
    cab = fi.CAB.pack(o.checksum, o.refs, len(pix), w, h, 7, flags, o._r, hsx, hsy, ax, ay, *o.trans)
    return fi.Imagen(o.handle, cab + pix)


def _imagenes(b, datos, avance):
    _, lista = fi.leer(b)
    pos = {h: p for h, p, _ in lista}
    handles = sorted({int(k.split("_")[0]) for k in datos.files})
    nuevas = {}
    for i, h in enumerate(handles):
        o = fi.cargar(b, h, pos[h])
        meta = datos[f"{h}_meta"]
        if f"{h}_entera_v" in datos.files:
            v, a = datos[f"{h}_entera_v"], datos[f"{h}_entera_a"]
        else:
            v, a = _a16(o)
            m = np.unpackbits(datos[f"{h}_m"])[:o.w * o.h].astype(bool).reshape(o.h, o.w)
            v[m], a[m] = datos[f"{h}_v"], datos[f"{h}_a"]
        nuevas[h] = _construir(o, v, a, meta)
        avance(0.3 + 0.15 * (i + 1) / len(handles))
    return fi.reescribir(b, nuevas, lambda x: avance(0.45 + 0.45 * x))


def traducir(b: bytes, parche_imagenes: Path, avance=lambda x: None) -> bytes:
    """Devuelve el ejecutable traducido. b debe ser el original (HUELLA_ORIGINAL)."""
    b = fe.parchar_eventos(b, 0, NUMEROS_PANTALLA0)
    n = 0
    while lp.subbloques(b, n) is not None:
        try:
            b = fe.transformar_eventos(b, n, _traducir_eventos)
        except ValueError:
            pass  # pantalla sin eventos
        n += 1
        avance(0.25 * n / 60)
    textos = {}
    for h, nombre, ps in fot.listar(b):
        if h in tt.OBJETOS:
            textos[(h, ps[0][0])] = tt.OBJETOS[h]
    b = fot.cambiar(b, textos, getattr(tt, "ANCHOS", {}))
    avance(0.3)
    with np.load(parche_imagenes) as datos:
        b = _imagenes(b, datos, avance)
    avance(0.92)
    b = fe.actualizar_proteccion(b)
    avance(0.97)
    return b


if __name__ == "__main__":
    # Prueba: python aplicar.py <exe original> <parche .npz> <exe de salida>
    import time
    t = time.time()
    origen = Path(sys.argv[1]).read_bytes()
    assert huella(origen) == HUELLA_ORIGINAL, "no es el ejecutable original de Steam"
    salida = traducir(origen, Path(sys.argv[2]), lambda x: print(f"\r{x:4.0%}", end="", flush=True))
    print()
    ok = huella(salida) == HUELLA_TRADUCIDO
    Path(sys.argv[3]).write_bytes(salida)
    print("resultado idéntico al probado" if ok else "EL RESULTADO NO COINCIDE", f"({time.time() - t:.0f} s)")
