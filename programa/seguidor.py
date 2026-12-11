"""Decide qué subtítulo mostrar a partir de los reconocimientos sucesivos.

Una línea se acepta solo cuando dos ventanas seguidas reconocen el mismo audio y
la posición avanzó lo que avanzó el reloj (la música no logra eso por azar).
Después se sigue el audio con el reloj y se reconfirma con cada ventana.
"""
from __future__ import annotations

from dataclasses import dataclass

from huellas import Coincidencia

VOTOS_MIN = 4        # votos mínimos para considerar una ventana
TOLERANCIA = 0.25    # s de diferencia admitida entre la posición esperada y la reconocida
PERDIDA = 2.5        # s sin reconfirmar (con sonido) para dar la línea por cortada
MANTENER = 1.5       # s que un subtítulo puede quedar después de que termina su voz
MARGEN = 1.5         # el mejor audio debe sacar 1,5 veces los votos del segundo (si dicen otra cosa)


@dataclass
class _Ancla:
    audio: str
    pos: float
    t: float

    def en(self, t: float) -> float:
        return self.pos + (t - self.t)


class Seguidor:
    def __init__(self, subtitulos: dict, duraciones: dict[str, float]):
        self.subs = subtitulos
        self.dur = duraciones
        self.actual: _Ancla | None = None
        self.candidato: _Ancla | None = None
        self.ultima = 0.0

    def _texto_en(self, audio: str, pos: float) -> str | None:
        for s in self.subs[audio]["segmentos"]:
            if s["inicio"] - 0.3 <= pos <= s["fin"] + 0.3:
                return s["texto"]
        return None

    def _ambigua(self, c: Coincidencia) -> bool:
        """Dos audios casi empatados que dicen cosas distintas (p. ej. los tres cuentos
        de Candy Cadet empiezan con la misma grabación): mejor esperar que adivinar."""
        if c.segundo_audio is None or c.votos >= MARGEN * c.segundo:
            return False
        return self._texto_en(c.audio, c.posicion) != self._texto_en(c.segundo_audio, c.segundo_posicion)

    def actualizar(self, c: Coincidencia | None, t: float, silencio: bool = False) -> None:
        if c is not None and c.votos >= VOTOS_MIN and not self._ambigua(c):
            nueva = _Ancla(c.audio, c.posicion, t)
            if self.actual and c.audio == self.actual.audio and abs(c.posicion - self.actual.en(t)) < TOLERANCIA:
                self.actual, self.ultima = nueva, t
            elif self.candidato and c.audio == self.candidato.audio and \
                    abs(c.posicion - self.candidato.en(t)) < TOLERANCIA:
                self.actual, self.ultima, self.candidato = nueva, t, None
            else:
                self.candidato = nueva
        elif silencio:
            self.ultima = t  # una pausa dentro de la grabación no corta la línea
        if self.actual:
            pos = self.actual.en(t)
            if t - self.ultima > PERDIDA or pos > self.dur[self.actual.audio] + MANTENER:
                self.actual = None

    def texto(self, t: float) -> str | None:
        if not self.actual:
            return None
        pos = self.actual.en(t)
        segs = self.subs[self.actual.audio]["segmentos"]
        for i, s in enumerate(segs):
            siguiente = segs[i + 1]["inicio"] if i + 1 < len(segs) else float("inf")
            if s["inicio"] <= pos < min(siguiente, s["fin"] + MANTENER):
                return s["texto"]
        return None
