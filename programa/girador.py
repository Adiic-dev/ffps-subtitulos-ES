"""Indicador de actividad: un arco que gira, para que se note que el programa sigue trabajando."""
from __future__ import annotations

import tkinter as tk

ETAPAS = ((0.0, "Traduciendo los textos"), (0.3, "Preparando las imágenes"), (0.45, "Comprimiendo las imágenes"),
          (0.92, "Comprobando el resultado"), (0.98, "Guardando"))


def etapa(avance: float) -> str:
    """Qué está haciendo la traducción del juego, según su avance."""
    texto = ETAPAS[0][1]
    for desde, nombre in ETAPAS:
        if avance >= desde:
            texto = nombre
    return texto


class Girador(tk.Canvas):
    def __init__(self, padre, fondo: str, color: str, tam: int = 16):
        super().__init__(padre, width=tam, height=tam, bg=fondo, highlightthickness=0, bd=0)
        self.arco = self.create_arc(2, 2, tam - 2, tam - 2, start=0, extent=100, style="arc", outline=color,
                                    width=2.5)
        self.angulo = 0
        self.activo = False

    def iniciar(self):
        if not self.activo:
            self.activo = True
            self._paso()

    def detener(self):
        self.activo = False

    def _paso(self):
        if not self.activo or not self.winfo_exists():
            return
        self.angulo = (self.angulo - 24) % 360
        self.itemconfigure(self.arco, start=self.angulo)
        self.after(40, self._paso)


class BarraSuave:
    """Mueve el valor mostrado de una barra hacia el real poco a poco, para que avance sin saltos."""

    def __init__(self, barra):
        self.barra = barra
        self.mostrado = 0.0

    def poner(self, real: float):
        if real < self.mostrado:
            self.mostrado = real
        self.mostrado += (real - self.mostrado) * 0.25
        self.barra["value"] = self.mostrado
