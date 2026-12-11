"""Ventana de carga animada: se muestra mientras el programa carga sus librerías.

Las imágenes las genera scripts/generar_carga.py (empaquetado/carga-*).
Si falta algo o falla la ventana, la carga sigue igual, solo que sin animación.
"""
from __future__ import annotations

import json
import sys
import threading
import time
import tkinter as tk
from pathlib import Path

MINIMO = 1.2   # segundos: al menos un ciclo completo del baile, para que no parpadee


def _carpeta() -> Path | None:
    raiz = Path(__file__).resolve().parent
    for d in (Path(getattr(sys, "_MEIPASS", raiz)), raiz.parent / "empaquetado"):
        if (d / "carga.json").exists():
            return d
    return None


def con_ventana_de_carga(trabajo):
    """Ejecuta trabajo() en segundo plano mostrando la ventana de carga, y devuelve su resultado."""
    resultado: dict = {}

    def correr():
        try:
            resultado["valor"] = trabajo()
        except BaseException as e:   # se vuelve a lanzar en el hilo principal
            resultado["error"] = e

    hilo = threading.Thread(target=correr, daemon=True)
    hilo.start()
    try:
        _animar(hilo)
    except Exception:
        pass          # sin ventana: se espera igual
    hilo.join()
    if "error" in resultado:
        raise resultado["error"]
    return resultado["valor"]


def _animar(hilo: threading.Thread):
    carpeta = _carpeta()
    if carpeta is None:
        return
    datos = json.loads((carpeta / "carga.json").read_text(encoding="utf-8"))

    raiz = tk.Tk()
    raiz.overrideredirect(True)
    raiz.attributes("-topmost", True)
    fondo = tk.PhotoImage(file=str(carpeta / "carga-fondo.png"))
    tira = tk.PhotoImage(file=str(carpeta / "carga-baile.png"))
    w, h = datos["ancho"], datos["alto"]
    cuadros = []
    for i in range(datos["cuadros"]):
        c = tk.PhotoImage(width=w, height=h)
        c.tk.call(c, "copy", tira, "-from", 0, i * h, w, (i + 1) * h)
        cuadros.append(c)

    ancho, alto = fondo.width(), fondo.height()
    x = (raiz.winfo_screenwidth() - ancho) // 2
    y = (raiz.winfo_screenheight() - alto) // 2
    raiz.geometry(f"{ancho}x{alto}+{x}+{y}")
    lienzo = tk.Canvas(raiz, width=ancho, height=alto, highlightthickness=0, bd=0)
    lienzo.pack()
    lienzo.create_image(0, 0, image=fondo, anchor="nw")
    baile = lienzo.create_image(datos["x"], datos["y"], image=cuadros[0], anchor="nw")

    inicio = time.monotonic()
    ms = datos["ms"]

    def paso():
        transcurrido = time.monotonic() - inicio
        if not hilo.is_alive() and transcurrido >= MINIMO:
            raiz.destroy()
            return
        # el cuadro sale del reloj, no de un contador: si algo se demora, el baile no se atrasa
        lienzo.itemconfigure(baile, image=cuadros[int(transcurrido * 1000 / ms) % len(cuadros)])
        raiz.after(15, paso)

    paso()
    raiz.mainloop()
