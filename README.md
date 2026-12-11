# Tinta de Tigre

Videojuego en PyGame sobre el proverbio chino **«Tres personas hacen un tigre»** (三人成虎):
si una persona dice que hay un tigre en el mercado, nadie le cree; si lo dicen dos, la gente duda;
si lo dicen tres, el tigre existe.

Todo el juego está pintado con tinta china sobre papel de arroz. Hay un solo color de acento, con una
regla de arte: **el rojo es la mentira**.

Game jam del curso de Computación Gráfica (UNI) · Farid Alonzo Villanueva Alzamora

## Demo

| | Enlace |
|---|---|
| Video de una partida | https://drive.google.com/file/d/1BrOWNqRsD-BxX12GklDc0CwK5BXXJPMH/view?usp=drivesdk |
| Jugar en el navegador (itch.io) | https://faalvial.itch.io/tinta-de-tigre |
| Presentación (PDF) | https://drive.google.com/file/d/1U03h4_frf7XZBXOvBs52LNg5GgRUtJ0Q/view?usp=drivesdk |
| Carpeta con la presentación y el video | https://drive.google.com/drive/folders/1LMqM_0bl0qT6CoLR-BHj1k8Z6UcH_8c- |
| Código | https://github.com/Faalvial/GameJam |

## Cómo se juega

**Fase 1 · El mercado (tres días de 45 s).** Los chismosos, de negro y con abanico rojo, lanzan susurros (虎)
que viajan por hilos rojos. Cada aldeano tiene ○○○ sobre la cabeza y cada susurro de una persona distinta llena
uno. Con 3 voces, el aldeano cree el rumor: se le marcan rayas de tigre, empieza a contagiar a otros y el tigre
del cielo gana un trazo. Las voces se olvidan si no se repiten. La gente comenta lo que oye
(«¿Un tigre?», «Ya van dos...», «¡Yo también lo vi!») y un tambor late cada vez más rápido a medida que
el tigre toma forma.

Cada noche la gente olvida sus dudas, pero quien cree sigue creyendo. Cada día es más difícil que el anterior:

| Día | Chismosos | Qué aparece ese día |
|---|---|---|
| 1 · El rumor nace | 2 | — |
| 2 · El rumor corre | 3 | Rumores veloces (chicos y rápidos) y **coros de tres**: tres voces a la vez sobre la misma persona |
| 3 · El rumor ruge | 4 | Rumores gordos: al cortarlos se dividen en dos (siguen los veloces y los coros) |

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

- **Victoria:** borrar todos los trazos del tigre, o defender al gatito (abajo).
- **Derrota:** perder las 3 vidas (sellos rojos), o que amanezca con el tigre en pie: a los 4:45 de partida
  el rumor gana (la cuenta regresiva «Amanece en» está arriba a la izquierda).
- **El gatito:** si al tercer anochecer el tigre no tiene ningún trazo (no dejaste que nadie creyera, o
  despertaste a todos los que creyeron), del papel sale un gatito... y los chismosos lanzan tres oleadas de
  rumores para convertirlo en tigre. Si sobrevive a las tres, ganas; si tres rumores lo alcanzan, se vuelve
  tigre y hay que pelear contra él.

Una partida suele durar entre 1:30 y 3 minutos (si no se hace nada, el tigre gana en menos de 1:30) y nunca
pasa de 4:45 (la consigna pide 5 como máximo). Se mide en tiempo real: las pausas de impacto y la cámara
lenta no la alargan.

## Puntos y récord

| Jugada | Puntos |
|---|---|
| Cortar un susurro o un eco | 10 (eco: 15) × el combo del tajo: el 2.º corte del mismo tajo vale el doble, el 3.º el triple... |
| Calmar a alguien que dudaba / callar a un chismoso / despertar a un creyente | 10 / 20 / 50 |
| Encerrar a tres personas en un mismo círculo: «¡Tres personas deshacen un tigre!» | 100 |
| Cortar las tres voces de un coro | 100 |
| Devolverle el rugido al tigre / borrar un trazo / rematarlo con el ensō | 60 / 40 / 140 |
| Cada vida que queda al ganar | 150 |
| Defender al gatito de las tres oleadas | 500 |

En la versión de escritorio, el mejor puntaje se guarda en `record.json`, junto al juego, y aparece en la
pantalla de título.

## Controles

| Acción | Control |
|---|---|
| Cortar un susurro | Arrastrar el mouse sobre la ficha roja o sobre el hilo que le falta recorrer |
| Calmar a alguien | Dibujar un círculo a su alrededor: el creyente despierta (el tigre pierde un trazo), quien duda se tranquiliza y el chismoso se calla 4 s |
| Volver al título | Esc |
| Pantalla completa | F11 en la versión de escritorio; en itch.io, el botón de pantalla completa bajo el juego |

El pincel tiene tinta limitada (barra arriba a la derecha) y se recarga cuando lo levantas.

## Ejecutar

```
pip install -r requirements.txt
python main.py
```

## Pruebas

```
python herramientas/prueba_matrices.py   # comprueba las matrices, su composición e inversa, y el corte con M⁻¹
python herramientas/prueba_partida.py    # juega 5 partidas simuladas sin ventana y revisa que terminen antes de los 5 min
```

## Versión web (itch.io)

