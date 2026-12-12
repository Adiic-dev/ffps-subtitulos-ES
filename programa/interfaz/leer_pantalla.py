import struct
import ffps_cifrado as fc
import ffps_paquete as fp
def cifrado_de(b):
    p = fp.saltar_pack(b, fp.inicio_datos(b)); build = struct.unpack_from("<i", b, p + 12)[0]; txt = {}
    for cid, flag, ph, pd, tam in fp.bloques(b, p):
        if cid in (0x2224, 0x223B, 0x222E): txt[cid] = fp.datos_bloque(b, flag, pd, tam).decode("utf-16-le").split("\0")[0]
    return fc.Cifrado(txt.get(0x2224), txt.get(0x223B), txt.get(0x222E), build), p
def subbloques(b, n_pantalla):
    c, p = cifrado_de(b); k = -1
    for cid, flag, ph, pd, tam in fp.bloques(b, p):
        if cid != 0x3333: continue
        k += 1
        if k != n_pantalla: continue
        d = fp.datos_bloque(b, flag, pd, tam); q = 0; out = []
        while q < len(d):
            sid, sf, st = struct.unpack_from("<hhi", d, q); sid &= 0xFFFF; raw = d[q+8:q+8+st]
            dd = c.descifrar_modo3(raw, sid) if sf == 3 else fp.datos_bloque(d, sf, q+8, st)
            out.append((sid, sf, dd)); q += 8 + st
            if sid == 0x7F7F: break
        return c, ph, pd, tam, out
