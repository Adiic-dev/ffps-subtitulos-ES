"""Construye programa/indice.npz con las huellas de los audios que tienen diálogo.

Uso: python programa/construir_indice.py
Solo indexa los audios presentes en transcripcion/final-es.json.
El índice contiene huellas (números), no audio: no se puede reconstruir el sonido a partir de él.
"""
import json
import time
from pathlib import Path

from huellas import Indice, huellas, leer_archivo

RAIZ = Path(__file__).resolve().parent.parent
subs = json.loads((RAIZ / "transcripcion" / "final-es.json").read_text(encoding="utf-8"))
rutas = {n: RAIZ / "audio-original" / n for n in subs}
faltan = [n for n, r in rutas.items() if not r.exists()]
if faltan:
    raise SystemExit(f"Faltan audios: {faltan}")

t0 = time.time()
# Las grabaciones del comercial y de los tutoriales traen música debajo. Si esa música
# suena sola en el juego, coincidiría con su propia grabación: se quitan del índice
# todas las huellas que también aparecen en los audios SIN diálogo (música y efectos).
excluir: set[int] = set()
for r in sorted((RAIZ / "audio-original").iterdir()):
    if r.name not in subs:
        excluir.update(huellas(leer_archivo(r))[0].tolist())
indice = Indice.construir(rutas, excluir)
indice.guardar(RAIZ / "programa" / "indice.npz")
print(f"{len(indice.nombres)} audios, {len(indice.hashes)} huellas "
      f"({len(excluir)} huellas de música y efectos excluidas), {time.time() - t0:.1f} s")
