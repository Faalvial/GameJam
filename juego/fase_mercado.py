"""Fase 1: el mercado durante tres días. Corta los susurros antes de que tres voces conviertan a alguien."""
import math
import random

import pygame

from .config import (ALTO, ANCHO, CONGELAR_CORTE, CONGELAR_CREYENTE, DIAS, ESPERA_CORO, INTERVALO_CREYENTE,
                     LENTA_COMBO, LENTA_CORO, MAX_SUSURROS, NOCHE, NUM_ALDEANOS, PAPEL, PAUSA_ENTRE_DIAS,
                     PROB_GORDO, PROB_VELOZ, PUNTOS_CALMAR, PUNTOS_CORO, PUNTOS_CORTE, PUNTOS_DESPERTAR,
                     PUNTOS_SILENCIO, PUNTOS_TRES, ROJO, ROJO_SUAVE, TINTA, TINTA_MEDIA, TRAZOS_TIGRE, ZONA_MERCADO)
from .escenas import Estadisticas, Fase
from .fase_tigre import FaseTigre
from .globos import Globos
from .hud import Guia, dibujar_aviso, dibujar_etiqueta, dibujar_sello, dibujar_tinta
from .personajes import Aldeano, Chismoso
from .susurro import Susurro
from .tigre import PinturaTigre
from .utilidades import detectar_circulo, distancia, mezclar, punto_en_poligono

POS_ETIQUETA = (750, 236)
PAUSA_CADENA = 1.0   # si el siguiente corte llega antes, la cadena sigue y suena una nota más aguda
NOVEDADES = {"veloz": "rumores veloces", "coro": "coros de tres voces", "gordo": "rumores gordos"}
AVISOS_NOVEDAD = {
    "veloz": "Los rumores pequeños vuelan casi al doble de velocidad",
    "gordo": "Un rumor gordo se divide en dos al cortarlo: corta también las mitades",
}


