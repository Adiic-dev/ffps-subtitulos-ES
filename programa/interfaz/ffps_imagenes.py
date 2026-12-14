"""Leer y reescribir el banco de imágenes de un juego de Clickteam Fusion 2.5 (formato normal).

Cada imagen del bloque 0x6666 es: handle, tamaño descomprimido, tamaño comprimido y
el bloque zlib. Dentro: cabecera de 36 bytes y los píxeles.
La tabla 0x5555 guarda, por handle, la posición de cada imagen dentro del bloque + 260.
"""
import struct
import zlib

import numpy as np

import ffps_paquete as fp

CAB = struct.Struct("<iiihhBBhhhhhBBBB")  # checksum, refs, tam_datos, w, h, modo, flags, _, hsx, hsy, ax, ay, r,g,b,a
BASE_OFFSET = 260
F_ALPHA = 1 << 4
F_LZX = 1 << 3


def _pad_px(width, punto, bytes_=2):
    pad = bytes_ - width * punto % bytes_
    if pad == bytes_:
        return 0
    return -(-pad // punto)


class Imagen:
    def __init__(self, handle, cuerpo):
        self.handle = handle
        self.cuerpo = cuerpo  # bytes descomprimidos
        (self.checksum, self.refs, self.tam, self.w, self.h, self.modo, self.flags, self._r,
         self.hsx, self.hsy, self.ax, self.ay, *self.trans) = CAB.unpack_from(cuerpo, 0)

    @property
    def pixeles(self):
        d = self.cuerpo[CAB.size:]
        if self.flags & F_LZX:
            d = zlib.decompress(d[4:])
        return d

    def a_rgba(self):
        d = self.pixeles
        w, h = self.w, self.h
        out = np.zeros((h, w, 4), np.uint8)
        pos = 0
        if self.modo == 4:
            pad = _pad_px(w, 3) * 3
            for y in range(h):
                fila = np.frombuffer(d, np.uint8, w * 3, pos).reshape(w, 3)
                out[y, :, 0] = fila[:, 2]; out[y, :, 1] = fila[:, 1]; out[y, :, 2] = fila[:, 0]
                pos += w * 3 + pad
        elif self.modo == 7:
            for y in range(h):
                v = np.frombuffer(d, "<u2", w, pos).astype(np.uint16)
                out[y, :, 0] = ((v >> 11) & 31) << 3
                out[y, :, 1] = ((v >> 5) & 63) << 2
                out[y, :, 2] = (v & 31) << 3
                pos += w * 2
        else:
            raise ValueError(f"modo {self.modo} no soportado")
        out[..., 3] = 255
        if self.flags & F_ALPHA:
            apad = _pad_px(w, 1, 4)
            for y in range(h):
                out[y, :, 3] = np.frombuffer(d, np.uint8, w, pos)
                pos += w + apad
        else:
            r, g, b, _ = self.trans
            m = (out[..., 0] == r) & (out[..., 1] == g) & (out[..., 2] == b)
            out[m, 3] = 0
        return out

    def con_rgba(self, rgba, hotspot=None, accion=None):
        """Devuelve una imagen nueva con estos píxeles, en el mismo formato del juego (16 bits + alfa).

        Si cambia el tamaño, indique el punto de anclaje (hotspot) nuevo: el juego ubica la
        imagen por ese punto. Por defecto se conservan los del original.
        """
        h, w, _ = rgba.shape
        hsx, hsy = hotspot if hotspot else (self.hsx, self.hsy)
        ax, ay = accion if accion else (self.ax, self.ay)
        assert self.modo == 7
        r = rgba[..., 0].astype(np.uint16) >> 3
        g = rgba[..., 1].astype(np.uint16) >> 2
        b_ = rgba[..., 2].astype(np.uint16) >> 3
        v = ((r << 11) | (g << 5) | b_).astype("<u2")
        apad = _pad_px(w, 1, 4)
        partes = [v.tobytes()]
        for y in range(h):
            partes.append(rgba[y, :, 3].tobytes() + b"\0" * apad)
        pix = b"".join(partes)
        flags = (self.flags | F_ALPHA) & ~F_LZX
        cab = CAB.pack(self.checksum, self.refs, len(pix), w, h, 7, flags, self._r,
                       hsx, hsy, ax, ay, *self.trans)
        return Imagen(self.handle, cab + pix)


def leer(b):
    p = fp.saltar_pack(b, fp.inicio_datos(b))
    bl = {}
    for cid, flag, ph, pd, tam in fp.bloques(b, p):
        bl.setdefault(cid, (flag, ph, pd, tam))
    flag, ph, pd, tam = bl[0x6666]
    assert flag == 0
    n = struct.unpack_from("<i", b, pd)[0]
    pos = pd + 4
    lista = []
    for _ in range(n):
        h, dsz, csz = struct.unpack_from("<iii", b, pos)
        lista.append((h, pos, 12 + csz))
        pos += 12 + csz
    return bl, lista


def cargar(b, h, pos):
    _, dsz, csz = struct.unpack_from("<iii", b, pos)
    return Imagen(h, zlib.decompress(b[pos + 12:pos + 12 + csz]))


def _comprimir_todas(reemplazos, avance):
    """Comprime las imágenes nuevas en paralelo (zlib libera el procesador entre hilos): el resultado es
    el mismo que de a una, pero usa todos los núcleos. Es lo que más tarda al traducir el juego."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    import os
    hechas = {}
    with ThreadPoolExecutor(max_workers=max(1, (os.cpu_count() or 2))) as ex:
        tareas = {ex.submit(zlib.compress, img.cuerpo, 9): h for h, img in reemplazos.items()}
        for k, t in enumerate(as_completed(tareas)):
            hechas[tareas[t]] = t.result()
            avance((k + 1) / len(tareas))
    return hechas


def reescribir(b, reemplazos, avance=lambda x: None):
    """reemplazos: {handle: Imagen}. Devuelve el ejecutable nuevo. avance(x) recibe de 0 a 1."""
    comprimidas = _comprimir_todas(reemplazos, avance)
    bl, lista = leer(b)
    flag, ph, pd, tam = bl[0x6666]
    partes = [struct.pack("<i", len(lista))]
    nuevas_pos = {}
    cursor = 4
    for h, pos, largo in lista:
        if h in reemplazos:
            cuerpo = reemplazos[h].cuerpo
            comp = comprimidas[h]
            bloque = struct.pack("<iii", h, len(cuerpo), len(comp)) + comp
        else:
            bloque = b[pos:pos + largo]
        nuevas_pos[h] = cursor
        partes.append(bloque)
        cursor += len(bloque)
    datos_img = b"".join(partes)

    # tabla de posiciones
    fo, pho, pdo, tamo = bl[0x5555]
    tabla = bytearray(fp.datos_bloque(b, fo, pdo, tamo))
    viejas = {h: pos - pd for h, pos, _ in lista}
    nvals = len(tabla) // 4
    for i in range(nvals):
        v = struct.unpack_from("<i", tabla, i * 4)[0]
        h = i + 1
        if h in viejas:
            assert v == viejas[h] + BASE_OFFSET, (h, v, viejas[h])
            struct.pack_into("<i", tabla, i * 4, nuevas_pos[h] + BASE_OFFSET)
    comp = zlib.compress(bytes(tabla), 9)
    tabla_bloque = struct.pack("<ii", len(tabla), len(comp)) + comp

    salida = bytearray()
    salida += b[:ph]
    salida += struct.pack("<hhi", 0x6666, 0, len(datos_img)) + datos_img
    assert pho == pd + tam, "la tabla debe ir justo después de las imágenes"
    salida += struct.pack("<hhi", 0x5555, fo, len(tabla_bloque)) + tabla_bloque
    salida += b[pdo + tamo:]
    return bytes(salida)
