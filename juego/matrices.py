"""Transformaciones 2D con matrices homogéneas 3x3 (clase de Transformaciones y Cámara).

Un punto (x, y) se trabaja como (x, y, 1). Así la traslación también es una matriz y una
cadena de transformaciones se junta en una sola: en componer(A, B, C) se aplica primero C,
después B y al final A, igual que M·v en las láminas.

Ojo: en pantalla el eje y apunta hacia abajo, así que un ángulo positivo se ve girar en
sentido horario.
"""
import math

IDENTIDAD = ((1.0, 0.0, 0.0),
             (0.0, 1.0, 0.0),
             (0.0, 0.0, 1.0))


def traslacion(tx, ty):
    return ((1.0, 0.0, float(tx)),
            (0.0, 1.0, float(ty)),
            (0.0, 0.0, 1.0))


def escalado(sx, sy):
    """Escala respecto del origen. Un factor negativo refleja (espejo)."""
    return ((float(sx), 0.0, 0.0),
            (0.0, float(sy), 0.0),
            (0.0, 0.0, 1.0))


def rotacion(angulo):
    """Rotación respecto del origen; el ángulo va en radianes."""
    c, s = math.cos(angulo), math.sin(angulo)
    return ((c, -s, 0.0),
            (s, c, 0.0),
            (0.0, 0.0, 1.0))


def multiplicar(a, b):
    """Producto de matrices 3x3: a · b."""
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def componer(*matrices):
    """componer(A, B, C) = A · B · C: se aplica primero C. El orden importa (T·R no es R·T)."""
    resultado = IDENTIDAD
    for m in matrices:
        resultado = multiplicar(resultado, m)
    return resultado


def inversa(m):
    """Inversa de una matriz afín [A t; 0 1], que es [A⁻¹  −A⁻¹·t; 0 1].

    Deshace la transformación: lleva puntos de la pantalla de vuelta a coordenadas locales.
    """
    (a, b, tx), (c, d, ty), _ = m
    det = a * d - b * c
    if abs(det) < 1e-12:
        raise ValueError("la matriz no tiene inversa (¿escala cero?)")
    ia, ib, ic, id_ = d / det, -b / det, -c / det, a / det
    return ((ia, ib, -(ia * tx + ib * ty)),
            (ic, id_, -(ic * tx + id_ * ty)),
            (0.0, 0.0, 1.0))


def aplicar(m, puntos):
    """Aplica la matriz a una lista de puntos (x, y). La última fila es (0, 0, 1), así que w queda en 1."""
    (a, b, tx), (c, d, ty), _ = m
    return [(a * x + b * y + tx, c * x + d * y + ty) for x, y in puntos]