class FaseMercado(Fase):
    def __init__(self, juego):
        super().__init__(juego, Estadisticas())
        self.rng = random.Random()
        zx, zy, zw, zh = ZONA_MERCADO
        self.aldeanos = [Aldeano(zx + (i + self.rng.uniform(0.15, 0.85)) * zw / NUM_ALDEANOS,
                                 self.rng.uniform(zy, zy + zh), self.rng) for i in range(NUM_ALDEANOS)]
        self.chismosos = []
        self.susurros = []
        self.pintura = PinturaTigre()
        self.guia = Guia()
        self.globos = Globos(juego, self.rng)
        self.dia = 0
        self.reloj_dia = 0.0            # segundos que van del día actual
        self.noche_entre_dias = None    # segundos que faltan para amanecer (None = es de día)
        self.anuncio = None             # [texto, segundos restantes]
        self.final = None               # cuenta regresiva antes de pasar a la fase 2
        self.motivo_final = ""
        self.cadena = 0                 # cortes seguidos: cada uno suena una nota más aguda
        self.ultimo_corte = -PAUSA_CADENA
        self.coros = {}                 # coro -> voces cortadas
        self.espera_coro = 0.0
        self.noche = pygame.Surface((ANCHO, ALTO))
        self.noche.fill(NOCHE)
        for _ in range(DIAS[0][3]):
            self._llega_chismoso(entra_caminando=False)
        self._empezar_dia(0)
        self.guia.mostrar("cortar", "Arrastra el mouse sobre los susurros rojos para cortarlos", 10)

    # --- Los tres días ---

    @property
    def duracion_dia(self):
        return DIAS[self.dia][2]

    @property
    def ultimo_dia(self):
        return self.dia == len(DIAS) - 1

    def _empezar_dia(self, dia):
        self.dia = dia
        self.reloj_dia = 0.0
        nombre, lema, _, _, self.intervalo, self.velocidad, self.novedades = DIAS[dia]
        self.espera_coro = 8.0
        self.anuncio = [f"{nombre} · {lema}", 2.5]

    def _anochecer(self):
        """Fin de un día que no es el último: la gente duerme y olvida sus dudas, pero quien cree
        sigue creyendo. De noche llega otro chismoso."""
        self.noche_entre_dias = PAUSA_ENTRE_DIAS
        for susurro in self.susurros:
            self.efectos.salpicar(susurro.posicion(), 4, ROJO_SUAVE, fuerza=60)
        self.susurros.clear()
        for aldeano in self.aldeanos:
            if not aldeano.creyente:
                aldeano.voces.clear()
        while len(self.chismosos) < DIAS[self.dia + 1][3]:
            self._llega_chismoso(entra_caminando=True)
        self.juego.recursos.sonidos.reproducir("llegada")

    def _novedades_de(self, dia):
        """Lo que trae un día nuevo, para la tarjeta de la noche."""
        cosas = ["otro chismoso"] if DIAS[dia][3] > DIAS[dia - 1][3] else []
        cosas += [NOVEDADES[n] for n in DIAS[dia][6] if n not in DIAS[dia - 1][6]]
        return ", ".join(cosas[:-1]) + " y " + cosas[-1] if len(cosas) > 1 else "".join(cosas)

    def _llega_chismoso(self, entra_caminando):
        zx, zy, zw, zh = ZONA_MERCADO
        izquierda = len(self.chismosos) % 2 == 0
        y = self.rng.uniform(zy + 20, zy + zh - 20)
        if entra_caminando:  # entra caminando desde un borde
            chismoso = Chismoso(-30 if izquierda else ANCHO + 30, y, self.rng)
            chismoso.objetivo = (zx + 70 if izquierda else zx + zw - 70, y)
        else:
            chismoso = Chismoso(zx + zw * (0.2 if izquierda else 0.8), y, self.rng)
        self.chismosos.append(chismoso)

    # --- El rumor ---

    def _tipo_de_rumor(self):
        if "gordo" in self.novedades and self.rng.random() < PROB_GORDO:
            return "gordo"
        if "veloz" in self.novedades and self.rng.random() < PROB_VELOZ:
            return "veloz"
        return "normal"

    def _susurrar(self, fuente, tipo="normal"):
        """La fuente elige a alguien cercano que todavía no la haya escuchado. Devuelve True si susurró."""
        if len(self.susurros) >= MAX_SUSURROS:
            return False
        en_camino = {(s.fuente, s.destino) for s in self.susurros}
        candidatos = [a for a in self.aldeanos if a.puede_escuchar(fuente) and (fuente, a) not in en_camino]
        if not candidatos:
            return False
        pesos = [1.0 / (60.0 + distancia(fuente.cabeza, a.cabeza)) for a in candidatos]
        destino = self.rng.choices(candidatos, weights=pesos)[0]
        self.susurros.append(Susurro(fuente, destino, self.velocidad, self.rng, tipo))
        if tipo in AVISOS_NOVEDAD:
            self.guia.mostrar(tipo, AVISOS_NOVEDAD[tipo], 6, urgente=True)
        return True

    def _coro(self):
        """Tres voces a la vez sobre la misma persona: el proverbio en un solo instante."""
        fuentes = [c for c in self.chismosos if c.puede_susurrar] + [a for a in self.aldeanos if a.creyente]
        objetivos = [a for a in self.aldeanos if not a.creyente and not a.voces]
        self.rng.shuffle(objetivos)
        for objetivo in objetivos:
            voces = [f for f in fuentes if objetivo.puede_escuchar(f)]
            if len(voces) < 3:
                continue
            coro = len(self.coros) + 1
            self.coros[coro] = 0
            for fuente in self.rng.sample(voces, 3):
                self.susurros.append(Susurro(fuente, objetivo, self.velocidad * 0.9, self.rng, coro=coro))
            self.anuncio = ["¡Coro de tres!", 2.0]
            self.juego.camara_lenta(*LENTA_CORO)
            self.juego.recursos.sonidos.reproducir("llegada")
            self.guia.mostrar("coro", "¡Coro de tres! Corta los tres hilos antes de que lleguen juntos", 6,
                              urgente=True)
            return True
        return False

    def _emitir(self, dt):
        for chismoso in self.chismosos:
            if chismoso.puede_susurrar:
                chismoso.temporizador -= dt
                if chismoso.temporizador <= 0:
                    if self._susurrar(chismoso, self._tipo_de_rumor()):
                        self.globos.decir(chismoso, "chismoso", probabilidad=0.25)
                    chismoso.temporizador = self.intervalo * self.rng.uniform(0.75, 1.25)
        for aldeano in self.aldeanos:
            if aldeano.creyente:
                aldeano.temporizador -= dt
                if aldeano.temporizador <= 0:
                    self._susurrar(aldeano)
                    aldeano.temporizador = INTERVALO_CREYENTE * self.rng.uniform(0.8, 1.2)
        if "coro" in self.novedades:
            self.espera_coro -= dt
            if self.espera_coro <= 0:
                self.espera_coro = self.rng.uniform(*ESPERA_CORO) if self._coro() else 1.0

    def _mover_susurros(self, dt):
        for susurro in self.susurros:
            if susurro.actualizar(dt):
                susurro.vivo = False
                destino = susurro.destino
                self.efectos.salpicar(destino.cabeza, 6, ROJO, fuerza=90)
                self.juego.recursos.sonidos.reproducir("voz")
                if destino.escuchar(susurro.fuente):
                    self._nuevo_creyente(destino)
                elif not destino.creyente:   # la gente comenta: así se ve cómo crece la duda
                    dos = len(destino.voces) >= 2
                    self.globos.decir(destino, "voz2" if dos else "voz1", probabilidad=0.9 if dos else 0.35)
        self.susurros = [s for s in self.susurros if s.vivo]

    def _nuevo_creyente(self, aldeano):
        self.stats.creyentes += 1
        self.pintura.agregar_trazo()
        self.efectos.salpicar(aldeano.cabeza, 22, ROJO, fuerza=260)
        self.efectos.sacudir(6)
        self.globos.decir(aldeano, "creyente", importante=True)
        self.efectos.texto(self.juego.superficie_texto("+1 trazo", 20, ROJO),
                           (POS_ETIQUETA[0], POS_ETIQUETA[1] - 26), 1.2)
        self.juego.recursos.sonidos.reproducir("tambor")
        self.juego.congelar(CONGELAR_CREYENTE)
        self.guia.mostrar("circulo", "¡Alguien cree el rumor! Enciérralo en un círculo para calmarlo", 8,
                          urgente=True)

    # --- El pincel ---

    def _cortar(self, segmentos):
        nacidos = []
        for a, b in segmentos:
            for susurro in self.susurros:
                if susurro.vivo and susurro.es_cortado(a, b):
                    susurro.vivo = False
                    self._celebrar_corte(susurro.posicion(), (b[0] - a[0], b[1] - a[1]))
                    if susurro.tipo == "gordo":
                        nacidos += self._dividir(susurro)
                    if susurro.coro is not None:
                        self._voz_del_coro_cortada(susurro)
        self.susurros = [s for s in self.susurros if s.vivo] + nacidos

    def _dividir(self, gordo):
        """Un rumor gordo cortado se parte en dos: callar un rumor a la fuerza a veces lo multiplica."""
        pos = gordo.posicion()
        candidatos = sorted((a for a in self.aldeanos if a is not gordo.destino and a.puede_escuchar(gordo.fuente)),
                            key=lambda a: distancia(pos, a.cabeza))
        self.efectos.salpicar(pos, 10, ROJO, fuerza=160)
        return [Susurro(gordo.fuente, destino, self.velocidad, self.rng, inicio=pos) for destino in candidatos[:2]]

    def _voz_del_coro_cortada(self, susurro):
        self.coros[susurro.coro] += 1
        if self.coros[susurro.coro] == 3:
            x, y = susurro.destino.cabeza
            self.sumar_puntos(PUNTOS_CORO, (x, y - 70), "¡Coro silenciado!", 24, duracion=1.6)
            self.juego.recursos.sonidos.reproducir("tres")

    def _celebrar_corte(self, pos, direccion):
        combo = self.celebrar_combo(PUNTOS_CORTE, pos)
        self.cadena = self.cadena + 1 if self.tiempo - self.ultimo_corte < PAUSA_CADENA else 1
        self.ultimo_corte = self.tiempo
        self.efectos.partir(pos, direccion)
        self.efectos.salpicar(pos, 12, TINTA, direccion=direccion)
        self.juego.recursos.sonidos.reproducir(f"corte{min(self.cadena, 6)}")
        self.juego.congelar(CONGELAR_CORTE)
        if combo == 3:   # triple corte: un instante en cámara lenta
            self.juego.camara_lenta(*LENTA_COMBO)
            self.efectos.sacudir(5)
        self.guia.cumplir("cortar")

    def _calmar(self, trazo):
        """Un círculo de tinta calma a quien encierra: el creyente despierta y el tigre pierde un trazo."""
        poligono = detectar_circulo(trazo)
        if poligono is None:
            return
        calmados = 0
        for persona in self.aldeanos + self.chismosos:
            if not punto_en_poligono(persona.centro, poligono):
                continue
            if isinstance(persona, Chismoso):
                # callarlo otra vez alarga el silencio, pero no vuelve a dar puntos
                mensaje, puntos, frase = "¡Silencio!", 0 if persona.silencio > 0 else PUNTOS_SILENCIO, "silencio"
            elif persona.creyente:
                mensaje, puntos, frase = "¡Despertó!", PUNTOS_DESPERTAR, "despierta"
                self.pintura.quitar_trazo()
                self.stats.calmados += 1
            elif persona.voces:
                mensaje, puntos, frase = "Ya no duda", PUNTOS_CALMAR, "tranquilo"
            else:
                continue
            persona.calmar()
            calmados += 1
            self.globos.decir(persona, frase, importante=True)
            if puntos:
                self.sumar_puntos(puntos, (persona.x, persona.y - 118), mensaje, duracion=1.1)
        if calmados:
            self.juego.recursos.sonidos.reproducir("despertar")
            self.guia.cumplir("circulo")
        if calmados >= 3:   # el proverbio al revés
            x = sum(p[0] for p in poligono) / len(poligono)
            y = min(p[1] for p in poligono) - 30
            self.sumar_puntos(PUNTOS_TRES, (min(ANCHO - 230, max(230, x)), y),
                              "¡Tres personas deshacen un tigre!", 24, duracion=1.8)
            self.juego.recursos.sonidos.reproducir("tres")
            self.juego.camara_lenta(*LENTA_COMBO)

    # --- Ciclo ---

    def _revisar_avisos(self):
        if any(len(a.voces) == 2 for a in self.aldeanos if not a.creyente):
            self.guia.mostrar("duda", "Ojo: con 3 voces distintas, un aldeano cree en el tigre", 6)
        if self.pintura.pintados >= TRAZOS_TIGRE - 2:
            self.guia.mostrar("casi", "¡El tigre está casi completo! Si se completa, despierta", 5, urgente=True)

    def _tension(self):
        """0 = calma. Sube con cada trazo del tigre y en los últimos 15 segundos del tercer día."""
        por_trazos = self.pintura.pintados / (TRAZOS_TIGRE - 1)
        restante = self.duracion_dia - self.reloj_dia
        por_reloj = 0.6 * (1 - restante / 15) if self.ultimo_dia and restante < 15 else 0.0
        return min(1.0, max(por_trazos, por_reloj))

    def _terminar(self, motivo):
        self.final = 2.6
        self.motivo_final = motivo
        self.stats.trazos = self.pintura.pintados
        self.susurros.clear()
        self.efectos.sacudir(8)
        self.juego.recursos.sonidos.reproducir("rugido" if self.pintura.pintados else "despertar")

    def actualizar(self, dt):
        super().actualizar(dt)
        for persona in self.aldeanos + self.chismosos:
            persona.actualizar(dt)
        self.pintura.actualizar(dt)
        self.guia.actualizar(dt)
        self.globos.actualizar(dt)
        if self.anuncio:
            self.anuncio[1] -= dt
            if self.anuncio[1] <= 0:
                self.anuncio = None
        if self.final is not None:
            self.final -= dt
            if self.final <= 0:
                self.siguiente = FaseTigre(self.juego, self.pintura, self.stats)
            return
        if self.noche_entre_dias is not None:   # de noche nadie susurra
            self.noche_entre_dias -= dt
            if self.noche_entre_dias <= 0:
                self.noche_entre_dias = None
                self._empezar_dia(self.dia + 1)
            return
        self.reloj_dia += dt
        pincel = self.juego.pincel
        self._emitir(dt)
        self._cortar(pincel.tomar_segmentos())
        for trazo in pincel.tomar_terminados():
            self._calmar(trazo)
        self._mover_susurros(dt)
        self._revisar_avisos()
        self.latido.actualizar(dt, self._tension())
        if self.pintura.completo:
            self._terminar("¡El tigre está completo! Despierta...")
        elif self.reloj_dia >= self.duracion_dia:
            if not self.ultimo_dia:
                self._anochecer()
            elif self.pintura.pintados:
                self._terminar("Tercera noche... el tigre sale del papel")
            else:
                self._terminar("Tercera noche... y no hay ningún tigre")

    # --- Dibujo ---

    def _oscuridad(self):
        """Transparencia de la noche: atardece durante el día y entre días cae la noche y amanece."""
        if self.noche_entre_dias is None:
            return 70 * (self.reloj_dia / self.duracion_dia) ** 1.5
        avance = 1 - self.noche_entre_dias / PAUSA_ENTRE_DIAS
        return 70 + 100 * avance / 0.4 if avance < 0.4 else 170 * (1 - (avance - 0.4) / 0.6)

    def dibujar(self, sup):
        j = self.juego
        sup.blit(j.papel, (0, 0))
        self.efectos.dibujar_manchas(sup)
        self.pintura.dibujar(sup)
        if self.final is None and self.noche_entre_dias is None:
            dibujar_etiqueta(sup, j, f"tigre {self.pintura.pintados}/{TRAZOS_TIGRE}", POS_ETIQUETA)
        for susurro in self.susurros:
            susurro.dibujar_hilo(sup)
        for persona in sorted(self.aldeanos + self.chismosos, key=lambda p: p.y):
            persona.dibujar(sup, self.tiempo)
        for susurro in self.susurros:
            susurro.dibujar_ficha(sup, self.tiempo, j.recursos.imagen_escalada("hu", susurro.alto_glifo))
        self.efectos.dibujar(sup)
        self.noche.set_alpha(int(self._oscuridad()))
        sup.blit(self.noche, (0, 0))
        if self.noche_entre_dias is not None:
            self._dibujar_tarjeta(sup)
        self.globos.dibujar(sup)
        self._dibujar_hud(sup)

    def _dibujar_tarjeta(self, sup):
        """La noche entre dos días: luna y la tarjeta del día que viene."""
        j = self.juego
        avance = 1 - self.noche_entre_dias / PAUSA_ENTRE_DIAS
        visible = min(1.0, avance * 4, (1 - avance) * 4)
        pygame.draw.circle(sup, mezclar(NOCHE, PAPEL, 0.8 * visible), (812, 92), 24)
        nombre, lema = DIAS[self.dia + 1][:2]
        j.texto(sup, f"{nombre} · {lema}", (ANCHO // 2, 205), 44, mezclar(NOCHE, PAPEL, visible))
        j.texto(sup, "La gente durmió y olvidó sus dudas... pero quien cree, sigue creyendo.",
                (ANCHO // 2, 258), 19, mezclar(NOCHE, PAPEL, 0.85 * visible))
        j.texto(sup, f"Llegan: {self._novedades_de(self.dia + 1)}", (ANCHO // 2, 292), 21,
                mezclar(NOCHE, ROJO_SUAVE, visible))

    def _dibujar_hud(self, sup):
        j = self.juego
        dibujar_sello(sup, j, (18, 14), 52)
        nombre, lema = DIAS[self.dia][:2]
        j.texto(sup, f"{nombre} de {len(DIAS)} · {lema}", (82, 18), 18, TINTA_MEDIA, "topleft")
        if self.noche_entre_dias is not None:
            j.texto(sup, "Es de noche...", (82, 40), 24, TINTA, "topleft")
        else:
            restante = max(0, math.ceil(self.duracion_dia - self.reloj_dia))
            j.texto(sup, f"Anochece en {restante // 60}:{restante % 60:02d}", (82, 40), 24, TINTA, "topleft")
        dibujar_tinta(sup, j, j.pincel.tinta, ANCHO - 162, 24)
        self.marcador.dibujar(sup, j, (ANCHO - 22, 44))
        if self.anuncio and self.noche_entre_dias is None:
            j.texto(sup, self.anuncio[0], (ANCHO // 2, 26), 24, ROJO)
        if self.final is not None:
            color = ROJO if self.pintura.pintados else TINTA
            dibujar_aviso(sup, j, self.motivo_final, y=ALTO // 2 - 10, tamano=30, color=color)
        elif self.guia.mensaje and self.noche_entre_dias is None:
            dibujar_aviso(sup, j, self.guia.mensaje)
