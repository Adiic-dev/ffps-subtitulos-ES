# FNaF: Freddy Fazbear's Pizzeria Simulator en español

[![Compilación](https://github.com/Adiic-dev/ffps-subtitulos-ES/actions/workflows/compilar.yml/badge.svg)](https://github.com/Adiic-dev/ffps-subtitulos-ES/actions/workflows/compilar.yml)
[![Última versión](https://img.shields.io/github/v/release/Adiic-dev/ffps-subtitulos-ES?label=versi%C3%B3n)](https://github.com/Adiic-dev/ffps-subtitulos-ES/releases/latest)
[![Licencia](https://img.shields.io/github/license/Adiic-dev/ffps-subtitulos-ES?label=licencia)](LICENSE)

Traducción al español de *Freddy Fazbear's Pizzeria Simulator*. Una sola descarga trae las dos partes, y cada una se activa o desactiva desde un menú:

| Parte | Qué hace |
|---|---|
| **[Juego en español](#juego-en-español)** | Traduce lo que aparece en pantalla: menús, catálogo, tareas de la noche, minijuegos, certificados y pantallas de los finales. |
| **[Subtítulos de las voces](#subtítulos-de-las-voces)** | Muestra en español todo lo que dicen los personajes: el comercial del inicio, los tutoriales, las cintas de Henry, los cuentos de Candy Cadet, los animatrónicos, los certificados y los cuatro finales. |

![El comercial del inicio del juego, con los carteles en español y los subtítulos](docs/demo.gif)

**[Descargar la última versión](https://github.com/Adiic-dev/ffps-subtitulos-ES/releases/latest)**

## Contenido

- [Instalación](#instalación)
- [Uso](#uso)
- [Problemas frecuentes](#problemas-frecuentes)
- [Juego en español](#juego-en-español)
- [Subtítulos de las voces](#subtítulos-de-las-voces)
- [Próximos pasos](#próximos-pasos)
- [Reportar un error o dar una idea](#reportar-un-error-o-dar-una-idea)
- [Para desarrolladores](#para-desarrolladores)
- [Por qué existe](#por-qué-existe)
- [Licencia y aviso legal](#licencia-y-aviso-legal)

## Instalación

> [!WARNING]
> **Descargue el programa solo desde la sección [Releases](https://github.com/Adiic-dev/ffps-subtitulos-ES/releases) de este repositorio.**
> Las copias publicadas en otros sitios pueden estar modificadas. Cada versión indica la huella SHA-256 de su archivo `.zip` para que pueda comprobar que su descarga es la original (ver [Comprobar la descarga](#comprobar-la-descarga)).

### Requisitos
- Windows 10 u 11.
- El juego *Freddy Fazbear's Pizzeria Simulator* (gratis en Steam).

### Pasos
1. Entre a la sección **[Releases](https://github.com/Adiic-dev/ffps-subtitulos-ES/releases)** de este repositorio.
2. Descargue el archivo `ffps-subtitulos-es-vX.Y.zip` de la versión más reciente.
3. Haga clic derecho sobre el `.zip` → **Extraer todo…** y elija una carpeta (por ejemplo, `Documentos\Subtitulos FFPS`). No lo ejecute desde dentro del `.zip` sin extraer.
4. Abra la carpeta extraída y haga doble clic en **`Subtitulos FFPS.exe`**.
   La primera vez Windows puede mostrar *«Windows protegió su PC»*, porque el programa no está firmado. Haga clic en **Más información → Ejecutar de todas formas**.
5. Se abre el menú del programa. Con el juego cerrado, active **Juego en español** (tarda unos 30 segundos, solo la primera vez) y deje **Subtítulos de las voces** activado.
6. Abra el juego y juegue normalmente. Los subtítulos aparecen solos en la parte baja de la pantalla cuando suena una voz.

Si ya tenía una versión anterior, puede borrar esa carpeta y usar la nueva. Si el juego ya estaba en español con la versión anterior, el menú lo indica: cierre el juego y pulse **Actualizar la traducción**.

**Actualizaciones:** al abrirse, el programa consulta la página del proyecto en GitHub y muestra en el menú la versión instalada y la más reciente. Si hay una nueva, pulse **ACTUALIZAR**: la descarga, comprueba su huella SHA-256 con la publicada, se cierra y vuelve a abrirse actualizado. La consulta es pública y no envía ningún dato.

**Para desinstalar:** desactive **Juego en español** en el menú (el juego vuelve a quedar como estaba) y luego borre la carpeta.

### Comprobar la descarga
Opcional. Abra PowerShell en la carpeta donde está el `.zip` y ejecute:
```
Get-FileHash .\ffps-subtitulos-es-v2.0.1.zip
```
El código que aparece en `Hash` debe ser igual al que figura en las notas de esa versión en [Releases](https://github.com/Adiic-dev/ffps-subtitulos-ES/releases). Si es distinto, el archivo no es el original: no lo use.

## Uso

> [!IMPORTANT]
> Al abrir el programa aparece unos segundos una ventana de carga y luego el menú. **Deje el menú abierto mientras juega** (puede minimizarlo): si lo cierra, los subtítulos dejan de mostrarse. Por eso, al cerrarlo, pide confirmación.
>
> La traducción del juego, en cambio, queda puesta aunque cierre el programa.

### El menú
| Opción | Qué hace |
|---|---|
| **Juego en español** | Activado: menús, carteles y pantallas del juego en español. Desactivado: el juego vuelve a estar en inglés. El juego debe estar cerrado para cambiarlo. |
| **Subtítulos de las voces** | Activado: muestra lo que dicen los personajes. Debajo indica si está escuchando, mostrando un subtítulo o si no se oye sonido en el equipo. |
| **Letra** | Pequeño, mediano o grande. El menú muestra cómo se verá y, al elegir un tamaño, aparece unos segundos un subtítulo de muestra en la pantalla. Se recuerda para la próxima vez. |

### Atajos de teclado
Funcionan aunque el juego esté en primer plano:

| Atajo | Acción |
|---|---|
| `Ctrl` + `Alt` + `S` | Ocultar / mostrar los subtítulos |
| `Ctrl` + `Alt` + `Q` | Cerrar el programa |

### Qué esperar de los subtítulos
- El subtítulo aparece **alrededor de 1 segundo después** de que empieza la voz (hasta 3 segundos en las cintas distorsionadas de Henry y en los cuentos de Candy Cadet, que empiezan con la misma grabación): es lo que tarda en reconocerla con seguridad.
- Funciona con cualquier volumen del sistema, mientras el sonido no esté silenciado.
- Si la música del juego está mucho más fuerte que las voces, algunas líneas cortas pueden no mostrarse.

> [!NOTE]
> El programa prefiere no mostrar nada antes que mostrar un subtítulo equivocado.

## Problemas frecuentes

### Traducción del juego

<details>
<summary><b>Dice «No se encontró el juego»</b></summary>

El programa busca el juego en todas las bibliotecas de Steam del equipo. Si lo tiene en otra carpeta, pulse **Buscar el juego…** y elija el archivo `Pizzeria Simulator.exe`. La ubicación se recuerda para la próxima vez.
</details>

<details>
<summary><b>Dice «Esta versión del juego no es compatible»</b></summary>

La traducción solo se aplica sobre la versión actual de Steam, sin modificar. Si instaló otro mod o cambió archivos del juego, en Steam use clic derecho sobre el juego → **Propiedades → Archivos instalados → Verificar integridad de los archivos** y vuelva a intentarlo.
</details>

<details>
<summary><b>Dice «Cierre el juego primero»</b></summary>

El juego no se puede traducir ni devolver al inglés mientras está abierto. Ciérrelo y vuelva a pulsar el botón.
</details>

<details>
<summary><b>Windows pide permiso de administrador</b></summary>

Pasa cuando el juego está en una carpeta protegida (por ejemplo, dentro de `Archivos de programa`). Acepte el aviso: el permiso se usa solo para cambiar el archivo del juego.
</details>

<details>
<summary><b>Los menús volvieron al inglés</b></summary>

Steam actualizó el juego o se usó *«Verificar integridad de los archivos»*, lo que devuelve el archivo original. Abra el programa y active **Juego en español** otra vez.
</details>

### Subtítulos

<details>
<summary><b>No veo los subtítulos</b></summary>

- Revise que el menú del programa siga abierto y que **Subtítulos de las voces** esté activado.
- Elija un tamaño de letra: si el subtítulo de muestra se ve en la pantalla, el problema es el sonido (ver el punto siguiente).
</details>

<details>
<summary><b>Se ven los subtítulos, pero no aparecen cuando habla un personaje</b></summary>

- El programa escucha el **dispositivo de salida predeterminado** de Windows (los audífonos o parlantes que tenga seleccionados). Si el juego suena por otro dispositivo, cámbielo en *Configuración → Sistema → Sonido → Salida*.
- Si cambia de dispositivo mientras juega (por ejemplo, conecta audífonos), el programa lo detecta solo en unos segundos.
- Revise que el juego no esté silenciado: el volumen puede ser bajo, pero sin sonido no hay nada que reconocer. El menú avisa si no oye ningún sonido.
- Si usa un ecualizador o "sonido espacial" que altera mucho el audio, pruebe desactivarlo.
</details>

<details>
<summary><b>Los atajos no funcionan</b></summary>

Otro programa ya usa esas combinaciones. Use los botones del menú, que funcionan igual.
</details>

<details>
<summary><b>Quiero cambiar una traducción de los subtítulos</b></summary>

Copie `final-es.json` (de la carpeta `transcripcion` de este repositorio) junto a `Subtitulos FFPS.exe` y edítelo con el Bloc de notas: el programa usa ese archivo en vez del incluido. Respete la estructura: cada subtítulo es un `"texto"`.
</details>

### General

<details>
<summary><b>El antivirus lo bloquea</b></summary>

Es un falso positivo habitual en programas hechos con PyInstaller que no están firmados. El código completo está en este repositorio; si lo prefiere, [ejecútelo desde el código](#ejecutar-desde-el-código).
</details>

---

## Juego en español

Traduce los textos que aparecen en pantalla. Se activa y desactiva con el botón **Juego en español** del menú.

| Parte | Estado |
|---|---|
| Advertencia inicial, menú principal y pantalla de título | Traducido |
| Catálogo (nombres, descripciones, botones y precios) | Traducido |
| Tareas de la noche y mensajes del computador | Traducido |
| Resumen del día, bonos y rescate de animatrónicos | Traducido |
| Tutoriales y minijuegos (también los retro, con letra pixelada) | Traducido |
| Pantalla del día y ofertas de patrocinio | Traducido |
| Certificados, documentos legales, planos y pantallas de los finales | Traducido |

Los nombres propios (animatrónicos, marcas y el nombre de la pizzería) se mantienen en inglés, como en el juego.

### Cómo se aplica
- Antes de cambiar nada, el programa guarda el original junto al juego como `Pizzeria Simulator.exe.original`, y lo devuelve al desactivar la traducción.
- Solo funciona con la versión actual de Steam: si el juego es otra versión o ya fue modificado, no toca nada y lo avisa. El resultado se comprueba con su huella SHA-256 antes de reemplazar el archivo.
- No incluye archivos del juego: trae los textos traducidos y, de cada imagen, solo los píxeles que cambian. Se aplican sobre la copia de cada quien.
- La partida guardada no se toca.

Si encuentra un texto en inglés, cortado o mal ubicado, repórtelo (ver [Reportar un error](#reportar-un-error-o-dar-una-idea)).

> [!TIP]
> Si encuentra algo que mejorar en la traducción del juego, coméntelo en [esta conversación](https://github.com/Adiic-dev/ffps-subtitulos-ES/discussions/1).

---

## Subtítulos de las voces

El programa escucha el audio del juego, reconoce qué línea está sonando y muestra el subtítulo en una franja transparente sobre la pantalla. Esta parte **no modifica el juego**.

| Característica | Detalle |
|---|---|
| **Contenido** | 115 líneas de voz traducidas (286 subtítulos) |
| **Juego** | Versión de Steam (debería funcionar con cualquier otra, porque se basa en el sonido) |
| **Pantalla** | Se ve sobre el juego en pantalla completa, sin cambiar su configuración |
| **Fiabilidad** | No reacciona a la música, a los efectos ni a otras voces (un video, el chat de voz) |
| **Pruebas** | Probado jugando el juego de verdad para comprobar que todo funcionara bien. Mi corazón se llevó la peor parte. ¡Que lo disfruten! |

---

## Próximos pasos

> [!NOTE]
> Esto es lo que se está **evaluando**, no un compromiso con fecha.

- Por ahora no hay nada planificado: la traducción está completa.

### Sus ideas
Si tiene otra propuesta, déjela en [Discussions → Ideas](https://github.com/Adiic-dev/ffps-subtitulos-ES/discussions/categories/ideas).

---

## Reportar un error o dar una idea

- **Error de traducción o del programa:** abra un reporte en **[Issues → New issue](https://github.com/Adiic-dev/ffps-subtitulos-ES/issues/new/choose)** y elija el formulario que corresponda. Pide solo los datos necesarios para encontrar el problema.
- **Preguntas, sugerencias o conversación:** use **[Discussions](https://github.com/Adiic-dev/ffps-subtitulos-ES/discussions)**.

> [!TIP]
> Antes de reportar, revise si alguien ya informó lo mismo en [Issues](https://github.com/Adiic-dev/ffps-subtitulos-ES/issues).

---

## Para desarrolladores

### Ejecutar desde el código
Para quien prefiera no usar el `.exe` o quiera modificar el programa.

1. Instale [Python 3.11 o superior](https://www.python.org/downloads/) (marque *«Add python.exe to PATH»* durante la instalación).
2. Descargue este repositorio (**Code → Download ZIP**) y extráigalo, o clónelo:
   ```
   git clone https://github.com/Adiic-dev/ffps-subtitulos-ES.git
   cd ffps-subtitulos-ES
   ```
3. Cree el entorno e instale las dependencias:
   ```
   python -m venv .venv
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
4. Ejecute **`Subtitulos FFPS.bat`** (doble clic). Abre el mismo menú y, además, una consola que muestra qué línea va reconociendo, útil para reportar problemas.

### Compilar el ejecutable
El `.exe` de cada versión se compila automáticamente en GitHub Actions ([`compilar.yml`](.github/workflows/compilar.yml)) a partir del código de este repositorio, con las versiones exactas de `requirements-compilacion.txt`. Para compilarlo en su equipo:
```
.venv\Scripts\python.exe -m pip install -r requirements-compilacion.txt
powershell -ExecutionPolicy Bypass -File scripts\compilar.ps1 -Version 2.0 -Python .venv\Scripts\python.exe
```
El `.zip` y su huella quedan en la carpeta `dist`.

### Cómo funciona

#### Subtítulos
1. **Reconocimiento por huella acústica.** El programa tiene la "huella" de cada línea de voz del juego (`programa/indice.npz`): pares de picos del espectro de sonido, el mismo método que usan las aplicaciones que reconocen canciones. Cada cuarto de segundo analiza los últimos 2 segundos de lo que suena en el equipo (llevados a un mismo nivel, para que el volumen no importe) y busca qué línea coincide y en qué segundo va.
2. **Confirmación.** Una coincidencia muy clara se muestra de inmediato; una débil se acepta solo si otro análisis, medio segundo después, coincide en el audio y en el avance del tiempo. La música sola nunca pasó de la mitad del umbral de una coincidencia clara. Cuando dos líneas empiezan con la misma grabación (los cuentos de Candy Cadet), el programa espera hasta saber cuál es.
3. **Franja de subtítulos.** Una ventana transparente, siempre encima y que deja pasar los clics, muestra el texto correspondiente a ese segundo.

El índice contiene solo números (huellas), no audio: no se puede reconstruir el sonido del juego a partir de él. Además se excluyeron las huellas de la música y los efectos, para que el comercial y los tutoriales (que traen música de fondo) se reconozcan solo por la voz.

#### Juego en español
1. **Comprobación.** El programa calcula la huella SHA-256 del ejecutable del juego. Si no es la de la versión de Steam para la que se hizo la traducción, no lo toca.
2. **Parche.** Sobre una copia en memoria del ejecutable aplica los textos traducidos (`programa/interfaz/traducciones_texto.py`) y, en cada imagen traducida, los píxeles que cambian (`programa/interfaz/interfaz-imagenes.npz`). El resto de cada imagen se toma del ejecutable de cada persona.
3. **Verificación.** Compara la huella del resultado con la del ejecutable que se probó. Solo si coincide guarda el original como `Pizzeria Simulator.exe.original` y reemplaza el archivo del juego.

### Pruebas
| Prueba | Qué comprueba |
|---|---|
| `programa/probar_reconocimiento.py` | Mezcla cada línea con la música y los efectos del juego a distintos volúmenes. Resultado: **0 subtítulos equivocados** y **0 falsos positivos** en 30 minutos de música sola. |
| `programa/probar_otras_voces.py` | Otras voces diciendo las mismas frases del juego no activan subtítulos. |
| `programa/interfaz/aplicar.py` | Aplica la traducción sobre una copia del ejecutable original y comprueba que el resultado sea idéntico al probado: `python programa\interfaz\aplicar.py <exe original> programa\interfaz\interfaz-imagenes.npz <exe de salida>`. |
| `programa/probar_todos.py` (`Probar todos los audios.bat`) | Reproduce las 115 líneas por los parlantes y verifica el reconocimiento con el audio real del equipo. Resultado: **115 de 115 correctas**, con un retraso mediano de 1 segundo. |

Las pruebas de los subtítulos necesitan los audios originales del juego (ver el paso 1 de la sección siguiente); la del juego en español, el ejecutable original de Steam.

### Cómo se hizo la traducción
1. **Extracción de los audios** del ejecutable del juego con [CTFAK 2.0](https://github.com/CTFAK/CTFAK2.0). Los audios **no** están en este repositorio: cada quien los extrae de su propia copia.
2. **Transcripción** con Whisper large-v3 ([faster-whisper](https://github.com/SYSTRAN/faster-whisper)) **sin filtro de detección de voz** (el filtro descartaba la voz distorsionada de Henry y de los animatrónicos), comparada con una segunda pasada y revisada línea por línea (`scripts/`).
3. **Contraste con la [wiki de FNaF](https://fivenightsatfreddys.fandom.com/)** para las cintas de Henry y los cuentos de Candy Cadet (coincidencia del 96 al 100 %). Las diferencias se resolvieron una por una y están documentadas en `scripts/consolidar.py` y `transcripcion/referencia-wiki.md`.
4. **Traducción** al español neutro, con criterios documentados en `transcripcion/criterios-traduccion.md` (trato de usted o tú según el personaje, glosario, frases que requieren interpretación) y ajustada para que cada subtítulo se alcance a leer (máximo 20 caracteres por segundo).

La traducción del juego se hizo aparte: los textos se tradujeron con los mismos criterios y las imágenes con texto se redibujaron en español, imitando la letra original. Las herramientas con que se armó el parche no están en este repositorio; aquí está el resultado y el código que lo aplica.

### Archivos principales
| Archivo | Contenido |
|---|---|
| `transcripcion/final-en.json` | Transcripción en inglés con tiempos |
| `transcripcion/traduccion-es.json` | Traducción, un texto por subtítulo (el que se edita) |
| `transcripcion/final-es.json` | Traducción con tiempos (la que usa el programa) |
| `transcripcion/revision-traduccion.md` | Inglés y español lado a lado |
| `programa/subtitulos.py` | El programa de subtítulos |
| `programa/indice.npz` | Huellas de las 115 líneas |
| `programa/carga.py` | Ventana de carga animada, mientras el programa carga sus librerías |
| `empaquetado/carga-*` | Imágenes de esa ventana (se generan con `scripts/generar_carga.py` a partir del video del meme) |
| `programa/menu.py` | El menú: estado, botones de juego y subtítulos, tamaño de letra con vista previa, versión y confirmación al cerrar |
| `programa/instalador.py` | Activa y desactiva la traducción de la interfaz (guarda y devuelve el original) |
| `programa/interfaz/aplicar.py` | Aplica el parche al ejecutable y comprueba el resultado con su huella SHA-256 |
| `programa/interfaz/traducciones_texto.py` | Textos de la interfaz traducidos |
| `programa/interfaz/interfaz-imagenes.npz` | Píxeles cambiados de cada imagen traducida |

Para cambiar la traducción en el repositorio: edite `transcripcion/traduccion-es.json` y ejecute `python scripts/aplicar_traduccion.py` (verifica que no falte ni sobre ningún subtítulo) y `python scripts/velocidad_lectura.py`.

---

## Por qué existe

Este proyecto nació porque traducirle el juego en voz alta a mi pareja cada vez que hablaba un personaje se volvió agotador.

---

## Licencia y aviso legal

El código de este repositorio está bajo licencia [MIT](LICENSE).

Proyecto hecho por fans, sin relación con Scott Cawthon, Steel Wool Studios ni los dueños de *Five Nights at Freddy's*. Para usarlo hace falta tener el juego. Este repositorio no contiene audio, imágenes completas ni código del juego: de las imágenes solo guarda los píxeles que cambió la traducción.

Las transcripciones de la wiki de FNaF que se usaron como referencia están bajo licencia [CC BY-SA](https://creativecommons.org/licenses/by-sa/3.0/).
