"""Escena base, base de las fases jugables, pantalla de título y pantalla de resultado.

Las dos fases jugables están en fase_mercado.py y fase_tigre.py.
"""
import sys
from dataclasses import dataclass

import pygame

from .config import ALTO, ANCHO, PAPEL, ROJO, TINTA, TINTA_MEDIA, TINTA_SUAVE, TRAZOS_TIGRE
from .efectos import Efectos
from .hud import Marcador, dibujar_etiqueta, dibujar_sello
from .puntaje import formato_puntos, texto_combo
from .sonido import Latido
from .tigre import PinturaTigre
from .utilidades import longitud, mezclar


@dataclass
class Estadisticas:
    cortados: int = 0
    creyentes: int = 0
    calmados: int = 0
    mejor_combo: int = 0
    trazos: int = 0      # trazos del tigre al anochecer
    puntos: int = 0
    gatito: bool = False   # nadie creyó y el gatito siguió siendo gatito


def es_clic(trazo):
    """Una pincelada muy corta cuenta como clic."""
    return longitud(trazo) < 25


class Escena:
    """Base de todas las pantallas: recibe eventos, se actualiza y se dibuja."""

    def __init__(self, juego):
        self.juego = juego
        self.siguiente = None
        self.tiempo = 0.0

    def evento(self, evento):
        pass

    def actualizar(self, dt):
        self.tiempo += dt

    def dibujar(self, sup):
        pass

    def desplazamiento(self):
        """Desplazamiento de cámara (para sacudir la pantalla)."""
        return (0, 0)

    def _jugar(self):
        from .fase_mercado import FaseMercado  # import local: evita un ciclo entre módulos
        self.juego.tiempo_partida = 0.0   # empieza a contar el tope de 5 minutos
        self.siguiente = FaseMercado(self.juego)


class Fase(Escena):
    """Base de las dos fases jugables: efectos, puntaje, latido de tensión y sacudida de cámara."""

    def __init__(self, juego, stats):
        super().__init__(juego)
        self.stats = stats
        self.efectos = Efectos()
        self.marcador = Marcador(stats.puntos)
        self.latido = Latido(juego.recursos.sonidos)

    def desplazamiento(self):
        return self.efectos.desplazamiento()

    def actualizar(self, dt):
        super().actualizar(dt)
        self.efectos.actualizar(dt)
        self.marcador.actualizar(dt, self.stats.puntos)

    def sumar_puntos(self, puntos, pos, mensaje="", tamano=20, color=TINTA, duracion=0.9, clave=None):
        """Suma puntos y los muestra flotando donde ocurrió la jugada."""
        self.stats.puntos += puntos
        self.marcador.saltar()
        texto = f"{mensaje} +{puntos}" if mensaje else f"+{puntos}"
        self.efectos.texto(self.juego.superficie_texto(texto, tamano, color), pos, duracion, clave)

    def celebrar_combo(self, puntos_base, pos):
        """Un corte más en el tajo actual: suma puntos por el combo y devuelve el combo.
        El texto de cada corte reemplaza al anterior del mismo tajo, para que no se encimen."""
        pincel = self.juego.pincel
        pincel.cortes_trazo += 1
        combo = pincel.cortes_trazo
        self.stats.cortados += 1
        self.stats.mejor_combo = max(self.stats.mejor_combo, combo)
        self.sumar_puntos(puntos_base * combo, (pos[0], pos[1] - 26), texto_combo(combo), 20 + 2 * min(combo, 4),
                          clave=("tajo", pincel.numero_trazo))
        return combo


class _EsperaClic(Escena):
    """Pantalla que avanza al juego con un clic, Espacio o Enter."""

    ESPERA = 0.5

    def evento(self, evento):
        if evento.type == pygame.KEYDOWN and evento.key in (pygame.K_SPACE, pygame.K_RETURN):
            self._jugar()

    def actualizar(self, dt):
        super().actualizar(dt)
        for trazo in self.juego.pincel.tomar_terminados():
            if es_clic(trazo) and self.tiempo > self.ESPERA:
                self._jugar()


