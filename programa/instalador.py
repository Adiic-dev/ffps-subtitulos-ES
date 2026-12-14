"""Pone (o quita) la interfaz en español en el juego de Steam. Lo usa el menú (menu.py).

Solo traduce el ejecutable original de Steam, y antes de tocar nada guarda el original como
'Pizzeria Simulator.exe.original'. Desactivar lo devuelve.
"""
from __future__ import annotations

import ctypes
import gc
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import tkinter as tk
import winreg
from pathlib import Path
from tkinter import ttk

sys.path.insert(0, str(Path(__file__).resolve().parent / "interfaz"))

CARPETA_JUEGO = "Freddy Fazbear's Pizzeria Simulator"
EXE = "Pizzeria Simulator.exe"
RESPALDO = EXE + ".original"
CONFIG = Path(os.environ.get("APPDATA", Path.home())) / "FFPS-subtitulos" / "config.json"

FONDO, TEXTO, SUAVE, ACENTO = "#141418", "#f2f2f2", "#a8a8b3", "#e0a32e"


# --------------------------------------------------------------------------- datos

def _config() -> dict:
    try:
        return json.loads(CONFIG.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _guardar_config(**cambios):
    datos = _config() | cambios
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    CONFIG.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")


def _huella(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for trozo in iter(lambda: f.read(1 << 22), b""):
            h.update(trozo)
    return h.hexdigest()


def _bibliotecas_steam() -> list[Path]:
    raices = []
    for clave, valor in ((winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam"),
                         (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam")):
        try:
            with winreg.OpenKey(clave, valor) as k:
                nombre = "SteamPath" if clave == winreg.HKEY_CURRENT_USER else "InstallPath"
                raices.append(Path(winreg.QueryValueEx(k, nombre)[0]))
        except OSError:
            pass
    libs = []
    for r in raices:
        libs.append(r)
        vdf = r / "steamapps" / "libraryfolders.vdf"
        if vdf.exists():
            for m in re.finditer(r'"path"\s+"([^"]+)"', vdf.read_text(encoding="utf-8", errors="ignore")):
                libs.append(Path(m.group(1).replace("\\\\", "\\")))
    return libs


def buscar_juego() -> Path | None:
    guardada = _config().get("juego")
    if guardada and Path(guardada).exists():
        return Path(guardada)
    for lib in _bibliotecas_steam():
        ruta = lib / "steamapps" / "common" / CARPETA_JUEGO / EXE
        if ruta.exists():
            return ruta
    return None


def _juego_abierto() -> bool:
    try:
        r = subprocess.run(["tasklist", "/FI", f"IMAGENAME eq {EXE}", "/NH"], capture_output=True,
                           text=True, creationflags=subprocess.CREATE_NO_WINDOW)
        return EXE.lower() in r.stdout.lower()
    except Exception:
        return False


# --------------------------------------------------------------------------- ventanas

class Ventana:
    """Ventana chica y oscura con un título, una línea de texto y botones."""

    def __init__(self, titulo: str):
        self.raiz = tk.Tk()
        self.raiz.title("Subtítulos FFPS")
        self.raiz.configure(bg=FONDO, padx=28, pady=22)
        self.raiz.resizable(False, False)
        self.raiz.minsize(440, 0)
        self.raiz.attributes("-topmost", True)
        self.titulo = tk.Label(self.raiz, text=titulo, bg=FONDO, fg=TEXTO, font=("Segoe UI Semibold", 15),
                               justify="left", anchor="w")
        self.titulo.pack(fill="x")
        self.texto = tk.Label(self.raiz, text="", bg=FONDO, fg=SUAVE, font=("Segoe UI", 10),
                              justify="left", anchor="w", wraplength=380)
        self.texto.pack(fill="x", pady=(6, 16))
        self.botones = tk.Frame(self.raiz, bg=FONDO)
        self.botones.pack(fill="x")
        self.respuesta = None
        self.raiz.protocol("WM_DELETE_WINDOW", self.cerrar)

    def boton(self, texto, valor, principal=False):
        b = tk.Button(self.botones, text=texto, font=("Segoe UI Semibold" if principal else "Segoe UI", 10),
                      bg=ACENTO if principal else "#2a2a31", fg="#141418" if principal else TEXTO,
                      activebackground=ACENTO, relief="flat", padx=18, pady=6, cursor="hand2",
                      command=lambda: self.cerrar(valor))
        b.pack(side="right", padx=(8, 0))
        return b

    def cerrar(self, valor=None):
        self.respuesta = valor
        self.raiz.destroy()

    def mostrar(self):
        self.raiz.update_idletasks()
        w, h = self.raiz.winfo_width(), self.raiz.winfo_height()
        self.raiz.geometry(f"+{(self.raiz.winfo_screenwidth() - w) // 2}+{(self.raiz.winfo_screenheight() - h) // 3}")
        self.raiz.mainloop()
        return self.respuesta


def aviso(titulo: str, texto: str = ""):
    v = Ventana(titulo)
    v.texto.configure(text=texto)
    v.boton("Aceptar", True, principal=True)
    v.mostrar()


def _con_avance(titulo: str, trabajo) -> object:
    """Ejecuta trabajo(avance) en segundo plano con una barra de avance."""
    v = Ventana(titulo)
    import girador
    v.texto.configure(text="No cierre esta ventana ni abra el juego mientras tanto.")
    estilo = ttk.Style(v.raiz)
    estilo.theme_use("clam")
    estilo.configure("A.Horizontal.TProgressbar", troughcolor="#2a2a31", background=ACENTO,
                     bordercolor=FONDO, lightcolor=ACENTO, darkcolor=ACENTO)
    fila = tk.Frame(v.botones, bg=FONDO)
    fila.pack(fill="x", pady=(0, 6))
    giro = girador.Girador(fila, FONDO, ACENTO)
    giro.pack(side="left", padx=(0, 8))
    etiqueta = tk.Label(fila, bg=FONDO, fg=TEXTO, font=("Segoe UI", 10), anchor="w")
    etiqueta.pack(side="left", fill="x", expand=True)
    barra = ttk.Progressbar(v.botones, style="A.Horizontal.TProgressbar", length=380, maximum=1.0)
    barra.pack(fill="x")
    suave = girador.BarraSuave(barra)
    giro.iniciar()
    v.raiz.protocol("WM_DELETE_WINDOW", lambda: None)
    estado = {"avance": 0.0}

    def correr():
        try:
            estado["valor"] = trabajo(lambda x: estado.__setitem__("avance", x))
        except BaseException as e:
            estado["error"] = e

    # Tk no tolera que otro hilo libere sus objetos: el recolector de ciclos se pausa mientras
    # trabaja el hilo (lo demás se libera igual, por conteo de referencias).
    gc.collect()
    gc.disable()
    hilo = threading.Thread(target=correr, daemon=True)
    hilo.start()

    def mirar():
        suave.poner(estado["avance"])
        etiqueta.configure(text=f"{girador.etapa(estado['avance'])}…  {suave.mostrado:.0%}")
        if hilo.is_alive():
            v.raiz.after(50, mirar)
        else:
            v.raiz.destroy()

    mirar()
    try:
        v.mostrar()
    finally:
        hilo.join()
        gc.enable()
    if "error" in estado:
        raise estado["error"]
    return estado.get("valor")


# --------------------------------------------------------------------------- instalar / quitar

class JuegoAbierto(Exception):
    pass


_cache_estado: dict = {}


def estado(juego: Path | None) -> str:
    """'activado', 'desactivado', 'anterior' (traducido por una versión anterior), 'incompatible' o 'no_encontrado'. Solo vuelve a calcular la huella
    si el archivo cambió (tamaño o fecha), así se puede consultar seguido."""
    import aplicar
    if juego is None or not juego.exists():
        return "no_encontrado"
    st = juego.stat()
    clave = (str(juego), st.st_size, st.st_mtime_ns)
    if clave not in _cache_estado:
        # la huella de la vez anterior se guarda: calcularla lee el ejecutable entero (unos 100 MB)
        guardada = _config().get("huella_juego") or {}
        if [guardada.get("ruta"), guardada.get("tamano"), guardada.get("fecha")] == list(clave):
            h = guardada.get("huella")
        else:
            h = _huella(juego)
            try:
                _guardar_config(huella_juego={"ruta": clave[0], "tamano": clave[1], "fecha": clave[2], "huella": h})
            except OSError:
                pass
        _cache_estado[clave] = ("activado" if h == aplicar.HUELLA_TRADUCIDO else
                                "desactivado" if h == aplicar.HUELLA_ORIGINAL else
                                "anterior" if h in aplicar.HUELLAS_ANTERIORES else "incompatible")
    return _cache_estado[clave]


def _datos_parche() -> Path:
    for d in (Path(getattr(sys, "_MEIPASS", "")), Path(__file__).resolve().parent / "interfaz"):
        if (d / "interfaz-imagenes.npz").exists():
            return d / "interfaz-imagenes.npz"
    raise FileNotFoundError("interfaz-imagenes.npz")


def traducir_juego(juego: Path, avance=lambda x: None) -> None:
    """Traduce el juego. Guarda el original como .original. Puede lanzar JuegoAbierto o PermissionError."""
    import aplicar
    if _juego_abierto():
        raise JuegoAbierto()
    original = juego.read_bytes()
    respaldo = juego.with_name(RESPALDO)
    if aplicar.huella(original) in aplicar.HUELLAS_ANTERIORES and respaldo.exists():
        original = respaldo.read_bytes()  # actualizar una traducción anterior: se parte del original guardado
    if aplicar.huella(original) != aplicar.HUELLA_ORIGINAL:
        raise RuntimeError("no es el juego original de Steam")
    traducido = aplicar.traducir(original, _datos_parche(), avance)
    if aplicar.huella(traducido) != aplicar.HUELLA_TRADUCIDO:
        raise RuntimeError("el resultado no coincide con el probado")
    avance(0.98)
    if not respaldo.exists():
        respaldo.write_bytes(original)
    temporal = juego.with_name(EXE + ".nuevo")
    temporal.write_bytes(traducido)
    os.replace(temporal, juego)
    _guardar_config(juego=str(juego))
    avance(1.0)


def restaurar_juego(juego: Path) -> None:
    """Devuelve el original. Puede lanzar JuegoAbierto, PermissionError o FileNotFoundError."""
    respaldo = juego.with_name(RESPALDO)
    if not respaldo.exists():
        raise FileNotFoundError(RESPALDO)
    if _juego_abierto():
        raise JuegoAbierto()
    os.replace(respaldo, juego)


def como_administrador(*args) -> bool:
    """Vuelve a abrir este programa con permisos de administrador para escribir en la carpeta del juego."""
    if ctypes.windll.shell32.IsUserAnAdmin():
        return False
    if getattr(sys, "frozen", False):
        exe, params = sys.executable, args
    else:
        exe, params = sys.executable, (str(Path(__file__).resolve().parent / "subtitulos.py"), *args)
    linea = subprocess.list2cmdline(params)
    return ctypes.windll.shell32.ShellExecuteW(None, "runas", exe, linea, None, 1) > 32


# --------------------------------------------------------------------------- copia con permisos
# Si Windows no deja escribir en la carpeta del juego, el menú abre una copia de este programa como
# administrador con --instalar-interfaz o --quitar-interfaz; esa copia usa estas ventanas.

def instalar_a_pedido(ruta: str) -> None:
    juego = Path(ruta)
    try:
        _con_avance("Traduciendo el juego…", lambda avance: traducir_juego(juego, avance))
    except JuegoAbierto:
        aviso("Cierre el juego primero", "Luego vuelva a intentarlo.")
    except Exception as e:
        aviso("No se pudo traducir", f"El juego quedó como estaba.\n({e})")
    else:
        aviso("Listo", "El juego ya está en español.")


def quitar_a_pedido(ruta: str) -> None:
    try:
        restaurar_juego(Path(ruta))
    except JuegoAbierto:
        aviso("Cierre el juego primero", "Luego vuelva a intentarlo.")
    except Exception as e:
        aviso("No se pudo quitar la traducción", f"({e})")
    else:
        aviso("Listo", "El juego volvió a estar en inglés.")
