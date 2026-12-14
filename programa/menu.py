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

import actualizar as act
import girador
import instalador as ins

# Estilo de la terminal de la oficina: fondo negro, letra de máquina en verde, ámbar solo para lo que pide atención.
FONDO, VERDE, MEDIO, TENUE, LINEA = "#050806", "#7dff9a", "#5fb878", "#3a8050", "#173520"
AMBAR, ROJO, VISTA = "#ffc14d", "#ff7a6b", "#0d0f14"
SUAVE, ACENTO, TEXTO = MEDIO, AMBAR, VERDE   # nombres que usan los mensajes
ANCHO = 560
MARGEN = 28
COLUMNA = 120                                # ancho de la columna de etiquetas
CONTENIDO = ANCHO - 2 * MARGEN - COLUMNA     # ancho de la columna de contenido
F, FB, FE, FP = ("Consolas", 11), ("Consolas", 11, "bold"), ("Consolas", 9, "bold"), ("Consolas", 9)
TAMANOS = (("pequeno", "pequeño"), ("mediano", "mediano"), ("grande", "grande"))
LETRA_VISTA = {"pequeno": 9, "mediano": 11, "grande": 14}   # la vista previa, a escala de la ventana
EJEMPLO = "Felicitaciones por completar su primer día."
ESTADOS_SUBS = {
    "mostrando": ("Mostrando un subtítulo.", VERDE),
    "escuchando": ("Escuchando: aparecen cuando habla un personaje.", MEDIO),
    "silencio": ("No se oye ningún sonido. Abra el juego o revise el volumen.", MEDIO),
    "error": ("No se pudo usar el sonido del equipo. Revise la salida de audio de Windows.", ROJO),
}


_hilos = 0


def _pausar_gc():
    """Tk no tolera que otro hilo libere sus objetos: el recolector de ciclos se pausa mientras haya hilos."""
    global _hilos
    if _hilos == 0:
        gc.collect()
        gc.disable()
    _hilos += 1


def _reanudar_gc():
    global _hilos
    _hilos -= 1
    if _hilos == 0:
        gc.enable()


class Boton(tk.Label):
    """Botón de terminal: texto con borde; se rellena al pasar el mouse. Con relleno=True, siempre lleno."""

    def __init__(self, padre, texto, accion, color=VERDE, relleno=False, ancho=None):
        super().__init__(padre, text=texto, font=FB, padx=10, pady=1, highlightthickness=1, bd=0,
                         width=ancho or 0)
        self.accion, self.color, self.relleno = accion, color, relleno
        self.habilitado, self.encima = True, False
        self.bind("<Button-1>", lambda e: self.habilitado and self.accion())
        self.bind("<Enter>", lambda e: self._mouse(True))
        self.bind("<Leave>", lambda e: self._mouse(False))
        self._pintar()

    def _mouse(self, encima):
        self.encima = encima
        self._pintar()

    def poner(self, texto=None, color=None, relleno=None, habilitado=True):
        if texto is not None and texto != self.cget("text"):
            self.configure(text=texto)
        if color is not None:
            self.color = color
        if relleno is not None:
            self.relleno = relleno
        self.habilitado = habilitado
        self._pintar()

    def _pintar(self):
        c = self.color if self.habilitado else LINEA
        lleno = self.habilitado and (self.relleno or self.encima)
        self.configure(bg=c if lleno else FONDO, fg=FONDO if lleno else (c if self.habilitado else TENUE),
                       highlightbackground=c, highlightcolor=c, cursor="hand2" if self.habilitado else "arrow")