class EscenaTitulo(_EsperaClic):
    FABULA = ("Si una persona dice que hay un tigre en el mercado, nadie le cree.",
              "Si lo dicen dos, la gente duda.",
              "Si lo dicen tres... el tigre existe.")

    def __init__(self, juego):
        super().__init__(juego)
        self.pintura = PinturaTigre(completo=True)

    def dibujar(self, sup):
        j = self.juego
        centro = ANCHO // 2
        sup.blit(j.papel, (0, 0))
        self.pintura.dibujar(sup, centro=(centro, 215), tinta=mezclar(PAPEL, TINTA, 0.15),
                             rojo=mezclar(PAPEL, TINTA, 0.15), guia=False)
        dibujar_sello(sup, j, (centro - 40, 22), 80)
        titulo = j.recursos.imagen("titulo")
        if titulo is not None:
            sup.blit(titulo, titulo.get_rect(center=(centro, 150)))
        else:
            j.texto(sup, "Tinta de Tigre", (centro, 150), 60, TINTA)
        j.texto(sup, "«Tres personas hacen un tigre» · proverbio chino", (centro, 200), 18, TINTA_SUAVE)
        for i, linea in enumerate(self.FABULA):
            aparicion = self.tiempo - 0.6 - i * 0.9
            if aparicion > 0:
                color = ROJO if i == len(self.FABULA) - 1 else TINTA_MEDIA
                j.texto(sup, linea, (centro, 262 + i * 34), 21, mezclar(PAPEL, color, min(1.0, aparicion * 2)))
        j.texto(sup, "Arrastra el mouse: corta los susurros rojos", (centro, 384), 19, TINTA)
        j.texto(sup, "Dibuja un círculo: calma a quien encierres", (centro, 412), 19, TINTA)
        if int(self.tiempo * 2) % 2 == 0:
            j.texto(sup, "Haz clic para empezar", (centro, 474), 26, ROJO)
        if j.record.mejor:
            j.texto(sup, f"Récord: {formato_puntos(j.record.mejor)} puntos", (centro, 512), 17, TINTA_SUAVE)
        if sys.platform != "emscripten":   # en el navegador la pantalla completa la da la página
            j.texto(sup, "F11: pantalla completa", (ANCHO - 14, ALTO - 10), 15, TINTA_SUAVE, "bottomright")


class EscenaResultado(_EsperaClic):
    ESPERA = 1.0

    def __init__(self, juego, victoria, stats, vidas, por_tiempo=False):
        super().__init__(juego)
        self.victoria = victoria
        self.stats = stats
        self.vidas = vidas
        self.por_tiempo = por_tiempo   # amaneció con el tigre en pie (tope de 5 minutos)
        self.pintura = PinturaTigre(completo=True)
        self.nuevo_record = juego.record.registrar(stats.puntos)

    def _rango(self):
        trazos = self.stats.trazos
        if self.victoria and self.stats.gatito:
            return "Sabio del mercado: no había ningún tigre"
        if self.victoria and trazos <= 3:
            return "Escéptico: el rumor apenas tomó forma"
        if self.victoria:
            return "Domador de tigres de tinta"
        if self.por_tiempo:
            return "Desvelado: el rumor sobrevivió a la noche"
        return "Crédulo: el tigre era de tinta, pero mordía"

    def dibujar(self, sup):
        j = self.juego
        centro = ANCHO // 2
        sup.blit(j.papel, (0, 0))
        if not self.victoria:
            self.pintura.dibujar(sup, centro=(centro, 250), tinta=mezclar(PAPEL, TINTA, 0.15),
                                 rojo=mezclar(PAPEL, ROJO, 0.7), guia=False)
        if self.victoria:
            titulo, color = "Borraste al tigre", TINTA
            moraleja = "Una mentira repetida no se vuelve verdad."
        elif self.por_tiempo:
            titulo, color = "Amaneció con el tigre en pie", ROJO
            moraleja = "Si nadie la desmiente a tiempo, la mentira se queda."
        else:
            titulo, color = "El tigre te atrapó", ROJO
            moraleja = "Bastaron tres voces para crear un tigre."
        j.texto(sup, titulo, (centro, 80), 50, color)
        j.texto(sup, moraleja, (centro, 130), 23, TINTA_MEDIA)
        dibujar_etiqueta(sup, j, self._rango(), (centro, 172), 19)
        s = self.stats
        j.texto(sup, f"{formato_puntos(s.puntos)} puntos", (centro, 222), 36, TINTA)
        if self.nuevo_record:
            if int(self.tiempo * 3) % 3:   # parpadea
                dibujar_etiqueta(sup, j, "¡Nuevo récord!", (centro, 260), 18)
        else:
            j.texto(sup, f"Récord: {formato_puntos(j.record.mejor)}", (centro, 260), 18, TINTA_SUAVE)
        filas = (("Susurros cortados", s.cortados),
                 ("Personas que creyeron", s.creyentes),
                 ("Personas calmadas", s.calmados),
                 ("Mejor combo", s.mejor_combo),
                 ("Trazos del tigre al anochecer", f"{s.trazos}/{TRAZOS_TIGRE}"))
        for i, (nombre, valor) in enumerate(filas):
            y = 298 + i * 29
            j.texto(sup, nombre, (centro + 70, y), 20, TINTA_MEDIA, "midright")
            j.texto(sup, str(valor), (centro + 100, y), 20, TINTA, "midleft")
        if self.tiempo > self.ESPERA and int(self.tiempo * 2) % 2 == 0:
            j.texto(sup, "Haz clic para jugar otra vez", (centro, 458), 26, ROJO)
        j.texto(sup, "Esc: volver al título", (centro, 496), 17, TINTA_SUAVE)
