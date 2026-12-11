"""Muestra una transcripción en texto plano para leerla.

Uso: python scripts/mostrar.py [archivo.json]
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ruta = RAIZ / "transcripcion" / (sys.argv[1] if len(sys.argv) > 1 else "transcripcion.json")
for nombre, e in sorted(json.loads(ruta.read_text(encoding="utf-8")).items()):
    if not e["segmentos"]:
        continue
    print(f"== {nombre} ({e['duracion']} s)")
    for s in e["segmentos"]:
        print(f"  {s['inicio']:>6}-{s['fin']:<6} nv={s['sin_voz']:<5} c={s['confianza']:<6} {s['texto']}")
