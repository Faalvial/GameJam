"""Pruebas de juego/matrices.py y de su uso en el tigre y los efectos.

Revisa que las matrices homogéneas den exactamente lo mismo que las fórmulas directas (sin matrices),
y que cortar al tigre con la matriz inversa (en coordenadas locales) dé el mismo resultado que
cortarlo en pantalla. Se ejecuta desde la raíz del repositorio:

    python herramientas/prueba_matrices.py
"""
import math
import os
import random
import sys

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # la consola de Windows no siempre es UTF-8
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from juego.matrices import IDENTIDAD, aplicar, componer, escalado, inversa, rotacion, traslacion  # noqa: E402
from juego.efectos import MEDIALUNA  # noqa: E402
from juego.tigre import CENTRO_LOCAL, TRAZOS, matriz_local_a_pantalla, transformar  # noqa: E402
from juego.utilidades import segmento_toca_polilinea  # noqa: E402

rng = random.Random(42)


def cerca(p, q, tolerancia=1e-9):
    return all(abs(a - b) <= tolerancia for a, b in zip(p, q))


def transformar_directo(puntos, centro, escala, espejo=False, aplastar=1.0):
    """Lo mismo que hace la matriz de modelo del tigre, escrito como fórmula directa (sin matrices)."""
    cx, cy = CENTRO_LOCAL
    sx = -escala if espejo else escala
    sy = escala * aplastar
    return [(centro[0] + (x - cx) * sx, centro[1] + (y - cy) * sy) for x, y in puntos]


def probar_matrices():
    assert cerca(aplicar(rotacion(math.pi / 2), [(1, 0)])[0], (0, 1))          # 90°: x pasa a y
    assert cerca(aplicar(escalado(-1, 1), [(3, 4)])[0], (-3, 4))               # espejo horizontal
    assert cerca(aplicar(traslacion(5, -2), [(1, 1)])[0], (6, -1))
    tr = aplicar(componer(traslacion(10, 0), rotacion(math.pi / 2)), [(1, 0)])[0]
    rt = aplicar(componer(rotacion(math.pi / 2), traslacion(10, 0)), [(1, 0)])[0]
    assert cerca(tr, (10, 1)) and cerca(rt, (0, 11)), "el orden de composición importa: T·R ≠ R·T"
    for _ in range(500):
        m = componer(traslacion(rng.uniform(-500, 500), rng.uniform(-500, 500)), rotacion(rng.uniform(-3, 3)),
                     escalado(rng.choice((-1, 1)) * rng.uniform(0.1, 3), rng.uniform(0.1, 3)))
        identidad = componer(m, inversa(m))
        assert all(cerca(fila, ideal, 1e-9) for fila, ideal in zip(identidad, IDENTIDAD)), "M · M⁻¹ debe ser I"
    print("OK  matrices: traslación, escalado, rotación, orden de composición e inversa")


def probar_tigre_igual_que_formula():
    peor = 0.0
    for _ in range(300):
        centro = (rng.uniform(0, 960), rng.uniform(0, 540))
        escala, espejo, aplastar = rng.uniform(0.2, 1.5), rng.random() < 0.5, rng.uniform(0.05, 1.0)
        for _, partes in TRAZOS:
            for puntos, _, _ in partes:
                for p, q in zip(transformar(puntos, centro, escala, espejo, aplastar),
                                transformar_directo(puntos, centro, escala, espejo, aplastar)):
                    peor = max(peor, abs(p[0] - q[0]), abs(p[1] - q[1]))
    assert peor < 1e-9, f"diferencia máxima {peor}"
    print(f"OK  tigre: la matriz de modelo da lo mismo que la fórmula directa (diferencia máxima {peor:.1e} px)")


def probar_corte_con_inversa():
    distintos = pruebas = 0
    for _ in range(4000):
        centro = (rng.uniform(200, 760), rng.uniform(180, 400))
        escala, espejo, inclinacion = rng.uniform(0.4, 1.2), rng.random() < 0.5, rng.uniform(-0.3, 0.3)
        a = (centro[0] + rng.uniform(-250, 250), centro[1] + rng.uniform(-180, 180))
        b = (a[0] + rng.uniform(-120, 120), a[1] + rng.uniform(-120, 120))
        a_local, b_local = aplicar(inversa(matriz_local_a_pantalla(centro, escala, espejo, 1.0, inclinacion)), (a, b))
        for _, partes in TRAZOS:
            for puntos, _, _ in partes:
                en_pantalla = segmento_toca_polilinea(a, b, transformar(puntos, centro, escala, espejo, 1.0,
                                                                         inclinacion), 16)
                en_local = segmento_toca_polilinea(a_local, b_local, puntos, 16 / escala)
                pruebas += 1
                distintos += en_pantalla != en_local
    assert distintos == 0, f"{distintos} de {pruebas} cortes dieron distinto"
    print(f"OK  corte: con M⁻¹ en coordenadas locales da lo mismo que en pantalla ({pruebas} casos)")


def probar_medialuna():
    for _ in range(300):
        x, y, angulo, r = rng.uniform(0, 960), rng.uniform(0, 540), rng.uniform(-10, 10), rng.uniform(1, 20)
        directa = [(x + math.cos(angulo + math.pi * k / 8) * r, y + math.sin(angulo + math.pi * k / 8) * r)
                 for k in range(9)]
        con_matriz = aplicar(componer(traslacion(x, y), rotacion(angulo), escalado(r, r)), MEDIALUNA)
        assert all(cerca(p, q, 1e-9) for p, q in zip(directa, con_matriz))
    print("OK  efectos: la medialuna con T·R·S da lo mismo que la fórmula directa")


if __name__ == "__main__":
    probar_matrices()
    probar_tigre_igual_que_formula()
    probar_corte_con_inversa()
    probar_medialuna()
    print("Todas las pruebas pasaron.")
