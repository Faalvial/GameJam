"""Aldeanos del mercado y chismosos que siembran el rumor."""
import math

import pygame

from .config import (INTERVALO_CREYENTE, PAPEL, PAPEL_SOMBRA, ROJO, ROJO_SUAVE, SILENCIO_CHISMOSO, TINTA,
                     TINTA_MEDIA, TINTA_SUAVE, VIDA_VOZ, VOCES_PARA_CREER, ZONA_MERCADO)
from .utilidades import mezclar


class Aldeano:
    """Persona del mercado: si tres personas distintas le susurran, cree en el tigre."""

    TONOS = ((70, 64, 58), (92, 84, 74), (56, 60, 64), (104, 90, 72))

    def __init__(self, x, y, rng):
        self.x, self.y = float(x), float(y)
        self.rng = rng
        self.objetivo = self._punto_al_azar()
        self.velocidad = rng.uniform(16.0, 28.0)
        self.pausa = rng.uniform(0.0, 2.0)
        self.mirando = 1 if rng.random() < 0.5 else -1
        self.paso = rng.uniform(0.0, math.tau)
        self.tono = rng.choice(self.TONOS)
        self.con_sombrero = rng.random() < 0.7
        self.voces = {}          # quién se lo dijo -> segundos desde entonces
        self.creyente = False
        self.temporizador = rng.uniform(1.0, INTERVALO_CREYENTE)
        self.pop = 0.0           # animación al oír un susurro
        self.destello = 0.0      # animación al ser calmado

    # --- Puntos de referencia del cuerpo ---

    @property
    def cabeza(self):
        return (self.x, self.y - 38)

    @property
    def boca(self):
        return (self.x + 6 * self.mirando, self.y - 36)

    @property
    def centro(self):
        return (self.x, self.y - 26)

    @property
    def caminando(self):
        return self.pausa <= 0

    def _punto_al_azar(self):
        zx, zy, zw, zh = ZONA_MERCADO
        return (self.rng.uniform(zx, zx + zw), self.rng.uniform(zy, zy + zh))

    # --- El rumor ---

    def puede_escuchar(self, fuente):
        return not self.creyente and fuente is not self and fuente not in self.voces

    def escuchar(self, fuente):
        """Recibe un susurro. Devuelve True si con esta voz pasa a creer en el tigre."""
        if self.creyente:
            return False
        self.voces[fuente] = 0.0
        self.pop = 0.35
        if len(self.voces) >= VOCES_PARA_CREER:
            self.creyente = True
            self.temporizador = self.rng.uniform(1.2, 2.2)
            return True
        return False

    def calmar(self):
        """El círculo de tinta le hace olvidar el rumor. Devuelve True si era creyente."""
        era_creyente = self.creyente
        self.creyente = False
        self.voces.clear()
        self.destello = 1.0
        return era_creyente

    # --- Ciclo de juego ---

    def actualizar(self, dt):
        for fuente in list(self.voces):
            self.voces[fuente] += dt
            if not self.creyente and self.voces[fuente] > VIDA_VOZ:
                del self.voces[fuente]
        self.pop = max(0.0, self.pop - dt)
        self.destello = max(0.0, self.destello - dt * 1.2)
        self._caminar(dt)

    def _caminar(self, dt):
        if self.pausa > 0:
            self.pausa -= dt
            return
        dx, dy = self.objetivo[0] - self.x, self.objetivo[1] - self.y
        restante = math.hypot(dx, dy)
        if restante < 4:
            self.pausa = self.rng.uniform(0.6, 2.6)
            self.objetivo = self._punto_al_azar()
            return
        velocidad = self.velocidad * (1.6 if self.creyente else 1.0)
        self.x += dx / restante * velocidad * dt
        self.y += dy / restante * velocidad * dt
        self.mirando = 1 if dx > 0 else -1
        self.paso += dt * 9

    # --- Dibujo ---

    def dibujar(self, sup, tiempo):
        x, y = int(self.x), int(self.y)
        salto = int(abs(math.sin(self.paso)) * 2) if self.caminando else 0
        pygame.draw.ellipse(sup, PAPEL_SOMBRA, (x - 16, y - 4, 32, 9))
        if self.creyente:
            self._dibujar_aura(sup, x, y, tiempo)
        self._dibujar_cuerpo(sup, x, y - salto)
        self._dibujar_voces(sup, x, y - salto, tiempo)
        if self.destello > 0:
            radio = int(14 + (1 - self.destello) * 36)
            pygame.draw.circle(sup, mezclar(PAPEL, TINTA, self.destello), (x, y - 28), radio, 2)

    def _dibujar_cuerpo(self, sup, x, y):
        tunica = TINTA if self.creyente else self.tono
        pygame.draw.polygon(sup, tunica, [(x - 10, y - 30), (x + 10, y - 30), (x + 15, y), (x - 15, y)])
        if self.creyente:  # rayas de tigre en la túnica
            for dy in (-25, -16, -7):
                pygame.draw.line(sup, ROJO, (x - 12, y + dy), (x - 5, y + dy + 3), 2)
                pygame.draw.line(sup, ROJO, (x + 12, y + dy), (x + 5, y + dy + 3), 2)
        pygame.draw.circle(sup, PAPEL, (x, y - 38), 8)
        pygame.draw.circle(sup, TINTA, (x, y - 38), 8, 2)
        ojo, radio_ojo = (ROJO, 2) if self.creyente else (TINTA, 1)
        desvio = 2 * self.mirando
        pygame.draw.circle(sup, ojo, (x - 3 + desvio, y - 39), radio_ojo)
        pygame.draw.circle(sup, ojo, (x + 3 + desvio, y - 39), radio_ojo)
        if self.con_sombrero:
            pygame.draw.polygon(sup, TINTA_MEDIA, [(x - 17, y - 42), (x, y - 57), (x + 17, y - 42)])
        else:
            pygame.draw.circle(sup, TINTA, (x, y - 48), 4)  # moño

    def _dibujar_voces(self, sup, x, y, tiempo):
        """Tres puntos sobre la cabeza: la regla del proverbio siempre a la vista."""
        edades = sorted(self.voces.values(), reverse=True)
        llenos = VOCES_PARA_CREER if self.creyente else len(edades)
        for i in range(VOCES_PARA_CREER):
            centro = (x - 10 + i * 10, y - 68)
            if i < llenos:
                radio = 4 + (int(self.pop * 10) if i == llenos - 1 else 0)
                olvidando = not self.creyente and edades[i] > VIDA_VOZ - 3 and int(tiempo * 6) % 2 == 0
                pygame.draw.circle(sup, ROJO_SUAVE if olvidando else ROJO, centro, radio)
            else:
                pygame.draw.circle(sup, TINTA_SUAVE, centro, 4, 1)
        if llenos == VOCES_PARA_CREER - 1 and not self.creyente:  # duda: gotas de sudor
            pygame.draw.line(sup, TINTA_MEDIA, (x + 12, y - 50), (x + 14, y - 45), 2)
            pygame.draw.line(sup, TINTA_MEDIA, (x + 17, y - 47), (x + 19, y - 42), 2)

    def _dibujar_aura(self, sup, x, y, tiempo):
        rect = pygame.Rect(0, 0, 66, 66)
        rect.center = (x, y - 30)
        for k in range(8):
            inicio = tiempo * 1.5 + k * math.tau / 8
            pygame.draw.arc(sup, ROJO_SUAVE, rect, inicio, inicio + 0.35, 2)


