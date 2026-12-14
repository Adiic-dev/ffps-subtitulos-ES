"""Huella acústica: reconoce qué audio suena y en qué segundo va.

Método de pares de picos (el de las aplicaciones tipo Shazam): se buscan los
picos del espectrograma y cada par de picos cercanos forma una huella
(frecuencia 1, frecuencia 2, distancia en el tiempo). Un audio se reconoce
cuando muchas huellas coinciden con el mismo desfase de tiempo, cosa que la
música o el ruido de fondo no producen por casualidad.
"""
from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

# scipy tarda varios segundos en cargar y solo se usaban dos funciones: se calculan con numpy.
# Dan el mismo resultado que scipy.ndimage.maximum_filter y scipy.signal.resample_poly (comprobado).

FS = 8000            # frecuencia de trabajo (la voz cabe de sobra)
NFFT = 512
SALTO = 256          # 32 ms por cuadro
SEG_POR_CUADRO = SALTO / FS
VECINDAD = (11, 7)   # (bins de frecuencia, cuadros) para decidir si algo es pico
ABANICO = 10         # con cuántos picos posteriores se empareja cada pico
DT_MAX = 40          # hasta ~1,3 s de distancia entre los dos picos del par
DF_MAX = 80


def leer_archivo(ruta: Path) -> np.ndarray:
    """Decodifica cualquier formato a mono, FS Hz, float32 (con ffmpeg)."""
    datos = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-i", str(ruta),
         "-f", "s16le", "-ac", "1", "-ar", str(FS), "-"],
        capture_output=True, check=True).stdout
    return np.frombuffer(datos, np.int16).astype(np.float32) / 32768.0


def _filtro_fir(paso: int) -> np.ndarray:
    """El mismo filtro que arma resample_poly para bajar 'paso' veces: firwin con ventana de Kaiser (5,0)."""
    medio = 10 * paso
    m = np.arange(2 * medio + 1) - medio
    h = np.sinc(m / paso) / paso * np.kaiser(2 * medio + 1, 5.0)
    return h / h.sum()


_FILTROS: dict[int, np.ndarray] = {}


