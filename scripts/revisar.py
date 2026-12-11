"""Revisa la transcripción y la compara con la de un segundo modelo.

Uso:
  python scripts/revisar.py lista       -> escribe transcripcion/con_voz.txt (audios con voz)
  python scripts/revisar.py informe     -> escribe transcripcion/revision.md

El informe marca:
  - frases con baja confianza o alta probabilidad de no ser voz,
  - frases repetidas seguidas (típico de Whisper sobre música),
  - tiempos fuera de la duración del audio,
  - diferencias entre medium.en y large-v3, palabra por palabra.
"""
import difflib
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DIR = RAIZ / "transcripcion"
PRINCIPAL = DIR / "transcripcion.json"
SEGUNDA = DIR / "transcripcion-large-v3.json"

UMBRAL_SIN_VOZ = 0.5
UMBRAL_CONFIANZA = -0.8


def cargar(ruta: Path) -> dict:
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else {}


NUMEROS = {"1": "one", "2": "two", "3": "three", "4": "four", "5": "five",
           "6": "six", "7": "seven", "8": "eight", "9": "nine"}

# Ritmo normal de habla: unas 2,5 palabras por segundo. Por debajo de 1 en un tramo
# largo, lo más probable es que el modelo se haya saltado palabras.
PALABRAS_POR_SEGUNDO_MIN = 1.0
TRAMO_MIN = 6.0


def palabras(texto: str) -> list[str]:
    """Palabras en minúscula, con los dígitos sueltos escritos en letras (5 = five)."""
    return [NUMEROS.get(p, p) for p in re.findall(r"[a-z0-9']+", texto.lower())]


def texto_completo(entrada: dict) -> str:
    return " ".join(s["texto"] for s in entrada["segmentos"])


def lista():
    datos = cargar(PRINCIPAL)
    con_voz = sorted(n for n, e in datos.items() if e["segmentos"])
    (DIR / "con_voz.txt").write_text("\n".join(con_voz) + "\n", encoding="utf-8")
    print(f"{len(con_voz)} de {len(datos)} audios tienen voz")


def informe():
    a, b = cargar(PRINCIPAL), cargar(SEGUNDA)
    lineas = ["# Revisión de la transcripción", ""]
    total_avisos = 0
    total_dif = 0
    for nombre in sorted(a):
        e = a[nombre]
        if not e["segmentos"] and not (b.get(nombre) or {}).get("segmentos"):
            continue
        avisos = []
        previo = None
        for s in e["segmentos"]:
            momento = f"{s['inicio']:.1f}-{s['fin']:.1f} s"
            if s["sin_voz"] > UMBRAL_SIN_VOZ:
                avisos.append(f"{momento}: probablemente no es voz ({s['sin_voz']}): «{s['texto']}»")
            if s["confianza"] < UMBRAL_CONFIANZA:
                avisos.append(f"{momento}: baja confianza ({s['confianza']}): «{s['texto']}»")
            if previo and palabras(previo) == palabras(s["texto"]):
                avisos.append(f"{momento}: frase repetida: «{s['texto']}»")
            if s["fin"] > e["duracion"] + 0.5:
                avisos.append(f"{momento}: termina después del audio ({e['duracion']} s)")
            largo = s["fin"] - s["inicio"]
            if largo >= TRAMO_MIN and len(palabras(s["texto"])) / largo < PALABRAS_POR_SEGUNDO_MIN:
                avisos.append(f"{momento}: muy pocas palabras para {largo:.0f} s, probablemente faltan: «{s['texto']}»")
            previo = s["texto"]

        diferencias = []
        if nombre in b:
            pa, pb = palabras(texto_completo(e)), palabras(texto_completo(b[nombre]))
            for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, pa, pb, autojunk=False).get_opcodes():
                if op != "equal":
                    ctx = " ".join(pa[max(0, i1 - 4):i1])
                    diferencias.append(
                        f"…{ctx} [medium: «{' '.join(pa[i1:i2]) or '—'}» / large-v3: «{' '.join(pb[j1:j2]) or '—'}»]"
                    )

        if avisos or diferencias:
            lineas.append(f"## {nombre} ({e['duracion']} s)")
            lineas += [f"- {x}" for x in avisos]
            lineas += [f"- Diferencia {x}" for x in diferencias]
            if nombre not in b:
                lineas.append("- Sin segunda transcripción")
            lineas.append("")
            total_avisos += len(avisos)
            total_dif += len(diferencias)

    lineas.insert(2, f"Avisos automáticos: {total_avisos}. Diferencias entre modelos: {total_dif}.\n")
    (DIR / "revision.md").write_text("\n".join(lineas), encoding="utf-8")
    print(f"Avisos: {total_avisos}. Diferencias: {total_dif}. Ver transcripcion/revision.md")


if __name__ == "__main__":
    {"lista": lista, "informe": informe}[sys.argv[1]]()
