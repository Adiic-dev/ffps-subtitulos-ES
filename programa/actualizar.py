"""Busca en GitHub si hay una versión más nueva del programa y, si se pide, la descarga y se reemplaza.

Solo se descarga el .zip publicado en la página de versiones del repositorio, y se instala únicamente si
su huella SHA-256 coincide con la que publica GitHub. No se envía ningún dato: es una consulta pública.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

REPO = "Adiic-dev/ffps-subtitulos-ES"
PAGINA = f"https://github.com/{REPO}/releases/latest"
API = f"https://api.github.com/repos/{REPO}/releases/latest"
NOMBRE_EXE = "Subtitulos FFPS.exe"
CABECERAS = {"User-Agent": "ffps-subtitulos", "Accept": "application/vnd.github+json"}


def version_instalada() -> str | None:
    """La versión con que se compiló este ejecutable (version.txt); None si se ejecuta desde el código."""
    archivo = Path(getattr(sys, "_MEIPASS", "")) / "version.txt"
    try:
        return archivo.read_text(encoding="utf-8").strip() or None
    except OSError:
        return None


def _numeros(version: str) -> tuple[int, ...] | None:
    if not re.fullmatch(r"v?\d+(\.\d+)*", version.strip()):
        return None   # p. ej. "dev-1a2b3c4": una compilación de prueba no se compara
    return tuple(int(x) for x in re.findall(r"\d+", version))


def es_mas_nueva(remota: str, instalada: str | None) -> bool:
    a, b = _numeros(remota), _numeros(instalada or "")
    if a is None or b is None:
        return False
    largo = max(len(a), len(b))
    return a + (0,) * (largo - len(a)) > b + (0,) * (largo - len(b))


def buscar(tiempo: float = 8) -> dict:
    """Datos de la versión más reciente: version, url del .zip, sha256 y tamaño. Lanza una excepción si falla."""
    with urllib.request.urlopen(urllib.request.Request(API, headers=CABECERAS), timeout=tiempo) as r:
        datos = json.loads(r.read().decode("utf-8"))
    zips = [a for a in datos.get("assets", []) if a.get("name", "").lower().endswith(".zip")]
    info = {"version": datos["tag_name"].lstrip("v"), "url": None, "sha256": None, "tamano": 0}
    if zips:
        a = zips[0]
        digest = a.get("digest") or ""
        info.update(url=a["browser_download_url"], tamano=a.get("size", 0),
                    sha256=digest.split(":", 1)[1].lower() if digest.startswith("sha256:") else None)
    return info


def carpeta_del_programa() -> Path | None:
    """La carpeta del ejecutable, si el programa está compilado; None si se ejecuta desde el código."""
    if not getattr(sys, "frozen", False):
        return None
    return Path(sys.executable).resolve().parent


def puede_actualizarse_solo(info: dict) -> bool:
    """Hace falta el .zip con su huella publicada y permiso para escribir en la carpeta del programa."""
    carpeta = carpeta_del_programa()
    if carpeta is None or not info.get("url") or not info.get("sha256"):
        return False
    prueba = carpeta / ".prueba-escritura"
    try:
        prueba.write_bytes(b"")
        prueba.unlink()
        return True
    except OSError:
        return False


def descargar(info: dict, avance=lambda x: None) -> Path:
    """Descarga y comprueba el .zip; devuelve la carpeta extraída que contiene el ejecutable nuevo."""
    trabajo = Path(tempfile.mkdtemp(prefix="ffps-actualizacion-"))
    zip_ = trabajo / "nueva.zip"
    h = hashlib.sha256()
    hecho = 0
    with urllib.request.urlopen(urllib.request.Request(info["url"], headers={"User-Agent": CABECERAS["User-Agent"]}),
                                timeout=30) as r, open(zip_, "wb") as f:
        total = int(r.headers.get("Content-Length") or info.get("tamano") or 0)
        for trozo in iter(lambda: r.read(1 << 16), b""):
            f.write(trozo)
            h.update(trozo)
            hecho += len(trozo)
            if total:
                avance(min(hecho / total, 1.0) * 0.9)
    if h.hexdigest() != info["sha256"]:
        shutil.rmtree(trabajo, ignore_errors=True)
        raise RuntimeError("la descarga no coincide con la publicada")
    extraida = trabajo / "nueva"
    with zipfile.ZipFile(zip_) as z:
        destino = extraida.resolve()
        for nombre in z.namelist():   # nada puede quedar fuera de la carpeta de extracción
            if not (extraida / nombre).resolve().is_relative_to(destino):
                raise RuntimeError("el archivo descargado no es válido")
        z.extractall(extraida)
    zip_.unlink()
    exes = list(extraida.rglob(NOMBRE_EXE))
    if len(exes) != 1:
        shutil.rmtree(trabajo, ignore_errors=True)
        raise RuntimeError("el archivo descargado no contiene el programa")
    avance(1.0)
    return exes[0].parent


def reemplazar_y_reiniciar(nueva: Path) -> None:
    """Deja en marcha un pequeño script que espera a que este programa se cierre, copia la versión nueva
    sobre la carpeta actual y vuelve a abrirlo. Después hay que cerrar el programa."""
    destino = carpeta_del_programa()
    trabajo = next(p for p in nueva.parents if p.name.startswith("ffps-actualizacion-"))

    def q(ruta: Path) -> str:
        return "'" + str(ruta).replace("'", "''") + "'"

    script = trabajo / "actualizar.ps1"
    script.write_text(
        "$ErrorActionPreference = 'SilentlyContinue'\n"
        f"Wait-Process -Id {os.getpid()} -Timeout 120\n"
        "Start-Sleep -Milliseconds 700\n"
        f"robocopy {q(nueva)} {q(destino)} /E /R:5 /W:1 /NFL /NDL /NJH /NJS | Out-Null\n"
        f"Start-Process -FilePath {q(destino / NOMBRE_EXE)} -WorkingDirectory {q(destino)}\n"
        "Start-Sleep -Seconds 2\n"
        f"Remove-Item -LiteralPath {q(trabajo)} -Recurse -Force\n",
        encoding="utf-8-sig")
    subprocess.Popen(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden",
                      "-File", str(script)],
                     creationflags=subprocess.CREATE_NO_WINDOW
                     | subprocess.CREATE_NEW_PROCESS_GROUP, close_fds=True)
