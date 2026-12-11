"""Lista los subtítulos que exigen leer demasiado rápido.

Uso: python scripts/velocidad_lectura.py [archivo.json] [límite c/s, por defecto 20]
Tiempo disponible = desde que empieza el segmento hasta que empieza el siguiente
(el último puede quedar 1,5 s más tras el fin del audio): así lo mostrará el programa.
"""
EXTRA_FINAL = 1.5
import json
import sys
from pathlib import Path

DIR = Path(__file__).resolve().parent.parent / "transcripcion"
archivo = sys.argv[1] if len(sys.argv) > 1 else "final-es.json"
limite = float(sys.argv[2]) if len(sys.argv) > 2 else 20
datos = json.loads((DIR / archivo).read_text(encoding="utf-8"))
n = 0
for nombre, v in datos.items():
    segs = v["segmentos"]
    for i, s in enumerate(segs):
        hasta = segs[i + 1]["inicio"] if i + 1 < len(segs) else s["fin"] + EXTRA_FINAL
        dur = max(hasta - s["inicio"], 0.01)
        cps = len(s["texto"]) / dur
        if cps > limite:
            n += 1
            print(f"{cps:5.1f} c/s {dur:5.2f} s  {nombre}: {s['texto'][:80]}")
print(f"{n} subtítulos sobre {limite} c/s")
