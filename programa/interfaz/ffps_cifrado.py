"""Cifrado de bloques de Clickteam Fusion 2.5 (modo 3: comprimido y cifrado), en ambos sentidos.

Adaptado de CTFAK (Memory/Decryption.cs). El flujo es tipo RC4: cifrar y descifrar son la misma
operación XOR, así que se puede volver a cifrar un bloque modificado.
"""
import struct
import zlib

MAGIC = 54


def _key_string(s):
    out = []
    for ch in s:
        c = ord(ch)
        if c & 0xFF:
            out.append(c & 0xFF)
        if (c >> 8) & 0xFF:
            out.append((c >> 8) & 0xFF)
    return out


def _make_key(datos):
    n = len(datos)
    d = (datos + [0] * 256)[:256]
    ultimo = MAGIC
    v = MAGIC
    for i in range(n + 1):
        v = ((v << 7) + (v >> 1)) & 0xFF
        d[i] ^= v
        ultimo = (ultimo + d[i] * ((v & 1) + 2)) & 0xFF
    d[n + 1] = ultimo
    return d


def _tabla(clave):
    buf = list(range(256))
    rot = lambda x: ((x << 7) | (x >> 1)) & 0xFF
    accum = hashv = MAGIC
    nunca = True
    i2 = 0
    key = 0
    for i in range(256):
        hashv = rot(hashv)
        if nunca:
            accum = (accum + (2 if (hashv & 1) == 0 else 3)) & 0xFF
            accum = (accum * clave[key]) & 0xFF
        if hashv == clave[key]:
            hashv = rot(MAGIC)
            key = 0
            nunca = False
        i2 = (i2 + ((hashv ^ clave[key]) + buf[i])) & 0xFF
        buf[i2], buf[i] = buf[i], buf[i2]
        key = (key + 1) & 0xFF
    return buf


_FLUJOS = {}   # clave -> secuencia ya calculada (cada pantalla crea su propio Cifrado con la misma clave)


class Cifrado:
    def __init__(self, nombre, copyright, editor, build):
        if build > 284:
            partes = (nombre, copyright, editor)
        else:
            partes = (editor, nombre, copyright)
        datos = []
        for p in partes:
            datos += _key_string(p or "")
        self.tabla = _tabla(_make_key(datos))
        self.build = build

    def _flujo(self, n):
        """Los primeros n bytes de la secuencia con que se cifra. Es siempre la misma (solo depende de la
        clave), así que se calcula una vez y se reutiliza: calcularla byte a byte en Python es lento."""
        hecho = _FLUJOS.get(bytes(self.tabla))
        if hecho is None or len(hecho[0]) < n:
            t = list(self.tabla)
            i = i2 = 0
            out = bytearray(max(n, 1 << 16, 2 * len(hecho[0]) if hecho else 0))
            for j in range(len(out)):
                i = (i + 1) & 0xFF
                i2 = (i2 + t[i]) & 0xFF
                t[i], t[i2] = t[i2], t[i]
                out[j] = t[(t[i] + t[i2]) & 0xFF]
            _FLUJOS[bytes(self.tabla)] = hecho = (bytes(out),)
        return hecho[0]

    def _xor(self, data):
        import numpy as np
        n = len(data)
        flujo = np.frombuffer(self._flujo(n), np.uint8, n)
        return bytearray((np.frombuffer(bytes(data), np.uint8) ^ flujo).tobytes())

    def descifrar_modo3(self, raw, cid):
        dsz = struct.unpack_from("<I", raw, 0)[0]
        r = bytearray(raw[4:])
        if (cid & 1) == 1 and self.build > 284:
            r[0] ^= ((cid & 0xFF) ^ (cid >> 8)) & 0xFF
        r = self._xor(r)
        csz = struct.unpack_from("<I", r, 0)[0]
        datos = zlib.decompress(bytes(r[4:4 + csz]))
        assert len(datos) == dsz
        return datos

    def cifrar_modo3(self, datos, cid):
        comp = zlib.compress(datos, 9)
        r = self._xor(struct.pack("<I", len(comp)) + comp)
        if (cid & 1) == 1 and self.build > 284:
            r[0] ^= ((cid & 0xFF) ^ (cid >> 8)) & 0xFF
        return struct.pack("<I", len(datos)) + bytes(r)
