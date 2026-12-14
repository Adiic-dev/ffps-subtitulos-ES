"""Ventana principal: dos interruptores (juego en español y subtítulos) y el aviso de no cerrarla.

Es una ventana más del mismo Tk que dibuja la franja de subtítulos: si se cierra, se cierra todo.
"""
from __future__ import annotations

import ctypes
import gc
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

import instalador as ins

FONDO, PANEL, TEXTO, SUAVE, ACENTO = "#141418", "#1d1d23", "#f2f2f2", "#a8a8b3", "#e0a32e"
APAGADO, ROJO, VERDE = "#3a3a44", "#ff8a80", "#7fd99a"
AVISO_FONDO = "#3a2c10"
ANCHO = 500
TAMANOS = (("pequeno", "Pequeño"), ("mediano", "Mediano"), ("grande", "Grande"))
ESTADOS_SUBS = {
    "mostrando": ("Mostrando un subtítulo.", VERDE),
    "escuchando": ("Escuchando: los subtítulos aparecen cuando habla un personaje.", SUAVE),
    "silencio": ("No se oye ningún sonido en el equipo. Abra el juego o revise el volumen.", SUAVE),
    "error": ("No se pudo usar el sonido del equipo. Revise la salida de audio de Windows.", ROJO),
}


class Interruptor(tk.Frame):
    """Texto "Activado / Desactivado" y un interruptor dibujado. Todo es clicable."""

    def __init__(self, padre, al_cambiar):
        super().__init__(padre, bg=PANEL, cursor="hand2")
        self.al_cambiar = al_cambiar
        self.etiqueta = tk.Label(self, bg=PANEL, font=("Segoe UI Semibold", 10), width=11, anchor="e")
        self.etiqueta.pack(side="left", padx=(0, 10))
        self.lienzo = tk.Canvas(self, width=50, height=26, bg=PANEL, highlightthickness=0)
        self.lienzo.pack(side="left")
        self.encendido = False
        self.habilitado = True
        for w in (self, self.etiqueta, self.lienzo):
            w.bind("<Button-1>", lambda e: self.habilitado and self.al_cambiar(not self.encendido))
        self.poner(False)

    def poner(self, encendido: bool, habilitado: bool = True):
        self.encendido, self.habilitado = encendido, habilitado
        c = self.lienzo
        c.delete("all")
        color = (ACENTO if encendido else APAGADO) if habilitado else "#2a2a31"
        c.create_oval(1, 1, 25, 25, fill=color, outline=color)
        c.create_oval(25, 1, 49, 25, fill=color, outline=color)
        c.create_rectangle(13, 1, 37, 25, fill=color, outline=color)
        x = 37 if encendido else 13
        c.create_oval(x - 10, 3, x + 10, 23, fill="#ffffff" if habilitado else "#6a6a74", outline="")
        self.etiqueta.configure(text="Activado" if encendido else "Desactivado",
                                fg=(ACENTO if encendido else SUAVE) if habilitado else "#6a6a74")
        cursor = "hand2" if habilitado else "arrow"
        for w in (self, self.etiqueta, self.lienzo):
            w.configure(cursor=cursor)


class Fila(tk.Frame):
    def __init__(self, padre, titulo, detalle, al_cambiar):
        super().__init__(padre, bg=PANEL, padx=18, pady=14)
        izquierda = tk.Frame(self, bg=PANEL)
        izquierda.pack(side="left", fill="x", expand=True)
        tk.Label(izquierda, text=titulo, bg=PANEL, fg=TEXTO, font=("Segoe UI Semibold", 12),
                 anchor="w").pack(fill="x")
        tk.Label(izquierda, text=detalle, bg=PANEL, fg=SUAVE, font=("Segoe UI", 9),
                 anchor="w").pack(fill="x")
        self.interruptor = Interruptor(self, al_cambiar)
        self.interruptor.pack(side="right")


