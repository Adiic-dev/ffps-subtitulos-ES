# FNaF: Freddy Fazbear's Pizzeria Simulator en español

[![Compilación](https://github.com/Adiic-dev/ffps-subtitulos-ES/actions/workflows/compilar.yml/badge.svg)](https://github.com/Adiic-dev/ffps-subtitulos-ES/actions/workflows/compilar.yml)
[![Última versión](https://img.shields.io/github/v/release/Adiic-dev/ffps-subtitulos-ES?label=versi%C3%B3n)](https://github.com/Adiic-dev/ffps-subtitulos-ES/releases/latest)
[![Licencia](https://img.shields.io/github/license/Adiic-dev/ffps-subtitulos-ES?label=licencia)](LICENSE)

Traducción al español de *Freddy Fazbear's Pizzeria Simulator*. Una sola descarga trae las dos partes:

| Parte | Estado | Qué hace |
|---|---|---|
| **[Subtítulos de las voces](#subtítulos-de-las-voces)** | Disponible ([descargar](https://github.com/Adiic-dev/ffps-subtitulos-ES/releases/latest)) | Muestra en español todo lo que dicen los personajes: el comercial del inicio, los tutoriales, las cintas de Henry, los cuentos de Candy Cadet, los animatrónicos, los certificados y los cuatro finales. |
| **[Traducción de la interfaz](#traducción-de-la-interfaz)** | Disponible (en la misma descarga) | Traduce los textos que aparecen en pantalla: menús, catálogo, tareas de la noche, minijuegos, certificados y finales. |

## Contenido

- [Subtítulos de las voces](#subtítulos-de-las-voces)
  - [Instalación](#instalación)
  - [Uso](#uso)
  - [Problemas frecuentes](#problemas-frecuentes)
- [Traducción de la interfaz](#traducción-de-la-interfaz)
- [Próximos pasos](#próximos-pasos)
- [Reportar un error o dar una idea](#reportar-un-error-o-dar-una-idea)
- [Para desarrolladores](#para-desarrolladores)
- [Por qué existe](#por-qué-existe)
- [Licencia y aviso legal](#licencia-y-aviso-legal)

## Subtítulos de las voces

Un programa aparte escucha el audio del juego, reconoce qué línea está sonando y muestra el subtítulo en una franja transparente sobre la pantalla. Los subtítulos **no modifican el juego ni incluyen ninguno de sus archivos**.

![El comercial del inicio del juego con los subtítulos en español](docs/demo.gif)

| Característica | Detalle |
|---|---|
| **Contenido** | 115 líneas de voz traducidas (286 subtítulos) |
| **Juego** | Versión de Steam (debería funcionar con cualquier otra, porque se basa en el sonido) |
| **Pantalla** | Se ve sobre el juego en pantalla completa, sin cambiar su configuración |
| **Fiabilidad** | No reacciona a la música, a los efectos ni a otras voces (un video, el chat de voz) |
| **Pruebas** | Probado jugando el juego de verdad para comprobar que todo funcionara bien. Mi corazón se llevó la peor parte. ¡Que lo disfruten! |

### Instalación

> [!WARNING]
> **Descargue el programa solo desde la sección [Releases](https://github.com/Adiic-dev/ffps-subtitulos-ES/releases) de este repositorio.**
> Las copias publicadas en otros sitios pueden estar modificadas. Cada versión indica la huella SHA-256 de su archivo `.zip` para que pueda comprobar que su descarga es la original (ver [Comprobar la descarga](#comprobar-la-descarga)).

#### Requisitos
- Windows 10 u 11.
- El juego *Freddy Fazbear's Pizzeria Simulator* (gratis en Steam).

#### Pasos
1. Entre a la sección **[Releases](https://github.com/Adiic-dev/ffps-subtitulos-ES/releases)** de este repositorio.
2. Descargue el archivo `ffps-subtitulos-es-vX.Y.zip` de la versión más reciente.
3. Haga clic derecho sobre el `.zip` → **Extraer todo…** y elija una carpeta (por ejemplo, `Documentos\Subtitulos FFPS`). No lo ejecute desde dentro del `.zip` sin extraer.
4. Abra la carpeta extraída y haga doble clic en **`Subtitulos FFPS.exe`**.
   La primera vez Windows puede mostrar *«Windows protegió su PC»*, porque el programa no está firmado. Haga clic en **Más información → Ejecutar de todas formas**.
5. Se abre el menú del programa. Active **Juego en español** para traducir los menús (tarda unos 2 minutos, solo la primera vez) y deje **Subtítulos de las voces** activado.
6. Abra el juego y juegue normalmente. Los subtítulos aparecen solos en la parte baja de la pantalla cuando suena una voz.

Para desinstalar: desactive **Juego en español** en el menú y luego borre la carpeta.

#### Comprobar la descarga
Opcional. Abra PowerShell en la carpeta donde está el `.zip` y ejecute:
```
Get-FileHash .\ffps-subtitulos-es-v2.0.zip
```
El código que aparece en `Hash` debe ser igual al que figura en las notas de esa versión en [Releases](https://github.com/Adiic-dev/ffps-subtitulos-ES/releases). Si es distinto, el archivo no es el original: no lo use.

### Uso

> [!IMPORTANT]
> Al abrir el programa aparece unos segundos una ventana de carga y luego el menú. **Deje el menú abierto mientras juega** (puede minimizarlo): si lo cierra, los subtítulos dejan de mostrarse. Por eso, al cerrarlo, pide confirmación.

#### El menú
| Opción | Qué hace |
|---|---|
| **Juego en español** | Activado: menús, carteles y pantallas del juego en español. Desactivado: el juego vuelve a estar en inglés. |
| **Subtítulos de las voces** | Activado: muestra lo que dicen los personajes. Debajo indica si está escuchando o mostrando un subtítulo. |
| **Tamaño de letra** | Pequeño, mediano o grande. Se recuerda para la próxima vez. |
| **Ver ejemplo** | Muestra un subtítulo de muestra unos segundos, para comprobar cómo se ve antes de jugar. |

#### Atajos de teclado
Funcionan aunque el juego esté en primer plano:

| Atajo | Acción |
|---|---|
| `Ctrl` + `Alt` + `S` | Ocultar / mostrar los subtítulos |
| `Ctrl` + `Alt` + `Q` | Cerrar el programa |

#### Qué esperar
- El subtítulo aparece **alrededor de 1 segundo después** de que empieza la voz (hasta 3 segundos en las cintas distorsionadas de Henry y en los cuentos de Candy Cadet, que empiezan con la misma grabación): es lo que tarda en reconocerla con seguridad.
- Funciona con cualquier volumen del sistema, mientras el sonido no esté silenciado.
- Si la música del juego está mucho más fuerte que las voces, algunas líneas cortas pueden no mostrarse.

> [!NOTE]
> El programa prefiere no mostrar nada antes que mostrar un subtítulo equivocado.

### Problemas frecuentes

<details>
<summary><b>No veo los subtítulos</b></summary>

- Revise que el menú del programa siga abierto y que **Subtítulos de las voces** esté activado.
- Pulse **Ver ejemplo**: si el subtítulo de muestra se ve, el problema es el sonido (ver el punto siguiente).
</details>

<details>
<summary><b>Se ven los subtítulos, pero no aparecen cuando habla un personaje</b></summary>

- El programa escucha el **dispositivo de salida predeterminado** de Windows (los audífonos o parlantes que tenga seleccionados). Si el juego suena por otro dispositivo, cámbielo en *Configuración → Sistema → Sonido → Salida*.
- Si cambia de dispositivo mientras juega (por ejemplo, conecta audífonos), el programa lo detecta solo en unos segundos.
- Revise que el juego no esté silenciado: el volumen puede ser bajo, pero sin sonido no hay nada que reconocer.
- Si usa un ecualizador o "sonido espacial" que altera mucho el audio, pruebe desactivarlo.
</details>

<details>
<summary><b>Los atajos no funcionan</b></summary>

Otro programa ya usa esas combinaciones. Use los interruptores del menú, que funcionan igual.
</details>

<details>
<summary><b>El antivirus lo bloquea</b></summary>

Es un falso positivo habitual en programas hechos con PyInstaller que no están firmados. El código completo está en este repositorio; si lo prefiere, [ejecútelo desde el código](#ejecutar-desde-el-código).
</details>

<details>
<summary><b>Quiero cambiar una traducción</b></summary>

Copie `final-es.json` (de la carpeta `transcripcion` de este repositorio) junto a `Subtitulos FFPS.exe` y edítelo con el Bloc de notas: el programa usa ese archivo en vez del incluido. Respete la estructura: cada subtítulo es un `"texto"`.
</details>

---

## Traducción de la interfaz

Traduce los textos que aparecen en pantalla. Viene dentro del mismo programa de los subtítulos: se activa y desactiva con el interruptor **Juego en español** del menú.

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

#### Cómo se instala
- El programa busca el juego en Steam y, antes de cambiar nada, guarda el original junto a él como `Pizzeria Simulator.exe.original`.
- Solo funciona con la versión actual de Steam: si el juego es otra versión o ya fue modificado, no toca nada y lo avisa.
- No incluye archivos del juego: trae los textos traducidos y, de cada imagen, solo los píxeles que cambian. Se aplican sobre la copia de cada quien.
- La partida guardada no se toca.

- Si el juego no está instalado con Steam en este equipo, el menú ofrece **Buscar el juego…** para elegir el archivo `Pizzeria Simulator.exe`.
- Para traducir o volver al inglés, el juego debe estar cerrado.

> [!NOTE]
> Si Steam actualiza el juego o usa *«Verificar integridad de los archivos»*, los menús vuelven al inglés. Abra el programa y active **Juego en español** otra vez.

Si encuentra un texto en inglés, cortado o mal ubicado, repórtelo (ver [Reportar un error](#reportar-un-error-o-dar-una-idea)).

> [!TIP]
> Si tiene comentarios sobre esta parte, déjelos en [esta conversación](https://github.com/Adiic-dev/ffps-subtitulos-ES/discussions/1).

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
4. Ejecute **`Subtitulos FFPS.bat`** (doble clic). Muestra en la consola qué línea va reconociendo, útil para reportar problemas.

### Compilar el ejecutable
El `.exe` de cada versión se compila automáticamente en GitHub Actions ([`compilar.yml`](.github/workflows/compilar.yml)) a partir del código de este repositorio, con las versiones exactas de `requirements-compilacion.txt`. Para compilarlo en su equipo:
```
.venv\Scripts\python.exe -m pip install -r requirements-compilacion.txt
powershell -ExecutionPolicy Bypass -File scripts\compilar.ps1 -Version 2.0 -Python .venv\Scripts\python.exe
```
El `.zip` y su huella quedan en la carpeta `dist`.

### Cómo funciona
1. **Reconocimiento por huella acústica.** El programa tiene la "huella" de cada línea de voz del juego (`programa/indice.npz`): pares de picos del espectro de sonido, el mismo método que usan las aplicaciones que reconocen canciones. Cada cuarto de segundo analiza los últimos 2 segundos de lo que suena en el equipo (llevados a un mismo nivel, para que el volumen no importe) y busca qué línea coincide y en qué segundo va.
2. **Confirmación.** Una coincidencia muy clara se muestra de inmediato; una débil se acepta solo si otro análisis, medio segundo después, coincide en el audio y en el avance del tiempo. La música sola nunca pasó de la mitad del umbral de una coincidencia clara. Cuando dos líneas empiezan con la misma grabación (los cuentos de Candy Cadet), el programa espera hasta saber cuál es.
3. **Franja de subtítulos.** Una ventana transparente, siempre encima y que deja pasar los clics, muestra el texto correspondiente a ese segundo.

El índice contiene solo números (huellas), no audio: no se puede reconstruir el sonido del juego a partir de él. Además se excluyeron las huellas de la música y los efectos, para que el comercial y los tutoriales (que traen música de fondo) se reconozcan solo por la voz.

### Pruebas
| Prueba | Qué comprueba |
|---|---|
| `programa/probar_reconocimiento.py` | Mezcla cada línea con la música y los efectos del juego a distintos volúmenes. Resultado: **0 subtítulos equivocados** y **0 falsos positivos** en 30 minutos de música sola. |
| `programa/probar_otras_voces.py` | Otras voces diciendo las mismas frases del juego no activan subtítulos. |
| `programa/probar_todos.py` (`Probar todos los audios.bat`) | Reproduce las 115 líneas por los parlantes y verifica el reconocimiento con el audio real del equipo. Resultado: **115 de 115 correctas**, con un retraso mediano de 1 segundo. |

Las pruebas necesitan los audios originales del juego (ver el paso 1 de la sección siguiente).

### Cómo se hizo la traducción
1. **Extracción de los audios** del ejecutable del juego con [CTFAK 2.0](https://github.com/CTFAK/CTFAK2.0). Los audios **no** están en este repositorio: cada quien los extrae de su propia copia.
2. **Transcripción** con Whisper large-v3 ([faster-whisper](https://github.com/SYSTRAN/faster-whisper)) **sin filtro de detección de voz** (el filtro descartaba la voz distorsionada de Henry y de los animatrónicos), comparada con una segunda pasada y revisada línea por línea (`scripts/`).
3. **Contraste con la [wiki de FNaF](https://fivenightsatfreddys.fandom.com/)** para las cintas de Henry y los cuentos de Candy Cadet (coincidencia del 96 al 100 %). Las diferencias se resolvieron una por una y están documentadas en `scripts/consolidar.py` y `transcripcion/referencia-wiki.md`.
4. **Traducción** al español neutro, con criterios documentados en `transcripcion/criterios-traduccion.md` (trato de usted o tú según el personaje, glosario, frases que requieren interpretación) y ajustada para que cada subtítulo se alcance a leer (máximo 20 caracteres por segundo).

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
| `programa/menu.py` | El menú: interruptores, estado de los subtítulos, tamaño de letra y confirmación al cerrar |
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