class Chismoso(Aldeano):
    """Siembra el rumor: nunca escucha, solo susurra con su abanico rojo."""

    def __init__(self, x, y, rng):
        super().__init__(x, y, rng)
        self.velocidad = rng.uniform(30.0, 42.0)
        self.pausa = 0.0
        self.silencio = 0.0
        self.temporizador = rng.uniform(0.6, 1.4)
        self.llego = False

    @property
    def puede_susurrar(self):
        return self.llego and self.silencio <= 0

    def puede_escuchar(self, fuente):
        return False

    def escuchar(self, fuente):
        return False

    def calmar(self):
        """Encerrado en un círculo, se queda callado un rato."""
        self.silencio = SILENCIO_CHISMOSO
        self.destello = 1.0
        return False

    def actualizar(self, dt):
        self.silencio = max(0.0, self.silencio - dt)
        zx, _, zw, _ = ZONA_MERCADO
        if not self.llego and zx <= self.x <= zx + zw:
            self.llego = True
        super().actualizar(dt)

    def _dibujar_cuerpo(self, sup, x, y):
        pygame.draw.polygon(sup, TINTA, [(x - 11, y - 32), (x + 11, y - 32), (x + 16, y), (x - 16, y)])
        pygame.draw.circle(sup, PAPEL, (x, y - 40), 8)
        pygame.draw.circle(sup, TINTA, (x, y - 40), 8, 2)
        m = self.mirando
        pygame.draw.line(sup, TINTA, (x - 5 + 2 * m, y - 42), (x - 1 + 2 * m, y - 40), 2)  # ojos de pícaro
        pygame.draw.line(sup, TINTA, (x + 1 + 2 * m, y - 40), (x + 5 + 2 * m, y - 42), 2)
        pygame.draw.polygon(sup, TINTA, [(x - 21, y - 45), (x - 7, y - 53), (x + 7, y - 53), (x + 21, y - 45)])
        if self.silencio > 0:  # boca sellada
            pygame.draw.line(sup, TINTA, (x - 3 + 2 * m, y - 37), (x + 3 + 2 * m, y - 33), 2)
            pygame.draw.line(sup, TINTA, (x - 3 + 2 * m, y - 33), (x + 3 + 2 * m, y - 37), 2)
        else:
            self._dibujar_abanico(sup, x + 10 * m, y - 36, m)

    def _dibujar_abanico(self, sup, x, y, m):
        aleteo = math.sin(self.paso * 2 + self.temporizador * 20) * 0.25 if self.temporizador < 0.5 else 0.0
        puntos = [(x, y)]
        for k in range(7):
            angulo = -0.9 + 1.8 * k / 6 + aleteo
            puntos.append((x + math.cos(angulo) * 14 * m, y - math.sin(angulo) * 14))
        pygame.draw.polygon(sup, ROJO, puntos)
        for px, py in puntos[1::2]:
            pygame.draw.line(sup, TINTA, (x, y), (px, py), 1)

    def _dibujar_voces(self, sup, x, y, tiempo):
        if self.silencio > 0:  # puntos suspensivos mientras está callado
            for i in range(3):
                pygame.draw.circle(sup, TINTA_SUAVE, (x - 8 + i * 8, y - 66), 2)
