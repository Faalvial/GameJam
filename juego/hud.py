"""Piezas de la interfaz: sello, tinta, vidas, puntos, avisos, etiquetas y la guía para aprender a jugar."""
import pygame

from .config import ALTO, ANCHO, PAPEL, ROJO, TINTA, TINTA_MAX, TINTA_MEDIA, VIDAS
from .puntaje import formato_puntos


def dibujar_sello(sup, juego, pos, tamano=52):
    imagen = juego.recursos.imagen_escalada("sello", tamano)
    if imagen is not None:
        sup.blit(imagen, pos)
    else:
        rect = pygame.Rect(pos, (tamano, tamano))
        pygame.draw.rect(sup, ROJO, rect, border_radius=6)
        juego.texto(sup, "3", rect.center, tamano // 2, PAPEL)


def dibujar_tinta(sup, juego, nivel, x, y, ancho=140):
    juego.texto(sup, "tinta", (x - 10, y + 6), 18, TINTA_MEDIA, "midright")
    pygame.draw.rect(sup, TINTA, (x, y, ancho, 12), 1, border_radius=6)
    lleno = int((ancho - 4) * nivel / TINTA_MAX)
    if lleno > 0:
        color = TINTA if nivel > TINTA_MAX * 0.2 else ROJO
        pygame.draw.rect(sup, color, (x + 2, y + 2, lleno, 8), border_radius=4)


def dibujar_vidas(sup, vidas, x, y):
    """Las vidas son sellos rojos: lleno = intacto, vacío = perdido."""
    for i in range(VIDAS):
        rect = pygame.Rect(x + i * 28, y, 22, 22)
        pygame.draw.rect(sup, ROJO, rect, 0 if i < vidas else 2, border_radius=4)


class Marcador:
    """Puntaje en pantalla: el número sube rodando y da un salto con cada jugada."""

    DURACION_SALTO = 0.25

    def __init__(self, puntos=0):
        self.mostrado = float(puntos)
        self.salto = 0.0

    def saltar(self):
        self.salto = self.DURACION_SALTO

    def actualizar(self, dt, puntos):
        self.salto = max(0.0, self.salto - dt)
        if self.mostrado < puntos:
            self.mostrado = min(float(puntos), self.mostrado + max(60.0, (puntos - self.mostrado) * 6) * dt)
        else:
            self.mostrado = float(puntos)

    def dibujar(self, sup, juego, pos):
        tamano = 24 + round(8 * self.salto / self.DURACION_SALTO)
        juego.texto(sup, f"{formato_puntos(int(self.mostrado))} pts", pos, tamano, TINTA, "topright")


def dibujar_aviso(sup, juego, mensaje, y=ALTO - 30, tamano=22, color=TINTA):
    imagen = juego.recursos.render(mensaje, tamano, color)
    rect = imagen.get_rect(center=(ANCHO // 2, y)).inflate(30, 14)
    pygame.draw.rect(sup, PAPEL, rect, border_radius=6)
    pygame.draw.rect(sup, color, rect, 2, border_radius=6)
    sup.blit(imagen, imagen.get_rect(center=rect.center))


def dibujar_etiqueta(sup, juego, mensaje, centro, tamano=18):
    imagen = juego.recursos.render(mensaje, tamano, PAPEL)
    rect = imagen.get_rect(center=centro).inflate(16, 8)
    pygame.draw.rect(sup, ROJO, rect, border_radius=4)
    sup.blit(imagen, imagen.get_rect(center=rect.center))


class Guia:
    """Enseña a jugar con mensajes cortos, de a uno, justo cuando hacen falta."""

    def __init__(self):
        self.actual = None   # [clave, mensaje, segundos restantes]
        self.cola = []
        self.vistos = set()

    @property
    def mensaje(self):
        return self.actual[1] if self.actual else None

    def mostrar(self, clave, mensaje, duracion=5.0, urgente=False):
        if clave in self.vistos:
            return
        self.vistos.add(clave)
        aviso = [clave, mensaje, duracion]
        if urgente or self.actual is None:
            self.actual = aviso
        else:
            self.cola.append(aviso)

    def cumplir(self, clave):
        """El jugador ya hizo lo que pedía el aviso: deja de mostrarse."""
        self.vistos.add(clave)
        if self.actual and self.actual[0] == clave:
            self.actual = None
        self.cola = [aviso for aviso in self.cola if aviso[0] != clave]

    def actualizar(self, dt):
        if self.actual:
            self.actual[2] -= dt
            if self.actual[2] <= 0:
                self.actual = None
        if self.actual is None and self.cola:
            self.actual = self.cola.pop(0)
