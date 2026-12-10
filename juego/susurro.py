"""Un susurro: el rumor viaja por un hilo rojo de una persona a otra."""
import math

import pygame

from .config import PAPEL, RADIO_CORTE, ROJO, ROJO_SUAVE
from .utilidades import (bezier2, distancia, distancia_punto_segmento, linea_punteada, mezclar,
                         segmento_toca_polilinea)

# Tipos de rumor: (multiplicador de velocidad, radio de la ficha, alto del carácter 虎)
TIPOS = {
    "normal": (1.0, 10, 14),
    "veloz": (1.8, 7, 10),     # chico y rápido, con una estela larga
    "gordo": (0.75, 15, 20),   # lento, pero al cortarlo se divide en dos
}


def dibujar_ficha(sup, pos, radio, glifo):
    """La ficha roja del rumor con el carácter 虎 (o tres rayas de tigre si falta la imagen)."""
    x, y = int(pos[0]), int(pos[1])
    pygame.draw.circle(sup, ROJO, (x, y), radio)
    if glifo is not None:
        sup.blit(glifo, glifo.get_rect(center=(x, y)))
    else:
        for dx in (-4, 0, 4):
            pygame.draw.line(sup, PAPEL, (x + dx - 1, y - 5), (x + dx + 1, y + 5), 2)


class Susurro:
    def __init__(self, fuente, destino, velocidad, rng, tipo="normal", inicio=None, coro=None):
        self.fuente = fuente
        self.destino = destino
        self.tipo = tipo
        multiplicador, self.radio, self.alto_glifo = TIPOS[tipo]
        self.velocidad = velocidad * multiplicador
        self.inicio = inicio       # un rumor que nace de otro (al dividirse) parte desde ese punto
        self.coro = coro           # los tres susurros de un coro comparten número
        self.inmune = 0.3 if inicio is not None else 0.0   # el mismo tajo que lo creó no lo corta
        self.t = 0.0               # avance por el hilo: 0 = boca, 1 = oído
        self.arco = rng.uniform(45, 100)
        self.desvio = rng.uniform(-35, 35)
        self.vivo = True

    def curva(self):
        """El hilo es una curva de Bézier que sigue a las dos personas mientras caminan."""
        p0 = self.inicio if self.inicio is not None else self.fuente.boca
        p1 = self.destino.cabeza
        control = ((p0[0] + p1[0]) / 2 + self.desvio, min(p0[1], p1[1]) - self.arco)
        return p0, control, p1

    def posicion(self):
        return bezier2(*self.curva(), self.t)

    def actualizar(self, dt):
        """Avanza por el hilo. Devuelve True cuando llega al oído del destino."""
        self.inmune = max(0.0, self.inmune - dt)
        p0, c, p1 = self.curva()
        largo = (distancia(p0, p1) + distancia(p0, c) + distancia(c, p1)) / 2
        self.t += self.velocidad * dt / max(30.0, largo)
        return self.t >= 1.0

    def tramo_restante(self, n=10):
        p0, c, p1 = self.curva()
        return [bezier2(p0, c, p1, self.t + (1.0 - self.t) * i / (n - 1)) for i in range(n)]

    def es_cortado(self, a, b):
        """Se corta si la pincelada pasa por la ficha o por el hilo que le falta recorrer."""
        if self.inmune > 0:
            return False
        if distancia_punto_segmento(self.posicion(), a, b) <= RADIO_CORTE + self.radio - 10:
            return True
        return segmento_toca_polilinea(a, b, self.tramo_restante())

    def dibujar_hilo(self, sup):
        linea_punteada(sup, ROJO_SUAVE, self.tramo_restante(16), 9, 2 if self.tipo == "gordo" else 1)

    def dibujar_ficha(self, sup, tiempo, glifo):
        p0, c, p1 = self.curva()
        estela, paso = (6, 0.03) if self.tipo == "veloz" else (3, 0.025)
        for k in range(estela, 0, -1):
            x, y = bezier2(p0, c, p1, max(0.0, self.t - paso * k))
            color = mezclar(PAPEL, ROJO, 0.7 - 0.54 * k / estela)
            pygame.draw.circle(sup, color, (int(x), int(y)), max(1, round(self.radio * 0.7) - k))
        radio = self.radio + int(math.sin(tiempo * 12 + self.arco) * 1.2)
        dibujar_ficha(sup, bezier2(p0, c, p1, self.t), radio, glifo)