El juego está publicado en https://faalvial.itch.io/tinta-de-tigre. El bucle principal es asíncrono
(`asyncio`) para que el mismo código funcione en el navegador con [pygbag](https://pypi.org/project/pygbag/).
La primera carga tarda unos segundos, porque el navegador descarga Python; después hay que hacer clic para
empezar, y ese clic también habilita el sonido.

```
pip install pygbag
pygbag .            # prueba local en http://localhost:8000
pygbag --archive .  # genera build/web.zip para subir a itch.io como juego HTML5 (960×540)
```

Conviene generarlo desde una copia limpia del repositorio, para que no se empaquete un `record.json` local.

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
| `juego/tigre.py` | Trazos del tigre, su matriz de modelo, `PinturaTigre` y `JefeTigre` (máquina de estados: acecho, salto, rugido, inmersión, aturdido) |
| `juego/matrices.py` | Matrices homogéneas 3×3: traslación, escalado, rotación, composición, inversa y aplicación a puntos |
| `juego/efectos.py` | Salpicaduras, fichas partidas, trazos que se deshacen, textos flotantes y sacudida de cámara |
| `juego/puntaje.py` | Textos de combo y `Record` (mejor puntaje guardado en JSON) |
| `juego/sonido.py` | Sonidos sintetizados por código (cuerda pulsada Karplus-Strong, tambor, gong, ruido filtrado) y `Latido` |
| `juego/hud.py` | Interfaz, `Marcador` de puntos y `Guia` (enseña a jugar con avisos en el momento justo) |
| `juego/utilidades.py` | Geometría y dibujo de pinceladas |
| `herramientas/generar_imagenes.py` | Genera el sello 三人成虎, el carácter 虎 y el título (se ejecuta una vez) |
| `herramientas/prueba_matrices.py` | Pruebas de las matrices y del corte con la matriz inversa |
| `herramientas/prueba_partida.py` | Juega partidas simuladas sin ventana y revisa que terminen antes de 5 minutos |
| `assets/` | Imágenes generadas y la fuente DejaVu Serif (licencia libre, ver `assets/fuentes`) |

## Lo que usamos del curso de Computación Gráfica

| Tema del curso | Dónde está en el juego |
|---|---|
| **Transformación de modelo** (coordenadas locales → pantalla) | `tigre.py` → `matriz_local_a_pantalla()`: el tigre se define una sola vez en coordenadas locales y se dibuja con M = T(centro) · R(inclinación) · S(sx, sy) · T(−centro local) |
| **Coordenadas homogéneas y composición** | `matrices.py`: matrices 3×3 de traslación, escalado y rotación; `componer(A, B, C)` = A·B·C, y el orden importa (T·R ≠ R·T) |
| **Escalado, reflexión y escala no uniforme** | El espejo es una escala −1 en x; el tigre se agacha y se hunde en el papel con una escala no uniforme en y |
| **Rotación** | El tigre sale del salto con la nariz arriba y cae con la nariz abajo; cada mitad de un rumor cortado gira con su propia matriz T·R·S (`efectos.py`) |
| **Transformación inversa** | `JefeTigre.cortar()`: el tajo se lleva al espacio local del tigre con M⁻¹ en vez de llevar todos sus trazos a la pantalla (`herramientas/prueba_matrices.py` comprueba que da lo mismo) |
| **Primitivas** | Puntos (`circle`), líneas, polilíneas abiertas y cerradas (`aalines`) y polígonos; las curvas se aproximan con segmentos, como las superficies con triángulos |
| **Normales** | `utilidades.py` → `dibujar_trazo()`: cada pincelada es un polígono que se arma desplazando los vértices sobre su normal (−dy, dx). Se calculan después de transformar, así que la escala no uniforme no las deforma y no hace falta la matriz normal (M⁻¹)ᵀ |
| **Doble búfer** | Cada escena se dibuja en un lienzo fuera de pantalla y `pygame.display.flip()` lo muestra de una sola vez (`motor.py`, `main.py`) |
| **Viewport** | La ventana usa `pygame.SCALED`: el juego dibuja en 960×540 lógicos y pygame lo lleva al tamaño real de la ventana o de la pantalla completa (F11) |
| **Mezcla alfa (blending)** | Capa de noche con transparencia, montañas en aguada, globos y textos que se desvanecen; `mezclar()` usa la misma ecuación de mezcla: α·origen + (1 − α)·destino |
| **Superficies ocultas** | En 2D usamos el algoritmo del pintor en vez de un z-buffer: los aldeanos se ordenan por su `y` y todo se dibuja por capas, de atrás hacia adelante |
| **Relleno de polígonos** | pygame rasteriza los polígonos; `punto_en_poligono()` usa la regla par-impar, la misma idea del relleno por líneas de barrido, para saber a quién encierra un círculo |
| **PyGame y programación orientada a objetos** | Escenas (título → mercado → tigre → resultado), herencia `Chismoso(Aldeano)`, colisiones, vidas, puntaje y récord, y bucle `async` para publicar en la web con pygbag |

### Además (fuera del temario)

- **Curvas de Bézier** cuadráticas y cúbicas: los hilos de los susurros y cada trazo del tigre.
- **Suavizado de Chaikin** para el trazo del mouse y **reconocimiento del gesto de círculo** por ángulo acumulado.
- **Geometría para colisiones:** intersección de segmentos (cortes) y distancia punto-segmento.
- **Animación con escala de tiempo:** pausas de impacto y cámara lenta que frenan el mundo pero no el pincel.
- **Vectores:** los ecos persiguen al pincel girando su dirección con un límite por segundo.
- **Sonido sintetizado por código** (cuerda pulsada Karplus-Strong, tambor y gong), sin archivos de audio.