class Menu:
    def __init__(self, raiz: tk.Tk, franja, juego: Path | None, estado_juego: str, estado_subs, tamano: str):
        self.franja = franja
        self.estado_subs = estado_subs
        self.tamano = tamano
        self.juego = juego
        self.estado_juego = estado_juego
        self.trabajo: dict | None = None   # traducción en curso
        self.mensaje = ("", SUAVE)
        self.cursor = True                 # el "_" que parpadea al final del estado

        v = self.ventana = tk.Toplevel(raiz)
        v.withdraw()
        v.title("FFPS en español")
        v.configure(bg=FONDO, padx=MARGEN, pady=22)
        v.resizable(False, False)
        v.protocol("WM_DELETE_WINDOW", self.al_cerrar)

        tk.Label(v, text="FNaF Pizzeria Simulator en español", bg=FONDO, fg=VERDE, font=("Consolas", 15, "bold"),
                 anchor="w").pack(fill="x")
        t = self.tabla = tk.Frame(v, bg=FONDO)
        t.pack(fill="x")
        t.columnconfigure(0, minsize=COLUMNA)
        t.columnconfigure(1, weight=1)
        self._r = 0

        estilo = ttk.Style(v)
        estilo.theme_use("clam")
        estilo.configure("T.Horizontal.TProgressbar", troughcolor="#0f1a12", background=VERDE,
                         bordercolor=FONDO, lightcolor=VERDE, darkcolor=VERDE, thickness=8)

        # estado general
        self._separador()
        self._etiqueta("ESTADO")
        caja = tk.Frame(t, bg=FONDO)
        caja.grid(row=self._r, column=1, columnspan=2, sticky="ew")
        self.linea_estado = tk.Label(caja, bg=FONDO, font=FB, anchor="w", justify="left", wraplength=CONTENIDO)
        self.linea_estado.pack(fill="x")
        self.linea_aviso = tk.Label(caja, text="No cierre esta ventana mientras juega.",
                                    bg=FONDO, fg=AMBAR, font=F, anchor="w", justify="left", wraplength=CONTENIDO)
        self._r += 1
        self._separador()

        # juego en español
        self._etiqueta("JUEGO")
        self._texto("Traduce menús y carteles.")
        self.boton_juego = Boton(t, "ACTIVADO", lambda: self.cambiar_juego(not self.boton_juego.encendido), ancho=11)
        self.boton_juego.encendido = False
        self.boton_juego.grid(row=self._r, column=2, sticky="ne")
        self._r += 1
        self.zona_estado = tk.Frame(t, bg=FONDO)
        self.zona_estado.grid(row=self._r, column=1, columnspan=2, sticky="ew", pady=(6, 0))
        self._r += 1
        self.linea = tk.Label(self.zona_estado, bg=FONDO, font=F, anchor="w", justify="left", wraplength=CONTENIDO)
        self.boton_buscar = Boton(self.zona_estado, "BUSCAR EL JUEGO", self.buscar)
        self.boton_actualizar = Boton(self.zona_estado, "ACTUALIZAR LA TRADUCCIÓN",
                                      lambda: self.cambiar_juego(True), color=AMBAR, relleno=True)
        self.fila_avance = tk.Frame(self.zona_estado, bg=FONDO)
        self.girador = girador.Girador(self.fila_avance, FONDO, VERDE)
        self.girador.pack(side="left", padx=(0, 8))
        self.texto_avance = tk.Label(self.fila_avance, bg=FONDO, fg=VERDE, font=F, anchor="w")
        self.texto_avance.pack(side="left", fill="x", expand=True)
        self.barra = ttk.Progressbar(self.zona_estado, style="T.Horizontal.TProgressbar", maximum=1.0)
        self.barra_suave = girador.BarraSuave(self.barra)
        self._espacio(12)

        # subtítulos
        self._etiqueta("SUBTÍTULOS")
        self._texto("Muestra lo que dicen las voces.")
        self.boton_subs = Boton(t, "ACTIVADO", lambda: self.cambiar_subtitulos(not self.franja.visible), ancho=11)
        self.boton_subs.grid(row=self._r, column=2, sticky="ne")
        self._r += 1
        self.linea_subs = tk.Label(t, bg=FONDO, font=F, anchor="w", justify="left", wraplength=CONTENIDO)
        self.linea_subs.grid(row=self._r, column=1, columnspan=2, sticky="ew", pady=(4, 0))
        self._r += 1
        self._espacio(12)

        # tamaño de letra, con la vista previa a la vista
        self._etiqueta("LETRA")
        opciones = tk.Frame(t, bg=FONDO)
        opciones.grid(row=self._r, column=1, columnspan=2, sticky="w")
        self._r += 1
        self.botones_tamano = {}
        for clave, nombre in TAMANOS:
            b = tk.Label(opciones, text=nombre, font=F, padx=7, pady=1, cursor="hand2")
            b.pack(side="left", padx=(0, 6))
            b.bind("<Button-1>", lambda e, c=clave: self.cambiar_tamano(c))
            self.botones_tamano[clave] = b
        self.vista = tk.Canvas(t, width=CONTENIDO, height=84, bg=VISTA, highlightthickness=0)
        self.vista.grid(row=self._r, column=1, columnspan=2, sticky="w", pady=(10, 0))
        self._r += 1
        self._dibujar_vista()
        self._separador()

        # versión del programa
        self._etiqueta("VERSIÓN")
        self.linea_version = tk.Label(t, bg=FONDO, font=F, anchor="w")
        self.linea_version.grid(row=self._r, column=1, sticky="w")
        self.boton_nueva = Boton(t, "ACTUALIZAR", self.actualizar_programa, color=AMBAR, relleno=True)
        self.boton_nueva.grid(row=self._r, column=2, sticky="e")
        self._r += 1
        self.zona_descarga = tk.Frame(t, bg=FONDO)
        self.zona_descarga.grid(row=self._r, column=1, columnspan=2, sticky="ew", pady=(6, 0))
        self._r += 1
        self.texto_nueva = tk.Label(self.zona_descarga, bg=FONDO, font=F, anchor="w", justify="left",
                                    wraplength=CONTENIDO)
        self.texto_nueva.pack(fill="x")
        self.barra_nueva = ttk.Progressbar(self.zona_descarga, style="T.Horizontal.TProgressbar", maximum=1.0)
        self.version = act.version_instalada()
        self.remota: dict | None = None
        self.busqueda = "buscando"   # buscando, lista, error
        self.descarga: dict | None = None
        self.puede_solo = False
        self._buscar_version()
        self._espacio(10)

        # atajos
        self._etiqueta("ATAJOS")
        tk.Label(t, text="Ctrl+Alt+S  ocultar o mostrar subtítulos\nCtrl+Alt+Q  cerrar el programa", bg=FONDO,
                 fg=MEDIO, font=F, anchor="w", justify="left").grid(row=self._r, column=1, columnspan=2, sticky="w")
        self._r += 1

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

    # ----------------------------------------------------------------- armado de la tabla

    def _separador(self):
        tk.Frame(self.tabla, bg=LINEA, height=1).grid(row=self._r, column=0, columnspan=3, sticky="ew", pady=14)
        self._r += 1

    def _espacio(self, alto):
        tk.Frame(self.tabla, bg=FONDO, height=alto).grid(row=self._r, column=0)
        self._r += 1

    def _etiqueta(self, texto):
        tk.Label(self.tabla, text=texto, bg=FONDO, fg=TENUE, font=FE, anchor="nw").grid(
            row=self._r, column=0, sticky="nw", pady=(3, 0))

    def _texto(self, texto):
        tk.Label(self.tabla, text=texto, bg=FONDO, fg=MEDIO, font=F, anchor="w").grid(
            row=self._r, column=1, sticky="w")

    @staticmethod
    def _mostrar(widget, visible, **grid):
        if visible:
            widget.grid(**grid) if grid else widget.grid()
        else:
            widget.grid_remove()

    # ----------------------------------------------------------------- aspecto

    def _en_barra_de_tareas(self):
        """Que la ventana tenga su botón en la barra de tareas, para poder volver a ella al minimizarla."""
        GWL_EXSTYLE, WS_EX_APPWINDOW, WS_EX_TOOLWINDOW = -20, 0x40000, 0x80
        user32 = ctypes.windll.user32
        hwnd = user32.GetParent(self.ventana.winfo_id())
        estilo = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, (estilo | WS_EX_APPWINDOW) & ~WS_EX_TOOLWINDOW)

    def _dibujar_vista(self):
        c, w = self.vista, CONTENIDO
        c.delete("all")
        c.create_text(8, 6, text="Así se verá en el juego:", font=("Consolas", 8), fill=TENUE, anchor="nw")
        fuente = ("Segoe UI", LETRA_VISTA.get(self.tamano, 12), "bold")
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            c.create_text(w / 2 + dx, 76 + dy, text=EJEMPLO, font=fuente, fill="#000000", anchor="s",
                          width=w - 24, justify="center")
        c.create_text(w / 2, 76, text=EJEMPLO, font=fuente, fill="#ffffff", anchor="s", width=w - 24,
                      justify="center")

    def _resumen(self):
        """La primera línea: si se puede jugar, o qué falta."""
        e = self.estado_juego
        if self.trabajo is not None:
            return "Traduciendo el juego…", VERDE
        if e == "no_encontrado":
            return "Falta encontrar el juego.", AMBAR
        if e == "anterior":
            return "Hay que actualizar la traducción del juego.", AMBAR
        if e == "incompatible":
            return "Esta versión del juego no es compatible.", ROJO
        juego, subs = e == "activado", self.franja.visible
        if juego and subs:
            return "Todo listo. Abra el juego cuando quiera.", VERDE
        if juego:
            return "Juego en español. Subtítulos apagados.", VERDE
        if subs:
            return "Subtítulos listos. El juego sigue en inglés.", VERDE
        return "Todo apagado.", MEDIO

    def actualizar(self):
        e = self.estado_juego
        en_curso = self.trabajo is not None
        texto_r, color_r = self._resumen()
        self.linea_estado.configure(text=texto_r + ("_" if self.cursor else " "), fg=color_r)
        if self.franja.visible:
            self.linea_aviso.pack(fill="x")
        else:
            self.linea_aviso.pack_forget()

        juego_on = e in ("activado", "anterior") or (en_curso and self.trabajo["tipo"] == "traducir")
        self.boton_juego.encendido = juego_on
        self.boton_juego.poner("ACTIVADO" if juego_on else "DESACTIVADO", VERDE if juego_on else MEDIO,
                               habilitado=e in ("activado", "desactivado", "anterior") and not en_curso)
        subs_on = self.franja.visible
        self.boton_subs.poner("ACTIVADO" if subs_on else "DESACTIVADO", VERDE if subs_on else MEDIO)
        if subs_on:
            texto_s, color_s = ESTADOS_SUBS.get(self.estado_subs(), ("", MEDIO))
        else:
            texto_s, color_s = "Apagados: no se muestra nada.", MEDIO
        self.linea_subs.configure(text=texto_s, fg=color_s)
        for clave, b in self.botones_tamano.items():
            elegido = clave == self.tamano
            b.configure(bg=VERDE if elegido else FONDO, fg=FONDO if elegido else MEDIO)

        for w in (self.linea, self.boton_buscar, self.boton_actualizar, self.fila_avance, self.barra):
            w.pack_forget()
        texto, color = self.mensaje
        if en_curso:
            av = self.trabajo["avance"]
            texto = ""
            self.texto_avance.configure(text=f"{girador.etapa(av)}…  {self.barra_suave.mostrado:.0%}")
            self.fila_avance.pack(fill="x", pady=(0, 6))
            self.girador.iniciar()
            self.barra_suave.poner(av)
            self.barra.pack(fill="x", pady=(0, 6))
            self.linea.configure(text="No abra el juego mientras tanto.", fg=MEDIO)
            self.linea.pack(fill="x")
        else:
            self.girador.detener()
            self.barra_suave.mostrado = 0.0
            if e == "no_encontrado":
                texto, color = "Si está en otra carpeta, búsquelo aquí:", AMBAR
            elif e == "anterior":
                texto, color = "Con el juego cerrado, actualícela aquí:", AMBAR
            elif e == "incompatible":
                texto, color = "Si lo modificó, use «Verificar integridad de los archivos» en Steam.", ROJO
        if texto:
            self.linea.configure(text=texto, fg=color)
            self.linea.pack(fill="x")
        if e == "no_encontrado" and not en_curso:
            self.boton_buscar.pack(anchor="w", pady=(6, 0))
        if e == "anterior" and not en_curso:
            self.boton_actualizar.pack(anchor="w", pady=(6, 0))
        self._mostrar(self.zona_estado, en_curso or bool(texto))
        self._mostrar_version()

    def _vigilar(self):
        """Refleja cambios hechos desde afuera: el atajo Ctrl+Alt+S, Steam, o la copia con permisos."""
        if self.trabajo is None:
            try:
                nuevo = ins.estado(self.juego)
            except Exception:
                nuevo = self.estado_juego
            if nuevo != self.estado_juego:
                self.estado_juego, self.mensaje = nuevo, ("", SUAVE)
        self.cursor = not self.cursor
        self.actualizar()
        self.ventana.after(500 if self.trabajo is None else 150, self._vigilar)

    # ----------------------------------------------------------------- acciones

    def cambiar_subtitulos(self, encendido: bool):
        self.franja.visible = encendido
        self.actualizar()

    def cambiar_tamano(self, tamano: str):
        self.tamano = tamano
        self.franja.poner_tamano(tamano)
        self._dibujar_vista()
        self.franja.mostrar_ejemplo(4)   # y en la pantalla, tal como saldrá en el juego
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

        _pausar_gc()
        threading.Thread(target=correr, daemon=True).start()
        self._esperar()

    def _esperar(self):
        t = self.trabajo
        if "fin" not in t:
            self.actualizar()
            self.ventana.after(50, self._esperar)
            return
        _reanudar_gc()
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

    # ----------------------------------------------------------------- versión del programa

    def _buscar_version(self):
        resultado = {}

        def correr():
            try:
                resultado["info"] = act.buscar()
            except BaseException as e:
                resultado["error"] = e

        def mirar():
            if not resultado:
                self.ventana.after(200, mirar)
                return
            _reanudar_gc()
            self.remota = resultado.get("info")
            self.busqueda = "lista" if self.remota else "error"
            self.puede_solo = bool(self.remota) and act.puede_actualizarse_solo(self.remota)
            self.actualizar()

        _pausar_gc()
        threading.Thread(target=correr, daemon=True).start()
        self.ventana.after(200, mirar)

    def _hay_nueva(self) -> bool:
        return bool(self.remota) and act.es_mas_nueva(self.remota["version"], self.version)

    def _mostrar_version(self):
        instalada = f"v{self.version}" if self.version and act._numeros(self.version) else "de desarrollo"
        nueva = self._hay_nueva()
        if self.busqueda == "buscando":
            texto, color = f"{instalada} · buscando novedades…", MEDIO
        elif self.busqueda == "error":
            texto, color = f"{instalada} · no se pudo comprobar", MEDIO
        elif nueva:
            texto, color = f"{instalada} · nueva: v{self.remota['version']}", AMBAR
        elif act._numeros(self.version or ""):
            texto, color = f"{instalada} · es la más reciente", MEDIO
        else:
            texto, color = f"{instalada} · la publicada es v{self.remota['version']}", MEDIO
        self.linea_version.configure(text=texto, fg=color)

        d = self.descarga
        boton = None
        detalle, color_d, barra = "", MEDIO, False
        if nueva and d is None:
            if self.puede_solo:
                boton = "ACTUALIZAR"
            else:
                boton, detalle = "DESCARGAR", "Descárguela y reemplace esta carpeta por la nueva."
        elif nueva and "fin" not in d:
            detalle, barra = f"Descargando… {d['avance']:.0%}", True
            self.barra_nueva["value"] = d["avance"]
        elif nueva and isinstance(d["fin"], Path):
            detalle, color_d = "Listo. El programa se cerrará y volverá a abrirse con la versión nueva.", VERDE
        elif nueva:
            boton = "DESCARGAR"
            detalle, color_d = f"No se pudo actualizar ({d['fin']}). Descárguela desde la página.", ROJO
        if boton:
            self.boton_nueva.poner(boton)
        self._mostrar(self.boton_nueva, bool(boton))
        self.texto_nueva.configure(text=detalle, fg=color_d)
        if barra:
            self.barra_nueva.pack(fill="x", pady=(4, 0))
        else:
            self.barra_nueva.pack_forget()
        self._mostrar(self.zona_descarga, bool(detalle))

    def actualizar_programa(self):
        import webbrowser
        if self.descarga is not None and "fin" in self.descarga and not isinstance(self.descarga["fin"], Path) \
                or not self.puede_solo:
            webbrowser.open(act.PAGINA)
            return
        if self.trabajo is not None:
            return
        d = self.descarga = {"avance": 0.0}

        def correr():
            try:
                d["fin"] = act.descargar(self.remota, lambda x: d.__setitem__("avance", x))
            except BaseException as e:
                d["fin"] = e

        def esperar():
            if "fin" not in d:
                self.actualizar()
                self.ventana.after(150, esperar)
                return
            _reanudar_gc()
            self.actualizar()
            if isinstance(d["fin"], Path):
                try:
                    act.reemplazar_y_reiniciar(d["fin"])
                except Exception as e:
                    d["fin"] = e
                    self.actualizar()
                    return
                self.ventana.after(1500, self.franja.cerrar)

        _pausar_gc()
        threading.Thread(target=correr, daemon=True).start()
        esperar()

    # ----------------------------------------------------------------- cerrar

    def al_cerrar(self):
        if self.descarga is not None and "fin" not in self.descarga:
            return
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
        d.configure(bg=FONDO, padx=26, pady=22)
        d.resizable(False, False)
        d.transient(padre)
        tk.Label(d, text="¿Cerrar los subtítulos?", bg=FONDO, fg=VERDE, font=("Consolas", 14, "bold"),
                 anchor="w").pack(fill="x")
        tk.Label(d, text="Si cierra esta ventana, los subtítulos dejan de funcionar.\n"
                         "Para seguir jugando con subtítulos, minimícela.", bg=FONDO, fg=MEDIO,
                 font=F, justify="left", anchor="w").pack(fill="x", pady=(8, 18))
        botones = tk.Frame(d, bg=FONDO)
        botones.pack(fill="x")
        Boton(botones, "MINIMIZAR", lambda: (d.destroy(), minimizar()), relleno=True).pack(side="right")
        Boton(botones, "CERRAR DE TODAS FORMAS", lambda: (d.destroy(), cerrar()), color=MEDIO).pack(
            side="right", padx=10)
        d.protocol("WM_DELETE_WINDOW", d.destroy)
        d.update_idletasks()
        x = padre.winfo_rootx() + (padre.winfo_width() - d.winfo_reqwidth()) // 2
        y = padre.winfo_rooty() + (padre.winfo_height() - d.winfo_reqheight()) // 3
        d.geometry(f"+{x}+{y}")
        d.deiconify()
        d.grab_set()
        d.focus_force()
