"""Lector del paquete de datos de un juego de Clickteam Fusion (formato del ejecutable).

Solo lee: devuelve dónde empieza cada bloque dentro del archivo, para luego
poder reemplazar imágenes sin tocar lo demás.
"""
import struct
import zlib

NOMBRES = {
    0x2223: "AppHeader", 0x2224: "AppName", 0x2253: "FrameItems2.5", 0x3333: "Frame",
    0x5555: "ImageOffsets", 0x5556: "FontOffsets", 0x5557: "SoundOffsets", 0x5558: "MusicOffsets",
    0x6665: "BankOffsets", 0x6666: "Images", 0x6667: "Fonts", 0x6668: "Sounds", 0x6669: "Music",
    0x7F7F: "Last",
}


def inicio_datos(b):
    """Posición donde termina la parte PE del ejecutable (como CTFAK)."""
    pe = struct.unpack_from("<H", b, 60)[0]
    nsec = struct.unpack_from("<H", b, pe + 6)[0]
    opt = struct.unpack_from("<H", b, pe + 20)[0]
    sec = pe + 24 + opt
    fin = 0
    for i in range(nsec):
        e = sec + 40 * i
        nombre = b[e:e + 8].rstrip(b"\0")
        tam, ptr = struct.unpack_from("<II", b, e + 16)
        if nombre == b".extra":
            return ptr
        fin = max(fin, ptr + tam)
    return fin


def saltar_pack(b, pos):
    """Recorre el 'pack data' (wwww...) y devuelve la posición de PAMU/PAME."""
    assert b[pos:pos + 4] == b"wwww", b[pos:pos + 8]
    i = b.find(b"PAMU", pos)
    # "PAME" solo importa si aparece antes: así no se recorre el resto del archivo (unos 100 MB)
    j = b.find(b"PAME", pos, i if i >= 0 else len(b))
    cands = [x for x in (i, j) if x >= 0]
    return min(cands)


def bloques(b, pos):
    """Itera (id, bandera, posición_cabecera, posición_datos, tamaño)."""
    assert b[pos:pos + 4] in (b"PAMU", b"PAME")
    pos += 4 + 2 + 2 + 4 + 4
    while pos < len(b):
        cid, flag, tam = struct.unpack_from("<hhi", b, pos)
        cid &= 0xFFFF
        yield cid, flag, pos, pos + 8, tam
        pos += 8 + tam
        if cid == 0x7F7F:
            break


def datos_bloque(b, flag, pdatos, tam):
    raw = b[pdatos:pdatos + tam]
    if flag == 0:
        return raw
    if flag == 1:
        dsz, csz = struct.unpack_from("<ii", raw, 0)
        return zlib.decompress(raw[8:8 + csz])
    return None  # cifrado


if __name__ == "__main__":
    import sys, collections
    b = open(sys.argv[1], "rb").read()
    d = inicio_datos(b)
    p = saltar_pack(b, d)
    print(f"datos en {d}, cabecera {b[p:p+4]} en {p}")
    cuenta = collections.Counter()
    for cid, flag, ph, pd, tam in bloques(b, p):
        cuenta[cid] += 1
        if cid in NOMBRES and cid != 0x3333:
            print(f"{NOMBRES[cid]:14s} id=0x{cid:04X} bandera={flag} cab={ph} tam={tam}")
    print("bloques distintos:", len(cuenta), "Frame:", cuenta[0x3333])
