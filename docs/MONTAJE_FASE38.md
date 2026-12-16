# Estratos · Montaje
## Fase 38: Trumpzilla, el monstruo en sprite con emociones

*Continúa `MONTAJE_FASES_32_37.md`. La fase 33 dejó el monstruo provisional (una esfera con dos ojos) en su propio COMP, «para cambiarlo por un sprite tipo arcade de 8 bits sin tocar la lógica». Esta fase lo hace: el monstruo es **Trumpzilla**, un sprite con diez caras que cambian con lo que le pasa en la partida. La lógica del juego no cambia (lo comprueba la autoprueba: la misma partida da el mismo resultado con la fase 37 y con la 38).*

| Fase | Script | Qué hace | Motor | Comun |
|---|---|---|---|---|
| 38 | `fase38_trumpzilla.py` | El monstruo en sprite: atlas de emociones, sombra, volteo, animaciones | v112 | v83 |
| 38 v6 | | Los sonidos suenan aunque `Carpetasontrump` no se evalúe; queda en modo constante | v179 | |
| 38 v7 | | Delay y reverb en los sonidos (`son_trump_fx`) | v180 | v117 |

```python
exec(open('src/fase38_trumpzilla.py').read())
```

**Antes de lanzarla:** copia la carpeta `sprites/` del repositorio dentro de la carpeta de los scripts (`sprites/trumpzilla_emociones.png`). Si falta, el informe dice `FALLO trumpzilla_atlas: no encuentro ...`.

---

## El atlas

`sprites/trumpzilla_emociones.png`: 768 × 768, 4 × 3 celdas de 192 × 256, con fondo transparente y recorte duro (el shader descarta por alfa). Las caras van de arriba a la izquierda en el orden de `EMOCIONES_MON` del motor:

| # | Cara | Sale de |
|---|---|---|
| 0 | serio | la figura seria, con el ceño fruncido |
| 1 | enfado | la figura que ruge con los puños cerrados |
| 2 | furia | la cara roja (fila de cuatro, b) |
| 3 | rie | fila de cuatro, a |
| 4 | carcajada | llora de risa (fila b) |
| 5 | susto | fila b |
| 6 | mueca | fila b |
| 7 | llora | fila a |
| 8 | panico | llora asustado (fila a) |
| 9 | calma | fila a |

Todas miran a la izquierda de la imagen, con los pies abajo y centrados, a la misma altura. `sprites/trumpzilla_emociones_lamina.png` es la hoja de prueba con los nombres.

**Rehacerlo.** `sprites/hacer_atlas_trumpzilla.py` (fuera de TouchDesigner, con Pillow, NumPy y SciPy) quita el fondo de cuadros pintado de los JPG, separa las cuatro figuras de cada fila por el contorno de la vecina y les pone debajo la espalda (espinas y cola) de la figura seria, porque en las filas la cola queda tapada por la vecina o cortada por el borde:

```
python3 sprites/hacer_atlas_trumpzilla.py enfado.jpg cuatro_a.jpg cuatro_b.jpg serio.jpg
```

Para añadir caras: más celdas en `COLS × FILAS`, el nombre en `EMOCIONES` del script y en `EMOCIONES_MON` del motor (mismo orden), y su regla en `emocion_mon`.

---

## Qué hace

- **El sprite.** Una lámina de pie sobre la celda del monstruo, con los pies en el suelo, que mira siempre a la cámara. Su «arriba» es el de la pantalla, inclinado hacia la vertical del planeta como mucho `Inclinasprite` grados (30): así no se tumba en el borde del globo ni queda boca abajo en el hemisferio sur. Con la cámara rasante la vertical del planeta ya es la de la pantalla. Lleva una sombra redonda en el suelo, sigue el giro del planeta, avanza entre celdas como el monstruo y **se voltea hacia donde camina**. Mide `Altosprite` celdas por `tam` (crece con lo que devora); el ancho, 3/4 del alto.
- **La luz (v2).** Lo iluminan las mismas luces que la piel del planeta (`luz_principal`, `luz_relleno`, `luz_destello` y el ambiente, con las expresiones de `mat_piel_mineral`): se ve con la luz de Stratos y se apaga con la noche. La luz envuelve un poco para que de lado no quede negro. `Brillosprite` lo ajusta. En la v1 iba sin luz y, junto al planeta iluminado, salía casi blanco.
- **Las emociones.** Salen del estado del monstruo; vale la primera de la lista:

| Situación | Cara | Animación |
|---|---|---|
| Se ahoga (muere) | panico | se hunde 2 s y desaparece |
| Petrificado (estatuas, fase 37) | calma | gris piedra, quieto |
| Aturdido (relámpago, fase 37) | mueca | se tambalea y parpadea |
| Cae en una zanja, y 1,5 s después | susto | tiembla |
| Su zanja tiene agua | panico | tiembla |
| En una zanja | llora | respira |
| Pisotón (fase 37) | llora | tiembla |
| Acorralado (cerco, fase 37) | panico | tiembla |
| Devora, y 1,2 s después de tragar | rie (carcajada si es grande) | mastica |
| Aparece | serio | respira |
| Busca y anda | enfado (furia si es grande) | bambolea |
| Quieto | serio (furia si es grande) | respira |

