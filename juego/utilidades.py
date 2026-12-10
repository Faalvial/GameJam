"""Geometría y dibujo con estilo de tinta china."""
import math
import random

import pygame

from .config import PAPEL, PAPEL_SOMBRA, TINTA


# --- Colores y geometría básica ---

def mezclar(c1, c2, t):
    """Mezcla dos colores RGB: t=0 devuelve c1 y t=1 devuelve c2."""
    t = max(0.0, min(1.0, t))
    return (int(c1[0] + (c2[0] - c1[0]) * t),
            int(c1[1] + (c2[1] - c1[1]) * t),
            int(c1[2] + (c2[2] - c1[2]) * t))


def distancia(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def longitud(puntos):
    return sum(distancia(puntos[i], puntos[i + 1]) for i in range(len(puntos) - 1))


def interpolar(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def bezier2(p0, c, p1, t):
    u = 1.0 - t
    return (u * u * p0[0] + 2 * u * t * c[0] + t * t * p1[0],
            u * u * p0[1] + 2 * u * t * c[1] + t * t * p1[1])


def bezier3(p0, p1, p2, p3, t):
    u = 1.0 - t
    a, b, c, d = u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t
    return (a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
            a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1])


def muestrear(funcion, n):
    """Evalúa una curva paramétrica en n puntos entre t=0 y t=1."""
    return [funcion(i / (n - 1)) for i in range(n)]


def _orientacion(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def segmentos_se_cruzan(a, b, c, d):
    o1, o2 = _orientacion(a, b, c), _orientacion(a, b, d)
    o3, o4 = _orientacion(c, d, a), _orientacion(c, d, b)
    return o1 * o2 < 0 and o3 * o4 < 0


def distancia_punto_segmento(p, a, b):
    abx, aby = b[0] - a[0], b[1] - a[1]
    largo2 = abx * abx + aby * aby
    if largo2 == 0:
        return distancia(p, a)
    t = ((p[0] - a[0]) * abx + (p[1] - a[1]) * aby) / largo2
    t = max(0.0, min(1.0, t))
    return distancia(p, (a[0] + abx * t, a[1] + aby * t))


def segmento_toca_polilinea(a, b, puntos, margen=0.0):
    """¿El segmento ab cruza la polilínea (o pasa a menos de `margen` de sus puntos)?"""
    for i in range(len(puntos) - 1):
        if segmentos_se_cruzan(a, b, puntos[i], puntos[i + 1]):
            return True
    if margen > 0:
        return any(distancia_punto_segmento(p, a, b) < margen for p in puntos)
    return False


def punto_en_poligono(p, poligono):
    """Prueba del rayo: cuenta cuántas veces un rayo horizontal cruza el borde."""
    x, y = p
    dentro = False
    j = len(poligono) - 1
    for i in range(len(poligono)):
        xi, yi = poligono[i]
        xj, yj = poligono[j]
        if (yi > y) != (yj > y):
            x_cruce = xi + (y - yi) * (xj - xi) / (yj - yi)
            if x < x_cruce:
                dentro = not dentro
        j = i
    return dentro


def detectar_circulo(puntos):
    """Devuelve el trazo si da (casi) una vuelta completa alrededor de su centro; si no, None."""
    if len(puntos) < 10 or longitud(puntos) < 140:
        return None
    cx = sum(p[0] for p in puntos) / len(puntos)
    cy = sum(p[1] for p in puntos) / len(puntos)
    if sum(distancia(p, (cx, cy)) for p in puntos) / len(puntos) < 22:
        return None
    giro = 0.0
    anterior = math.atan2(puntos[0][1] - cy, puntos[0][0] - cx)
    for x, y in puntos[1:]:
        angulo = math.atan2(y - cy, x - cx)
        giro += (angulo - anterior + math.pi) % math.tau - math.pi
        anterior = angulo
    return puntos if abs(giro) >= math.radians(290) else None


def suavizar(puntos):
    """Un paso del algoritmo de Chaikin: redondea las esquinas del trazo del mouse."""
    if len(puntos) < 3:
        return list(puntos)
    nuevos = [puntos[0]]
    for (x0, y0), (x1, y1) in zip(puntos, puntos[1:]):
        nuevos.append((0.75 * x0 + 0.25 * x1, 0.75 * y0 + 0.25 * y1))
        nuevos.append((0.25 * x0 + 0.75 * x1, 0.25 * y0 + 0.75 * y1))
    nuevos.append(puntos[-1])
    return nuevos


# --- Pinceladas ---

def perfil_pincel(t):
    """Grosor relativo de una pincelada: entra con fuerza y termina en punta."""
    entrada = min(1.0, 0.35 + 0.65 * t / 0.12)
    return entrada * (1.0 - t) ** 0.6


def perfil_vivo(t):
    """Trazo que se está pintando: grueso donde está el pincel, fino en la cola."""
    return 0.15 + 0.85 * t ** 0.7


def dibujar_trazo(sup, puntos, grosor, color, grosor_min=1.0, perfil=perfil_pincel):
    """Dibuja una pincelada como un polígono cuyo grosor cambia a lo largo de la línea."""
    n = len(puntos)
    if n < 2:
        return
    acumulado = [0.0]
    for i in range(1, n):
        acumulado.append(acumulado[-1] + distancia(puntos[i - 1], puntos[i]))
    total = acumulado[-1]
    if total < 0.5:
        return
    izquierda, derecha, mitades = [], [], []
    for i in range(n):
        ax, ay = puntos[max(0, i - 1)]
        bx, by = puntos[min(n - 1, i + 1)]
        dx, dy = bx - ax, by - ay
        largo = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / largo, dx / largo
        mitad = (grosor_min + (grosor - grosor_min) * perfil(acumulado[i] / total)) / 2
        mitades.append(mitad)
        x, y = puntos[i]
        izquierda.append((x + nx * mitad, y + ny * mitad))
        derecha.append((x - nx * mitad, y - ny * mitad))
    contorno = izquierda + derecha[::-1]
    pygame.draw.polygon(sup, color, contorno)
    pygame.draw.aalines(sup, color, True, contorno)
    for indice in (0, n - 1):  # extremos redondeados
        if mitades[indice] >= 1.5:
            x, y = puntos[indice]
            pygame.draw.circle(sup, color, (int(x), int(y)), int(mitades[indice]))


def linea_punteada(sup, color, puntos, separacion=8.0, radio=1):
    """Dibuja puntos separados a distancia fija a lo largo de una polilínea."""
    resto = 0.0
    for a, b in zip(puntos, puntos[1:]):
        d = distancia(a, b)
        pos = resto
        while pos < d:
            x, y = interpolar(a, b, pos / d)
            pygame.draw.circle(sup, color, (int(x), int(y)), radio)
            pos += separacion
        resto = pos - d


# --- Fondo ---

def _circulo_translucido(sup, color, alfa, centro, radio):
    r = int(radio)
    capa = pygame.Surface((2 * r, 2 * r), pygame.SRCALPHA)
    pygame.draw.circle(capa, (*color, alfa), (r, r), r)
    sup.blit(capa, (int(centro[0]) - r, int(centro[1]) - r))


def _puesto(capa, x, y, ancho, color):
    """Silueta de un puesto del mercado con techo curvo."""
    arriba = muestrear(lambda t: bezier2((x - 14, y - 40), (x + ancho / 2, y - 80), (x + ancho + 14, y - 40), t), 14)
    abajo = muestrear(lambda t: bezier2((x + ancho + 4, y - 36), (x + ancho / 2, y - 60), (x - 4, y - 36), t), 14)
    pygame.draw.polygon(capa, color, arriba + abajo)
    pygame.draw.rect(capa, color, (x + 6, y - 42, 3, 42))
    pygame.draw.rect(capa, color, (x + ancho - 9, y - 42, 3, 42))
    pygame.draw.rect(capa, color, (x, y - 14, ancho, 4))


def crear_papel(ancho, alto, semilla=7):
    """Fondo que se pinta una sola vez: papel de arroz, montañas en aguada y puestos."""
    rng = random.Random(semilla)
    papel = pygame.Surface((ancho, alto))
    papel.fill(PAPEL)
    for _ in range(1500):  # fibras del papel
        x, y = rng.uniform(0, ancho), rng.uniform(0, alto)
        angulo, largo = rng.uniform(0, math.pi), rng.uniform(3, 12)
        tono = mezclar(PAPEL, PAPEL_SOMBRA, rng.uniform(0.2, 0.9))
        pygame.draw.line(papel, tono, (x, y), (x + math.cos(angulo) * largo, y + math.sin(angulo) * largo))
    for _ in range(40):  # manchas de humedad
        _circulo_translucido(papel, PAPEL_SOMBRA, rng.randint(10, 26),
                             (rng.uniform(0, ancho), rng.uniform(0, alto)), rng.uniform(25, 90))
    for base, altura, alfa, fase in ((300, 120, 14, 0.0), (326, 74, 22, 2.3)):  # montañas
        capa = pygame.Surface((ancho, alto), pygame.SRCALPHA)
        puntos = [(0, alto)]
        for x in range(0, ancho + 12, 12):
            forma = 0.5 + 0.3 * math.sin(x * 0.009 + fase) + 0.2 * math.sin(x * 0.031 + fase * 1.7)
            puntos.append((x, base - altura * forma))
        puntos.append((ancho, alto))
        pygame.draw.polygon(capa, (*TINTA, alfa), puntos)
        papel.blit(capa, (0, 0))
    capa = pygame.Surface((ancho, alto), pygame.SRCALPHA)
    for x, y, w in ((26, 322, 130), (800, 318, 136), (600, 306, 92)):
        _puesto(capa, x, y, w, (*TINTA, 64))
    papel.blit(capa, (0, 0))
    vineta = pygame.Surface((ancho, alto), pygame.SRCALPHA)
    pasos = 26
    for i in range(pasos):
        alfa = int(40 * (1 - i / pasos) ** 2)
        pygame.draw.rect(vineta, (70, 52, 30, alfa), (i * 4, i * 4, ancho - i * 8, alto - i * 8), 4)
    papel.blit(vineta, (0, 0))
    return papel
