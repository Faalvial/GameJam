"""Efectos visuales: salpicaduras de tinta, fichas partidas, manchas, textos flotantes y sacudidas."""
import math
import random

import pygame

from .config import ANCHO, PAPEL, ROJO, TINTA
from .matrices import aplicar, componer, escalado, rotacion, traslacion
from .utilidades import dibujar_trazo, mezclar, suavizar

TOPE_TEXTOS = 130   # los textos flotantes empiezan más abajo que esto: arriba está la interfaz
# Media luna de radio 1 definida una sola vez en coordenadas locales. Cada mitad de una ficha cortada
# se dibuja con su propia matriz de modelo T(posición) · R(giro) · S(radio).
MEDIALUNA = [(math.cos(math.pi * k / 8), math.sin(math.pi * k / 8)) for k in range(9)]


class Efectos:
    MAX_MANCHAS = 220
    VIDA_MITAD = 0.55

    def __init__(self):
        self._rng = random.Random()
        self.gotas = []      # [x, y, vx, vy, radio, color, vida]
        self.mitades = []    # [x, y, vx, vy, angulo, giro, radio, color, vida]
        self.manchas = []    # [x, y, radio, color, vida, vida_max]
        self.textos = []     # [superficie, x, y, vida, vida_max, clave]
        self.pinceladas = [] # [puntos, grosor, color, vida, vida_max]: trazos que quedan pintados un rato
        self.sacudida = 0.0

    def pintar(self, puntos, grosor=14, color=TINTA, duracion=2.5):
        """Deja una pincelada en el papel que se adelgaza hasta desaparecer (p. ej. el ensō final)."""
        self.pinceladas.append([suavizar(puntos), grosor, color, duracion, duracion])

    def partir(self, pos, direccion, color=ROJO, radio=10):
        """Parte una ficha en dos medialunas que salen despedidas a cada lado del tajo."""
        angulo = math.atan2(direccion[1], direccion[0])
        ux, uy = math.cos(angulo), math.sin(angulo)
        nx, ny = -uy, ux                      # normal al tajo
        for lado in (1, -1):
            empuje = self._rng.uniform(80, 140)
            # la mitad que empieza en `angulo` queda del lado de la normal y sale hacia ese lado
            inicio = angulo if lado > 0 else angulo + math.pi
            self.mitades.append([pos[0], pos[1], nx * lado * empuje + ux * 60, ny * lado * empuje + uy * 60 - 40,
                                 inicio, self._rng.uniform(3, 7) * lado, radio, color, self.VIDA_MITAD])

    def disolver(self, lineas):
        """Un trazo borrado se deshace en gotas: lineas es una lista de (puntos, color)."""
        rng = self._rng
        for puntos, color in lineas:
            for x, y in puntos:
                angulo, velocidad = rng.uniform(0, math.tau), rng.uniform(20, 110)
                self.gotas.append([x, y, math.cos(angulo) * velocidad, math.sin(angulo) * velocidad - 30,
                                   rng.uniform(2.0, 5.0), color, rng.uniform(0.25, 0.6)])

    def salpicar(self, pos, cantidad=14, color=TINTA, fuerza=200.0, direccion=None):
        """Lanza gotas de tinta; si hay dirección, salen en abanico hacia ese lado."""
        rng = self._rng
        base = math.atan2(direccion[1], direccion[0]) if direccion else None
        for _ in range(cantidad):
            angulo = base + rng.uniform(-0.8, 0.8) if base is not None else rng.uniform(0, math.tau)
            velocidad = fuerza * rng.uniform(0.25, 1.0)
            self.gotas.append([pos[0], pos[1], math.cos(angulo) * velocidad, math.sin(angulo) * velocidad,
                               rng.uniform(1.2, 3.8), color, rng.uniform(0.18, 0.5)])

    def texto(self, superficie, pos, duracion=0.9, clave=None):
        """Texto flotante. Uno nuevo con la misma clave reemplaza al anterior (p. ej. el combo de un tajo).
        Siempre entra entero en pantalla y por debajo de la interfaz de arriba."""
        if clave is not None:
            self.textos = [t for t in self.textos if t[5] != clave]
        mitad = superficie.get_width() / 2
        x = min(ANCHO - mitad - 8, max(mitad + 8, pos[0]))
        self.textos.append([superficie, x, max(TOPE_TEXTOS, pos[1]), duracion, duracion, clave])

    def sacudir(self, intensidad):
        self.sacudida = max(self.sacudida, intensidad)

    def desplazamiento(self):
        if self.sacudida < 0.5:
            return (0, 0)
        return (int(self._rng.uniform(-1, 1) * self.sacudida), int(self._rng.uniform(-1, 1) * self.sacudida))

    def actualizar(self, dt):
        roce = max(0.0, 1 - 6 * dt)
        vivas = []
        for g in self.gotas:
            g[0] += g[2] * dt
            g[1] += g[3] * dt
            g[2] *= roce
            g[3] = g[3] * roce + 60 * dt  # un poco de gravedad
            g[6] -= dt
            if g[6] > 0:
                vivas.append(g)
            else:  # la gota cae y deja una mancha que se seca
                self.manchas.append([g[0], g[1], g[4] * 1.3, g[5], 3.0, 3.0])
        self.gotas = vivas
        for m in self.mitades:
            m[0] += m[2] * dt
            m[1] += m[3] * dt
            m[3] += 520 * dt  # caen
            m[4] += m[5] * dt
            m[8] -= dt
            if m[8] <= 0:
                self.manchas.append([m[0], m[1], m[6] * 0.6, m[7], 3.0, 3.0])
        self.mitades = [m for m in self.mitades if m[8] > 0]
        for p in self.pinceladas:
            p[3] -= dt
        self.pinceladas = [p for p in self.pinceladas if p[3] > 0]
        for m in self.manchas:
            m[4] -= dt
        self.manchas = [m for m in self.manchas if m[4] > 0][-self.MAX_MANCHAS:]
        for t in self.textos:
            t[2] -= 28 * dt
            t[3] -= dt
        self.textos = [t for t in self.textos if t[3] > 0]
        self.sacudida = max(0.0, self.sacudida - 30 * dt)

    def dibujar_manchas(self, sup):
        for x, y, radio, color, vida, vida_max in self.manchas:
            tono = mezclar(PAPEL, color, 0.55 * vida / vida_max)
            pygame.draw.circle(sup, tono, (int(x), int(y)), max(1, int(radio)))

    def dibujar(self, sup):
        for puntos, grosor, color, vida, vida_max in self.pinceladas:
            dibujar_trazo(sup, puntos, 1 + grosor * vida / vida_max, color)
        for x, y, _, _, radio, color, _ in self.gotas:
            pygame.draw.circle(sup, color, (int(x), int(y)), max(1, int(radio)))
        for x, y, _, _, angulo, _, radio, color, vida in self.mitades:
            r = radio * (0.6 + 0.4 * min(1.0, vida / 0.2))
            borde = aplicar(componer(traslacion(x, y), rotacion(angulo), escalado(r, r)), MEDIALUNA)
            pygame.draw.polygon(sup, color, borde)
            pygame.draw.line(sup, TINTA, borde[0], borde[-1], 2)   # el filo del corte
        for superficie, x, y, vida, vida_max, _ in self.textos:
            superficie.set_alpha(int(255 * min(1.0, 2 * vida / vida_max)))
            sup.blit(superficie, superficie.get_rect(center=(int(x), int(y))))
