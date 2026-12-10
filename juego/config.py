"""Configuración del juego: pantalla, paleta y balance."""

# Pantalla
ANCHO = 960
ALTO = 540
FPS = 60
TITULO_VENTANA = "Tinta de Tigre - Tres personas hacen un tigre"

# Paleta: papel, tinta y un único acento. Regla de arte: el rojo es la mentira.
PAPEL = (239, 230, 210)
PAPEL_SOMBRA = (222, 209, 182)
TINTA = (24, 22, 20)
TINTA_MEDIA = (62, 57, 52)
TINTA_SUAVE = (120, 111, 100)
ROJO = (179, 38, 30)
ROJO_SUAVE = (206, 104, 90)
NOCHE = (52, 40, 34)

# Reglas del proverbio
VOCES_PARA_CREER = 3      # tres personas hacen un tigre
TRAZOS_TIGRE = 9          # trazos que necesita el tigre para despertar
VIDAS = 3

# Duración: la consigna pide partidas de 5 minutos como máximo. Se mide en tiempo real (las pausas
# de impacto y la cámara lenta no la alargan). Si a los 4:45 el tigre sigue en pie, amanece y el
# rumor gana.
LIMITE_PARTIDA = 285.0

# Fase 1: el mercado dura tres días; al tercer anochecer el tigre sale del papel
# (nombre, lema, segundos, chismosos, segundos entre susurros, velocidad en px/s, novedades)
DIAS = (
    ("Día 1", "El rumor nace", 45.0, 2, 2.3, 125.0, ()),
    ("Día 2", "El rumor corre", 45.0, 3, 2.0, 140.0, ("veloz", "coro")),
    ("Día 3", "El rumor ruge", 45.0, 4, 1.7, 155.0, ("veloz", "coro", "gordo")),
)
PAUSA_ENTRE_DIAS = 2.8    # la noche entre un día y otro
NUM_ALDEANOS = 10
VIDA_VOZ = 14.0           # una voz se olvida si no se repite en este tiempo
ZONA_MERCADO = (70, 345, 820, 150)   # x, y, ancho, alto (donde pisan los aldeanos)
MAX_SUSURROS = 14
INTERVALO_CREYENTE = 4.2  # cada cuánto susurra alguien que ya cree
SILENCIO_CHISMOSO = 4.0   # segundos que calla un chismoso encerrado en un círculo
PROB_VELOZ = 0.3          # rumor chico que vuela casi al doble de velocidad
PROB_GORDO = 0.25         # rumor gordo: al cortarlo se divide en dos
ESPERA_CORO = (12.0, 17.0)   # segundos entre coros: tres voces a la vez sobre la misma persona

# Pincel
TINTA_MAX = 100.0
COSTO_TINTA_PX = 0.06
RECARGA_TINTA = 24.0      # tinta por segundo con el pincel levantado
RADIO_CORTE = 18

# Fase 2: el tigre sale del papel
ESCALA_JEFE = 0.75
TIEMPO_ENTRADA = 1.6
TIEMPO_ACECHO = (1.3, 2.2)
TIEMPO_PREPARACION = 0.9
TIEMPO_BLOQUEO = 0.3      # el destino del salto se fija este tiempo antes de saltar
DURACION_SALTO = 0.38
TIEMPO_ATURDIDO = 1.9
BORRADOS_POR_ATURDIDO = 2   # tras 2 trazos borrados, el tigre se sacude y vuelve a acechar
INVULNERABLE = 1.2
TIEMPO_RUGIDO = 0.9         # aviso antes de que el rugido suelte sus tres ecos
TIEMPO_TRAS_RUGIDO = (2.4, 3.0)   # acecho largo: deja tiempo para cortar los ecos
VELOCIDAD_ECO = 185.0
TRAZOS_INMERSION = 6        # con 6 trazos o menos aprende a hundirse en el papel
TIEMPO_HUNDIRSE = 0.5
TIEMPO_MANCHA = 2.0         # bajo el papel, su mancha persigue al pincel
VELOCIDAD_MANCHA = 230.0
DURACION_EMERGER = 0.35
TRAZOS_FURIA = 3            # con 3 trazos o menos se enfurece
FUERZA_FURIA = 1.25
OLEADAS_GATITO = ((1.8, 3), (6.5, 4), (11.0, 5))   # (segundo, rumores) contra el gatito
VELOCIDAD_RUMOR_GATITO = 150.0

# Impacto: pausas breves al golpear (hit-stop) y cámara lenta, en segundos reales
CONGELAR_CORTE = 0.04
CONGELAR_CREYENTE = 0.06
CONGELAR_BORRADO = 0.07
CONGELAR_GOLPE = 0.12
LENTA_COMBO = (0.45, 0.3)   # (duración, velocidad del juego) en un triple corte
LENTA_CORO = (0.5, 0.45)    # cuando empieza un coro de tres: tiempo para verlo venir
LENTA_FINAL = (1.4, 0.25)   # al borrar el último trazo del tigre

# Puntos
PUNTOS_CORTE = 10           # por el combo: en un mismo tajo, el 2.º corte vale 20, el 3.º 30...
PUNTOS_CALMAR = 10          # alguien que dudaba
PUNTOS_SILENCIO = 20        # un chismoso callado
PUNTOS_DESPERTAR = 50       # un creyente despierta y el tigre pierde un trazo
PUNTOS_TRES = 100           # tres personas en un mismo círculo: el proverbio al revés
PUNTOS_CORO = 100           # cortar las tres voces de un coro
PUNTOS_ECO = 15             # también por el combo
PUNTOS_CONTRAATAQUE = 60    # cortar los tres ecos de un rugido
PUNTOS_BORRAR = 40
PUNTOS_ENSO = 100           # el círculo final que borra el último trazo
PUNTOS_VIDA = 150           # por cada vida que queda al ganar
PUNTOS_GATITO = 500         # nadie creyó el rumor
