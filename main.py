"""Tinta de Tigre: punto de entrada.

Se ejecuta con `python main.py`. El bucle es asíncrono para que el mismo código
funcione en el navegador con pygbag (itch.io).
"""
import asyncio
import sys

import pygame

from juego.config import ALTO, ANCHO, TITULO_VENTANA
from juego.motor import Juego


async def main():
    pygame.mixer.pre_init(22050, -16, 1, 512)
    pygame.init()
    # SCALED es la transformación de viewport: el juego dibuja en 960x540 lógicos y pygame lo lleva al
    # tamaño real de la ventana o de la pantalla completa (F11), sin deformarlo y ajustando el mouse.
    # En el navegador (pygbag) el canvas ya se escala solo, así que ahí no hace falta.
    banderas = 0 if sys.platform == "emscripten" else pygame.SCALED
    pantalla = pygame.display.set_mode((ANCHO, ALTO), banderas)
    pygame.display.set_caption(TITULO_VENTANA)
    juego = Juego(pantalla)
    while juego.corriendo:
        juego.paso()
        pygame.display.flip()
        await asyncio.sleep(0)  # cede el turno al navegador (pygbag)
    pygame.quit()


asyncio.run(main())
