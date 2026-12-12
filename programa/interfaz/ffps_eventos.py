"""Cambiar números en la programación (eventos) de una pantalla, sin mover nada más del archivo.

El bloque de eventos va comprimido y cifrado. Se descifra, se cambian los bytes, se vuelve a
comprimir y cifrar, y se rellena hasta el tamaño original para que todo lo demás quede en su lugar.
"""
import struct
import sys
import zlib

import leer_pantalla as lp  # noqa: E402


def parchar_eventos(b, n_pantalla, cambios):
    """cambios: lista de (offset, formato_struct, valor_esperado, valor_nuevo) dentro del bloque 0x333D."""
    def f(ev):
        ev = bytearray(ev)
        for off, fmt, viejo, nuevo in cambios:
            actual = struct.unpack_from(fmt, ev, off)[0]
            assert actual == viejo, (off, actual, viejo)
            struct.pack_into(fmt, ev, off, nuevo)
        return bytes(ev)
    return transformar_eventos(b, n_pantalla, f)


def transformar_eventos(b, n_pantalla, funcion):
    """Reemplaza el bloque de eventos de una pantalla por funcion(eventos_descifrados)."""
    c, ph, pd, tam, _ = lp.subbloques(b, n_pantalla)
    d = bytes(b[pd:pd + tam])  # el bloque Frame (bandera 0)
    q = 0
    while q < len(d):
        sid, sf, st = struct.unpack_from("<hhi", d, q)
        sid &= 0xFFFF
        if sid == 0x333D:
            assert sf == 3
            raw = d[q + 8:q + 8 + st]
            ev = funcion(bytes(c.descifrar_modo3(raw, sid)))
            if ev is None:
                return b
            # comprimir hasta caber en el tamaño original
            dsz = len(ev)
            comp = zlib.compress(bytes(ev), 9)  # igual que el original (otras variantes las rechaza el juego)
            # sin relleno: el juego exige que el bloque mida exactamente lo comprimido
            interno = struct.pack("<I", len(comp)) + comp
            r = c._xor(interno)
            if (sid & 1) == 1 and c.build > 284:
                r[0] ^= ((sid & 0xFF) ^ (sid >> 8)) & 0xFF
            nuevo_raw = struct.pack("<I", dsz) + bytes(r)
            assert bytes(c.descifrar_modo3(nuevo_raw, sid)) == bytes(ev)
            nuevo_frame = d[:q] + struct.pack("<hhi", 0x333D, sf, len(nuevo_raw)) + nuevo_raw + d[q + 8 + st:]
            # cabecera del bloque Frame (8 bytes antes de sus datos) con el tamaño nuevo
            cab = bytearray(b[pd - 8:pd])
            struct.pack_into("<i", cab, 4, len(nuevo_frame))
            return bytes(b[:pd - 8]) + bytes(cab) + nuevo_frame + bytes(b[pd + tam:])
        q += 8 + st
    raise ValueError("sin eventos")


def _suma(data):
    import numpy as np
    r = 0
    n = len(data) >> 2
    for v in np.frombuffer(data[:n * 4], "<u4").tolist():
        r = (v + (r >> 31) + 2 * r) & 0xFFFFFFFF
    for x in data[n * 4:]:
        r = (((r >> 31) + x) + 2 * r) & 0xFFFFFFFF
    return (r & 0xFFFFFF00) | ((r & 0xFF) ^ 13)


def actualizar_proteccion(b):
    """Recalcula el bloque 'Protection' (0x2242): suma de control desde el bloque 0x222F hasta él."""
    import ffps_paquete as fp
    c, p = lp.cifrado_de(b)
    ini = None
    for cid, flag, ph, pd, tam in fp.bloques(b, p):
        if cid == 0x222F:
            ini = ph
        if cid == 0x2242:
            assert flag == 2 and tam == 4 and ini is not None
            valor = _suma(b[ini:ph])
            salida = bytearray(b)
            salida[pd:pd + 4] = c._xor(struct.pack("<I", valor))
            return bytes(salida)
    raise ValueError("sin bloque de protección")
