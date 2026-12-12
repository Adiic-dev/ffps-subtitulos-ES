"""Traducciones de los textos que el juego escribe con fuente (no imágenes).

EVENTOS: cadenas que la programación pone en objetos de texto (acción 3:88), por texto original.
OBJETOS: texto inicial de los objetos de texto, por handle.
Los nombres propios (animatrónicos, personajes, juegos) se dejan como en el original.
"""

EVENTOS = {
    "Additional Income": "Ingresos adicionales",
    "Balloon Barrel": "Barril de globos",
    "Balloon Cart": "Carrito de globos",
    "Ballpit Tower": "Torre de pelotas",
    "Carnival Hoops": "Aros de feria",
    "Colorful Cups and Plates": "Vasos y platos de colores",
    "Confetti Tile Floor": "Piso de confeti",
    "Construction": "Construcción",
    "Deluxe Ball Pit": "Piscina de pelotas de lujo",
    "Deluxe Concert Stage": "Escenario de concierto de lujo",
    "Deluxe Speaker Set": "Altavoces de lujo",
    "Dining": "Comedor",
    "Disco Pizza Light": "Luz disco de pizza",
    "Discount Ball Pit": "Piscina de pelotas económica",
    "Discount Cooling Unit": "Enfriador económico",
    "Double Stage": "Escenario doble",
    "Duck Pond": "Estanque de patos",
    "Egg Baby (Data Archive)": "Egg Baby (Archivo de datos)",
    "Enhanced Speaker Set": "Altavoces mejorados",
    "Entertainment": "Entretenimiento",
    "Foil Party Set": "Set de fiesta metalizado",
    "Monday": "Lunes",
    "Tuesday": "Martes",
    "Wednesday": "Miércoles",
    "Thursday": "Jueves",
    "Friday": "Viernes",
    "Saturday": "Sábado",
    "Fruit Punch Clown": "Payaso de ponche de frutas",
    "Fruity Maze Arcade": "Arcade Fruity Maze",
    "Gravity Vortex": "Vórtice de gravedad",
    "Health and Safety": "Salud y seguridad",
    "Heavy Animatronic": "Animatrónico pesado",
    "Item condition: Good": "Estado del artículo: Bueno",
    "Item condition: Poor": "Estado del artículo: Malo",
    "Item condition: Terrible": "Estado del artículo: Pésimo",
    "Item condition: Very Good": "Estado del artículo: Muy bueno",
    "Item condition: Very Poor": "Estado del artículo: Muy malo",
    "Ladder Tower": "Torre de escaleras",
    "Lemonade Clown": "Payaso de limonada",
    "Light Animatronic": "Animatrónico ligero",
    "Medical Stations": "Estaciones médicas",
    "Mid-Size Animatronic": "Animatrónico mediano",
    "Mid-size Animatronic": "Animatrónico mediano",
    "Midnight Motorist Arcade": "Arcade Midnight Motorist",
    "Neon Jukebox": "Rocola de neón",
    "Neon Party Set": "Set de fiesta de neón",
    "Neon Stage Lights": "Luces de neón para escenario",
    "No. 1 Crate": "Caja N.º 1",
    "Novelty": "Novedad",
    "Novelty Traffic Light": "Semáforo decorativo",
    "Paper Cups and Plates": "Vasos y platos de papel",
    "Riding Rockets": "Cohetes montables",
    "Sanitation Station": "Estación de higiene",
    "Security Doors": "Puertas de seguridad",
    "Single Stage": "Escenario simple",
    "Stage for 1 heavy animatronic.": "Escenario para 1 animatrónico pesado.",
    "Stage for 1 light animatronic.": "Escenario para 1 animatrónico ligero.",
    "Stage for 1 mid-size animatronic.": "Escenario para 1 animatrónico mediano.",
    "Stage for 2 light animatronics.": "Escenario para 2 animatrónicos ligeros.",
    "Stage for 2 mid-size animatronics.": "Escenario para 2 animatrónicos medianos.",
    "Stage for 4 heavy animatronics.": "Escenario para 4 animatrónicos pesados.",
    "Star Curtain Stage": "Escenario de telón estrellado",
    "Sturdy Stage": "Escenario resistente",
    "Sturdy Stage- Extended": "Escenario resistente ampliado",
    "WARNING: Purchasing a bulky item in this condition comes with a slight risk of something undesirable hiding inside.":
        "ADVERTENCIA: Comprar un artículo voluminoso en este estado conlleva un riesgo leve de que algo indeseable se esconda dentro.",
    "WARNING: Purchasing a bulky item in this condition comes with a moderate risk of something undesirable hiding inside.":
        "ADVERTENCIA: Comprar un artículo voluminoso en este estado conlleva un riesgo moderado de que algo indeseable se esconda dentro.",
    "WARNING: Purchasing a bulky item in this condition comes with a significant risk of something undesirable hiding inside.":
        "ADVERTENCIA: Comprar un artículo voluminoso en este estado conlleva un riesgo considerable de que algo indeseable se esconda dentro.",
    "(Down from $": "(Antes $",
    "Upgrade this room to a larger floorplan?": "¿Ampliar esta sala a una planta más grande?",
    "LAP ": "VUELTA ",
    "LAP 1": "VUELTA 1",
    "Come on, you know you can't be here. Don't make this more difficult than it has to be.":
        "Vamos, sabes que no puedes estar aquí. No lo hagas más difícil de lo necesario.",
    "I told you not to close your door.": "Te dije que no cerraras tu puerta.",
    "I'll find a way in from outside...": "Encontraré la forma de entrar desde afuera...",
    "Leave him alone tonight. He had a rough day.": "Déjalo tranquilo esta noche. Tuvo un día difícil.",
    "OPEN THE DOOR!": "¡ABRE LA PUERTA!",
    "Ran off to that place again. He will be sorry when he gets back.":
        "Se escapó a ese lugar otra vez. Se va a arrepentir cuando vuelva.",
    "This is my house. He can't ignore me like that.": "Esta es mi casa. No puede ignorarme así.",
}

