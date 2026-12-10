"""El tigre: se pinta con cada creyente y, al anochecer, sale del papel."""
import math

import pygame

from .config import (ALTO, ANCHO, BORRADOS_POR_ATURDIDO, DURACION_EMERGER, DURACION_SALTO, ESCALA_JEFE,
                     FUERZA_FURIA, PAPEL, ROJO, ROJO_SUAVE, TIEMPO_ACECHO, TIEMPO_ATURDIDO, TIEMPO_BLOQUEO,
                     TIEMPO_ENTRADA, TIEMPO_HUNDIRSE, TIEMPO_MANCHA, TIEMPO_PREPARACION, TIEMPO_RUGIDO,
                     TIEMPO_TRAS_RUGIDO, TINTA, TINTA_MEDIA, TRAZOS_FURIA, TRAZOS_INMERSION, TRAZOS_TIGRE,
                     VELOCIDAD_MANCHA)
from .matrices import aplicar, componer, escalado, inversa, rotacion, traslacion
from .utilidades import (bezier2, bezier3, dibujar_trazo, distancia, interpolar, linea_punteada, mezclar,
                         muestrear, punto_en_poligono, segmento_toca_polilinea)


def _q(p0, c, p1, n=16):
    return muestrear(lambda t: bezier2(p0, c, p1, t), n)


def _c(p0, p1, p2, p3, n=20):
    return muestrear(lambda t: bezier3(p0, p1, p2, p3, t), n)


def _l(*vertices, n=5):
    """Polilínea recta subdividida (para que el trazo pueda dibujarse de a poco)."""
    puntos = []
    for a, b in zip(vertices, vertices[1:]):
        puntos += [interpolar(a, b, k / n) for k in range(n)]
    return puntos + [vertices[-1]]


# Trazos del tigre en coordenadas locales: (nombre, [(puntos, grosor, es_rojo), ...]).
# El orden es el orden en que se pinta; los ojos rojos van al final: el tigre despierta.
TRAZOS = (
    ("lomo", [(_q((322, 100), (440, 52), (560, 100)), 11, False)]),
    ("cabeza", [(_c((318, 98), (290, 86), (262, 104), (266, 132))
                 + _c((266, 132), (270, 160), (304, 170), (326, 152))[1:], 11, False),
                (_q((276, 144), (282, 150), (288, 144), 8), 3, False)]),
    ("patas delanteras", [(_q((340, 160), (336, 190), (330, 218)) + _l((330, 218), (314, 220))[1:], 9, False),
                          (_q((366, 166), (368, 194), (372, 218)) + _l((372, 218), (386, 218))[1:], 9, False)]),
    ("vientre", [(_q((326, 156), (440, 184), (552, 150)), 9, False)]),
    ("patas traseras", [(_q((528, 150), (548, 182), (536, 218)) + _l((536, 218), (550, 218))[1:], 9, False),
                        (_q((556, 132), (584, 172), (572, 218)) + _l((572, 218), (586, 218))[1:], 9, False)]),
    ("cola", [(_q((560, 100), (612, 92), (606, 62)) + _q((606, 62), (600, 36), (628, 32))[1:], 8, False)]),
    ("orejas", [(_l((278, 104), (272, 84), (292, 95)), 7, False),
                (_l((306, 92), (313, 74), (323, 93)), 7, False)]),
    ("rayas", [(_q((398, 78), (406, 108), (396, 140)), 8, False), (_q((436, 70), (444, 106), (434, 146)), 8, False),
               (_q((474, 72), (482, 106), (472, 144)), 8, False), (_q((510, 82), (516, 110), (508, 138)), 7, False)]),
    ("ojos", [(_l((280, 125), (292, 121)), 6, True), (_l((300, 121), (312, 117)), 6, True)]),
)
assert len(TRAZOS) == TRAZOS_TIGRE
CENTRO_LOCAL = (445.0, 126.0)
CABEZA_LOCAL = (296.0, 128.0)
BOCA_LOCAL = (280.0, 146.0)


def matriz_local_a_pantalla(centro, escala, espejo=False, aplastar=1.0, inclinacion=0.0):
    """Matriz de modelo del tigre: M = T(centro) · R(inclinación) · S(±escala, escala·aplastar) · T(−c_local).

    Se lee de derecha a izquierda: lleva el centro del dibujo al origen, escala (el espejo es una escala
    negativa en x y el agachado una escala no uniforme en y), inclina y lo pone en su lugar de la pantalla.
    """
    sx = -escala if espejo else escala
    return componer(traslacion(*centro), rotacion(inclinacion), escalado(sx, escala * aplastar),
                    traslacion(-CENTRO_LOCAL[0], -CENTRO_LOCAL[1]))


