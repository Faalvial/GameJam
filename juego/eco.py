"""Ecos del rugido: el rumor vuelve contra el pincel que quiso borrarlo."""
import math

import pygame

from .config import PAPEL, RADIO_CORTE, ROJO
from .susurro import dibujar_ficha
from .utilidades import distancia, distancia_punto_segmento, mezclar, segmentos_se_cruzan


class Eco:
    """Una ficha 虎 que sale de las fauces del tigre y persigue al pincel."""

    VIDA = 2.6
    GIRO = 1.6      # radianes por segundo: qué tan rápido corrige el rumbo (se puede esquivar)
    RADIO = 11

    def __init__(self, pos, angulo, velocidad, grupo, vida=VIDA):
        self.x, self.y = pos
        self.angulo = angulo
        self.velocidad = velocidad
        self.grupo = grupo          # los tres ecos de un mismo rugido comparten grupo
        self.vida = self.vida_inicial = vida
        self.rastro = []
        self.vivo = True

    @property
    def pos(self):
        return (self.x, self.y)

    @property
    def edad(self):
        return self.vida_inicial - self.vida

    def actualizar(self, dt, objetivo):
        """Gira hacia el objetivo sin pasar del giro máximo y avanza."""
        deseado = math.atan2(objetivo[1] - self.y, objetivo[0] - self.x)
        diferencia = (deseado - self.angulo + math.pi) % math.tau - math.pi
        limite = self.GIRO * dt
        self.angulo += max(-limite, min(limite, diferencia))
        self.x += math.cos(self.angulo) * self.velocidad * dt
        self.y += math.sin(self.angulo) * self.velocidad * dt
        self.rastro = (self.rastro + [self.pos])[-6:]
        self.vida -= dt
        self.vivo = self.vida > 0

    def es_cortado(self, a, b):
        """Se corta si el tajo pasa cerca o cruza el tramo que recorrió en el último cuadro."""
        if distancia_punto_segmento(self.pos, a, b) <= RADIO_CORTE + 4:
            return True
        return len(self.rastro) >= 2 and segmentos_se_cruzan(a, b, self.rastro[-2], self.rastro[-1])

    def toca(self, punto):
        return distancia(self.pos, punto) < self.RADIO + 3

    def dibujar(self, sup, glifo):
        for k, (x, y) in enumerate(self.rastro[:-1]):
            pygame.draw.circle(sup, mezclar(PAPEL, ROJO, 0.2 + 0.08 * k), (int(x), int(y)), 3 + k // 2)
        parpadeo = self.vida < 0.5 and int(self.vida * 12) % 2 == 0   # está por desvanecerse
        dibujar_ficha(sup, self.pos, self.RADIO - 3 if parpadeo else self.RADIO, glifo)
