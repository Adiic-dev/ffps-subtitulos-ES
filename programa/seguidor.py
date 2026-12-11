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
MARGEN = 2.0         # el mejor audio debe sacar 2 veces los votos del segundo (si dicen otra cosa)
CONFIRMAR_TRAS = 0.5 # s mínimos entre la ventana candidata y la que la confirma
CANDIDATO_VENCE = 1.0  # s máximos para confirmarla
VOTOS_DIRECTO = 10  # con esto se acepta sin esperar la segunda ventana (la música sola
                     # no pasó de 5 votos en 3000 ventanas; ver medir_umbral.py)


def _normalizar(texto: str | None) -> str:
    return "".join(ch for ch in (texto or "").lower() if ch.isalnum())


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
        a = _normalizar(self._texto_en(c.audio, c.posicion))
        b = _normalizar(self._texto_en(c.segundo_audio, c.segundo_posicion))
        # la misma grabación puede estar transcrita como una línea o como dos
        # (p. ej. prompt2 frente a prompt3): si un texto contiene al otro, dicen lo mismo
        return not (a and b and (a in b or b in a))

    def _salto_en_misma_linea(self, c: Coincidencia) -> bool:
        """La línea actual reconocida en OTRA posición. Pasa cuando una grabación repite
        un sonido (el final de un cuento de Candy Cadet coincide con su segundo 16): un
        salto así se acepta solo con dos ventanas que lo confirmen, nunca de inmediato."""
        return self.actual is not None and c.audio == self.actual.audio

    def actualizar(self, c: Coincidencia | None, t: float, silencio: bool = False) -> None:
        # un candidato que nadie confirmó a tiempo caduca: si esperara indefinidamente,
        # tarde o temprano otra coincidencia casual de la música lo "confirmaría"
        if self.candidato and t - self.candidato.t > CANDIDATO_VENCE:
            self.candidato = None
        if c is not None and c.votos >= VOTOS_MIN and not self._ambigua(c):
            nueva = _Ancla(c.audio, c.posicion, t)
            if self.actual and c.audio == self.actual.audio and abs(c.posicion - self.actual.en(t)) < TOLERANCIA:
                self.actual, self.ultima = nueva, t
            elif self.candidato and c.audio == self.candidato.audio and \
                    abs(c.posicion - self.candidato.en(t)) < TOLERANCIA:
                # la confirmación vale solo si la ventana es otra de verdad: dos ventanas
                # muy seguidas comparten casi todo el audio y repetirían un falso acierto
                if t - self.candidato.t >= CONFIRMAR_TRAS:
                    self.actual, self.ultima, self.candidato = nueva, t, None
                elif c.votos >= VOTOS_DIRECTO and not self._salto_en_misma_linea(c):
                    self.actual, self.ultima, self.candidato = nueva, t, None
            elif c.votos >= VOTOS_DIRECTO and not self._salto_en_misma_linea(c):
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
