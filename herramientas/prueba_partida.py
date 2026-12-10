"""Prueba automática de partidas completas, sin ventana ni sonido.

Juega partidas con jugadores simulados y revisa que terminen sin errores y antes de los
5 minutos que pide la consigna. Se ejecuta desde la raíz del repositorio:

    python herramientas/prueba_partida.py            # todos los escenarios
    python herramientas/prueba_partida.py bot 3      # un escenario, con otra semilla

Escenarios:
    pasivo     nadie toca el mouse
    esquiva    en la fase 2 el pincel da vueltas sin cortar nunca
    bot        corta casi todos los rumores y calma a los creyentes
    bot_medio  deja pasar muchos rumores y pelea contra el tigre
    tope       jugador inmortal que solo esquiva, con el límite bajado a 100 s: debe terminar por tiempo
"""
import math
import os
import random
import sys
import tempfile
import time

os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", PYGAME_HIDE_SUPPORT_PROMPT="1")
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # la consola de Windows no siempre es UTF-8
sys.path.insert(0, RAIZ)

_Random = random.Random


class _RandomConSemilla(_Random):
    """Hace repetibles los random.Random() que crea el juego."""
    semilla = 1
    creados = 0

    def __init__(self, x=None):
        _RandomConSemilla.creados += 1
        super().__init__(self.semilla * 1000 + self.creados if x is None else x)


random.Random = _RandomConSemilla

import pygame  # noqa: E402

pygame.mixer.pre_init(22050, -16, 1, 512)
pygame.init()
PANTALLA = pygame.display.set_mode((960, 540))

import juego.fase_tigre as fase_tigre  # noqa: E402
from juego.config import LIMITE_PARTIDA  # noqa: E402
from juego.escenas import EscenaResultado, EscenaTitulo  # noqa: E402
from juego.fase_mercado import FaseMercado  # noqa: E402
from juego.fase_tigre import FaseTigre  # noqa: E402
from juego.motor import Juego  # noqa: E402
from juego.puntaje import Record  # noqa: E402

DT = 1 / 60
LIMITE_TOPE = 100.0
ESCENARIOS = ("pasivo", "esquiva", "bot", "bot_medio", "tope")


def _evento(tipo, pos, **datos):
    pygame.event.post(pygame.event.Event(tipo, pos=pos, **datos))


