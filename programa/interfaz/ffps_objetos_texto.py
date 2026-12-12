"""Leer y cambiar el texto inicial de los objetos de texto (tipo 3) en el bloque Frame Items (0x2229).

Cada objeto: subbloques 0x4444 (cabecera: handle, tipo), 0x4445 (nombre), 0x4446 (propiedades), ... 0x7F7F.
Propiedades (ObjectCommon, build 289): int32 tamaño y desplazamientos int16 a cada sección; la sección de
texto está en el desplazamiento de 'objeto de sistema' (posición 36).
Texto: int32 tamaño, int32 ancho, int32 alto, int32 n, n × int32 desplazamientos; párrafo: uint16 fuente,
uint16 flags, color (4), cadena UTF-16 terminada en cero.
"""
import struct
import sys
import zlib

import ffps_paquete as fp  # noqa: E402
import leer_pantalla as lp  # noqa: E402

# desplazamientos int16 dentro de ObjectCommon que apuntan a secciones
CAMPOS_DESPL = [4, 6, 12, 14, 36, 38, 40]


def _subbloques(d, q):
    while q + 8 <= len(d):
        sid, sf, st = struct.unpack_from("<hhi", d, q)
        yield sid & 0xFFFF, sf, q, st
        q += 8 + st


def _decodificar(c, d, sid, sf, q, st):
    raw = d[q + 8:q + 8 + st]
    if sf == 3:
        return bytes(c.descifrar_modo3(raw, sid))
    if sf == 1:
        return fp.datos_bloque(d, 1, q + 8, st)
    if sf == 0:
        return bytes(raw)
    raise ValueError(sf)


def _codificar(c, datos, sid, sf):
    if sf == 0:
        return datos
    comp = zlib.compress(datos, 9)
    if sf == 1:
        return struct.pack("<II", len(datos), len(comp)) + comp
    interno = c._xor(struct.pack("<I", len(comp)) + comp)
    if (sid & 1) == 1 and c.build > 284:
        interno[0] ^= ((sid & 0xFF) ^ (sid >> 8)) & 0xFF
    return struct.pack("<I", len(datos)) + bytes(interno)


def _parrafos(props):
    t0 = struct.unpack_from("<h", props, 36)[0]
    n = struct.unpack_from("<i", props, t0 + 12)[0]
    out = []
    for i in range(n):
        off = struct.unpack_from("<i", props, t0 + 16 + 4 * i)[0]
        s0 = t0 + off + 8
        s1 = s0
        while props[s1:s1 + 2] != b"\0\0":
            s1 += 2
        out.append((i, s0, s1, props[s0:s1].decode("utf-16-le")))
    return t0, out


def listar(b):
    """[(handle, nombre, [(índice, texto)])] de los objetos de texto."""
    c, p = lp.cifrado_de(b)
    res = []
    for cid, flag, ph, pd, tam in fp.bloques(b, p):
        if cid != 0x2229:
            continue
        d = fp.datos_bloque(b, flag, pd, tam)
        h = tipo = nombre = None
        for sid, sf, q, st in _subbloques(d, 4):
            dd = _decodificar(c, d, sid, sf, q, st)
            if sid == 0x4444:
                h, tipo = struct.unpack_from("<hh", dd, 0)
            elif sid == 0x4445:
                nombre = dd.decode("utf-16-le").rstrip("\0")
            elif sid == 0x4446 and tipo == 3:
                res.append((h, nombre, [(i, t) for i, _, _, t in _parrafos(dd)[1]]))
    return res


def cambiar(b, cambios, anchos=None):
    """cambios: {(handle, índice_párrafo): texto_nuevo}; anchos: {handle: ancho nuevo del recuadro}.
    Devuelve el archivo nuevo (Frame Items reescrito)."""
    anchos = anchos or {}
    c, p = lp.cifrado_de(b)
    for cid, flag, ph, pd, tam in fp.bloques(b, p):
        if cid != 0x2229:
            continue
        assert flag == 0
        d = b[pd:pd + tam]
        salida = bytearray(d[:4])
        h = tipo = None
        hechos = 0
        for sid, sf, q, st in _subbloques(d, 4):
            bloque = d[q:q + 8 + st]
            if sid == 0x4444:
                h, tipo = struct.unpack_from("<hh", _decodificar(c, d, sid, sf, q, st), 0)
            elif sid == 0x4446 and tipo == 3 and (any(k[0] == h for k in cambios) or h in anchos):
                props = bytearray(_decodificar(c, d, sid, sf, q, st))
                t0, pars = _parrafos(props)
                if h in anchos:  # el texto traducido es más largo y no cabía en el recuadro original
                    struct.pack_into("<i", props, t0 + 4, anchos[h])
                for i, s0, s1, _ in sorted(pars, key=lambda x: -x[1]):
                    if (h, i) not in cambios:
                        continue
                    nuevo = cambios[(h, i)].encode("utf-16-le")
                    delta = len(nuevo) - (s1 - s0)
                    props[s0:s1] = nuevo
                    struct.pack_into("<i", props, 0, struct.unpack_from("<i", props, 0)[0] + delta)
                    struct.pack_into("<i", props, t0, struct.unpack_from("<i", props, t0)[0] + delta)
                    n = struct.unpack_from("<i", props, t0 + 12)[0]
                    for j in range(n):
                        po = t0 + 16 + 4 * j
                        off = struct.unpack_from("<i", props, po)[0]
                        if t0 + off + 8 > s0:
                            struct.pack_into("<i", props, po, off + delta)
                    for pc in CAMPOS_DESPL:
                        v = struct.unpack_from("<h", props, pc)[0]
                        if v > s0 - 0:
                            struct.pack_into("<h", props, pc, v + delta)
                    hechos += 1
                datos = _codificar(c, bytes(props), sid, sf)
                bloque = struct.pack("<hhi", sid, sf, len(datos)) + datos
            salida += bloque
        assert hechos == len(cambios), (hechos, len(cambios))
        cab = bytearray(b[pd - 8:pd])
        struct.pack_into("<i", cab, 4, len(salida))
        return bytes(b[:pd - 8]) + bytes(cab) + bytes(salida) + bytes(b[pd + tam:])
    raise ValueError("sin Frame Items")
