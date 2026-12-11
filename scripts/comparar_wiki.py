"""Compara la transcripción sin filtro (large-v3) con el texto de la wiki, palabra por palabra.

Uso: python scripts/comparar_wiki.py
Muestra el porcentaje de palabras que coinciden y cada diferencia con su contexto.
"""
import difflib
import json
from pathlib import Path

from revisar import palabras

DIR = Path(__file__).resolve().parent.parent / "transcripcion"
wiki = json.loads((DIR / "wiki-henry.json").read_text(encoding="utf-8"))
nuestra = json.loads((DIR / "transcripcion-large-v3-sinvad.json").read_text(encoding="utf-8"))

for nombre, texto_wiki in wiki.items():
    if nombre.startswith("_") or nombre not in nuestra:
        continue
    a = palabras(" ".join(s["texto"] for s in nuestra[nombre]["segmentos"]))
    b = palabras(texto_wiki)
    m = difflib.SequenceMatcher(None, a, b, autojunk=False)
    print(f"== {nombre}: {100 * m.ratio():.0f} % de coincidencia")
    for op, i1, i2, j1, j2 in m.get_opcodes():
        if op != "equal":
            ctx = " ".join(a[max(0, i1 - 4):i1])
            print(f"   …{ctx} [audio: «{' '.join(a[i1:i2]) or '—'}» / wiki: «{' '.join(b[j1:j2]) or '—'}»]")
