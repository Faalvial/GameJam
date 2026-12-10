# Tinta de Tigre

Videojuego en PyGame sobre el proverbio chino **«Tres personas hacen un tigre»** (三人成虎):
si una persona dice que hay un tigre en el mercado, nadie le cree; si lo dicen dos, la gente duda;
si lo dicen tres, el tigre existe.

Todo el juego está pintado con tinta china sobre papel de arroz. Hay un solo color de acento, con una
regla de arte: **el rojo es la mentira**.

## Cómo se juega

**Fase 1 · El mercado (tres días de 45 s).** Los chismosos, de negro y con abanico rojo, lanzan susurros (虎)
que viajan por hilos rojos. Cada aldeano tiene ○○○ sobre la cabeza y cada susurro de una persona distinta llena
uno. Con 3 voces, el aldeano cree el rumor: se le marcan rayas de tigre, empieza a contagiar a otros y el tigre
del cielo gana un trazo. Las voces se olvidan si no se repiten. La gente comenta lo que oye
(«¿Un tigre?», «Ya van dos...», «¡Yo también lo vi!») y un tambor late cada vez más rápido a medida que
el tigre toma forma.

Cada noche la gente olvida sus dudas, pero quien cree sigue creyendo, y el día siguiente trae novedades:

| Día | Chismosos | Novedades |
|---|---|---|
| 1 · El rumor nace | 2 | — |
| 2 · El rumor corre | 3 | Rumores veloces (chicos y rápidos) y **coros de tres**: tres voces a la vez sobre la misma persona |
| 3 · El rumor ruge | 4 | Rumores gordos: al cortarlos se dividen en dos |

**Fase 2 · El tigre.** Al tercer anochecer, o antes si se completan sus 9 trazos, el tigre sale del papel con
los trazos que dejaste pintar. Mientras más trazos le borras, más trucos usa:

- **Salto:** apunta a tu pincel y salta. Si lo esquivas, queda aturdido al aterrizar.
- **Rugido:** suelta tres ecos (虎) que persiguen al pincel. Si cortas los tres, le devuelves el rugido y
  queda aturdido; si uno te toca, pierdes una vida.
- **Inmersión** (con 6 trazos o menos): se hunde en el papel y su mancha te persigue; al salir, golpea
  donde está la mancha.
- **Furia** (con 3 trazos o menos): se tiñe de rojo y se vuelve más rápido.

Mientras está aturdido puedes borrarle hasta 2 trazos. El último no se corta: hay que encerrarlo en un
**ensō** (el círculo zen de la tinta china). Entonces el tigre se deshace en tinta y amanece.

- **Victoria:** borrar todos los trazos del tigre.
- **Derrota:** perder las 3 vidas (sellos rojos).
- Si no dejas pasar ningún rumor, del papel sale un gatito... y los chismosos lanzan oleadas de rumores para
  convertirlo en tigre. Si tres lo alcanzan, lo logran.

Una partida dura entre 2 y 3 minutos.

## Puntos y récord

| Jugada | Puntos |
|---|---|
| Cortar un susurro o un eco | 10 (eco: 15) × el combo del tajo: el 2.º corte del mismo tajo vale el doble, el 3.º el triple... |
| Calmar a alguien que dudaba / callar a un chismoso / despertar a un creyente | 10 / 20 / 50 |
| Encerrar a tres personas en un mismo círculo: «¡Tres personas deshacen un tigre!» | 100 |
| Cortar las tres voces de un coro | 100 |
| Devolverle el rugido al tigre / borrar un trazo / rematarlo con el ensō | 60 / 40 / 140 |
| Cada vida que queda al ganar | 150 |
| Que nadie crea el rumor | 500 |

El mejor puntaje se guarda en `record.json`, junto al juego, y aparece en la pantalla de título.

## Controles

| Acción | Control |
|---|---|
| Cortar un susurro | Arrastrar el mouse sobre la ficha roja o sobre el hilo que le falta recorrer |
| Calmar a alguien | Dibujar un círculo a su alrededor: el creyente despierta (el tigre pierde un trazo), quien duda se tranquiliza y el chismoso se calla 4 s |
| Volver al título | Esc |