class Menu:
    def __init__(self, raiz: tk.Tk, franja, juego: Path | None, estado_juego: str, estado_subs, tamano: str):
        self.franja = franja
        self.estado_subs = estado_subs
        self.tamano = tamano
        self.juego = juego
        self.estado_juego = estado_juego
        self.trabajo: dict | None = None   # traducción en curso
        self.mensaje = ("", SUAVE)

        v = self.ventana = tk.Toplevel(raiz)
        v.withdraw()
        v.title("FFPS en español")
        v.configure(bg=FONDO, padx=22, pady=20)
        v.resizable(False, False)
        v.protocol("WM_DELETE_WINDOW", self.al_cerrar)

        tk.Label(v, text="FNaF Pizzeria Simulator en español", bg=FONDO, fg=TEXTO,
                 font=("Segoe UI Semibold", 16), anchor="w").pack(fill="x")

        # advertencia
        aviso = tk.Frame(v, bg=AVISO_FONDO, padx=14, pady=10, highlightbackground=ACENTO, highlightthickness=1)
        aviso.pack(fill="x", pady=(12, 14))
        tk.Label(aviso, text="No cierre esta ventana mientras juega.", bg=AVISO_FONDO, fg=ACENTO,
                 font=("Segoe UI Semibold", 11), anchor="w").pack(fill="x")
        tk.Label(aviso, text="Si la cierra, los subtítulos dejan de funcionar. Puede minimizarla.",
                 bg=AVISO_FONDO, fg=TEXTO, font=("Segoe UI", 10), anchor="w").pack(fill="x")

        # juego en español
        self.fila_juego = Fila(v, "Juego en español", "Menús, carteles y pantallas del juego", self.cambiar_juego)
        self.fila_juego.pack(fill="x")
        self.zona_estado = tk.Frame(v, bg=PANEL, padx=18)
        self.zona_estado.pack(fill="x")
        self.linea = tk.Label(self.zona_estado, bg=PANEL, font=("Segoe UI", 9), anchor="w", justify="left",
                              wraplength=ANCHO - 40)
        self.boton_buscar = tk.Button(self.zona_estado, text="Buscar el juego…", command=self.buscar,
                                      font=("Segoe UI", 9), bg="#2a2a31", fg=TEXTO, activebackground=APAGADO,
                                      activeforeground=TEXTO, relief="flat", padx=12, pady=3, cursor="hand2")
        self.boton_actualizar = tk.Button(self.zona_estado, text="Actualizar la traducción",
                                          command=lambda: self.cambiar_juego(True), font=("Segoe UI Semibold", 9),
                                          bg=ACENTO, fg=FONDO, activebackground=ACENTO, activeforeground=FONDO,
                                          relief="flat", padx=12, pady=3, cursor="hand2")
        estilo = ttk.Style(v)
        estilo.theme_use("clam")
        estilo.configure("A.Horizontal.TProgressbar", troughcolor="#2a2a31", background=ACENTO,
                         bordercolor=PANEL, lightcolor=ACENTO, darkcolor=ACENTO)
        self.barra = ttk.Progressbar(self.zona_estado, style="A.Horizontal.TProgressbar", maximum=1.0)
        tk.Frame(v, bg=PANEL, height=12).pack(fill="x")

        tk.Frame(v, bg=FONDO, height=10).pack(fill="x")

        # subtítulos
        self.fila_subs = Fila(v, "Subtítulos de las voces", "Muestra en español lo que dicen los personajes",
                              self.cambiar_subtitulos)
        self.fila_subs.pack(fill="x")
        zona_subs = tk.Frame(v, bg=PANEL, padx=18)
        zona_subs.pack(fill="x")
        self.linea_subs = tk.Label(zona_subs, bg=PANEL, font=("Segoe UI", 9), anchor="w", justify="left",
                                   wraplength=ANCHO - 40)
        self.linea_subs.pack(fill="x")
        opciones = tk.Frame(zona_subs, bg=PANEL)
        opciones.pack(fill="x", pady=(10, 0))
        tk.Label(opciones, text="Tamaño de letra", bg=PANEL, fg=SUAVE, font=("Segoe UI", 9)).pack(side="left")
        self.botones_tamano = {}
        for clave, nombre in TAMANOS:
            b = tk.Label(opciones, text=nombre, font=("Segoe UI", 9), padx=10, pady=3, cursor="hand2")
            b.pack(side="left", padx=(8 if clave == "pequeno" else 2, 0))
            b.bind("<Button-1>", lambda e, c=clave: self.cambiar_tamano(c))
            self.botones_tamano[clave] = b
        tk.Button(opciones, text="Ver ejemplo", command=self.franja.mostrar_ejemplo, font=("Segoe UI", 9),
                  bg="#2a2a31", fg=TEXTO, activebackground=APAGADO, activeforeground=TEXTO, relief="flat",
                  padx=12, pady=3, cursor="hand2").pack(side="right")
        tk.Frame(v, bg=PANEL, height=14).pack(fill="x")

        tk.Label(v, text="Atajos mientras juega:  Ctrl+Alt+S mostrar u ocultar subtítulos  ·  "
                         "Ctrl+Alt+Q cerrar", bg=FONDO, fg=SUAVE, font=("Segoe UI", 9),
                 anchor="w").pack(fill="x", pady=(12, 0))

        self.actualizar()
        v.update_idletasks()
        v.minsize(ANCHO, 0)   # ancho fijo; el alto crece solo con la barra de avance o un mensaje
        v.maxsize(ANCHO, 10000)
        v.geometry(f"+{(v.winfo_screenwidth() - ANCHO) // 2}+{(v.winfo_screenheight() - v.winfo_reqheight()) // 3}")
        self._en_barra_de_tareas()
        v.deiconify()
        v.lift()
        v.focus_force()
        v.after(300, self._vigilar)

    # ----------------------------------------------------------------- aspecto

    def _en_barra_de_tareas(self):
        """Que la ventana tenga su botón en la barra de tareas, para poder volver a ella al minimizarla."""
        GWL_EXSTYLE, WS_EX_APPWINDOW, WS_EX_TOOLWINDOW = -20, 0x40000, 0x80
        user32 = ctypes.windll.user32
        hwnd = user32.GetParent(self.ventana.winfo_id())
        estilo = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, (estilo | WS_EX_APPWINDOW) & ~WS_EX_TOOLWINDOW)

    def actualizar(self):
        e = self.estado_juego
        en_curso = self.trabajo is not None
        self.fila_juego.interruptor.poner(e in ("activado", "anterior") or (en_curso and self.trabajo["tipo"] == "traducir"),
                                          habilitado=e in ("activado", "desactivado", "anterior") and not en_curso)
        self.fila_subs.interruptor.poner(self.franja.visible)
        if self.franja.visible:
            texto_s, color_s = ESTADOS_SUBS.get(self.estado_subs(), ("", SUAVE))
        else:
            texto_s, color_s = "Desactivados: no se muestra nada.", SUAVE
        self.linea_subs.configure(text=texto_s, fg=color_s)
        for clave, b in self.botones_tamano.items():
            elegido = clave == self.tamano
            b.configure(bg=ACENTO if elegido else "#2a2a31", fg=FONDO if elegido else TEXTO)

        for w in (self.linea, self.boton_buscar, self.boton_actualizar, self.barra):
            w.pack_forget()
        texto, color = self.mensaje
        if en_curso:
            texto, color = f"Traduciendo… {self.trabajo['avance']:.0%}   (unos 2 minutos)", SUAVE
            self.barra["value"] = self.trabajo["avance"]
            self.barra.pack(fill="x", pady=(0, 4))
        elif e == "no_encontrado":
            texto, color = "No se encontró el juego. Si está instalado en otra carpeta, búsquelo aquí:", ROJO
        elif e == "anterior":
            texto, color = "Hay una traducción más nueva. Con el juego cerrado, actualícela aquí:", ACENTO
        elif e == "incompatible":
            texto, color = ("Esta versión del juego no es compatible. Si lo modificó, use «Verificar "
                            "integridad de los archivos» en Steam."), ROJO
        if texto:
            self.linea.configure(text=texto, fg=color)
            self.linea.pack(fill="x")
        if e == "no_encontrado" and not en_curso:
            self.boton_buscar.pack(anchor="w", pady=(4, 0))
        if e == "anterior" and not en_curso:
            self.boton_actualizar.pack(anchor="w", pady=(4, 0))

    def _vigilar(self):
        """Refleja cambios hechos desde afuera: el atajo Ctrl+Alt+S, Steam, o la copia con permisos."""
        if self.trabajo is None:
            try:
                nuevo = ins.estado(self.juego)
            except Exception:
                nuevo = self.estado_juego
            if nuevo != self.estado_juego:
                self.estado_juego, self.mensaje = nuevo, ("", SUAVE)
        self.actualizar()
        self.ventana.after(500 if self.trabajo is None else 150, self._vigilar)

    # ----------------------------------------------------------------- acciones

    def cambiar_subtitulos(self, encendido: bool):
        self.franja.visible = encendido
        self.actualizar()

    def cambiar_tamano(self, tamano: str):
        self.tamano = tamano
        self.franja.poner_tamano(tamano)
        self.franja.mostrar_ejemplo(4)   # para ver enseguida cómo queda
        ins._guardar_config(tamano=tamano)
        self.actualizar()

    def buscar(self):
        ruta = filedialog.askopenfilename(parent=self.ventana, title="Elija Pizzeria Simulator.exe",
                                          filetypes=[("Pizzeria Simulator", ins.EXE)])
        if ruta:
            self.juego = Path(ruta)
            ins._guardar_config(juego=ruta)
            self.estado_juego = ins.estado(self.juego)
            self.actualizar()

    def cambiar_juego(self, encendido: bool):
        if ins._juego_abierto():
            self.mensaje = ("Cierre el juego primero y vuelva a intentarlo.", ROJO)
            self.actualizar()
            return
        if not encendido:
            try:
                ins.restaurar_juego(self.juego)
                self.estado_juego, self.mensaje = "desactivado", ("El juego volvió a estar en inglés.", SUAVE)
            except PermissionError:
                self._con_permisos("--quitar-interfaz")
            except Exception as e:
                self.mensaje = (f"No se pudo quitar la traducción ({e}).", ROJO)
            self.actualizar()
            return
        self.trabajo = {"tipo": "traducir", "avance": 0.0}

        def correr():
            try:
                ins.traducir_juego(self.juego, lambda x: self.trabajo.__setitem__("avance", x))
                self.trabajo["fin"] = "ok"
            except BaseException as e:
                self.trabajo["fin"] = e

        # Tk no tolera que otro hilo libere sus objetos: el recolector de ciclos se pausa mientras dura.
        gc.collect()
        gc.disable()
        threading.Thread(target=correr, daemon=True).start()
        self._esperar()

    def _esperar(self):
        t = self.trabajo
        if "fin" not in t:
            self.actualizar()
            self.ventana.after(150, self._esperar)
            return
        gc.enable()
        self.trabajo = None
        fin = t["fin"]
        if fin == "ok":
            self.estado_juego, self.mensaje = "activado", ("Listo: el juego ya está en español.", VERDE)
        elif isinstance(fin, ins.JuegoAbierto):
            self.mensaje = ("Cierre el juego primero y vuelva a intentarlo.", ROJO)
        elif isinstance(fin, PermissionError):
            self._con_permisos("--instalar-interfaz")
        else:
            self.mensaje = (f"No se pudo traducir; el juego quedó como estaba ({fin}).", ROJO)
        self.actualizar()

    def _con_permisos(self, opcion: str):
        if ins.como_administrador(opcion, str(self.juego)):
            self.mensaje = ("Windows pidió permiso para modificar la carpeta del juego: siga en la otra ventana.",
                            SUAVE)
        else:
            self.mensaje = ("Windows no permitió modificar la carpeta del juego.", ROJO)

    # ----------------------------------------------------------------- cerrar

    def al_cerrar(self):
        if self.trabajo is not None:
            self.mensaje = ("Espere a que termine la traducción para cerrar.", ROJO)
            self.actualizar()
            return
        if not self.franja.visible:
            self.franja.cerrar()
            return
        Confirmacion(self.ventana, self.ventana.iconify, self.franja.cerrar)


