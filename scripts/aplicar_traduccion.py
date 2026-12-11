"""Une la traducción con los tiempos de la transcripción final.

Uso: python scripts/aplicar_traduccion.py
Lee transcripcion/final-en.json y transcripcion/traduccion-es.json; escribe
transcripcion/final-es.json (mismos tiempos) y transcripcion/revision-traduccion.md
(inglés y español lado a lado). Se detiene si falta un audio o si la cantidad de
segmentos no coincide: nunca reparte el texto a ciegas.
"""
import json
import sys
from pathlib import Path

DIR = Path(__file__).resolve().parent.parent / "transcripcion"
en = json.loads((DIR / "final-en.json").read_text(encoding="utf-8"))
es = json.loads((DIR / "traduccion-es.json").read_text(encoding="utf-8"))

errores = [f"{k}: falta la traducción" for k in en if k not in es]
errores += [f"{k}: traducido pero no está en final-en.json" for k in es if k not in en]
for k in en.keys() & es.keys():
    if len(en[k]["segmentos"]) != len(es[k]):
        errores.append(f"{k}: {len(en[k]['segmentos'])} segmentos en inglés, {len(es[k])} en español")
    errores += [f"{k}: segmento vacío" for t in es[k] if not t.strip()]
if errores:
    sys.exit("\n".join(errores))

salida, md = {}, ["# Revisión de la traducción", ""]
for k, v in en.items():
    segs = [{**s, "texto": t} for s, t in zip(v["segmentos"], es[k])]
    salida[k] = {**v, "segmentos": segs}
    md += [f"## {k}", ""]
    for s, t in zip(v["segmentos"], es[k]):
        md += [f"- **{s['inicio']:.1f} s** — {s['texto']}", f"  - {t}"]
    md.append("")

(DIR / "final-es.json").write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8")
(DIR / "revision-traduccion.md").write_text("\n".join(md), encoding="utf-8")
print(f"{len(salida)} audios, {sum(len(v['segmentos']) for v in salida.values())} segmentos traducidos")
