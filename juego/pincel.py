"""El pincel del jugador: corta susurros y dibuja círculos que calman."""
import pygame

from .config import ALTO, ANCHO, COSTO_TINTA_PX, PAPEL, RECARGA_TINTA, TINTA, TINTA_MAX, TINTA_MEDIA, TINTA_SUAVE
from .utilidades import dibujar_trazo, distancia, mezclar, perfil_vivo, suavizar


class Pincel:
    MAX_PUNTOS_VISIBLES = 140

    def __init__(self):
        self.tinta = TINTA_MAX
        self.cursor = (ANCHO // 2, ALTO // 2)
        self.presionado = False
        self.seco = False
        self.trazo = []
        self.numero_trazo = 0          # cuántas pinceladas van (identifica la actual)
        self.cortes_trazo = 0          # cortes hechos con la pincelada actual (para combos)
        self._segmentos = []           # tramos nuevos que todavía pueden cortar algo
        self._terminados = []          # pinceladas completas (para reconocer círculos)
        self._desvaneciendo = []       # [puntos, vida] de pinceladas que se secan

    # --- Entrada (la llama el motor con los eventos del mouse) ---

    def presionar(self, pos):
        self.presionado = True
        self.cursor = pos
        self.trazo = [pos]
        self.numero_trazo += 1
        self.cortes_trazo = 0

    def mover(self, pos):
        anterior, self.cursor = self.cursor, pos
        if not self.presionado:
            return
        d = distancia(anterior, pos)
        if d < 1:
            return
        costo = d * COSTO_TINTA_PX
        if self.tinta >= costo:
            self.tinta -= costo
            self.seco = False
            self._segmentos.append((anterior, pos))
        else:  # sin tinta el pincel pinta en seco y no corta
            self.tinta = 0.0
            self.seco = True
        self.trazo.append(pos)

    def soltar(self, pos):
        if not self.presionado:
            return
        self.mover(pos)
        self.presionado = False
        self._terminados.append(self.trazo)  # un clic sin movimiento también cuenta
        if len(self.trazo) > 1:
            self._desvaneciendo.append([self.trazo[-self.MAX_PUNTOS_VISIBLES:], 1.0])
        self.trazo = []

    # --- Consultas de las escenas ---

    def tomar_segmentos(self):
        segmentos, self._segmentos = self._segmentos, []
        return segmentos

    def tomar_terminados(self):
        terminados, self._terminados = self._terminados, []
        return terminados

    # --- Ciclo ---

    def actualizar(self, dt):
        recarga = RECARGA_TINTA * (0.3 if self.presionado else 1.0)
        self.tinta = min(TINTA_MAX, self.tinta + recarga * dt)
        for trazo in self._desvaneciendo:
            trazo[1] -= dt * 2.5
        self._desvaneciendo = [t for t in self._desvaneciendo if t[1] > 0]

    def dibujar(self, sup):
        for puntos, vida in self._desvaneciendo:
            dibujar_trazo(sup, suavizar(puntos), 2 + 9 * vida, mezclar(PAPEL, TINTA, vida), perfil=perfil_vivo)
        if self.presionado and len(self.trazo) > 1:
            color = TINTA_SUAVE if self.seco else TINTA
            dibujar_trazo(sup, suavizar(self.trazo[-self.MAX_PUNTOS_VISIBLES:]), 11, color, perfil=perfil_vivo)
        self._dibujar_cursor(sup)

    def _dibujar_cursor(self, sup):
        x, y = int(self.cursor[0]), int(self.cursor[1])
        color = TINTA_SUAVE if self.tinta < TINTA_MAX * 0.15 else TINTA
        pygame.draw.line(sup, TINTA_MEDIA, (x + 6, y - 6), (x + 22, y - 22), 4)   # mango
        pygame.draw.polygon(sup, color, [(x, y), (x + 9, y - 4), (x + 4, y - 9)])  # punta
        pygame.draw.circle(sup, color, (x, y), 3)