El pincel tiene tinta limitada (barra arriba a la derecha) y se recarga cuando lo levantas.

## Ejecutar

```
pip install -r requirements.txt
python main.py
```

## Versión web (itch.io)

El bucle principal es asíncrono (`asyncio`) para que el mismo código funcione en el navegador con
[pygbag](https://pypi.org/project/pygbag/). La versión web todavía no se ha probado.

```
pip install pygbag
pygbag .            # prueba local en http://localhost:8000
pygbag --archive .  # genera build/web.zip para subir a itch.io como juego HTML5
```

## Estructura del código

| Archivo | Contenido |
|---|---|
| `main.py` | Punto de entrada: crea la ventana y corre el bucle asíncrono |
| `juego/config.py` | Constantes: pantalla, paleta, balance y puntos |
| `juego/motor.py` | `Juego` (eventos, escena actual, dibujo, pausa de impacto y cámara lenta) y `Recursos` (fuentes, imágenes, sonidos) |
| `juego/escenas.py` | `Escena` base, `Fase` (base de las fases jugables: efectos, puntos y latido), título, resultado y `Estadisticas` |
| `juego/fase_mercado.py` | Fase 1: los tres días, chismosos, susurros (normales, veloces y gordos), coros, cortes y círculos |
| `juego/fase_tigre.py` | Fase 2: pelea contra el tigre (ecos, furia y ensō) y la defensa del gatito |
| `juego/personajes.py` | `Aldeano` (regla de las 3 voces) y `Chismoso` |
| `juego/susurro.py` | `Susurro`: viaja por una curva de Bézier entre dos personas |
| `juego/eco.py` | `Eco`: ficha que persigue al pincel con un giro limitado |
| `juego/globos.py` | `Globos`: lo que dice la gente según cuántas voces escuchó |
| `juego/pincel.py` | `Pincel`: entrada del mouse, tinta y trazos |
| `juego/tigre.py` | Trazos del tigre, `PinturaTigre` y `JefeTigre` (máquina de estados: acecho, salto, rugido, inmersión, aturdido) |
| `juego/efectos.py` | Salpicaduras, fichas partidas, trazos que se deshacen, textos flotantes y sacudida de cámara |
| `juego/puntaje.py` | Textos de combo y `Record` (mejor puntaje guardado en JSON) |
| `juego/sonido.py` | Sonidos sintetizados por código (cuerda pulsada Karplus-Strong, tambor, gong, ruido filtrado) y `Latido` |
| `juego/hud.py` | Interfaz, `Marcador` de puntos y `Guia` (enseña a jugar con avisos en el momento justo) |
| `juego/utilidades.py` | Geometría y dibujo de pinceladas |
| `herramientas/generar_imagenes.py` | Genera el sello 三人成虎, el carácter 虎 y el título (se ejecuta una vez) |
| `assets/` | Imágenes generadas y la fuente DejaVu Serif (licencia libre, ver `assets/fuentes`) |

## Conceptos de computación gráfica que usa

- **Curvas de Bézier** cuadráticas y cúbicas: los hilos de los susurros y cada trazo del tigre.
- **Transformaciones 2D:** el tigre se define en coordenadas locales y se lleva a pantalla con escala,
  traslación y reflexión (espejo); al agacharse se aplica una escala no uniforme.
- **Rasterización de polígonos:** cada pincelada es un polígono de grosor variable construido con las
  normales de la línea; las fichas cortadas son medialunas generadas en coordenadas polares que giran
  mientras caen.
- **Mezcla alfa:** el papel, las montañas en aguada, los globos de diálogo y el ciclo de día y noche entre
  los tres días (y el amanecer al vencer al tigre).
- **Geometría para colisiones:** intersección de segmentos (cortes), distancia punto-segmento,
  punto en polígono (círculos) y ángulo acumulado para reconocer el gesto de círculo.
- **Animación con escala de tiempo:** pausas de impacto y cámara lenta que frenan el mundo pero no el pincel.
- **Vectores:** los ecos persiguen al pincel girando su dirección con un límite por segundo.