def maximo_local(x: np.ndarray, tam: tuple[int, int]) -> np.ndarray:
    """Igual que scipy.ndimage.maximum_filter(x, size=tam) (bordes en modo 'reflect')."""
    for eje, t in enumerate(tam):
        pad = [(0, 0), (0, 0)]
        pad[eje] = (t // 2, (t - 1) // 2)
        x = sliding_window_view(np.pad(x, pad, mode="symmetric"), t, axis=eje).max(axis=-1)
    return x


def a_fs(senal: np.ndarray, fs_origen: int) -> np.ndarray:
    """Convierte la captura (por ejemplo 48 kHz) a FS."""
    fs_origen = int(fs_origen)
    if fs_origen == FS:
        return senal.astype(np.float32)
    if fs_origen % FS == 0:   # el caso de siempre (48 kHz): filtrar y quedarse con una de cada 'paso' muestras
        paso = fs_origen // FS
        h = _FILTROS.setdefault(paso, _filtro_fir(paso))
        n = -(-len(senal) // paso)
        y = np.convolve(senal.astype(np.float64), h)[10 * paso::paso][:n]
        return np.pad(y, (0, n - len(y))).astype(np.float32)
    from scipy.signal import resample_poly   # otras frecuencias: poco común
    g = np.gcd(fs_origen, FS)
    return resample_poly(senal, FS // g, fs_origen // g).astype(np.float32)


def picos(senal: np.ndarray) -> np.ndarray:
    """Devuelve una matriz (n, 2) con [cuadro, bin] de cada pico, ordenada por cuadro."""
    if len(senal) < NFFT:
        return np.zeros((0, 2), np.int32)
    n = 1 + (len(senal) - NFFT) // SALTO
    idx = np.arange(NFFT)[None, :] + SALTO * np.arange(n)[:, None]
    marcos = senal[idx] * np.hanning(NFFT).astype(np.float32)
    espec = np.log(np.abs(np.fft.rfft(marcos, axis=1)) + 1e-6).T   # (bins, cuadros)
    espec[:4] = espec.min()                                         # sin zumbido grave
    es_max = maximo_local(espec, VECINDAD) == espec
    umbral = np.median(espec) + 1.5                                 # descarta el piso de ruido
    f, t = np.nonzero(es_max & (espec > umbral) & (espec > np.log(1e-3)))
    orden = np.argsort(t, kind="stable")
    return np.stack([t[orden], f[orden]], axis=1).astype(np.int32)


def huellas(senal: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Devuelve (hashes int64, cuadro del primer pico de cada par)."""
    p = picos(senal)
    hs, ts = [], []
    for i in range(len(p)):
        t1, f1 = p[i]
        n = 0
        for j in range(i + 1, len(p)):
            t2, f2 = p[j]
            dt = t2 - t1
            if dt > DT_MAX:
                break
            if dt < 1 or abs(int(f2) - int(f1)) > DF_MAX:
                continue
            hs.append((int(f1) << 16) | (int(f2) << 6) | int(dt))
            ts.append(t1)
            n += 1
            if n >= ABANICO:
                break
    return np.array(hs, np.int64), np.array(ts, np.int32)


@dataclass
class Coincidencia:
    audio: str
    posicion: float   # segundo del audio original que corresponde al FINAL de la ventana
    votos: int
    segundo: int      # votos del segundo mejor audio (para medir cuán claro es)
    segundo_audio: str | None = None
    segundo_posicion: float = 0.0


class Indice:
    """Base de huellas de los audios con diálogo."""

    def __init__(self, nombres, hashes, audio_id, tiempos, duraciones):
        self.nombres = list(nombres)
        orden = np.argsort(hashes, kind="stable")
        self.hashes = hashes[orden]
        self.audio_id = audio_id[orden]
        self.tiempos = tiempos[orden]
        self.duraciones = np.asarray(duraciones, np.float32)

    @classmethod
    def construir(cls, rutas: dict[str, Path], excluir: set[int] | None = None) -> "Indice":
        """`excluir`: huellas que no se indexan (las de la música y los efectos)."""
        excluir_arr = np.array(sorted(excluir or ()), np.int64)
        nombres, hs, ids, ts, durs = [], [], [], [], []
        for i, (nombre, ruta) in enumerate(sorted(rutas.items())):
            senal = leer_archivo(ruta)
            h, t = huellas(senal)
            quedan = ~np.isin(h, excluir_arr)
            h, t = h[quedan], t[quedan]
            nombres.append(nombre)
            hs.append(h)
            ts.append(t)
            ids.append(np.full(len(h), i, np.int32))
            durs.append(len(senal) / FS)
        return cls(nombres, np.concatenate(hs), np.concatenate(ids), np.concatenate(ts), durs)

    def guardar(self, ruta: Path) -> None:
        np.savez_compressed(ruta, nombres=np.array(self.nombres), hashes=self.hashes,
                            audio_id=self.audio_id, tiempos=self.tiempos, duraciones=self.duraciones)

    @classmethod
    def cargar(cls, ruta: Path) -> "Indice":
        d = np.load(ruta)
        return cls(d["nombres"].tolist(), d["hashes"], d["audio_id"], d["tiempos"], d["duraciones"])

    def buscar(self, senal: np.ndarray) -> Coincidencia | None:
        """Reconoce la ventana `senal` (a FS). Devuelve el mejor audio o None."""
        h, tq = huellas(senal)
        if len(h) == 0:
            return None
        izq = np.searchsorted(self.hashes, h, "left")
        der = np.searchsorted(self.hashes, h, "right")
        largo = der - izq
        if largo.sum() == 0:
            return None
        rep = np.repeat(np.arange(len(h)), largo)
        pos = np.concatenate([np.arange(a, b) for a, b in zip(izq, der) if b > a])
        ids = self.audio_id[pos]
        desfase = self.tiempos[pos] - tq[rep]
        # votos por (audio, desfase); se suman los desfases vecinos (±1 cuadro)
        clave = ids.astype(np.int64) * 100000 + (desfase + 50000)
        unicas, cuentas = np.unique(clave, return_counts=True)
        dic = dict(zip(unicas.tolist(), cuentas.tolist()))
        mejor_por_audio: dict[int, tuple[int, int]] = {}
        for k, c in dic.items():
            total = c + dic.get(k - 1, 0) + dic.get(k + 1, 0)
            a = k // 100000
            if total > mejor_por_audio.get(a, (0, 0))[0]:
                mejor_por_audio[a] = (total, k % 100000 - 50000)
        ranking = sorted(mejor_por_audio.items(), key=lambda x: -x[1][0])
        # el cuadro 0 de la ventana es el cuadro d del original: el final de la ventana
        # corresponde a d·SALTO + len(senal) muestras del original
        def pos(d):
            return float((d * SALTO + len(senal)) / FS)

        a, (votos, d) = ranking[0]
        if len(ranking) > 1:
            a2, (votos2, d2) = ranking[1]
            return Coincidencia(self.nombres[a], pos(d), int(votos), int(votos2), self.nombres[a2], pos(d2))
        return Coincidencia(self.nombres[a], pos(d), int(votos), 0)