def jugar(escenario, semilla):
    """Juega una partida y devuelve un resumen (dict). Lanza AssertionError si algo falla."""
    _RandomConSemilla.semilla, _RandomConSemilla.creados = semilla, 0
    rng = _Random(semilla)
    pygame.event.clear()
    juego = Juego(PANTALLA)
    juego.record = Record(os.path.join(tempfile.gettempdir(), "tinta_record_prueba.json"))  # no toca el récord real
    acciones = []   # ("abajo" | "mover" | "arriba", pos): una por cuadro

    def tajo(a, b, n=6):
        acciones.append(("abajo", a))
        acciones.extend(("mover", (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
                        for k in range(1, n + 1))
        acciones.append(("arriba", b))

    def circulo(centro, rx, ry, n=36):
        puntos = [(centro[0] + rx * math.cos(math.tau * k / n), centro[1] + ry * math.sin(math.tau * k / n))
                  for k in range(n + 3)]
        acciones.append(("abajo", puntos[0]))
        acciones.extend(("mover", p) for p in puntos[1:])
        acciones.append(("arriba", puntos[-1]))

    t, espera, inicio_partida = 0.0, 0.0, None
    cuadros = []
    while t < 400:
        escena = juego.escena
        if isinstance(escena, EscenaResultado):
            break
        if inicio_partida is None and isinstance(escena, FaseMercado):
            inicio_partida = t
        espera -= DT
        if isinstance(escena, EscenaTitulo):
            if escena.tiempo > 0.7 and not acciones:
                acciones += [("abajo", (480, 300)), ("arriba", (480, 300))]
        elif escenario in ("esquiva", "tope") and isinstance(escena, FaseTigre):
            angulo = t * math.pi   # media vuelta por segundo
            _evento(pygame.MOUSEMOTION, (480 + 300 * math.cos(angulo), 300 + 170 * math.sin(angulo)),
                    rel=(0, 0), buttons=(0, 0, 0))
        elif escenario in ("bot", "bot_medio") and not acciones and espera <= 0:
            if isinstance(escena, FaseMercado) and escena.final is None:
                creyentes = [a for a in escena.aldeanos if a.creyente]
                vivos = [s for s in escena.susurros if s.vivo and s.inmune <= 0]
                if escenario == "bot_medio" and rng.random() < 0.6:
                    pass
                elif escenario == "bot" and creyentes and rng.random() < 0.5:
                    circulo(creyentes[0].centro, 48, 40)
                elif vivos:
                    x, y = max(vivos, key=lambda s: s.t).posicion()   # el que está por llegar
                    tajo((x - 45, y - 30), (x + 45, y + 30))
                espera = 0.25
            elif isinstance(escena, FaseTigre) and escena.final is None:
                jefe = escena.jefe
                if escena.ecos:
                    eco = escena.ecos[0]
                    tajo((eco.x - 50, eco.y - 30), (eco.x + 50, eco.y + 30), n=4)
                elif jefe is not None and jefe.estado == "aturdido" and len(jefe.restantes) > 1:
                    x, y = jefe.pos
                    tajo((x - 160, y - 60), (x + 160, y + 40), n=10)
                elif jefe is not None and jefe.estado == "aturdido":
                    circulo(jefe.pos, 130, 100, n=40)   # el ensō
                elif jefe is not None:   # lejos del tigre
                    x, y = jefe.pos
                    _evento(pygame.MOUSEMOTION, (80 if x > 480 else 880, 120 if y > 300 else 460),
                            rel=(0, 0), buttons=(0, 0, 0))
                espera = 0.15
        if acciones:
            tipo, pos = acciones.pop(0)
            if tipo == "abajo":
                _evento(pygame.MOUSEBUTTONDOWN, pos, button=1)
            elif tipo == "arriba":
                _evento(pygame.MOUSEBUTTONUP, pos, button=1)
            else:
                _evento(pygame.MOUSEMOTION, pos, rel=(0, 0), buttons=(1, 0, 0))
        inicio = time.perf_counter()
        juego.paso(DT)
        pygame.display.flip()
        cuadros.append((time.perf_counter() - inicio) * 1000)
        t += DT

    escena = juego.escena
    assert isinstance(escena, EscenaResultado), f"{escenario}: la partida no terminó (escena {type(escena).__name__})"
    duracion = t - inicio_partida
    if escenario == "tope":
        assert escena.por_tiempo and not escena.victoria, "tope: debía terminar por tiempo"
        assert abs(duracion - (LIMITE_TOPE + 2.4)) < 1.0, f"tope: terminó a los {duracion:.1f} s"
    else:
        assert duracion <= 300, f"{escenario}: duró {duracion:.0f} s, más de 5 minutos"
    cuadros.sort()
    return {"duracion": duracion, "victoria": escena.victoria, "por_tiempo": escena.por_tiempo,
            "vidas": escena.vidas, "puntos": escena.stats.puntos, "creyentes": escena.stats.creyentes,
            "ms_mediana": cuadros[len(cuadros) // 2], "ms_max": cuadros[-1]}


def main():
    escenarios = [sys.argv[1]] if len(sys.argv) > 1 else list(ESCENARIOS)
    semilla = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    fallas = 0
    for escenario in escenarios:
        if escenario not in ESCENARIOS:
            sys.exit(f"Escenario desconocido: {escenario}. Opciones: {', '.join(ESCENARIOS)}")
        original_limite, original_golpe = fase_tigre.LIMITE_PARTIDA, FaseTigre._recibir_golpe
        if escenario == "tope":   # inmortal y con poco tiempo, para probar el límite rápido
            fase_tigre.LIMITE_PARTIDA = LIMITE_TOPE
            FaseTigre._recibir_golpe = lambda self, pos: None
        try:
            r = jugar(escenario, semilla)
            minutos, segundos = divmod(round(r["duracion"]), 60)
            final = "victoria" if r["victoria"] else ("se acabó el tiempo" if r["por_tiempo"] else "derrota")
            print(f"OK    {escenario:<9} {minutos}:{segundos:02d}  {final:<18} vidas={r['vidas']} "
                  f"puntos={r['puntos']:<5} creyentes={r['creyentes']:<2} "
                  f"ms/cuadro: mediana {r['ms_mediana']:.1f}, máx {r['ms_max']:.1f}")
        except AssertionError as error:
            fallas += 1
            print(f"FALLA {error}")
        finally:
            fase_tigre.LIMITE_PARTIDA, FaseTigre._recibir_golpe = original_limite, original_golpe
    print(f"Límite real de una partida: {LIMITE_PARTIDA:.0f} s")
    sys.exit(1 if fallas else 0)


if __name__ == "__main__":
    main()
