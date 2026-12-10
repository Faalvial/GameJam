"""Genera las imágenes de texto del juego con fuentes instaladas en Windows.

Se ejecuta una sola vez (python herramientas/generar_imagenes.py). El juego usa los PNG
de assets/, así que también funciona en el navegador, donde no hay fuentes de Windows.
"""
import os
import random
import sys

import pygame

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from juego.config import PAPEL, ROJO, TINTA  # noqa: E402
from juego.utilidades import bezier2, dibujar_trazo, muestrear  # noqa: E402

FUENTE_CHINA = "C:/Windows/Fonts/msyhbd.ttc"    # Microsoft YaHei Bold
FUENTE_TITULO = "C:/Windows/Fonts/palai.ttf"    # Palatino Linotype cursiva
DESTINO = os.path.join(RAIZ, "assets")


def sello():
    """Sello rojo con 三人成虎. Se lee de arriba abajo y de derecha a izquierda."""
    tamano = 120
    sup = pygame.Surface((tamano, tamano), pygame.SRCALPHA)
    pygame.draw.rect(sup, ROJO, (0, 0, tamano, tamano), border_radius=12)
    pygame.draw.rect(sup, PAPEL, (7, 7, tamano - 14, tamano - 14), 3, border_radius=9)
    fuente = pygame.font.Font(FUENTE_CHINA, 44)
    columnas = (("三", "人"), ("成", "虎"))  # primero la columna derecha
    for c, (arriba, abajo) in enumerate(columnas):
        x = tamano * (0.73 - 0.46 * c)
        for f, caracter in enumerate((arriba, abajo)):
            img = fuente.render(caracter, True, PAPEL)
            sup.blit(img, img.get_rect(center=(x, tamano * (0.30 + 0.42 * f))))
    rng = random.Random(3)
    for _ in range(70):  # desgaste del sello: pequeñas zonas donde no tomó la tinta
        pygame.draw.circle(sup, (*PAPEL, 150), (rng.randrange(8, tamano - 8), rng.randrange(8, tamano - 8)), 1)
    return sup


def caracter_tigre():
    return pygame.font.Font(FUENTE_CHINA, 48).render("虎", True, PAPEL)


def titulo():
    texto = pygame.font.Font(FUENTE_TITULO, 76).render("Tinta de Tigre", True, TINTA)
    ancho, alto = texto.get_width() + 40, texto.get_height() + 26
    sup = pygame.Surface((ancho, alto), pygame.SRCALPHA)
    sup.blit(texto, (20, 0))
    subrayado = muestrear(lambda t: bezier2((26, alto - 18), (ancho / 2, alto - 4), (ancho - 30, alto - 20), t), 30)
    dibujar_trazo(sup, subrayado, 8, TINTA)
    pygame.draw.circle(sup, ROJO, (ancho - 18, alto - 22), 6)
    return sup


def main():
    for ruta in (FUENTE_CHINA, FUENTE_TITULO):
        if not os.path.exists(ruta):
            sys.exit(f"No encontré la fuente {ruta}")
    pygame.init()
    os.makedirs(DESTINO, exist_ok=True)
    for nombre, imagen in (("sello", sello()), ("hu", caracter_tigre()), ("titulo", titulo())):
        pygame.image.save(imagen, os.path.join(DESTINO, nombre + ".png"))
        print("assets/" + nombre + ".png", imagen.get_size())


if __name__ == "__main__":
    main()
