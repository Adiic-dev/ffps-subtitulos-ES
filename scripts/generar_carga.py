"""Genera la ventana de carga animada que muestra el programa al abrirse:

  empaquetado/carga-fondo.png   fondo con el texto
  empaquetado/carga-baile.png   cuadros del baile, uno debajo del otro
  empaquetado/carga.json        tamaño, posición y ritmo de los cuadros

El baile sale del meme «Purple guy dance». El video no va en el repositorio.
Uso: python scripts/generar_carga.py "ruta/al/video.mp4"   (requiere Pillow y ffmpeg)
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ANCHO, ALTO = 640, 320
FONDO = (12, 12, 16)
AMARILLO = (245, 197, 24)
BLANCO = (255, 255, 255)
GRIS = (150, 150, 160)
FUENTES = Path("C:/Windows/Fonts")
SALIDA = Path(__file__).resolve().parent.parent / "empaquetado"

# Recorte del video original (1280x720) que contiene al personaje, y su tamaño final.
RECORTE = (392, 92, 532, 500)     # x, y, ancho, alto
ESCALA = 0.4
POS_BAILE = (20, 54)              # dónde va el baile dentro de la ventana
FPS = 25


def fuente(archivo: str, tam: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FUENTES / archivo), tam)


def centrado(d, cx, y, texto, f, color, borde=0):
    x0, _, x1, _ = d.textbbox((0, 0), texto, font=f, stroke_width=borde)
    d.text((cx - (x1 - x0) / 2, y), texto, font=f, fill=color, stroke_width=borde, stroke_fill=(0, 0, 0))


def fondo() -> Image.Image:
    img = Image.new("RGB", (ANCHO, ALTO), FONDO)
    d = ImageDraw.Draw(img)
    for y in range(0, ALTO, 4):                       # líneas tenues de cinta de video
        d.line([(0, y), (ANCHO, y)], fill=(16, 16, 21))
    d.rectangle([0, 0, ANCHO - 1, ALTO - 1], outline=(40, 40, 48))
    d.rectangle([0, 0, ANCHO, 5], fill=AMARILLO)
    cx = 418                                          # a la derecha del baile
    centrado(d, cx, 62, "SUBTÍTULOS", fuente("segoeuib.ttf", 54), BLANCO, borde=3)
    centrado(d, cx, 126, "EN ESPAÑOL", fuente("segoeuib.ttf", 38), AMARILLO, borde=2)
    centrado(d, cx, 182, "Freddy Fazbear's Pizzeria Simulator", fuente("segoeui.ttf", 19), GRIS)
    centrado(d, cx, 240, "Cargando, espere unos segundos…", fuente("segoeui.ttf", 16), BLANCO)
    f = fuente("segoeuil.ttf", 14)
    x0, _, x1, _ = d.textbbox((0, 0), "Adiic-dev", font=f)
    d.text((ANCHO - (x1 - x0) - 14, ALTO - 26), "Adiic-dev", font=f, fill=(110, 110, 122))
    return img


def cuadros(video: Path) -> list[np.ndarray]:
    x, y, w, h = RECORTE
    ancho, alto = round(w * ESCALA), round(h * ESCALA)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-an",
                        "-vf", f"fps={FPS},crop={w}:{h}:{x}:{y},scale={ancho}:{alto}:flags=area",
                        str(Path(tmp) / "%04d.png")], check=True)
        return [np.asarray(Image.open(p).convert("RGB")) for p in sorted(Path(tmp).glob("*.png"))]


def ciclo(fr: list[np.ndarray]) -> tuple[int, int]:
    """Busca el tramo que mejor se repite (el baile completo), para que el bucle no salte."""
    m = np.stack([(f[..., 2] > 60) & (f[..., 2] > f[..., 1] + 30) for f in fr])

    def diferencia(a, b):
        return float(np.mean(m[a] != m[b]))
    # El largo del ciclo: el desfase con el que el video entero más se parece a sí mismo.
    largo = min(range(26, 34),
                key=lambda L: np.mean([diferencia(i, i + L) for i in range(len(m) - L)]))
    # El inicio: donde el último cuadro empalma mejor con el primero.
    ini = min(range(0, 60), key=lambda i: diferencia(i, i + largo))
    return ini, largo


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    fr = cuadros(Path(sys.argv[1]))
    ini, largo = ciclo(fr)
    base = fondo()
    base.save(SALIDA / "carga-fondo.png", optimize=True)

    # Cada cuadro se mezcla con el pedazo de fondo que tapa (el negro del video desaparece).
    h, w = fr[0].shape[:2]
    bx, by = POS_BAILE
    parche = np.asarray(base.crop((bx, by, bx + w, by + h)))
    tira = np.concatenate([np.maximum(parche, f) for f in fr[ini:ini + largo]], axis=0)
    Image.fromarray(tira).save(SALIDA / "carga-baile.png", optimize=True)

    (SALIDA / "carga.json").write_text(json.dumps(
        {"cuadros": largo, "ancho": w, "alto": h, "x": bx, "y": by, "ms": 1000 // FPS}, indent=2) + "\n",
        encoding="utf-8")
    print(f"Listo: {largo} cuadros de {w}x{h} (desde el cuadro {ini})")


if __name__ == "__main__":
    main()
