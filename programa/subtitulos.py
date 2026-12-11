"""Subtítulos en español para Freddy Fazbear's Pizzeria Simulator.

Escucha lo que suena en el equipo, reconoce qué línea de voz del juego es y
muestra su subtítulo en una franja transparente encima de todo. No toca el juego.

Uso: python programa/subtitulos.py [--diagnostico] [--prueba]
  --diagnostico  muestra en la consola lo que va reconociendo
  --prueba       muestra un subtítulo de ejemplo para ver tamaño y posición

Atajos (funcionan aunque el juego tenga el foco):
  Ctrl+Alt+S  ocultar / mostrar los subtítulos
  Ctrl+Alt+Q  salir
"""
from __future__ import annotations

import argparse
import ctypes
import ctypes.wintypes
import json
import sys
import threading
import time
import tkinter as tk
from collections import deque
from pathlib import Path

from carga import con_ventana_de_carga

# numpy, scipy (vía huellas) y soundcard tardan unos segundos en cargar: se importan en
# cargar_librerias(), mientras se muestra la ventana de carga.
np = sc = Indice = a_fs = Seguidor = None

BASE = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
FS_CAPTURA = 48000
VENTANA = 2.0
PASO = 0.25
SILENCIO_RMS = 0.00003   # unos -90 dB: solo el silencio digital (nada sonando)
NIVEL_ANALISIS = 0.1     # nivel al que se lleva la señal antes de analizarla

# Apariencia
FUENTE = ("Segoe UI", 26, "bold")
COLOR_TEXTO = "#ffffff"
COLOR_BORDE = "#000000"
GROSOR_BORDE = 2
TRANSPARENTE = "#010203"       # color que Windows vuelve invisible
ANCHO_RELATIVO = 0.8           # ancho máximo del texto, respecto de la pantalla
ALTURA_RELATIVA = 0.88         # dónde va la base del texto (0 arriba, 1 abajo)


def buscar_archivo(nombre: str) -> Path:
    """Primero junto al programa (así se puede editar la traducción sin recompilar),
    luego en la carpeta del repositorio y por último dentro del ejecutable."""
    interno = Path(getattr(sys, "_MEIPASS", BASE))
    for d in (BASE, BASE.parent / "transcripcion", BASE / "datos", interno):
        if (d / nombre).exists():
            return d / nombre
    raise SystemExit(f"No se encontró {nombre}")