def transformar(puntos, centro, escala, espejo=False, aplastar=1.0, inclinacion=0.0):
    """Lleva puntos locales del tigre a la pantalla con su matriz de modelo."""
    return aplicar(matriz_local_a_pantalla(centro, escala, espejo, aplastar, inclinacion), puntos)


def _parcial(puntos, progreso):
    """Primera parte de una polilínea (para animar la pincelada mientras se pinta)."""
    if progreso >= 1.0:
        return puntos
    limite = progreso * (len(puntos) - 1)
    i = int(limite)
    parte = puntos[:i + 1]
    if i + 1 < len(puntos):
        parte = parte + [interpolar(puntos[i], puntos[i + 1], limite - i)]
    return parte


def dibujar_trazo_tigre(sup, indice, centro, escala, progreso=1.0, tinta=TINTA, rojo=ROJO, espejo=False,
                        aplastar=1.0, resaltar=False, grosor_extra=1.0, inclinacion=0.0):
    modelo = matriz_local_a_pantalla(centro, escala, espejo, aplastar, inclinacion)
    for puntos, grosor, es_rojo in TRAZOS[indice][1]:
        linea = aplicar(modelo, _parcial(puntos, progreso))
        if len(linea) < 2:
            continue
        ancho = grosor * escala * grosor_extra
        if resaltar:
            dibujar_trazo(sup, linea, ancho + 9, ROJO_SUAVE, grosor_min=4)
        dibujar_trazo(sup, linea, ancho, rojo if es_rojo else tinta)


class PinturaTigre:
    """El tigre que se va pintando en el cielo con cada persona que cree el rumor."""

    CENTRO = (510.0, 152.0)
    ESCALA = 1.12

    def __init__(self, completo=False):
        self.pintados = TRAZOS_TIGRE if completo else 0
        self.progreso = [1.0 if completo else 0.0] * TRAZOS_TIGRE
        self.tiempo = 0.0

    @property
    def completo(self):
        return self.pintados >= TRAZOS_TIGRE

    def agregar_trazo(self):
        self.pintados = min(TRAZOS_TIGRE, self.pintados + 1)

    def quitar_trazo(self):
        self.pintados = max(0, self.pintados - 1)

    def actualizar(self, dt):
        self.tiempo += dt
        for i in range(TRAZOS_TIGRE):
            if i < self.pintados:
                self.progreso[i] = min(1.0, self.progreso[i] + dt * 1.5)
            else:
                self.progreso[i] = max(0.0, self.progreso[i] - dt * 2.5)

    def dibujar(self, sup, centro=None, tinta=TINTA_MEDIA, rojo=ROJO, guia=True):
        centro = centro or self.CENTRO
        if TRAZOS_TIGRE - 2 <= self.pintados < TRAZOS_TIGRE:  # respira: está por despertar
            centro = (centro[0], centro[1] + math.sin(self.tiempo * 3) * 2)
        if guia:  # contorno punteado de lo que falta pintar
            tono = mezclar(PAPEL, TINTA, 0.22)
            for i in range(TRAZOS_TIGRE):
                if self.progreso[i] < 1.0:
                    for puntos, _, _ in TRAZOS[i][1]:
                        linea_punteada(sup, tono, transformar(puntos, centro, self.ESCALA), 7, 1)
        for i in range(TRAZOS_TIGRE):
            if self.progreso[i] > 0:
                dibujar_trazo_tigre(sup, i, centro, self.ESCALA, self.progreso[i], tinta, rojo)


