"""Fase 2: el tigre sale del papel. Esquiva sus ataques, corta sus ecos, bórrale los trazos y remátalo con un ensō.

Si nadie creyó el rumor sale un gatito... y los chismosos insisten en convertirlo en tigre.
"""
import math
import random

import pygame

from .config import (ALTO, ANCHO, CONGELAR_BORRADO, CONGELAR_CORTE, CONGELAR_GOLPE, INVULNERABLE, LENTA_COMBO,
                     LENTA_FINAL, LIMITE_PARTIDA, NOCHE, OLEADAS_GATITO, PUNTOS_BORRAR, PUNTOS_CONTRAATAQUE, PUNTOS_ECO,
                     PUNTOS_ENSO, PUNTOS_GATITO, PUNTOS_VIDA, ROJO, TIEMPO_ATURDIDO, TINTA, TINTA_MEDIA,
                     VELOCIDAD_ECO, VELOCIDAD_RUMOR_GATITO, VIDAS)
from .eco import Eco
from .escenas import EscenaResultado, Fase
from .hud import dibujar_aviso, dibujar_etiqueta, dibujar_sello, dibujar_vidas
from .tigre import JefeTigre, dibujar_gatito
from .utilidades import detectar_circulo, distancia

AVISOS = {
    "entrada": ("¡El tigre sale del papel!", ROJO),
    "acecho": ("Aleja el pincel: el tigre salta hacia él", TINTA),
    "preparacion": ("¡Va a saltar! ¡Muévete!", ROJO),
    "rugido": ("¡Va a rugir! Prepárate para cortar", ROJO),
    "hundirse": ("¡Se hunde en el papel!", ROJO),
    "mancha": ("¡Te sigue bajo el papel! Aléjate de la mancha antes de que salga", ROJO),
    "emerge": ("¡Sale del papel!", ROJO),
    "aturdido": ("¡Ahora! Corta hasta 2 de sus trazos", TINTA),
}
AVISO_ECOS = "Corta los 3 ecos: si los cortas todos, el tigre queda aturdido"
AVISO_ENSO = "¡Último trazo! Enciérralo en un ensō: dibuja un círculo a su alrededor"
AVISO_ENSO_ESPERA = "El último trazo no se corta: cuando quede aturdido, enciérralo en un círculo"
AVISO_GATITO = "¡Protege al gatito! Corta los rumores antes de que lo alcancen"
ALFA_NOCHE = 70
# El rugido sale en abanico: tres voces que llegan por caminos y a ritmos distintos (desvío, velocidad)
ECOS_DEL_RUGIDO = ((-0.75, 0.9), (0.0, 1.0), (0.75, 1.12))
POS_GATITO = (ANCHO // 2, 360)
RAYAS_PARA_TIGRE = 3   # tres voces bastan para convertir un gato en tigre


class FaseTigre(Fase):
    def __init__(self, juego, pintura, stats):
        super().__init__(juego, stats)
        self.rng = random.Random()
        self.vidas = VIDAS
        self.invulnerable = 0.0
        self.final = None
        self.victoria = False
        self.por_tiempo = False   # amaneció antes de borrar al tigre (tope de 5 minutos)
        self.amanecer = 0.0       # tras vencer, la noche se levanta (0 = noche, 1 = día)
        self.ecos = []
        self.rugidos = {}         # rugido -> ecos cortados (None si alguno se escapó)
        self.rayas_gatito = 0
        self.oleada = 0
        indices = list(range(pintura.pintados))   # los trazos se pintan en orden
        self.jefe = JefeTigre(indices, self.rng) if indices else None
        self.noche = pygame.Surface((ANCHO, ALTO))
        self.noche.fill(NOCHE)
        if self.jefe is not None:
            self.efectos.sacudir(10)

    def actualizar(self, dt):
        super().actualizar(dt)
        pincel = self.juego.pincel
        self.invulnerable = max(0.0, self.invulnerable - dt)
        segmentos = pincel.tomar_segmentos()
        terminados = pincel.tomar_terminados()
        if self.final is not None:
            self.final -= dt
            if self.victoria or self.por_tiempo:
                self.amanecer = min(1.0, self.amanecer + dt / 1.5)
            if self.final <= 0:
                self.siguiente = EscenaResultado(self.juego, self.victoria, self.stats, self.vidas, self.por_tiempo)
            return
        if self.juego.tiempo_partida >= LIMITE_PARTIDA:   # consigna: la partida dura 5 minutos como máximo
            self.por_tiempo = True
            self._terminar(False)
            return
        if self.jefe is None:
            self._defender_gatito(dt, segmentos)
            return
        for a, b in segmentos:   # primero el pincel: un corte a tiempo gana a un golpe
            direccion = (b[0] - a[0], b[1] - a[1])
            self._cortar_ecos(a, b, direccion)
            for indice in self.jefe.cortar(a, b):
                self._celebrar_borrado(indice, direccion)
        for trazo in terminados:
            self._intentar_enso(trazo)
        if self.jefe.derrotado:
            self._golpe_final()
            return
        if self.jefe.debe_enfurecer:
            self._enfurecer()
        for evento in self.jefe.actualizar(dt, pincel.cursor):
            self._reaccionar(evento)
        self._mover_ecos(dt, pincel.cursor)
        if self.final is None and self.invulnerable <= 0 and self.jefe.golpea(pincel.cursor):
            self._recibir_golpe(pincel.cursor)
        self.latido.actualizar(dt, 0.45 + 0.2 * (VIDAS - self.vidas))   # menos vidas, late más rápido

    # --- Ataques del tigre ---

    def _reaccionar(self, evento):
        sonidos = self.juego.recursos.sonidos
        jefe = self.jefe
        if evento == "aterrizo":
            self.efectos.sacudir(7)
            self.efectos.salpicar((jefe.pos[0], jefe.pos[1] + 60), 16, TINTA, fuerza=220)
            sonidos.reproducir("tambor")
        elif evento == "ruge":
            self.efectos.sacudir(5)
            sonidos.reproducir("rugido")
        elif evento == "rugio":
            self._soltar_ecos()
        elif evento == "hunde":
            self.efectos.salpicar((jefe.pos[0], jefe.pos[1] + 50), 20, TINTA, fuerza=160)
            sonidos.reproducir("borrar")
        elif evento == "emerge":
            self.efectos.sacudir(9)
            self.efectos.salpicar(jefe.pos, 30, TINTA, fuerza=320)
            self.efectos.salpicar(jefe.pos, 10, ROJO, fuerza=240)
            sonidos.reproducir("tambor")

    def _enfurecer(self):
        self.jefe.enfurecer()
        self.efectos.sacudir(10)
        self.juego.camara_lenta(0.4, 0.4)
        self.juego.recursos.sonidos.reproducir("rugido")
        x, y = self.jefe.pos
        self.efectos.texto(self.juego.superficie_texto("¡El tigre se enfurece!", 28, ROJO), (x, y - 120), 1.6)

    def _soltar_ecos(self):
        origen = self.jefe.fauces
        cursor = self.juego.pincel.cursor
        base = math.atan2(cursor[1] - origen[1], cursor[0] - origen[0])
        grupo = len(self.rugidos) + 1
        self.rugidos[grupo] = 0
        velocidad = VELOCIDAD_ECO * self.jefe.fuerza ** 0.5
        self.ecos += [Eco(origen, base + desvio, velocidad * ritmo, grupo) for desvio, ritmo in ECOS_DEL_RUGIDO]
        self.efectos.salpicar(origen, 12, ROJO, fuerza=200, direccion=(math.cos(base), math.sin(base)))

    def _mover_ecos(self, dt, cursor):
        for eco in list(self.ecos):
            eco.actualizar(dt, cursor)
            if not eco.vivo:   # se desvaneció: ese rugido ya no se puede devolver
                self.rugidos[eco.grupo] = None
            elif self.invulnerable <= 0 and eco.toca(cursor):
                eco.vivo = False
                self.rugidos[eco.grupo] = None
                self._recibir_golpe(cursor)
        self.ecos = [eco for eco in self.ecos if eco.vivo]

    def _recibir_golpe(self, pos):
        self.vidas -= 1
        self.invulnerable = INVULNERABLE
        self.efectos.sacudir(14)
        self.efectos.salpicar(pos, 26, ROJO, fuerza=300)
        self.juego.recursos.sonidos.reproducir("golpe")
        self.juego.congelar(CONGELAR_GOLPE)
        if self.vidas <= 0:
            self._terminar(False)

    # --- El pincel ---

    def _cortar_ecos(self, a, b, direccion):
        for eco in self.ecos:
            if eco.vivo and eco.es_cortado(a, b):
                eco.vivo = False
                self._celebrar_eco(eco, direccion)
        self.ecos = [eco for eco in self.ecos if eco.vivo]

    def _celebrar_eco(self, eco, direccion):
        combo = self.celebrar_combo(PUNTOS_ECO, eco.pos)
        self.efectos.partir(eco.pos, direccion, ROJO, Eco.RADIO)
        self.efectos.salpicar(eco.pos, 10, TINTA, direccion=direccion)
        self.juego.recursos.sonidos.reproducir(f"corte{min(combo, 6)}")
        self.juego.congelar(CONGELAR_CORTE)
        cortados = self.rugidos.get(eco.grupo)
        if cortados is not None:
            self.rugidos[eco.grupo] = cortados + 1
            if cortados + 1 == len(ECOS_DEL_RUGIDO):
                self._contraataque()

    def _contraataque(self):
        """Los tres ecos cortados: el rugido vuelve al tigre y lo deja aturdido."""
        self.jefe.aturdir(TIEMPO_ATURDIDO + 0.6)
        self.juego.camara_lenta(*LENTA_COMBO)
        self.efectos.sacudir(8)
        self.juego.recursos.sonidos.reproducir("tres")
        x, y = self.jefe.pos
        self.sumar_puntos(PUNTOS_CONTRAATAQUE, (x, y - 110), "¡Le devolviste el rugido!", 24, duracion=1.6)

    def _celebrar_borrado(self, indice, direccion, mensaje="¡Trazo borrado!", puntos=PUNTOS_BORRAR, tamano=22):
        pos = self.jefe.punto_medio(indice)
        self.efectos.disolver(self.jefe.lineas_trazo(indice))
        self.efectos.salpicar(pos, 14, TINTA, fuerza=220, direccion=direccion)
        self.sumar_puntos(puntos, (pos[0], pos[1] - 30), mensaje, tamano, duracion=1.2)
        self.juego.recursos.sonidos.reproducir("borrar")
        self.juego.congelar(CONGELAR_BORRADO)

    def _intentar_enso(self, trazo):
        """El último trazo solo se borra encerrando al tigre aturdido en un círculo (ensō)."""
        poligono = detectar_circulo(trazo)
        if poligono is None:
            return
        indice = self.jefe.sellar(poligono)
        if indice is not None:
            self.efectos.pintar(poligono, 16)
            self._celebrar_borrado(indice, (1.0, 0.0), "¡Ensō!", PUNTOS_BORRAR + PUNTOS_ENSO, 30)

    # --- Si nadie creyó: el gatito ---

    def _defender_gatito(self, dt, segmentos):
        """Nadie creyó el rumor, pero los chismosos insisten: «¡ese gato es un tigre!»."""
        if self.oleada < len(OLEADAS_GATITO) and self.tiempo >= OLEADAS_GATITO[self.oleada][0]:
            self._lanzar_oleada(OLEADAS_GATITO[self.oleada][1])
            self.oleada += 1
        for a, b in segmentos:
            self._cortar_ecos(a, b, (b[0] - a[0], b[1] - a[1]))
        for eco in list(self.ecos):
            eco.actualizar(dt, POS_GATITO)
            if eco.vivo and distancia(eco.pos, POS_GATITO) < 28:
                eco.vivo = False
                self._raya_al_gatito()
                if self.jefe is not None:   # ya se convirtió en tigre
                    break
        self.ecos = [eco for eco in self.ecos if eco.vivo]
        if self.jefe is None and self.oleada == len(OLEADAS_GATITO) and not self.ecos:
            self.stats.gatito = True
            self.sumar_puntos(PUNTOS_GATITO, (ANCHO // 2, 240), "Siguió siendo un gatito", 24, duracion=2.0)
            self._terminar(True)

    def _lanzar_oleada(self, cantidad):
        """Rumores desde los dos costados, escalonados, que buscan al gatito."""
        for i in range(cantidad):
            izquierda = i % 2 == 0
            x = -30 - 70 * (i // 2) if izquierda else ANCHO + 30 + 70 * (i // 2)
            y = self.rng.uniform(150, 450)
            angulo = math.atan2(POS_GATITO[1] - y, POS_GATITO[0] - x) + self.rng.uniform(-0.6, 0.6)
            velocidad = VELOCIDAD_RUMOR_GATITO * self.rng.uniform(0.85, 1.2)
            self.ecos.append(Eco((x, y), angulo, velocidad, grupo=0, vida=9.0))
        self.rugidos[0] = None   # estos rumores no se le devuelven a nadie
        self.juego.recursos.sonidos.reproducir("llegada")

    def _raya_al_gatito(self):
        self.rayas_gatito += 1
        self.efectos.salpicar(POS_GATITO, 16, ROJO, fuerza=220)
        self.efectos.sacudir(5)
        self.juego.recursos.sonidos.reproducir("tambor")
        if self.rayas_gatito >= RAYAS_PARA_TIGRE:
            self._gato_a_tigre()
        else:
            texto = "¡Le pintaron una raya!" if self.rayas_gatito == 1 else "¡Ya van dos rayas!"
            self.efectos.texto(self.juego.superficie_texto(texto, 22, ROJO), (POS_GATITO[0], POS_GATITO[1] - 80),
                               1.2)

    def _gato_a_tigre(self):
        """Tres voces bastaron: el gatito se vuelve un tigre de tres trazos."""
        self.jefe = JefeTigre(range(RAYAS_PARA_TIGRE), self.rng, origen=POS_GATITO, escala_inicial=0.2)
        self.ecos.clear()
        self.efectos.salpicar(POS_GATITO, 40, ROJO, fuerza=320)
        self.efectos.sacudir(12)
        self.juego.recursos.sonidos.reproducir("rugido")
        self.efectos.texto(self.juego.superficie_texto("¡Tres voces convirtieron al gato en tigre!", 26, ROJO),
                           (ANCHO // 2, 190), 2.2)

    # --- Final ---

    def _golpe_final(self):
        """El último trazo: cámara lenta, el tigre se deshace en tinta y amanece."""
        self.efectos.salpicar(self.jefe.pos, 60, TINTA, fuerza=420)
        self.efectos.sacudir(12)
        self.juego.camara_lenta(*LENTA_FINAL)
        self.juego.recursos.sonidos.reproducir("gong")
        self._terminar(True)

    def _terminar(self, victoria):
        self.victoria = victoria
        self.final = 3.0 if victoria else 2.4
        self.ecos.clear()
        self.juego.recursos.sonidos.reproducir("victoria" if victoria else "derrota")
        if victoria:
            vidas = "1 vida" if self.vidas == 1 else f"{self.vidas} vidas"
            self.sumar_puntos(PUNTOS_VIDA * self.vidas, (ANCHO // 2, 178), vidas, 22, duracion=1.6)

    # --- Dibujo ---

    def dibujar(self, sup):
        j = self.juego
        sup.blit(j.papel, (0, 0))
        self.efectos.dibujar_manchas(sup)   # antes que la noche: las manchas se secan sobre el papel
        self.noche.set_alpha(int(ALFA_NOCHE * (1 - self.amanecer)))
        sup.blit(self.noche, (0, 0))
        if self.jefe is not None:
            self.jefe.dibujar(sup, self.tiempo)
        else:
            dibujar_gatito(sup, POS_GATITO, self.tiempo, self.rayas_gatito)
            j.texto(sup, "miau", (POS_GATITO[0] - 22, POS_GATITO[1] - 70), 26, TINTA)
        glifo = j.recursos.imagen_escalada("hu", 14)
        for eco in self.ecos:
            eco.dibujar(sup, glifo)
        self.efectos.dibujar(sup)
        if self.invulnerable > INVULNERABLE - 0.25:  # destello rojo al recibir un golpe
            pygame.draw.rect(sup, ROJO, (0, 0, ANCHO, ALTO), 8)
        self._dibujar_hud(sup)

    def _dibujar_hud(self, sup):
        j = self.juego
        dibujar_sello(sup, j, (18, 14), 52)
        j.texto(sup, "Fase 2 · El tigre", (82, 18), 18, TINTA_MEDIA, "topleft")
        if self.jefe is not None:
            rect = j.texto(sup, f"Trazos del tigre: {len(self.jefe.restantes)}", (82, 40), 24, TINTA, "topleft")
            if self.jefe.furioso:
                dibujar_etiqueta(sup, j, "¡furioso!", (rect.right + 52, rect.centery))
        else:
            j.texto(sup, f"Rayas del gatito: {self.rayas_gatito}/{RAYAS_PARA_TIGRE}", (82, 40), 24, TINTA, "topleft")
        if self.final is None:   # cuenta regresiva del tope de 5 minutos
            restante = max(0, math.ceil(LIMITE_PARTIDA - j.tiempo_partida))
            j.texto(sup, f"Amanece en {restante // 60}:{restante % 60:02d}", (82, 68), 18,
                    ROJO if restante <= 30 else TINTA_MEDIA, "topleft")
        j.texto(sup, "vidas", (ANCHO - 104, 33), 18, TINTA_MEDIA, "midright")
        dibujar_vidas(sup, self.vidas, ANCHO - 94, 22)
        self.marcador.dibujar(sup, j, (ANCHO - 22, 52))
        if self.final is not None:
            if self.por_tiempo:
                mensaje, color = "Amaneció y el tigre sigue en pie: el rumor ganó", ROJO
            elif self.stats.gatito:
                mensaje, color = "No había ningún tigre. Solo un gatito.", TINTA
            elif self.victoria:
                mensaje, color = "¡Borraste al tigre!", TINTA
            else:
                mensaje, color = "El tigre te atrapó", ROJO
            dibujar_aviso(sup, j, mensaje, y=110, tamano=30, color=color)
            return
        if self.jefe is None:
            if self.tiempo < OLEADAS_GATITO[0][0]:
                dibujar_aviso(sup, j, "No dejaste pasar ni un rumor... pero los chismosos insisten")
            else:
                dibujar_aviso(sup, j, AVISO_GATITO, color=ROJO)
            return
        ultimo = len(self.jefe.restantes) == 1
        if self.ecos and self.jefe.estado != "aturdido":
            dibujar_aviso(sup, j, AVISO_ECOS, color=ROJO)
        elif ultimo and self.jefe.estado == "aturdido":
            dibujar_aviso(sup, j, AVISO_ENSO, color=ROJO)
        elif ultimo and self.jefe.estado == "acecho":
            dibujar_aviso(sup, j, AVISO_ENSO_ESPERA)
        else:
            mensaje, color = AVISOS.get(self.jefe.estado, ("", TINTA))
            if mensaje:
                dibujar_aviso(sup, j, mensaje, color=color)
