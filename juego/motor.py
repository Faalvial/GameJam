"""Motor del juego: recursos, escena actual y un paso del bucle principal (apto para pygbag)."""
import os

import pygame

from .config import ALTO, ANCHO, FPS, PAPEL, TINTA
from .escenas import EscenaTitulo, Fase
from .pincel import Pincel
from .puntaje import Record
from .sonido import Sonidos
from .utilidades import crear_papel

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Recursos:
    """Carga y guarda en memoria fuentes, imágenes, textos ya dibujados y sonidos."""

    MAX_TEXTOS = 300

    def __init__(self):
        self.sonidos = Sonidos()
        self._fuentes = {}
        self._textos = {}
        self._escaladas = {}
        ruta_fuente = os.path.join(RAIZ, "assets", "fuentes", "DejaVuSerif.ttf")
        self._ruta_fuente = ruta_fuente if os.path.exists(ruta_fuente) else None  # None = fuente de pygame
        self._imagenes = {}
        for nombre in ("sello", "hu", "titulo"):
            ruta = os.path.join(RAIZ, "assets", nombre + ".png")
            if os.path.exists(ruta):
                self._imagenes[nombre] = pygame.image.load(ruta).convert_alpha()

    def fuente(self, tamano):
        if tamano not in self._fuentes:
            self._fuentes[tamano] = pygame.font.Font(self._ruta_fuente, tamano)
        return self._fuentes[tamano]

    def render(self, mensaje, tamano, color):
        """Texto dibujado y guardado: los textos que se repiten cada cuadro no se vuelven a dibujar."""
        clave = (mensaje, tamano, color)
        if clave not in self._textos:
            if len(self._textos) > self.MAX_TEXTOS:
                self._textos.clear()
            self._textos[clave] = self.fuente(tamano).render(mensaje, True, color)
        return self._textos[clave]

    def imagen(self, nombre):
        return self._imagenes.get(nombre)

    def imagen_escalada(self, nombre, alto):
        clave = (nombre, alto)
        if clave not in self._escaladas:
            original = self._imagenes.get(nombre)
            if original is None:
                return None
            ancho = round(original.get_width() * alto / original.get_height())
            self._escaladas[clave] = pygame.transform.smoothscale(original, (ancho, alto))
        return self._escaladas[clave]


class Juego:
    def __init__(self, pantalla):
        self.pantalla = pantalla
        self.reloj = pygame.time.Clock()
        self.corriendo = True
        self.recursos = Recursos()
        self.record = Record(os.path.join(RAIZ, "record.json"))
        self.pincel = Pincel()
        self.papel = crear_papel(ANCHO, ALTO)
        self.lienzo = pygame.Surface((ANCHO, ALTO))
        self._congelado = 0.0              # pausa breve tras un golpe (hit-stop)
        self._lenta = 0.0                  # segundos reales que quedan de cámara lenta
        self._velocidad_lenta = 1.0
        self.tiempo_partida = 0.0          # segundos reales de la partida actual (tope de 5 minutos)
        pygame.mouse.set_visible(False)   # el cursor es el pincel
        self.escena = EscenaTitulo(self)

    def texto(self, sup, mensaje, pos, tamano=24, color=TINTA, ancla="center"):
        imagen = self.recursos.render(mensaje, tamano, color)
        rect = imagen.get_rect(**{ancla: pos})
        sup.blit(imagen, rect)
        return rect

    def superficie_texto(self, mensaje, tamano=24, color=TINTA):
        """Texto nuevo (no compartido), para efectos que cambian su transparencia."""
        return self.recursos.fuente(tamano).render(mensaje, True, color)

    # --- Tiempo de juego: el mundo puede detenerse o ir lento; el pincel nunca ---

    def congelar(self, segundos):
        """Detiene la acción un instante: así un golpe se siente más fuerte."""
        self._congelado = max(self._congelado, segundos)

    def camara_lenta(self, segundos, velocidad):
        self._lenta = max(self._lenta, segundos)
        self._velocidad_lenta = velocidad

    def _tiempo_de_juego(self, dt):
        """Cuánto avanza la escena en este cuadro: nada si está congelada, menos en cámara lenta."""
        if self._congelado > 0:
            self._congelado -= dt
            return 0.0
        if self._lenta > 0:
            self._lenta -= dt
            return dt * self._velocidad_lenta
        return dt

    def manejar(self, evento):
        if evento.type == pygame.QUIT:
            self.corriendo = False
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            self.pincel.presionar(evento.pos)
        elif evento.type == pygame.MOUSEMOTION:
            self.pincel.mover(evento.pos)
        elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
            self.pincel.soltar(evento.pos)
        elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
            self.escena.siguiente = EscenaTitulo(self)
        elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_F11:
            try:
                pygame.display.toggle_fullscreen()
            except pygame.error:
                pass   # si el sistema no deja cambiar a pantalla completa, el juego sigue en ventana
        self.escena.evento(evento)

    def paso(self, dt=None):
        """Un cuadro del juego: eventos, lógica y dibujo."""
        if dt is None:
            real = self.reloj.tick(FPS) / 1000.0
            dt = min(real, 0.05)
        else:
            real = dt
        if isinstance(self.escena, Fase):
            self.tiempo_partida += real   # tiempo real: no lo frenan el hit-stop ni la cámara lenta
        for evento in pygame.event.get():
            self.manejar(evento)
        self.pincel.actualizar(dt)
        self.escena.actualizar(self._tiempo_de_juego(dt))
        self.pincel.tomar_segmentos()   # lo que la escena no usó se descarta
        self.pincel.tomar_terminados()
        self.escena.dibujar(self.lienzo)
        self.pantalla.fill(PAPEL)
        self.pantalla.blit(self.lienzo, self.escena.desplazamiento())
        self.pincel.dibujar(self.pantalla)
        if self.escena.siguiente is not None:
            self.escena = self.escena.siguiente
            self._congelado = self._lenta = 0.0