class Confirmacion:
    """¿Cerrar? Si se cierra, los subtítulos dejan de funcionar."""

    def __init__(self, padre, minimizar, cerrar):
        d = self.d = tk.Toplevel(padre)
        d.withdraw()
        d.title("¿Cerrar los subtítulos?")
        d.configure(bg=FONDO, padx=24, pady=20)
        d.resizable(False, False)
        d.transient(padre)
        tk.Label(d, text="¿Cerrar los subtítulos?", bg=FONDO, fg=TEXTO, font=("Segoe UI Semibold", 14),
                 anchor="w").pack(fill="x")
        tk.Label(d, text="Si cierra esta ventana, los subtítulos dejan de funcionar.\n"
                         "Para seguir jugando con subtítulos, minimícela.", bg=FONDO, fg=SUAVE,
                 font=("Segoe UI", 10), justify="left", anchor="w").pack(fill="x", pady=(6, 16))
        botones = tk.Frame(d, bg=FONDO)
        botones.pack(fill="x")
        self._boton(botones, "Minimizar", lambda: (d.destroy(), minimizar()), principal=True).pack(side="right")
        self._boton(botones, "Cerrar de todas formas", lambda: (d.destroy(), cerrar())).pack(side="right", padx=8)
        d.protocol("WM_DELETE_WINDOW", d.destroy)
        d.update_idletasks()
        x = padre.winfo_rootx() + (padre.winfo_width() - d.winfo_reqwidth()) // 2
        y = padre.winfo_rooty() + (padre.winfo_height() - d.winfo_reqheight()) // 3
        d.geometry(f"+{x}+{y}")
        d.deiconify()
        d.grab_set()
        d.focus_force()

    @staticmethod
    def _boton(padre, texto, accion, principal=False):
        return tk.Button(padre, text=texto, command=accion,
                         font=("Segoe UI Semibold" if principal else "Segoe UI", 10),
                         bg=ACENTO if principal else "#2a2a31", fg=FONDO if principal else TEXTO,
                         activebackground=ACENTO if principal else APAGADO,
                         activeforeground=FONDO if principal else TEXTO,
                         relief="flat", padx=16, pady=6, cursor="hand2")
