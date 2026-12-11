"""Compara la pasada de large-v3 con filtro de voz contra la pasada sin filtro.

Uso: python scripts/comparar_pasadas.py
Lista solo los audios en que las dos pasadas no coinciden, con cada diferencia.
"""
import difflib
import json
from pathlib import Path

from revisar import palabras

DIR = Path(__file__).resolve().parent.parent / "transcripcion"
con = json.loads((DIR / "transcripcion-large-v3.json").read_text(encoding="utf-8"))
sin = json.loads((DIR / "transcripcion-large-v3-sinvad.json").read_text(encoding="utf-8"))
final = json.loads((DIR / "final-en.json").read_text(encoding="utf-8"))

iguales = 0
for nombre in sorted(final):
    a = palabras(" ".join(s["texto"] for s in con.get(nombre, {}).get("segmentos", [])))
    b = palabras(" ".join(s["texto"] for s in sin.get(nombre, {}).get("segmentos", [])))
    if a == b:
        iguales += 1
        continue
    print(f"== {nombre}")
    print(f"   con filtro: {' '.join(s['texto'] for s in con.get(nombre, {}).get('segmentos', []))}")
    print(f"   sin filtro: {' '.join(s['texto'] for s in sin.get(nombre, {}).get('segmentos', []))}")
print(f"\nIdénticos: {iguales} de {len(final)}")
