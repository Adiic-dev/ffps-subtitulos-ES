# Revisión manual de la transcripción (medium.en)

> **Superado (2026-12-11):** estas notas son de la primera pasada. La mayoría de los problemas venían del filtro de voz (VAD), que descartaba la voz filtrada de Henry y de los animatrónicos. La base final es large-v3 sin filtro, contrastada con la wiki; ver `scripts/consolidar.py` y `referencia-wiki.md`. Solo queda pendiente `end_comm15.wav`.

Lectura completa de los 122 audios marcados con voz. Pendiente: cruzar con large-v3 y con la pasada sin filtro de silencio.

## Texto inventado sobre música o efectos (descartar)
Whisper escribe frases típicas cuando no hay voz. Todas tienen probabilidad de "no es voz" alta (> 0,3) o confianza baja.
- `A slice and a scoop.wav`, `Just Add Water.wav`, `drive2.wav`, `jump.wav`, `laser.wav`, `round.wav`, `laugh1.wav`: «You»
- `rain.mp3`: «Thank you for watching!»; `score.wav`: «Thanks for watching!»
- `crash.wav`: «No.»
- `laugh3.wav`: «Laughter» (es una risa; se puede subtitular como sonido, no como diálogo)

## Errores probables de palabra (confirmar con large-v3 o escuchando)
- `tell.wav`: «I cut your thought» → casi seguro «throat».
- `HowcanIresist.mp3`: «Can I resist…» → el nombre del archivo dice «How can I resist»; falta «How».
- `story1.wav` 23.7 s: «He left one date» → probablemente «one day».
- `story2b.wav` 2.9 s: «a redder snake» → dudoso; 35.1 s: «cut snake open» → probablemente «cut the snake open».
- `end_comm7.wav`: «Most of you, I believe Smoke clears.» → frase incompleta o mal oída.
- `Dave_2linerB.mp3`: termina en «paregr-» (palabra cortada en el audio o mal oída).

## Fragmentos dañados o incompletos (los más delicados)
- `Tape03.mp3` (85 s, cinta distorsionada): varias frases sin sentido («a new way to death's innocence», «He set some c** what it was», «He overpowered them all back»). Requiere segunda transcripción y casi con seguridad escucha humana.
- `introrecording04e.mp3` (102 s): frases cortadas y juntas al principio; de 41 s a 104 s repite «Begin audio prompt in three, two, one» con probabilidad de no voz 0,64: posible repetición inventada.
- `Part2A.wav`: tramos largos con pocas palabras (24.8-40.4 s, 48.3-68.2 s): faltan palabras.
- `prompt1.wav`: «use your company-issued taser state if…» y «only use it three times before it in three, two, one»: faltan palabras.
- `end_comm11.wav`: el audio dura 5,3 s y el texto termina a los 2,4 s: puede faltar la segunda mitad.

## Tiempos
- Varios audios cortos (por ejemplo `14-Entertainment.wav`, `Lemonade_2.wav`) tienen un fin de frase posterior a la duración del audio. No afecta al texto; al generar los subtítulos se recorta a la duración real.
- Varias frases de un mismo audio comparten los mismos valores de confianza: Whisper los calcula por bloque, no por frase. La confianza sirve para encontrar bloques dudosos, no frases sueltas.

## Bien transcritos a simple vista
El asistente de la tienda (01 a 28), los certificados (Bankruptcy, Blacklist, Good, Insanity, Mediocre), los tutoriales, los tres cuentos (salvo lo marcado arriba), los finales `end_comm*` (salvo 7 y 11) y las frases cortas de los animatrónicos.
