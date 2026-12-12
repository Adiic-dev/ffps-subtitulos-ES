"""Leer y reemplazar las cadenas de texto que aparecen en la programación (eventos) de cada pantalla.

Estructura (build 289, no MFA):
  bloque de eventos: etiquetas de 4 letras; 'ERev' trae int32 tamaño y luego los grupos.
  grupo:      int16 tamaño (negativo), byte condiciones, byte acciones, uint16 flags, int16 línea, int32, int32
  cond/acc:   uint16 tamaño, int16 tipo de objeto, int16 número, uint16 objeto, int16 lista, sbyte, sbyte,
              byte parámetros, byte deftype  (+ int16 identificador solo en condiciones)
  parámetro:  int16 tamaño, int16 código, datos
  expresión:  int16 tipo, int16 número, [int16 tamaño, datos]  (0,0 termina la lista)
Una cadena es la expresión de sistema tipo -1, número 3: texto UTF-16 terminado en cero.
Al cambiar el largo de una cadena se corrigen todos los tamaños que la contienen.
"""
import struct

CODIGOS_EXPRESION = {15, 22, 23, 27, 28, 45, 46, 52, 53, 54, 59, 62}


class Sitio:
    def __init__(self, texto, pos_texto, largo_bytes, tamanos, contexto):
        self.texto = texto
        self.pos = pos_texto          # inicio del texto dentro del bloque
        self.largo = largo_bytes      # bytes del texto sin el cero final
        self.tamanos = tamanos        # lista de (posición, formato, signo)
        self.contexto = contexto      # (es_accion, tipo_objeto, numero, objeto, codigo_parametro)


def leer_cadenas(ev):
    sitios = []
    q = 0
    pos_erev = None
    pos_eres = None
    while q < len(ev):
        etiq = ev[q:q + 4]
        q += 4
        if etiq == b"ER>>":
            q += 6 + 17 * 2
            nq = struct.unpack_from("<h", ev, q)[0]
            q += 2 + nq * 4
        elif etiq == b"ERes":
            pos_eres = q  # tamaño total de los datos de eventos: el juego reserva memoria con él
            q += 4
        elif etiq == b"ERev":
            pos_erev = q
            tam = struct.unpack_from("<i", ev, q)[0]
            q += 4
            fin = q + tam
            while q < fin:
                q = _grupo(ev, q, sitios, pos_erev, pos_eres)
        elif etiq == b"ERop":
            q += 4
        elif etiq == b"<<ER":
            break
        else:
            raise ValueError(f"etiqueta desconocida {etiq!r} en {q - 4}")
    return sitios


def _grupo(ev, q, sitios, pos_erev, pos_eres):
    g0 = q
    tam = struct.unpack_from("<h", ev, q)[0]
    nc, na = ev[q + 2], ev[q + 3]
    p = q + 16
    for i in range(nc + na):
        es_accion = i >= nc
        a0 = p
        tam_a = struct.unpack_from("<H", ev, p)[0]
        tipo, num, obj = struct.unpack_from("<hhH", ev, p + 2)
        npar = ev[p + 12]
        p2 = p + 14 + (0 if es_accion else 2)
        for _ in range(npar):
            pr0 = p2
            tam_p, cod = struct.unpack_from("<hh", ev, p2)
            if cod in CODIGOS_EXPRESION:
                e = p2 + 4 + 2
                while True:
                    et, en = struct.unpack_from("<hh", ev, e)
                    if et == 0 and en == 0:
                        break
                    tam_e = struct.unpack_from("<h", ev, e + 4)[0]
                    if et == -1 and en == 3:
                        t0 = e + 6
                        t1 = t0
                        while ev[t1:t1 + 2] != b"\0\0":
                            t1 += 2
                        sitios.append(Sitio(
                            ev[t0:t1].decode("utf-16-le"), t0, t1 - t0,
                            [(e + 4, "<h", 1), (pr0, "<h", 1), (a0, "<H", 1), (g0, "<h", -1), (pos_erev, "<i", 1), (pos_eres, "<i", 1)],
                            (es_accion, tipo, num, obj, cod)))
                    e += tam_e
            p2 = pr0 + tam_p
        p = a0 + tam_a
    assert p == g0 - tam, (g0, p, tam)
    return g0 - tam


def reemplazar(ev, cambios):
    """cambios: {posición_del_texto: texto_nuevo}. Devuelve el bloque nuevo."""
    sitios = {s.pos: s for s in leer_cadenas(ev)}
    ev = bytearray(ev)
    # de atrás hacia adelante, para que las posiciones anteriores sigan valiendo
    for pos in sorted(cambios, reverse=True):
        s = sitios[pos]
        nuevo = cambios[pos].encode("utf-16-le")
        delta = len(nuevo) - s.largo
        for pt, fmt, signo in s.tamanos:
            v = struct.unpack_from(fmt, ev, pt)[0]
            struct.pack_into(fmt, ev, pt, v + signo * delta)
        ev[s.pos:s.pos + s.largo] = nuevo
    return bytes(ev)