class Captura(threading.Thread):
    """Graba en bucle lo que sale por el altavoz predeterminado (loopback de WASAPI)."""

    def __init__(self):
        super().__init__(daemon=True)
        self.buffer = deque(maxlen=int(VENTANA * FS_CAPTURA))
        self.lock = threading.Lock()
        self.ultimo_bloque = 0.0
        self.error: str | None = None

    def run(self):
        while True:
            try:
                altavoz = sc.default_speaker()
                micro = sc.get_microphone(id=str(altavoz.name), include_loopback=True)
                with micro.recorder(samplerate=FS_CAPTURA, blocksize=1024) as rec:
                    self.error = None
                    nombre_actual = altavoz.name
                    revisado = time.monotonic()
                    while True:
                        bloque = rec.record(numframes=FS_CAPTURA // 20)   # 50 ms
                        mono = bloque.mean(axis=1).astype(np.float32)
                        with self.lock:
                            self.buffer.extend(mono)
                            self.ultimo_bloque = time.monotonic()
                        # si cambió el altavoz predeterminado (p. ej. audífonos), reabrir
                        if time.monotonic() - revisado > 3:
                            revisado = time.monotonic()
                            if sc.default_speaker().name != nombre_actual:
                                break
            except Exception as e:  # el dispositivo desapareció, etc.
                self.error = str(e)
                time.sleep(1)

    def ventana(self) -> np.ndarray | None:
        with self.lock:
            if len(self.buffer) < self.buffer.maxlen:
                return None
            return np.array(self.buffer, np.float32)


class Reconocedor(threading.Thread):
    def __init__(self, captura: Captura, indice: Indice, seguidor: Seguidor, diagnostico: bool):
        super().__init__(daemon=True)
        self.captura, self.indice, self.seguidor = captura, indice, seguidor
        self.diagnostico = diagnostico
        self.ultimo_audio: str | None = None
        self.lock = threading.Lock()

    def run(self):
        proximo = time.monotonic()
        while True:
            proximo += PASO
            time.sleep(max(0.0, proximo - time.monotonic()))
            v = self.captura.ventana()
            if v is None:
                continue
            t = time.monotonic()
            nivel = float(np.sqrt(np.mean(v ** 2)))
            silencio = nivel < SILENCIO_RMS
            # la captura llega con el volumen de Windows aplicado: con el volumen bajo la
            # señal es débil, así que se lleva a un nivel fijo antes de buscar la huella
            c = None if silencio else self.indice.buscar(a_fs(v * (NIVEL_ANALISIS / nivel), FS_CAPTURA))
            with self.lock:
                self.seguidor.actualizar(c, t, silencio)
                actual = self.seguidor.actual
            if self.diagnostico and c is not None and c.votos >= 3:
                estado = f"-> {actual.audio}" if actual else ""
                print(f"{time.strftime('%H:%M:%S')} {c.audio} @ {c.posicion:6.1f} s  "
                      f"votos {c.votos:3d} (2.º {c.segundo:3d})  {estado}", flush=True)
            elif not self.diagnostico:
                # una línea por audio reconocido: sirve para reportar un problema
                audio = actual.audio if actual else None
                if audio and audio != self.ultimo_audio:
                    print(f"{time.strftime('%H:%M:%S')}  reconocido: {audio}", flush=True)
                self.ultimo_audio = audio

    def texto(self) -> str | None:
        with self.lock:
            return self.seguidor.texto(time.monotonic())


class Atajos(threading.Thread):
    """Atajos globales de Windows (RegisterHotKey)."""
    MOD_ALT, MOD_CONTROL, WM_HOTKEY = 0x1, 0x2, 0x0312

    def __init__(self, al_alternar, al_salir):
        super().__init__(daemon=True)
        self.acciones = {1: al_alternar, 2: al_salir}

    def run(self):
        user32 = ctypes.windll.user32
        mods = self.MOD_CONTROL | self.MOD_ALT
        ok = user32.RegisterHotKey(None, 1, mods, ord("S")) and user32.RegisterHotKey(None, 2, mods, ord("Q"))
        if not ok:
            print("Aviso: no se pudieron registrar los atajos Ctrl+Alt+S / Ctrl+Alt+Q "
                  "(otro programa los usa). Cierre con Ctrl+C en esta consola.")
        msg = ctypes.wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) != 0:
            if msg.message == self.WM_HOTKEY and msg.wParam in self.acciones:
                self.acciones[msg.wParam]()


class Franja:
    """Ventana sin bordes, transparente, siempre encima y que deja pasar los clics."""

    def __init__(self, obtener_texto):
        self.obtener_texto = obtener_texto
        self.visible = True
        self.salir = False
        self.texto_actual: str | None = "∅"
        self.raiz = tk.Tk()
        self.raiz.overrideredirect(True)
        self.raiz.attributes("-topmost", True)
        self.raiz.configure(bg=TRANSPARENTE)
        self.raiz.attributes("-transparentcolor", TRANSPARENTE)
        ancho, alto = self.raiz.winfo_screenwidth(), self.raiz.winfo_screenheight()
        self.raiz.geometry(f"{ancho}x{alto}+0+0")
        self.lienzo = tk.Canvas(self.raiz, bg=TRANSPARENTE, highlightthickness=0, width=ancho, height=alto)
        self.lienzo.pack()
        self.x, self.y = ancho // 2, int(alto * ALTURA_RELATIVA)
        self.ancho_texto = int(ancho * ANCHO_RELATIVO)
        self.raiz.update_idletasks()
        self._dejar_pasar_clics()
        self.raiz.after(100, self._tick)

    def _dejar_pasar_clics(self):
        GWL_EXSTYLE = -20
        WS_EX_LAYERED, WS_EX_TRANSPARENT = 0x80000, 0x20
        WS_EX_TOOLWINDOW, WS_EX_NOACTIVATE = 0x80, 0x08000000
        user32 = ctypes.windll.user32
        hwnd = user32.GetParent(self.raiz.winfo_id())
        estilo = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, estilo | WS_EX_LAYERED | WS_EX_TRANSPARENT
                              | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE)

    def dibujar(self, texto: str | None):
        self.lienzo.delete("all")
        if not texto:
            return
        g = GROSOR_BORDE
        # contorno: el texto repetido en negro alrededor, y encima en blanco
        for dx in range(-g, g + 1):
            for dy in range(-g, g + 1):
                if dx or dy:
                    self.lienzo.create_text(self.x + dx, self.y + dy, text=texto, font=FUENTE, fill=COLOR_BORDE,
                                            width=self.ancho_texto, justify="center", anchor="s")
        self.lienzo.create_text(self.x, self.y, text=texto, font=FUENTE, fill=COLOR_TEXTO,
                                width=self.ancho_texto, justify="center", anchor="s")

    def _tick(self):
        if self.salir:
            self.raiz.destroy()
            return
        texto = self.obtener_texto() if self.visible else None
        if texto != self.texto_actual:
            self.dibujar(texto)
            self.texto_actual = texto
        # reafirmar "siempre encima" por si el juego se puso adelante
        self.raiz.attributes("-topmost", True)
        self.raiz.after(100, self._tick)

    def alternar(self):
        self.visible = not self.visible

    def cerrar(self):
        self.salir = True


