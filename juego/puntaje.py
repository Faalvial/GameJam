"""Puntos de la partida: textos de combo, formato y récord guardado en disco."""
import json

COMBOS = ("¡Corte!", "¡Doble corte!", "¡Triple corte!")


def texto_combo(combo):
    return COMBOS[combo - 1] if combo <= len(COMBOS) else f"¡Pincel maestro! x{combo}"


def formato_puntos(puntos):
    """1240 -> '1 240' (miles separados con un espacio)."""
    return f"{puntos:,}".replace(",", " ")


class Record:
    """El mejor puntaje, guardado en un archivo JSON junto al juego."""

    def __init__(self, ruta):
        self.ruta = ruta
        self.mejor = 0
        try:
            with open(ruta, encoding="utf-8") as archivo:
                self.mejor = int(json.load(archivo)["record"])
        except (OSError, ValueError, TypeError, KeyError):
            pass   # primera partida o archivo dañado: el récord empieza en cero

    def registrar(self, puntos):
        """Guarda el puntaje si supera al récord. Devuelve True si es un récord nuevo."""
        if puntos <= self.mejor:
            return False
        self.mejor = puntos
        try:
            with open(self.ruta, "w", encoding="utf-8") as archivo:
                json.dump({"record": puntos}, archivo)
        except OSError:
            pass   # sin permiso de escritura (p. ej. en el navegador): el récord dura esta sesión
        return True
