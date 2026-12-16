# Requerimiento · La cámara recentra al monstruo del mal cuando se pierde en la cara oscura

> **Estado (diciembre de 2026): implementado** (motor v167, comun v111, fase 45 v7) con las propuestas de la sección 6: D1 = A (la sala va con la cámara), D2 = se queda y vuelve a `CAM_DIR` en una ronda nueva o al salir del juego, D3 = solo longitud, D5 = la cara de atrás, D6 = los valores propuestos. **D4, distinto de lo propuesto:** `Siguemal` sigue siendo un interruptor (cambiar de tipo un parámetro que ya existe en el .toe es arriesgado); el nuevo interruptor `Recentra` (encendido) manda en el juego, y `Siguemal` sigue valiendo fuera de él.
>
> **Cambio del motor v178 (comun v116, fase 22 v3, fase 45 v8), a petición de la sala:** con `Mapeosala` = pantalla (por defecto) la sala es lo que se ve en la pantalla y no gira con el mundo (ni con `Tilt` ni con `Balanceo`), así que al acabar un recentrado la gente casi no cambia de sitio en el planeta. El disparo ya no es «más de `Recentraang` grados durante `Recentraespera` s»: la cámara recentra **en cuanto el monstruo llega a un borde de la sala** (a menos de `Recentraborde`, 0,12, del borde del cuadrado, o fuera de él; `Recentraespera` pasa a 0 s) y lo sigue en latitud y longitud (la latitud, como mucho 50°) hasta tenerlo a menos de `Recentracentro`; ahí se para. Con `Mapeosala` = latlon todo sigue como en el motor v167. Además, cada movimiento de un monstruo dura 16 pasos de juego (`Pasomonstruo` y `Pasogrande` 64 semicorcheas).
>
> Lo que sigue es la propuesta tal como se revisó.

*Basado en `motor v166` y la rama `feature/multi-td-proyect` a 13 de diciembre de 2026.*

---

## 1. El problema

En modo juego, Trumpzilla (o NefanyaMuto) se queda a veces en la **cara oscura** del planeta: la que no mira a la cámara. El planeta sigue girando, el monstruo sigue devorando, y el público no lo ve ni lo puede alcanzar. La partida se para.

## 2. Lo que hay hoy (motor v163, `Siguemal`)

| Pieza | Qué hace | Dónde |
|---|---|---|
| `celdas_monstruo_mal()` | la celda del monstruo del mal desde que aparece hasta que muere | `estratos_motor.py:25818` |
| `foco_objetivo()` | con `Siguemal` encendido, la dirección hacia el monstruo, **cada fotograma**, como mucho `Siguemalmax` (90°) lejos de `CAM_DIR` | `estratos_motor.py:25832` |
| `_dir_foco()` | la cámara llega con suavidad (`FOCO_SUAVE` = 1,6 s) | `estratos_motor.py:25861` |
| el foco de una demo | manda sobre `Siguemal` | `foco_camara()`, `estratos_motor.py:25800` |
| la sala → las celdas | la sala se proyecta alrededor de `Loncentral` = la cara que mira a **`CAM_DIR`** (solo depende del giro del planeta, **no** de hacia dónde mire la cámara) | `lon_central()`, `estratos_motor.py:23973`; `cara_visible()`, `:18367` |

Dos problemas con lo de hoy:

1. **Persigue sin parar.** La cámara gira cada fotograma para tener delante al monstruo: no hay imagen quieta; y con el tope de 90° no llega cuando está detrás del todo.
2. **La cámara y la sala no van juntas.** Si la cámara mira al monstruo, la sala sigue jugando en la cara de `CAM_DIR`: se ve al monstruo, pero el público pisa otras celdas.

## 3. Lo que se pide

Una cámara de juego **con dos estados** (histéresis), que sustituye a la persecución continua en modo juego:

```
            el monstruo entra en la cara oscura
 QUIETA  ───────────────────────────────────────▶  RECENTRA
   ▲                                                  │
   └──────────── el monstruo, centrado ───────────────┘
```

- **QUIETA** (por defecto). La cámara no se mueve: mira a una dirección fija en el mundo. El planeta sigue girando con su ritmo, así que el monstruo se desplaza por la imagen con lo demás, como en cualquier momento sin `Siguemal`.
- **RECENTRA**. Se activa cuando el monstruo **se pierde en la cara oscura**. La cámara gira alrededor del planeta (la distancia no cambia; la misma suavidad que el foco de las demos) hasta tenerlo **en el centro**. Al centrarlo, vuelve a QUIETA y **se queda en esa nueva dirección**: no vuelve a `CAM_DIR` ni le sigue.
- Si el planeta vuelve a llevárselo a la cara oscura, se repite.

### 3.1 Definiciones

