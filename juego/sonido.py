"""Sonidos generados por código (sin archivos): pincel, tambor, cítara, gong y rugido."""
import math
import random
from array import array

import pygame

NOTAS_CORTE = (523, 587, 659, 784, 880, 1047)   # escala pentatónica: cada corte seguido suena más agudo


class Sonidos:
    def __init__(self):
        self.activo = False
        self._sonidos = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(22050, -16, 1, 512)
            pygame.mixer.set_num_channels(16)
            frecuencia, formato, canales = pygame.mixer.get_init()
            bits = abs(formato) if abs(formato) <= 32 else formato & 0xFF
            if bits != 16:
                return
            self._f = frecuencia
            self._canales = canales
            self._rng = random.Random(5)
            self._crear()
            self.activo = True
        except Exception:  # sin audio (p. ej. sin tarjeta de sonido): el juego sigue en silencio
            self._sonidos = {}

    def reproducir(self, nombre, volumen=1.0):
        sonido = self._sonidos.get(nombre)
        if sonido is None:
            return
        canal = sonido.play()
        if canal is not None:
            canal.set_volume(volumen)

    # --- Síntesis ---

    def _n(self, segundos):
        return int(self._f * segundos)

    def _a_sonido(self, muestras, volumen):
        valores = [int(max(-1.0, min(1.0, m * volumen)) * 32000) for m in muestras]
        if self._canales > 1:
            valores = [v for v in valores for _ in range(self._canales)]
        return pygame.mixer.Sound(buffer=array("h", valores).tobytes())

    def _ruido(self, segundos, ataque, caida, brillo):
        """Ruido filtrado con envolvente. Brillo bajo = sonido más grave."""
        total = self._n(segundos)
        salida, suave = [], 0.0
        for i in range(total):
            t = i / total
            suave += (self._rng.uniform(-1, 1) - suave) * brillo
            salida.append(suave * min(1.0, t / ataque) * (1 - t) ** caida)
        return salida

    def _tono(self, segundos, f0, f1, caida):
        """Seno cuya frecuencia baja de f0 a f1 (golpe de tambor)."""
        total = self._n(segundos)
        salida, fase = [], 0.0
        for i in range(total):
            t = i / total
            fase += math.tau * (f0 + (f1 - f0) * t) / self._f
            salida.append(math.sin(fase) * (1 - t) ** caida)
        return salida

    def _cuerda(self, frecuencia, segundos, amortiguacion=0.996):
        """Cuerda pulsada (Karplus-Strong): suena parecido a una cítara china."""
        largo = max(2, int(self._f / frecuencia))
        memoria = [self._rng.uniform(-1, 1) for _ in range(largo)]
        salida, i = [], 0
        for _ in range(self._n(segundos)):
            actual, siguiente = memoria[i], memoria[(i + 1) % largo]
            memoria[i] = amortiguacion * 0.5 * (actual + siguiente)
            salida.append(actual)
            i = (i + 1) % largo
        return salida

    def _rugido(self, segundos):
        total = self._n(segundos)
        salida, suave, fase = [], 0.0, 0.0
        for i in range(total):
            t = i / total
            suave += (self._rng.uniform(-1, 1) - suave) * 0.08
            fase += math.tau * (85 - 40 * t) / self._f
            vibrato = 0.55 + 0.45 * math.sin(math.tau * 24 * i / self._f)
            envolvente = min(1.0, t / 0.12) * (1 - t) ** 1.3
            salida.append((suave * 3.0 * vibrato + 0.5 * math.sin(fase)) * envolvente)
        return salida

    def _gong(self, segundos, f):
        """Gong: senos con parciales inarmónicos que se apagan despacio."""
        parciales = ((1.0, 1.0), (2.76, 0.6), (5.4, 0.35), (8.93, 0.2))
        salida = []
        for i in range(self._n(segundos)):
            t = i / self._f
            envolvente = math.exp(-2.2 * t) * min(1.0, t / 0.005)
            salida.append(0.45 * envolvente * sum(a * math.sin(math.tau * f * k * t) for k, a in parciales))
        return salida

    @staticmethod
    def _mezcla(*pistas):
        """Suma pistas (muestras, retraso_en_muestras) en una sola."""
        salida = [0.0] * max(len(m) + r for m, r in pistas)
        for muestras, retraso in pistas:
            for i, valor in enumerate(muestras):
                salida[i + retraso] += valor
        return salida

    def _crear(self):
        n, s = self._n, self._sonidos
        tajo = self._ruido(0.17, 0.25, 2.2, 0.85)
        for i, f in enumerate(NOTAS_CORTE, start=1):   # "corte1" ... "corte6"
            s[f"corte{i}"] = self._a_sonido(self._mezcla((tajo, 0), ([0.5 * m for m in self._cuerda(f, 0.35)], 0)),
                                            0.32)
        golpe = self._mezcla((self._tono(0.18, 120, 50, 2.4), 0), (self._ruido(0.03, 0.05, 3.0, 0.5), 0))
        s["latido"] = self._a_sonido(self._mezcla((golpe, 0), ([0.6 * m for m in golpe], n(0.17))), 0.7)
        s["tres"] = self._a_sonido(self._mezcla(*[(self._cuerda(f, 0.6), n(0.08 * i))
                                                  for i, f in enumerate((659, 784, 1047))]), 0.4)
        s["gong"] = self._a_sonido(self._gong(1.6, 140), 0.8)
        s["voz"] = self._a_sonido(self._ruido(0.10, 0.4, 1.6, 0.25), 0.10)
        s["tambor"] = self._a_sonido(self._mezcla((self._tono(0.55, 130, 42, 2.4), 0),
                                                  (self._ruido(0.05, 0.05, 3.0, 0.6), 0)), 0.75)
        s["despertar"] = self._a_sonido(self._mezcla((self._cuerda(784, 1.0), 0),
                                                     (self._cuerda(1175, 0.9), n(0.07))), 0.40)
        s["llegada"] = self._a_sonido(self._mezcla((self._cuerda(147, 1.2, 0.997), 0),
                                                   (self._cuerda(220, 1.0, 0.997), n(0.12))), 0.45)
        s["rugido"] = self._a_sonido(self._rugido(1.2), 0.8)
        s["golpe"] = self._a_sonido(self._mezcla((self._ruido(0.3, 0.02, 1.8, 0.35), 0),
                                                 (self._tono(0.3, 95, 40, 2.0), 0)), 0.8)
        s["borrar"] = self._a_sonido(self._mezcla((self._ruido(0.22, 0.15, 2.0, 0.7), 0),
                                                  (self._tono(0.25, 320, 140, 2.0), 0)), 0.45)
        victoria = (523, 587, 659, 784, 880, 1047)
        s["victoria"] = self._a_sonido(self._mezcla(*[(self._cuerda(f, 0.8), n(0.11 * i))
                                                      for i, f in enumerate(victoria)]), 0.35)
        derrota = (440, 392, 330, 262)
        s["derrota"] = self._a_sonido(self._mezcla(*[(self._cuerda(f, 1.0, 0.994), n(0.3 * i))
                                                     for i, f in enumerate(derrota)]), 0.45)


class Latido:
    """Un tambor que late más rápido cuanto mayor es el peligro: la tensión se oye antes de verse."""

    def __init__(self, sonidos):
        self.sonidos = sonidos
        self.espera = 0.0

    def actualizar(self, dt, tension):
        """tension: 0 = calma (no suena) ... 1 = pánico (late cada 0.45 s)."""
        if tension <= 0:
            self.espera = 0.0
            return
        self.espera -= dt
        if self.espera <= 0:
            self.sonidos.reproducir("latido", 0.3 + 0.7 * min(1.0, tension))
            self.espera = 1.25 - 0.8 * min(1.0, tension)