def cargar_librerias():
    """Importa lo pesado (numpy y scipy). Corre en segundo plano, durante la ventana de carga."""
    global np, Indice, a_fs, Seguidor
    import numpy
    from huellas import Indice as _Indice, a_fs as _a_fs
    from seguidor import Seguidor as _Seguidor
    np, Indice, a_fs, Seguidor = numpy, _Indice, _a_fs, _Seguidor


def cargar_soundcard():
    """soundcard prepara el audio de Windows (COM) en el hilo que lo importa:
    se importa en el hilo principal, como siempre."""
    global sc
    import soundcard
    sc = soundcard


def main():
    ap = argparse.ArgumentParser(description="Subtítulos en español para FNaF Pizzeria Simulator")
    ap.add_argument("--diagnostico", action="store_true", help="muestra en la consola lo que reconoce")
    ap.add_argument("--prueba", action="store_true", help="muestra un subtítulo de ejemplo")
    args = ap.parse_args()

    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)   # texto nítido con escalado de Windows
    except Exception:
        pass

    def preparar():
        cargar_librerias()
        subs = json.loads(buscar_archivo("final-es.json").read_text(encoding="utf-8"))
        indice = Indice.cargar(buscar_archivo("indice.npz"))
        return indice, Seguidor(subs, dict(zip(indice.nombres, indice.duraciones.tolist())))

    indice, seguidor = con_ventana_de_carga(preparar)
    cargar_soundcard()

    if args.prueba:
        franja = Franja(lambda: "Felicitaciones por completar su primer día. Sin embargo, "
                                "su trabajo aún no ha terminado.")
    else:
        captura = Captura()
        captura.start()
        reconocedor = Reconocedor(captura, indice, seguidor, args.diagnostico)
        reconocedor.start()
        franja = Franja(reconocedor.texto)

    Atajos(franja.alternar, franja.cerrar).start()
    print("Subtítulos en español para FNaF: Freddy Fazbear's Pizzeria Simulator\n"
          "\n"
          "  ==============================================================\n"
          "   NO CIERRE ESTA VENTANA MIENTRAS JUEGA.\n"
          "   Si la cierra, los subtítulos dejan de mostrarse.\n"
          "   Puede minimizarla.\n"
          "  ==============================================================\n"
          "\n"
          "  - Abra el juego: los subtítulos aparecen solos cuando suena una voz.\n"
          "  - Ctrl+Alt+S: ocultar o mostrar los subtítulos.\n"
          "  - Ctrl+Alt+Q: cerrar el programa al terminar de jugar.\n"
          "\n"
          "Subtítulos activos.", flush=True)
    if args.diagnostico:
        print("Modo diagnóstico: abajo aparece lo que se va reconociendo.\n", flush=True)
    try:
        franja.raiz.mainloop()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
