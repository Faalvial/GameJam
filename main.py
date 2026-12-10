"""Tinta de Tigre: punto de entrada.

Se ejecuta con `python main.py`. El bucle es asíncrono para que el mismo código
funcione en el navegador con pygbag (itch.io).
"""
import asyncio

import pygame

from juego.config import ALTO, ANCHO, TITULO_VENTANA
from juego.motor import Juego


async def main():
    pygame.mixer.pre_init(22050, -16, 1, 512)
    pygame.init()
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption(TITULO_VENTANA)
    juego = Juego(pantalla)
    while juego.corriendo:
        juego.paso()
        pygame.display.flip()
        await asyncio.sleep(0)  # cede el turno al navegador (pygbag)
    pygame.quit()


asyncio.run(main())