- **El render.** Las geometrías del juego (`marcas`, `brotes_mal`, `tocon`, `monstruo`, `agua_juego`) no estaban en la lista del Render TOP y **no se dibujaban**. Desde comun v83 están, y `trumpzilla` con ellas.
- **La leyenda.** La línea `MONSTRUO` termina con la cara: `MONSTRUO #3  busca  celda 40 -> 52  tam 0.62  acum 5/8  x2   cara enfado`.

### Operadores nuevos (en /project1/FASE1)

| Operador | Tipo | Qué es |
|---|---|---|
| `trumpzilla`, `i_trumpzilla` | Geometry COMP + Script CHOP | Una lámina (Rectangle SOP 1 × 1) instanciada: la sombra y el sprite |
| `mat_sprite` | GLSL MAT | `sprite_vertex` y `sprite_pixel`; sampler `sAtlas`; uniformes `uSprite` (reloj `sprite_t` de `frame_u`, `Pixelsprite`, columnas y filas) `uSpriteInc` (`Inclinasprite`, `Brillosprite`) y las luces de la piel (`uLuz0` a `uLuz2Col`, `uAmbiente`). Blending One / One Minus Source Alpha, escribe profundidad, sin culling |
| `trumpzilla_atlas` | Movie File In TOP | `sprites/trumpzilla_emociones.png` |
| `sprite_vertex`, `sprite_pixel` | Text DAT | Los shaders |
| `son_trump`, `son_trump_out` | Audio File In CHOP, Audio Device Out CHOP | (v4) Los sonidos de Trumpzilla |
| `son_trump_fx`, `son_trump_fx_callbacks` | Script CHOP + Text DAT | (v7) El delay y la reverb, entre los dos |

En cada fila de `trumpzilla`, el alfa lleva `cara + 16 × animación` (el sprite) o `256` (la sombra). El eje z local de la instancia es hacia donde camina; el shader lo usa para voltear el dibujo. La cara se lee del atlas con `texelFetch` (sin suavizar).

### Parámetros (página Monstruos; hasta la fase 38 v2, página Fase38)

| Parámetro | Defecto | Qué hace |
|---|---|---|
| `Spritemonstruo` | encendido | Trumpzilla en lugar del cuerpo provisional de la fase 33 |
| `Emocion` | auto | Fija una cara (ensayo o función); auto, la del estado |
| `Altosprite` | 0,8 | Alto en celdas, por `tam` (la v1 tenía 1,6: un proyecto con 1,6 pasa a 0,8 una sola vez) |
| `Pixelsprite` | 0 | Filas de píxeles de alto (96 o 64: arcade de 8 bits); 0, el atlas tal cual |
| `Inclinasprite` | 30 | Grados que se inclina hacia la vertical del planeta (180: del todo) |
| `Brillosprite` | 1 | Multiplica la luz que recibe (0,1 a 3) |
| `Sontrump` | encendido | (v4) Los sonidos de Trumpzilla |
| `Carpetasontrump` | `sonidos/trump` | (v4) La carpeta de los mp3. v5: en el proyecto; una ruta relativa se busca en `src/` y luego en la carpeta del `.toe`. **v6: siempre en modo constante** (ver abajo) |
| `Volumensontrump` | 1 | (v4) El volumen de `son_trump_out` (0 a 2) |
| `Reverbtrump` | 0,3 | (v7) La mezcla de la reverb (0 a 1; 0, sin reverb) |
| `Salareverb` | 0,6 | (v7) El tamaño de la sala: el largo de la cola (0 a 1) |
| `Delaytrump` | 0,25 | (v7) La mezcla del delay (0 a 1; 0, sin delay) |
| `Tiempodelay` | 0,3 | (v7) Segundos entre ecos (0,02 a 1,5) |
| `Feedbackdelay` | 0,35 | (v7) La realimentación: cuántas repeticiones (0 a 0,9) |

### Los sonidos (v4: comun v114, motor v176)

Cada vez que Trumpzilla **aparece** (evento `aparece`) o **se encuentra con otro monstruo** (la `lucha` con Godzilla, el `baile` con NefanyaMuto) suena un archivo al azar del array de los `.mp3` (y `.wav`) de `Carpetasontrump`, nunca el mismo dos veces seguidas. El array se relee en cada sonido: basta con dejar o quitar archivos en la carpeta. Suena por `son_trump` (Audio File In CHOP, Play Mode Sequential, sin Repeat; el motor le pone `file` y pulsa Cue Pulse) → `son_trump_out` (Audio Device Out CHOP). Un evento de hace más de 1,5 s (al recargar el motor) no suena. El Textport dice `SONIDO  Trumpzilla aparece: archivo.mp3`.

