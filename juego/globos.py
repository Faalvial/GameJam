"""Globos de diálogo: el mercado comenta el rumor y el proverbio se entiende sin explicarlo."""
import pygame

from .config import ANCHO, PAPEL, ROJO, TINTA

# Lo que dice cada persona según el momento. En rojo, lo que repite la mentira.
FRASES = {
    "voz1": (("¿Un tigre?", "¿Qué dices?", "¿En el mercado?"), TINTA),
    "voz2": (("Ya van dos...", "¿Tú también?", "Mmm... ¿será?"), TINTA),
    "creyente": (("¡Yo también lo vi!", "¡HAY UN TIGRE!", "¡Es enorme!", "¡Corran!"), ROJO),
    "chismoso": (("¡Lo vi con mis propios ojos!", "Dicen que es enorme...", "¡Un tigre en el mercado!",
                  "No se lo digas a nadie..."), ROJO),
    "despierta": (("¿Qué tigre?", "Era un gato...", "Uf, qué alivio"), TINTA),
    "tranquilo": (("Ah, era un chisme", "Menos mal...", "¿Tigre? Nah"), TINTA),
    "silencio": (("¡Mmmf!", "..."), TINTA),
}


class Globos:
    """Un globo por persona y pocos a la vez, para que no tapen el juego."""

    MAXIMO = 4
    DURACION = 1.7
    TAMANO_LETRA = 15

    def __init__(self, juego, rng):
        self.juego = juego
        self.rng = rng
        self.activos = {}   # persona -> [superficie, vida]

    def decir(self, persona, tipo, probabilidad=1.0, importante=False):
        """Muestra una frase al azar del tipo pedido. Las importantes no respetan el máximo."""
        if self.rng.random() > probabilidad:
            return
        if not importante and persona not in self.activos and len(self.activos) >= self.MAXIMO:
            return
        frases, color = FRASES[tipo]
        self.activos[persona] = [self._crear(self.rng.choice(frases), color), self.DURACION]

    def _crear(self, frase, color):
        texto = self.juego.recursos.render(frase, self.TAMANO_LETRA, color)
        ancho, alto = texto.get_width() + 14, texto.get_height() + 8
        globo = pygame.Surface((ancho, alto + 7), pygame.SRCALPHA)
        cuerpo = pygame.Rect(0, 0, ancho, alto)
        pygame.draw.rect(globo, PAPEL, cuerpo, border_radius=8)
        pygame.draw.rect(globo, color, cuerpo, 2, border_radius=8)
        punta = [(ancho // 2 - 6, alto - 2), (ancho // 2 + 6, alto - 2), (ancho // 2, alto + 6)]
        pygame.draw.polygon(globo, PAPEL, punta)
        pygame.draw.line(globo, color, punta[0], punta[2], 2)
        pygame.draw.line(globo, color, punta[1], punta[2], 2)
        globo.blit(texto, (7, 4))
        return globo

    def actualizar(self, dt):
        for persona in list(self.activos):
            self.activos[persona][1] -= dt
            if self.activos[persona][1] <= 0:
                del self.activos[persona]

    def dibujar(self, sup):
        for persona, (globo, vida) in self.activos.items():
            edad = self.DURACION - vida
            subida = int(6 * max(0.0, 1 - edad / 0.15))   # aparece con un saltito
            x = min(ANCHO - globo.get_width() - 6, max(6, int(persona.x) - globo.get_width() // 2))
            y = int(persona.y) - 74 - globo.get_height() + subida
            globo.set_alpha(int(255 * min(1.0, vida / 0.3)))
            sup.blit(globo, (x, y))