_CREDITOS = (
    "Freddy Fazbear's\r\nPizzeria Simulator" + "\r\n" * 21 + "Reparto\r\n\r\n\r\n"
    "Scrap Baby\r\nHeather Masters\r\n\r\n\r\nWilliam Afton\r\nPJ Heywood\r\n\r\n\r\n"
    "Molten Freddy\r\nKellen Goff\r\n\r\n\r\nUnidad de tutorial\r\nAndy Field\r\n\r\n\r\n"
    "Cassette Man\r\nDave Steele" + "\r\n" * 6 + "Arte\r\n\r\n"
    "Emese Szigetvári\r\nClaudia Schröder\r\nNeko Pilarcik-Tellez" + "\r\n" * 6 + "Música\r\n\r\n"
    "Leon Riskin" + "\r\n" * 6 + "Probadores\r\n\r\nIan Cawthon\r\nBraden Cawthon" + "\r\n" * 6 +
    "Creado por\r\n\r\nScott Cawthon" + "\r\n" * 17 +
    "Este juego está dedicado a los fans. ¡Ha sido un placer crear juegos para ustedes!\r\n"
)

OBJETOS = {
    157: "Ambiente:",
    167: "Ya tienes este artículo.",
    176: "Estado del artículo:",
    177: "ADVERTENCIA",
    179: "Salud y seguridad:",
    180: "Entretenimiento:",
    181: "Antes",
    182: "Riesgo legal:",
    187: "Ingresos extra:",
    195: "Felicidad:",
    224: "Lunes",
    250: "¿Agregar una sala extra a tu pizzería?",
    251: "-1 RIESGO\r\n\r\n",
    388: "Fichas restantes:\r\n\r\n",
    412: "AMBI:\r\nSALU:\r\nENTR:\r\nINGR:\r\nRIES:\r\n\r\n",
    512: "VUELTA 1",
    642: "PUNTOS",
    670: "Usa el Modo Plano para colocar artículos, mejorarlos y ampliar tu planta.",
    677: "CÓMO HACERLO: Guía de 2 pasos para administrar un restaurante",
    705: "Valor de rescate",
    719: "Perdiste el rescate.",
    721: "(Y algo anda suelto en tu pizzería.)",
    875: "Puedes saltar\r\neste anuncio en:",
    957: _CREDITOS,
    984: "RONDA 5",
    1004: "INTENTOS:",
    1008: "Puntuación Faz-Rating final:",
    1017: "¡GANASTE!",
    1034: "¡Encesta 20 veces para ganar el\r\npremio de 5.000 puntos!",
    1076: "Lanza",
    1106: "Este no era el niño que te asignaron.",
    1107: "VERDE",
    1173: "Ir a la pizzería",
    1179: "¡Presiona ENTER al terminar!",
    1199: "¡BONO PERFECTO!\r\n5.000 puntos",
    1209: "¡BONO PERFECTO!\r\n10.000 puntos",
}


# Recuadros de texto que hay que ensanchar porque la traducción es más larga.
# 512: contador del minijuego del auto (x=15). Medía 189 px para "LAP 1"; "VUELTA 1" se cortaba.
ANCHOS = {512: 400}
