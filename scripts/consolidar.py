"""Arma la transcripción final en inglés a partir de large-v3.

Uso: python scripts/consolidar.py -> escribe transcripcion/final-en.json
Base: large-v3 SIN filtro de voz. El filtro descartaba la voz filtrada de Henry y de
los animatrónicos (comprobado contra la wiki: 96-100 % de coincidencia sin filtro).
Para los audios sin diálogo se usa la pasada con filtro, que los deja vacíos.
Cada corrección está escrita aquí con su motivo. Si el texto a corregir no aparece
tal cual, el script se detiene: nunca corrige a ciegas.
"""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DIR = RAIZ / "transcripcion"
con_filtro = json.loads((DIR / "transcripcion-large-v3.json").read_text(encoding="utf-8"))
sin_filtro = json.loads((DIR / "transcripcion-large-v3-sinvad.json").read_text(encoding="utf-8"))
base = {**con_filtro, **sin_filtro}

# tutorial02: las dos pasadas dicen lo mismo; sin filtro pierde la puntuación de la
# primera mitad, así que se usa la pasada con filtro (y se le quita el «it.» suelto).
base["tutorial02.wav"] = con_filtro["tutorial02.wav"]

# Texto inventado por Whisper sobre música o efectos (probabilidad de no voz alta,
# o frases típicas como «Thanks for watching!»). No hay diálogo en estos audios.
DESCARTAR = {
    "A slice and a scoop.wav", "Just Add Water.wav", "boom.wav", "crash.wav",
    "drive2.wav", "jump.wav", "laser.wav", "laugh1.wav", "rain.mp3", "round.wav",
    "score.wav",
}

# Sonidos que no son diálogo pero pueden mostrarse como efecto entre corchetes.
SONIDOS = {"laugh3.wav": "[risa]"}

# (archivo, texto equivocado, texto correcto, motivo)
CORRECCIONES = [
    ("story1.wav", "five oftens", "five orphans",
     "el cuento sigue con «he adopted all five»; medium.en también oyó «orphans»"),
    ("Lemonade_2.wav", "Lemonade for Everone", "Lemonade for everyone.",
     "error de escritura de large-v3; medium.en oyó «Lemonade for everyone.»"),
    ("Fruitpunch.wav", "Fruit Bunch For Everyone", "Fruit punch for everyone.",
     "medium.en oyó «Fruit punch for everyone.»; es la pareja de la línea de la limonada"),
    ("story2b.wav", "He had already a snake", "He had a red snake",
     "wiki de FNaF (Candy Cadet): «He had a red snake»; medium.en oyó «a redder snake»"),
    ("tutorial02.wav", "it. We've got you covered.", "We've got you covered.",
     "«it.» suelto al inicio de un segmento; la pasada sin filtro no lo oye"),
    ("end_comm15.wav", "This ends for all of us in communication.",
     "This ends for all of us. End communication.",
     "wiki de FNaF (Henry Emily); decisión del usuario: cierra el «Connection terminated» inicial"),
    ("Part2C.wav", "you can throw it back into the alley", "you can put it back in the alley",
     "wiki de FNaF (Henry Emily); decisión del usuario de seguir la wiki"),
]
# Nota: en Tape03 la wiki escribe «lead them there»; el audio y la gramática dicen «led».
# Se deja «led», tal como lo oyó el modelo.

# Pendientes de escuchar (ver para-escuchar/GUIA.md). Quedan marcados, no corregidos.
PENDIENTES: set[str] = set()

final = {}
for nombre, e in sorted(base.items()):
    if nombre in DESCARTAR or not e["segmentos"]:
        continue
    segmentos = [dict(s) for s in e["segmentos"]]
    for s in segmentos:
        s["fin"] = min(s["fin"], e["duracion"])  # Whisper a veces se pasa del final
    final[nombre] = {
        "duracion": e["duracion"],
        "pendiente": nombre in PENDIENTES,
        "segmentos": [{"inicio": s["inicio"], "fin": s["fin"], "texto": s["texto"]} for s in segmentos],
    }

for nombre, texto in SONIDOS.items():
    final[nombre]["segmentos"] = [{**final[nombre]["segmentos"][0], "texto": texto}]

for nombre, malo, bueno, motivo in CORRECCIONES:
    aciertos = [s for s in final[nombre]["segmentos"] if malo in s["texto"]]
    if len(aciertos) != 1:
        raise SystemExit(f"{nombre}: «{malo}» aparece {len(aciertos)} veces; revisar la corrección ({motivo})")
    aciertos[0]["texto"] = aciertos[0]["texto"].replace(malo, bueno)

(DIR / "final-en.json").write_text(json.dumps(final, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"{len(final)} audios con diálogo; {sum(e['pendiente'] for e in final.values())} pendientes de escuchar")