class JefeTigre:
    """Fase 2: el tigre salta del papel con tantos trazos como rumores dejaste pasar.

    La pelea crece con los trazos que le borras: primero salta y ruge; con 6 trazos o menos aprende a
    hundirse en el papel; con 3 o menos se enfurece; y el último trazo solo se borra con un ensō.
    """

    LIMITES = (150, 160, ANCHO - 150, ALTO - 140)   # el cuerpo entero queda en pantalla

    def __init__(self, indices, rng, origen=None, escala_inicial=None):
        self.restantes = list(indices)
        self.total = len(indices)
        self.rng = rng
        self.pos = origen or PinturaTigre.CENTRO     # sale del cielo pintado (o de donde estaba el gatito)
        self.escala_inicial = escala_inicial or PinturaTigre.ESCALA
        self.escala = self.escala_inicial
        self.espejo = False
        self.inclinacion = 0.0                  # radianes: se inclina durante el salto
        self.estado = "entrada"
        self.reloj = 0.0
        self.duracion = TIEMPO_ENTRADA
        self.origen = self.pos
        self.destino = (ANCHO / 2, 330)
        self.objetivo = None
        self.mancha = self.pos                  # dónde está bajo el papel
        self.borrados_ahora = 0                 # trazos borrados en el aturdimiento actual
        self.fuerza = 0.8 + 0.04 * self.total   # más trazos, más rápido y agresivo
        self.furioso = False
        self.vistos = set()                     # ataques que ya mostró
        self.ultimo_ataque = None

    @property
    def derrotado(self):
        return not self.restantes

    @property
    def puede_hundirse(self):
        return len(self.restantes) <= TRAZOS_INMERSION

    @property
    def debe_enfurecer(self):
        return not self.furioso and self.total > TRAZOS_FURIA and len(self.restantes) <= TRAZOS_FURIA

    def enfurecer(self):
        self.furioso = True
        self.fuerza *= FUERZA_FURIA

    def _tiempo_aturdido(self):
        """Más tiempo si solo falta el ensō; menos si está furioso."""
        return TIEMPO_ATURDIDO * (1.6 if len(self.restantes) == 1 else 1.0) * (0.85 if self.furioso else 1.0)

    def _cambiar(self, estado, duracion):
        self.estado, self.reloj, self.duracion = estado, 0.0, duracion
        self.inclinacion = 0.0

    def _matriz(self):
        """Matriz de modelo actual (sin las deformaciones que son solo de dibujo)."""
        return matriz_local_a_pantalla(self.pos, self.escala, self.espejo, 1.0, self.inclinacion)

    def _limitar(self, x, y):
        izq, arriba, der, abajo = self.LIMITES
        return (max(izq, min(der, x)), max(arriba, min(abajo, y)))

    def actualizar(self, dt, cursor):
        """Avanza la máquina de estados. Devuelve eventos: 'prepara', 'aterrizo', 'ruge', 'rugio',
        'hunde' y 'emerge'."""
        eventos = []
        self.reloj += dt
        avance = min(1.0, self.reloj / self.duracion) if self.duracion > 0 else 1.0
        if self.estado == "entrada":
            suave = 1 - (1 - avance) ** 3
            self.pos = interpolar(self.origen, self.destino, suave)
            self.escala = self.escala_inicial + (ESCALA_JEFE - self.escala_inicial) * suave
            if avance >= 1:
                self._cambiar("acecho", self.rng.uniform(*TIEMPO_ACECHO) / self.fuerza)
        elif self.estado == "hundirse" and avance >= 1:
            self.mancha = self.pos
            self._cambiar("mancha", TIEMPO_MANCHA / self.fuerza ** 0.5)
        elif self.estado == "mancha":
            if self.duracion - self.reloj > TIEMPO_BLOQUEO:   # bajo el papel, persigue al pincel
                dx, dy = cursor[0] - self.mancha[0], cursor[1] - self.mancha[1]
                d = math.hypot(dx, dy)
                paso = min(d, VELOCIDAD_MANCHA * self.fuerza * dt)
                if d > 1:
                    self.mancha = self._limitar(self.mancha[0] + dx / d * paso, self.mancha[1] + dy / d * paso)
            if avance >= 1:
                self.pos = self.mancha
                self.espejo = cursor[0] > self.pos[0]
                self._cambiar("emerge", DURACION_EMERGER)
                eventos.append("emerge")
        elif self.estado == "emerge" and avance >= 1:   # salir del papel también lo marea
            self.borrados_ahora = 0
            self._cambiar("aturdido", self._tiempo_aturdido())
        elif self.estado == "acecho":
            self._acechar(dt, cursor)
            if avance >= 1:
                eventos.append(self._atacar(cursor))
        elif self.estado == "rugido":
            self.espejo = cursor[0] > self.pos[0]   # ruge mirando al pincel
            if avance >= 1:
                eventos.append("rugio")             # la escena suelta los ecos desde sus fauces
                self._cambiar("acecho", self.rng.uniform(*TIEMPO_TRAS_RUGIDO) / self.fuerza)
        elif self.estado == "preparacion":
            if self.duracion - self.reloj > TIEMPO_BLOQUEO:
                self.objetivo = cursor   # apunta al pincel hasta el último momento
            self.espejo = self.objetivo[0] > self.pos[0]
            if avance >= 1:
                dx, dy = self.objetivo[0] - self.pos[0], self.objetivo[1] - self.pos[1]
                largo = math.hypot(dx, dy) or 1.0
                self.origen = self.pos
                self.destino = self._limitar(self.objetivo[0] + dx / largo * 40, self.objetivo[1] + dy / largo * 40)
                self._cambiar("salto", DURACION_SALTO)
        elif self.estado == "salto":
            suave = 0.5 - 0.5 * math.cos(math.pi * avance)
            x, y = interpolar(self.origen, self.destino, suave)
            self.pos = (x, y - math.sin(math.pi * avance) * 50)
            # rotación: sale con la nariz arriba y cae con la nariz abajo (en pantalla, ángulo
            # positivo = horario; mirando a la derecha el giro se invierte)
            self.inclinacion = 0.3 * math.cos(math.pi * avance) * (-1 if self.espejo else 1)
            if avance >= 1:
                self.pos = self.destino
                self.borrados_ahora = 0
                self._cambiar("aturdido", self._tiempo_aturdido())
                eventos.append("aterrizo")
        elif self.estado == "aturdido" and avance >= 1:
            self._cambiar("acecho", self.rng.uniform(*TIEMPO_ACECHO) / self.fuerza)
        return eventos

    def _atacar(self, cursor):
        """Cada ataque nuevo se muestra la primera vez que está disponible (salto, rugido, hundirse);
        después elige al azar sin repetir el último. Devuelve el evento."""
        disponibles = ["salto", "rugido"] + (["hundirse"] if self.puede_hundirse else [])
        nuevos = [a for a in disponibles if a not in self.vistos]
        ataque = nuevos[0] if nuevos else self.rng.choice([a for a in disponibles if a != self.ultimo_ataque])
        self.vistos.add(ataque)
        self.ultimo_ataque = ataque
        if ataque == "rugido":
            self._cambiar("rugido", TIEMPO_RUGIDO)
            return "ruge"
        if ataque == "hundirse":
            self._cambiar("hundirse", TIEMPO_HUNDIRSE)
            return "hunde"
        self._cambiar("preparacion", TIEMPO_PREPARACION / self.fuerza ** 0.5)
        self.objetivo = cursor
        return "prepara"

    def aturdir(self, duracion=TIEMPO_ATURDIDO):
        """Si le devuelven el rugido queda aturdido donde esté. Devuelve True si lo logró."""
        if self.estado not in ("acecho", "rugido"):
            return False
        self.borrados_ahora = 0
        self._cambiar("aturdido", duracion)
        return True

    def sellar(self, poligono):
        """Ensō: un círculo alrededor del tigre aturdido borra su último trazo. Devuelve el trazo o None."""
        if self.estado != "aturdido" or len(self.restantes) != 1 or not punto_en_poligono(self.pos, poligono):
            return None
        indice = self.restantes.pop()
        self._cambiar("derrotado", 1.0)
        return indice

    @property
    def fauces(self):
        return aplicar(self._matriz(), [BOCA_LOCAL])[0]

    def lineas_trazo(self, indice):
        """El trazo en pantalla como [(puntos, color)], para deshacerlo en gotas al borrarlo."""
        modelo = self._matriz()
        return [(aplicar(modelo, puntos), ROJO if es_rojo else TINTA) for puntos, _, es_rojo in TRAZOS[indice][1]]

    def _acechar(self, dt, cursor):
        """Ronda al pincel manteniendo cierta distancia, como un gato antes de saltar."""
        dx, dy = cursor[0] - self.pos[0], cursor[1] - self.pos[1]
        d = math.hypot(dx, dy) or 1.0
        self.espejo = dx > 0
        deseada = 220
        if abs(d - deseada) > 10:
            paso = min(abs(d - deseada), 110 * self.fuerza * dt) * (1 if d > deseada else -1)
            self.pos = self._limitar(self.pos[0] + dx / d * paso, self.pos[1] + dy / d * paso)

    def zonas_golpe(self):
        cabeza = aplicar(self._matriz(), [CABEZA_LOCAL])[0]
        return ((self.pos, 100 * self.escala), (cabeza, 60 * self.escala))

    def golpea(self, punto):
        return self.estado in ("salto", "emerge") and any(distancia(c, punto) < r for c, r in self.zonas_golpe())

    def cortar(self, a, b):
        """Mientras está aturdido se le pueden borrar hasta 2 trazos, menos el último (ese pide un ensō).
        Devuelve los borrados."""
        if self.estado != "aturdido" or len(self.restantes) <= 1:
            return []
        # En vez de llevar todos los trazos a la pantalla, se lleva el tajo al espacio local del tigre
        # con la matriz inversa: son 2 puntos en lugar de cientos. Rotar y reflejar no cambian distancias
        # y la escala es uniforme, así que el margen de 16 px de pantalla equivale a 16/escala en local.
        a_local, b_local = aplicar(inversa(self._matriz()), (a, b))
        margen = 16 / self.escala   # margen generoso: los trazos chicos (ojos, orejas) también deben poder cortarse
        borrados = []
        for indice in list(self.restantes):
            if self.borrados_ahora >= BORRADOS_POR_ATURDIDO or len(self.restantes) <= 1:
                break
            for puntos, _, _ in TRAZOS[indice][1]:
                if segmento_toca_polilinea(a_local, b_local, puntos, margen):
                    self.restantes.remove(indice)
                    borrados.append(indice)
                    self.borrados_ahora += 1
                    break
        if self.derrotado:
            self._cambiar("derrotado", 1.0)
        elif self.borrados_ahora >= BORRADOS_POR_ATURDIDO:  # se sacude y vuelve a acechar
            self._cambiar("acecho", self.rng.uniform(*TIEMPO_ACECHO) / self.fuerza)
        return borrados

    def punto_medio(self, indice):
        puntos = aplicar(self._matriz(), TRAZOS[indice][1][0][0])
        return puntos[len(puntos) // 2]

    def dibujar(self, sup, tiempo):
        if self.estado == "derrotado":
            return
        if self.estado == "mancha":   # bajo el papel solo se ve su mancha
            self._dibujar_mancha(sup, tiempo)
            return
        avance = min(1.0, self.reloj / self.duracion) if self.duracion > 0 else 1.0
        escala, aplastar, pos = self.escala, 1.0, self.pos
        if self.estado == "preparacion":
            aplastar = 0.86 + 0.04 * math.sin(tiempo * 40)
        elif self.estado == "hundirse":   # se aplasta contra el papel hasta desaparecer
            aplastar = max(0.05, 1 - avance)
            pos = (pos[0], pos[1] + 60 * escala * avance)
        elif self.estado == "emerge":     # brota de la mancha
            self._dibujar_mancha(sup, tiempo, desvanecer=avance)
            escala *= 0.35 + 0.65 * avance
        elif self.estado == "rugido":     # tiembla mientras toma aire
            pos = (pos[0] + math.sin(tiempo * 70) * 2.5, pos[1] + math.cos(tiempo * 55) * 1.5)
        sombra = pygame.Rect(0, 0, int(300 * escala), int(30 * escala))
        sombra.center = (int(pos[0]), int(pos[1] + 96 * escala))
        pygame.draw.ellipse(sup, mezclar(PAPEL, TINTA, 0.14), sombra)
        tinta = mezclar(TINTA, ROJO, 0.3 + 0.12 * math.sin(tiempo * 6)) if self.furioso else TINTA
        for indice in self.restantes:
            dibujar_trazo_tigre(sup, indice, pos, escala, tinta=tinta, espejo=self.espejo, aplastar=aplastar,
                                resaltar=self.estado == "aturdido", grosor_extra=1.5, inclinacion=self.inclinacion)
        if self.estado == "rugido":
            self._dibujar_ondas(sup)
        if self.estado == "aturdido" and len(self.restantes) == 1:   # guía punteada del ensō
            contorno = [(self.pos[0] + math.cos(k * math.tau / 48) * 120, self.pos[1] + math.sin(k * math.tau / 48) * 88)
                        for k in range(49)]
            linea_punteada(sup, ROJO_SUAVE, contorno, 11, 2)
        if self.estado == "preparacion" and self.objetivo and int(tiempo * 10) % 2 == 0:
            ox, oy = int(self.objetivo[0]), int(self.objetivo[1])
            pygame.draw.circle(sup, ROJO, (ox, oy), 34, 2)
            pygame.draw.line(sup, ROJO, (ox - 44, oy), (ox - 24, oy), 2)
            pygame.draw.line(sup, ROJO, (ox + 24, oy), (ox + 44, oy), 2)
        if self.estado == "aturdido":  # estrellitas de mareo
            cabeza = aplicar(self._matriz(), [CABEZA_LOCAL])[0]
            for k in range(3):
                angulo = tiempo * 5 + k * math.tau / 3
                x = cabeza[0] + math.cos(angulo) * 26
                y = cabeza[1] - 40 + math.sin(angulo) * 8
                pygame.draw.circle(sup, TINTA, (int(x), int(y)), 3)

    def _dibujar_mancha(self, sup, tiempo, desvanecer=0.0):
        """Charco de tinta que crece y late; justo antes de salir se marca en rojo."""
        crecer = min(1.0, self.reloj / 0.6) if self.estado == "mancha" else 1.0
        rx = int(40 + 32 * crecer)
        ry = int(rx * 0.45)
        x, y = int(self.mancha[0]), int(self.mancha[1])
        charco = pygame.Rect(0, 0, 2 * rx, 2 * ry)
        charco.center = (x, y)
        pygame.draw.ellipse(sup, mezclar(PAPEL, TINTA, 0.6 * (1 - desvanecer)), charco)
        for k in range(2):   # ondas en el papel
            r = rx + (tiempo * 50 + k * 22) % 44
            onda = pygame.Rect(0, 0, int(2 * r), int(0.9 * r))
            onda.center = (x, y)
            pygame.draw.ellipse(sup, mezclar(PAPEL, TINTA, 0.35 * (1 - desvanecer)), onda, 1)
        if self.estado == "mancha" and self.duracion - self.reloj <= TIEMPO_BLOQUEO + 0.25 and int(tiempo * 12) % 2:
            pygame.draw.ellipse(sup, ROJO, charco.inflate(16, 10), 3)

    def _dibujar_ondas(self, sup):
        """Arcos rojos que salen de las fauces: aviso de que va a soltar los ecos."""
        x, y = self.fauces
        base = 0.0 if self.espejo else math.pi   # hacia donde mira
        avance = min(1.0, self.reloj / self.duracion)
        for k in range(3):
            radio = int(16 + 14 * k + 18 * avance)
            rect = pygame.Rect(0, 0, 2 * radio, 2 * radio)
            rect.center = (int(x), int(y))
            pygame.draw.arc(sup, ROJO, rect, base - 0.6, base + 0.6, 3)


def dibujar_gatito(sup, pos, tiempo, rayas=0):
    """Si no dejaste pasar ni un rumor, del papel solo sale esto. Cada rumor que lo alcanza le pinta una raya."""
    x, y = int(pos[0]), int(pos[1])
    cola = math.sin(tiempo * 3) * 8
    dibujar_trazo(sup, _q((x + 18, y - 4), (x + 44, y - 8), (x + 38, y - 34 + cola)), 7, TINTA)
    pygame.draw.ellipse(sup, PAPEL, (x - 22, y - 18, 46, 30))
    for i in range(rayas):
        pygame.draw.line(sup, ROJO, (x - 8 + 11 * i, y - 16), (x - 4 + 11 * i, y + 9), 4)
    pygame.draw.ellipse(sup, TINTA, (x - 22, y - 18, 46, 30), 3)
    pygame.draw.circle(sup, PAPEL, (x - 22, y - 26), 15)
    pygame.draw.circle(sup, TINTA, (x - 22, y - 26), 15, 3)
    pygame.draw.polygon(sup, TINTA, [(x - 35, y - 33), (x - 33, y - 50), (x - 24, y - 39)])
    pygame.draw.polygon(sup, TINTA, [(x - 20, y - 40), (x - 11, y - 52), (x - 9, y - 35)])
    pygame.draw.circle(sup, TINTA, (x - 27, y - 27), 2)
    pygame.draw.circle(sup, TINTA, (x - 17, y - 27), 2)
    for dy in (-22, -18):
        pygame.draw.line(sup, TINTA, (x - 32, y + dy), (x - 46, y + dy - 3), 1)
        pygame.draw.line(sup, TINTA, (x - 12, y + dy), (x + 2, y + dy - 3), 1)
