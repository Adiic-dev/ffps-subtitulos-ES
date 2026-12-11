"""Genera empaquetado/carga.png, la ventana de carga que muestra el ejecutable al abrirse.

Solo texto y formas propias: no usa imágenes del juego.
Uso: python scripts/generar_carga.py   (requiere Pillow; solo para regenerar la imagen)
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ANCHO, ALTO = 640, 320
FONDO = (12, 12, 16)
AMARILLO = (245, 197, 24)
BLANCO = (255, 255, 255)
GRIS = (150, 150, 160)
FUENTES = Path("C:/Windows/Fonts")
SALIDA = Path(__file__).resolve().parent.parent / "empaquetado" / "carga.png"


def fuente(archivo: str, tam: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FUENTES / archivo), tam)


def centrado(d: ImageDraw.ImageDraw, y: int, texto: str, f, color, borde: int = 0):
    x0, _, x1, _ = d.textbbox((0, 0), texto, font=f, stroke_width=borde)
    d.text(((ANCHO - (x1 - x0)) / 2, y), texto, font=f, fill=color,
           stroke_width=borde, stroke_fill=(0, 0, 0))


def main():
    img = Image.new("RGB", (ANCHO, ALTO), FONDO)
    d = ImageDraw.Draw(img)

    # Líneas horizontales tenues, como una cinta de video vieja.
    for y in range(0, ALTO, 4):
        d.line([(0, y), (ANCHO, y)], fill=(16, 16, 21))
    d.rectangle([0, 0, ANCHO - 1, ALTO - 1], outline=(40, 40, 48))
    d.rectangle([0, 0, ANCHO, 5], fill=AMARILLO)

    centrado(d, 62, "SUBTÍTULOS", fuente("segoeuib.ttf", 54), BLANCO, borde=3)
    centrado(d, 126, "EN ESPAÑOL", fuente("segoeuib.ttf", 38), AMARILLO, borde=2)
    centrado(d, 182, "Freddy Fazbear's Pizzeria Simulator", fuente("segoeui.ttf", 20), GRIS)

    # Sin barra de progreso: una barra fija parecería una carga detenida.
    centrado(d, 240, "Cargando, espere unos segundos…", fuente("segoeui.ttf", 16), BLANCO)

    # Marca de agua.
    f = fuente("segoeuil.ttf", 14)
    x0, _, x1, _ = d.textbbox((0, 0), "Adiic-dev", font=f)
    d.text((ANCHO - (x1 - x0) - 14, ALTO - 26), "Adiic-dev", font=f, fill=(110, 110, 122))

    img.save(SALIDA, optimize=True)
    print(f"Listo: {SALIDA} ({SALIDA.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