**Los mp3, en el proyecto (v5).** Van en `sonidos/trump/` del repositorio, como `sprites/`: copia la carpeta `sonidos/` en la de los scripts (`src/sonidos/trump/`). Un proyecto que tenía la carpeta de la v4 (`D:/Docs/.../TRUMP`) pasa a `sonidos/trump` al relanzar la fase 38, una sola vez.

**`Carpetasontrump`, en modo constante (v6: motor v179).** En el `.toe` real Trumpzilla no sonaba nunca: `Carpetasontrump` estaba en **modo expresión** con la ruta escrita tal cual (`C:\Users\...\src\sonidos\trump`). Eso no es Python: la expresión daba error y el motor callaba. No escribas una ruta en modo expresión: deja el parámetro en modo constante (o, si hace falta una expresión, que sea Python que dé un texto, con comillas). Desde la v6:

- el motor prueba, en orden, lo que da el parámetro, el texto de la expresión tomado como ruta, el valor constante y `sonidos/trump`, y suena con la primera carpeta que tenga mp3. Si el parámetro no se evalúa, o suena otra carpeta, lo dice una vez en el Textport (`AVISO  Carpetasontrump no se evalua ...`);
- al relanzar la fase 38 (cada vez, no una sola), si `Carpetasontrump` no se evalúa o no tiene mp3, queda **en modo constante** con la primera carpeta que tenga (`sonidos/trump` si es la del proyecto) y el informe lo dice.

### Delay y reverb (v7: comun v117, motor v180)

La cadena es `son_trump` (Audio File In) → **`son_trump_fx`** (Script CHOP, en Time Slice) → `son_trump_out` (Audio Device Out). El callbacks DAT `son_trump_fx_callbacks` solo llama a `op('motor').module.son_fx_cook(scriptOp)`, como `mic_flujo`; el cálculo está en el motor:

- **Delay:** `v = x + Delaytrump · eco`, con `d[n] = x[n] + Feedbackdelay · d[n − D]` y `eco = d[n − D]`, `D = Tiempodelay` s.
- **Reverb:** `y = v + Reverbtrump · reverb(v)`, una Freeverb reducida: 4 filtros peine (1116, 1188, 1277 y 1356 muestras a 44,1 kHz, escalados con el rate) con amortiguado, y 2 pasa todo (556 y 441). `Salareverb` alarga la cola. El canal derecho, 23 muestras más largo (estéreo).
- Con `Delaytrump` y `Reverbtrump` a 0, el sonido sale **idéntico** y se borran las colas.

Coste: unos 0,2–0,45 ms por bloque estéreo de 800 muestras (numpy, sin bucle por muestra). Mira `son_trump_fx` en el Performance Monitor.

Los nombres de los parámetros del Audio File In (`playmode`, `repeat`, `cuepulse`) no están comprobados en TouchDesigner: si alguno no está, el informe lo dice con `..` y hay que ponerlo a mano.

---

## Prueba manual

1. `Modojuego`. `Sembrar` hasta 3 en una celda a dos de la del monstruo; `Simmonstruo`: aparece **serio**, va **enfadado** a la celda (bambolea, mirando hacia donde va) y se la come **riendo**.
2. Deja que devore 8 escalones: forma grande, **furia** al buscar y **carcajada** al devorar.
3. Con una fila de 3 a su paso (`Simfila` 3, `Simformarfila`): cae con **susto** y **llora** en la zanja. Con 4 (zanja con agua): **pánico**, y al ahogarse se hunde.
4. `Emocion`: pasa por las diez caras. `Pixelsprite` 96 y 64: más arcade. `Inclinasprite` 0 y 180: siempre vertical en pantalla / siempre de pie sobre el planeta.
5. `Spritemonstruo` apagado: vuelve la esfera de la fase 33.
6. (v6, v7) `Simmonstruo`: suena un mp3 y el Textport dice `SONIDO  Trumpzilla aparece: ...`. Con `Delaytrump` 0,5 se oyen los ecos cada `Tiempodelay` s; con `Reverbtrump` 1 y `Salareverb` 1, una cola larga; con las dos mezclas a 0, seco.

## Qué ajustar en sala

- **`Altosprite`** según la distancia del público y el tamaño de las celdas: que se lea la cara sin tapar las construcciones que devora.
- **`Brillosprite`**: si se ve apagado o quemado frente al planeta.
- **`Pixelsprite`**: con el proyector, 0 puede verse ruidoso de lejos; 96 da un aire arcade y se lee mejor.
- **`Inclinasprite`**: 30 es el término medio en la vista de globo; si molesta que se incline, 0.

## Pruebas

`python3 pruebas/correr_fases.py` corre las fases 3 a 38 en el TouchDesigner simulado (la autoprueba de la fase 38: once comprobaciones; v6 y v7: la carpeta en modo expresión con una ruta, la cadena con `son_trump_fx`, los ecos exactos del delay, la salida idéntica sin mezcla y la cola de la reverb). La autoprueba de la fase 33 (v2) apaga `Spritemonstruo` para seguir probando el cuerpo provisional.