| Término | Propuesta | Parámetro |
|---|---|---|
| **cara oscura** | el monstruo está a más de `Recentraang` grados de la dirección de la cámara (ángulo entre la normal de su celda, girada con el planeta, y la dirección de la cámara). Por defecto **70°**: aún se ve en el borde, pero ya no se juega | `Recentraang` |
| **tiempo de gracia** | tiene que estar ahí `Recentraespera` s seguidos (por defecto **1,5 s**) para no saltar por un paso suelto en el borde | `Recentraespera` |
| **centrado** | a menos de `Recentracentro` grados (por defecto **5°**) del centro de la imagen | `Recentracentro` |
| **velocidad** | la de `FOCO_SUAVE`; con un tope de grados por segundo para que un recentrado de 180° no maree | `Recentravel` |

Durante RECENTRA el objetivo se recalcula cada fotograma (el planeta gira mientras la cámara llega); en QUIETA no.

### 3.2 Cuándo vale

- Solo con **Modojuego** y el monstruo del mal en escena (desde que aparece hasta que muere: `celdas_monstruo_mal`).
- Una demo de la sala con foco (`foco_camara`) **manda** sobre esto, como hoy.
- Fuera del juego, la cámara se comporta exactamente como ahora.
- Cuando el monstruo muere o acaba la ronda: **[DECIDIR D2]**.

## 4. Lo importante: ¿la sala va con la cámara? **[DECIDIR D1]**

Hoy la sala cae siempre en la cara de `CAM_DIR`. Si la cámara recentra pero la sala no, el público **ve** al monstruo pero **sigue sin poder tocarlo**: el juego sigue roto. Opciones:

| | Qué | Pros | Contras |
|---|---|---|---|
| **A** (recomendada) | `Loncentral` (y la latitud de la sala) siguen a la dirección de la cámara: la sala siempre cae en la cara que se ve | arregla la jugabilidad de verdad; lo que se ve es lo que se pisa | cada recentrado «mueve el suelo» del público: lo que tenían debajo se va. Toca `lon_central`, el mapeo de casillas, `cara_visible`, el radar y la proyección |
| **B** | solo se mueve la cámara | cambio pequeño, solo en `camera_state` | se ve pero no se alcanza: no arregla el problema |
| **C** | en lugar de mover la cámara, **se gira el planeta** (se adelanta el giro) hasta traer al monstruo a la cara de siempre | cámara y sala no cambian; la imagen siempre es «la de siempre» | un acelerón del planeta que se nota; toca el ritmo (`_ritmo().rotation`), del que dependen otras cosas (sincronía, noche) |

Con **A**, en lat/lon la cámara solo se mueve en longitud (alrededor del eje), o también en latitud: **[DECIDIR D3]**. Propuesta: solo longitud, para que la sala no se tuerza ni se acerque a los polos.

## 5. Qué se tocaría (si se elige A)

| Archivo | Cambio |
|---|---|
| `estratos_motor.py` | estado de la cámara de juego (`QUIETA`/`RECENTRA`, dirección fija, contador de gracia) en `_CACHE`; `foco_objetivo` / `_dir_foco` con la histéresis; `lon_central` sumando la longitud de la cámara; `cam_reset` lo limpia; una línea en la leyenda (`CAMARA quieta / recentra 42°`) |
| `estratos_comun.py` | parámetros `Recentra` (toggle), `Recentraang`, `Recentraespera`, `Recentracentro`, `Recentravel` en la página Cámara; qué pasa con `Siguemal` / `Siguemalmax` **[DECIDIR D4]** |
| fase nueva (`fase46_recentra.py`) o versión de la 45 | montaje y pruebas: (1) quieta no se mueve con el monstruo a 30°; (2) a 80° durante menos de la gracia, no recentra; (3) pasada la gracia, recentra y acaba centrado (< 5°); (4) ya centrado, la cámara no se mueve aunque el monstruo se desplace; (5) vuelve a recentrar al perderlo otra vez; (6) con foco de demo, manda la demo; (7) sin Modojuego, nada cambia; (8) con A, la casilla de la sala bajo la cámara es la celda del centro |
| `docs/HISTORIAL_MOTOR.md` | la entrada de la versión |
| `proyector.py`, `radar_camara.py` | revisar que la máscara y el radar sigan a `Loncentral` (solo con A) |

## 6. Decisiones

| # | Pregunta | Propuesta |
|---|---|---|
| **D1** | ¿La sala (las celdas que pisa el público) sigue a la cámara (A), solo se mueve la cámara (B), o se gira el planeta (C)? | **A** |
| **D2** | Al morir el monstruo o acabar la ronda, ¿la cámara se queda donde está o vuelve despacio a `CAM_DIR`? | se queda; vuelve a `CAM_DIR` solo al empezar una ronda nueva |
| **D3** | ¿Recentra solo en longitud o también en latitud? | solo longitud |
| **D4** | ¿`Siguemal` (persecución continua) desaparece, queda como alternativa, o se convierte en este modo? | `Siguemal` pasa a ser un menú: `no` / `persigue` (lo de hoy) / `recentra` (por defecto en juego) |
| **D5** | «Cara oscura»: ¿es la cara de atrás (no mira a la cámara), como se propone, o la parte en sombra de la luz principal? | la de atrás, a más de 70° |
| **D6** | Valores por defecto: 70°, 1,5 s, 5°, velocidad de `FOCO_SUAVE` | estos |
