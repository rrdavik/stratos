# Estratos · La sala virtual en su propio proyecto (Sala.toe)

*Pasos M4 y M5 del requerimiento «La sala virtual en su propio proyecto de TouchDesigner». sala_virtual v53 (sala v35, sala_comun v4), fase 44 v5, fase 45 v4, fase 43 v12, fase 23 v4, motor v160, contrato v4.*

## En una frase

La pieza (`Estratos.toe`, con `/project1/FASE1`) y la maqueta de la sala (`Sala.toe`, con `/project1/SALA`) son dos proyectos de TouchDesigner abiertos a la vez en la misma máquina, y solo se hablan por el contrato (`contrato_sala.py`): los mismos canales que el hardware de verdad. Estratos corre sin la sala dentro; con `Sala.toe` cerrado, FASE1 sigue como siempre y su leyenda dice `SALA  sin enlace`.

## Los dos proyectos

| | `Estratos.toe` | `Sala.toe` |
|---|---|---|
| Qué tiene | `/project1/FASE1`: el motor, las fases y, de la sala, solo el receptor del contrato (fase 44) y el director de las demos (fase 45) | `/project1/SALA`: la sala, su gente, su micrófono, sus focos, su pantalla y su espejo de las demos |
| Cómo se monta | `recargar_todo.py` (las fases; no monta la sala) | `sala_virtual.py` (o `recargar_todo.py`, que en este proyecto solo relanza la sala) |
| Su página | Salavirtual (enlace, puertos, `Publicosala`, `Oirsala`, las demos: `Demosala`...) | Sala y Enlace (`Hostfase1`, puertos, `Spoutfase1`, `Universodmx`) |
| Su ventana | la de la obra (al proyector) | la de la sala (`salida_sala`; puede ir a otro monitor) |

Los dos cargan los scripts de la misma carpeta (`C:/Users/DareDave/Downloads/est`): `estratos_comun.py`, `contrato_sala.py` y `sala_comun.py` son una sola copia para los dos.

## Montarlo la primera vez

1. **Estratos.toe.** Lanza `recargar_todo.py` como siempre. La fase 44 v3 limpia lo que una sala de antes le dejó a FASE1 (`out_render`, `Chopmic` apuntando a `audio_mic` de la sala, lo guardado al alimentar, su demo si la jugaba ella) y, si la sala de antes sigue en este proyecto, **la deja parada** (Activa apagada, su latido, sus botones y sus operadores de red inactivos y sin cocinar) y lo dice en el informe: `SALA DE ANTES: /project1/SALA ... se queda parada`. No la borra: lleva tu tabla de equipos.
2. **Llévate la sala de antes (si quieres conservar su tabla de equipos).** En Estratos.toe, selecciona `/project1/SALA` y copia (Ctrl+C).
3. **Sala.toe.** En TouchDesigner, un proyecto nuevo (*File › New*); guárdalo como `Sala.toe` (mejor en la misma carpeta que Estratos.toe). Si traes la sala de antes, pégala (Ctrl+V) en `/project1`. Abre su Textport (Alt+T) y lanza:

   ```python
   exec(open('C:/Users/DareDave/Downloads/est/sala_virtual.py').read())
   ```

   Monta la sala (o pone al día la que pegaste: conserva su tabla de equipos y su `dmx_patch`; si venía parada por la fase 44, la pone en marcha como estaba: *Allow Cooking*, `Activa` y cada operador que la fase 44 paró, con su valor o su expresión, que la fase 44 guardó en el storage de la sala, `parada_fase44`) y su autoprueba acaba en `AUTOPRUEBA OK`. Si la lanzas en Estratos.toe, se niega y dice esto mismo.
4. **Con los dos abiertos**, en un segundo: el rótulo de la sala dice `ENLACE  enlazada con FASE1 (contrato v3)` y la leyenda de FASE1, `SALA  enlazada con la sala`.
5. **Borra la sala de antes de Estratos.toe** (la parada) cuando la tengas en Sala.toe. Si no la borras, la fase 44 la vuelve a parar cada vez y `recargar_todo.py` te lo recuerda al final.
6. **La prueba del enlace**, en Estratos.toe con Sala.toe abierto (unos 30 s, sin tocar nada):

   ```python
   exec(open('C:/Users/DareDave/Downloads/est/probar_enlace.py').read())
   ```

   Copia la tabla del final: H, V, P, A, E, K y L, cada uno OK o FALLO con lo que midió.

## Los canales (contrato v4)

| Canal | De → a | Por | Puerto / nombre (por defecto) |
|---|---|---|---|
| H latido | los dos | OSC (`osc_sala_out` ↔ `osc_enlace_out`) | FASE1 escucha en 7400, la sala en 7401 |
| V imagen | FASE1 → sala | Spout (`spout_sala` → `spout_fase1`) | «Estratos FASE1»; la imagen con el título de la ronda |
| L luz | FASE1 → sala | Art-Net (`dmx_sala` → `dmx_in`) | universo 0 a 127.0.0.1; los canales de la fase 23 |
| P personas | sala → FASE1 | OSC | FASE1 las pone en `sala_personas` (`Fuente` = simulada, con `Publicosala`) |
| A oído | sala → FASE1 | OSC (`/estratos/a`) | v4: las 16 bandas de cada bloque del micrófono (unos 30 mensajes por segundo); FASE1 las oye con `Fuentemic` = chop y `Chopmic` = sala virtual (A) (con `Oirsala`) |
| E demo | FASE1 → sala | OSC | el estado de la demo (unas 10 veces por segundo) y los tramos de su gente |
| K órdenes | sala → FASE1 | OSC | `demo`, `caso`, `siguiente`, `salir` y la geometría de la sala (cada 2 s) |

Con la sala cerrada, en 2 s FASE1 vuelve a su `Fuente` y a su micrófono; al abrirla, se enlaza sola y vuelve a tomar lo de la sala.

## El equipo de la sala: el rider técnico

Desde sala_virtual v52 (sala_comun v3) la sala lleva el equipo del último rider técnico: **tres focos y el estrobo**. `foco1` y `foco2`, en la pared del fondo, uno a cada lado de la proyección y hacia el público; `foco3`, encima de la entrada, hacia el suelo (no a la proyección). El estrobo sigue en el suelo junto a la esquina de la esfera. `dmx_patch` de fábrica: bano1-3 a foco1-3 (canales 1-12) y el 17 al estrobo. En Estratos, la tabla de fábrica de la fase 23 (`dmx_canales`, fase 23 v4, motor v158) es la misma: tres baños (1 a 12) y el estrobo en el 17; si la tuya era la de fábrica de antes (cuatro baños, 1 a 16), `recargar_todo.py` la cambia, y si la editaste, se conserva.

Una sala de antes se pone al rider **una sola vez** al relanzar `sala_virtual.py`: rehace la tabla `equipos` con sus medidas y, si su `dmx_patch` era la de fábrica de antes, también esa. Lo que edites después se conserva (`Recolocar` la vuelve a rehacer).

Con la proyección, la esfera no está; el foco de la izquierda pasa por su esquina, así que «ningún foco apunta a la esfera» solo se comprueba con `Soporte` = esfera.

## Rendimiento: la sala no le quita la GPU a Estratos

Los dos proyectos comparten la tarjeta. Sala.toe es la maqueta, así que se aligera ella:

- **`Fpssala`** (30 por defecto): los fotogramas por segundo de Sala.toe (`project.cookRate`). Su micrófono manda bloques más largos, no menos audio.
- **`Sombras`** (apagado por defecto): con sombras, cada foco vuelve a dibujar la sala para su mapa de sombras; en TouchDesigner, con los cinco, Sala.toe no pasaba de 17 fps y FASE1 se quedaba en 8.
- **La miniatura** (`render_plano`) se ilumina solo con `plano_luz` y `luz_casa`, sin los focos.
- **En FASE1** (motor v157), con `Fuentemic` = chop el Audio Device In `mic_in` se queda parado: `mic_flujo` lo cocinaba igualmente.
- **El micrófono de la sala, en bandas** (contrato v4: fase 44 v5, sala_virtual v53, motor v159). Hasta el contrato v3, la sala mandaba el audio entero por Touch Out y FASE1 lo recibía con un Touch In (`audio_sala_in`) que costaba unos 50 ms por fotograma, aun con Sala.toe cerrado. Ahora la sala hace ella la cuenta que hacía el motor (16 bandas de 200 a 12000 Hz en dB, `contrato_sala.bandas`, la misma que `bandas_mic`) y manda solo esos 16 números por bloque, por el mismo OSC que el latido. FASE1 hace con ellos el flujo, el onset y la erosión (`motor.mic_oido`). La fase 44 v5 borra `audio_sala_in`, `sala_audio` y `sala_audio_cb`; sala_virtual v53 borra `audio_enlace`. `Puertoaudio` se queda en las dos páginas, sin uso.

Para medir: `pruebas/diagnostico_fps.py` dos veces (unos 10 s entre una y otra) en cada proyecto; en Estratos.toe dice también lo que tarda el director de las demos.

## Recargar

- En **Estratos.toe**, `recargar_todo.py` lanza las fases (de la 3 a la última) y no monta la sala.
- En **Sala.toe**, `recargar_todo.py` solo relanza `sala_virtual.py`. En un proyecto nuevo y vacío, `recargar_todo.py` empieza Estratos desde cero (fase12_base); para montar la sala en uno vacío, `SALA = True` al principio del script (o lanza directamente `sala_virtual.py`).

## Qué se quitó (M5: ningún resto de la sala en FASE1 salvo el receptor del contrato)

- **En FASE1**: el Out TOP `out_render` (fase 43 v12 ya no lo enchufa; la fase 44 v3 lo borra), `Chopmic` apuntando a la sala, lo que la sala guardaba al alimentar (`pub_guardado`) y su demo vieja. FASE1 no nombra `/project1/SALA` en ningún sitio (lo comprueban las autopruebas de las fases 44 y 45).
- **En la sala**: `imagen_fase1` (el Switch TOP) e `imagen_local` (el Select TOP de `out_render`): la imagen de FASE1 llega solo por Spout, `spout_fase1` va directo a la esfera, a su miniatura y a la pantalla (`mat_pantalla`). La sala ya no pone al día el motor de FASE1, ni le toca `Fuentemic`, `Chopmic`, `Fuente` o `sala_personas`, ni busca `/project1/FASE1`.
- **Las autopruebas**: la de la sala es solo de la sala (sin el motor de FASE1). Lo que FASE1 oye de su micrófono (el drone sin onsets, una palmada junto al micro con su onset) lo prueba la fase 45 v2 con el mismo `sala_comun` y el detector del motor. Que la fase 24 contaba cada monigote una vez en `render_cenital` ya no se prueba: FASE1 no mira la cámara de la sala, la gente le llega por P.

## Las pruebas en el simulador

`pruebas/correr_fases.py` monta Estratos en un proyecto simulado y la sala en otro (`td_simulado.Sim.juntar`: avanzan a la vez, cada uno con su reloj, y solo se hablan por la red simulada: OSC, Spout y Art-Net). Comprueba que `sala_virtual.py` se niega en el de Estratos, juega la sesión (FASE1 oye las palmadas de la sala por A), la partida, las demos (FASE1 las juega y la sala dibuja a la misma gente) y la prueba del enlace; cierra Sala.toe y lo vuelve a abrir (`Sim.cerrar`, `Sim.abrir`), y al relanzar comprueba que Estratos sigue sin la sala dentro.

`pruebas/medir_sala.py` en Estratos.toe (sin sala) mide FASE1 en dos tramos: sin demo y con la demo GENoZilla (su director está en FASE1). Lánzalo con Sala.toe abierto y con Sala.toe cerrado y compara.

## Lo que hay que mirar en TouchDesigner (el simulador no lo sabe)

- **Spout entre dos procesos**: que `spout_fase1` de Sala.toe vea a `spout_sala` de Estratos.toe (nombre «Estratos FASE1»). Depende de la licencia (D3) y de que los dos usen la misma GPU.
- **Art-Net a 127.0.0.1 entre dos procesos**: que `dmx_in` de la sala reciba lo de `dmx_sala` (sin tarjeta, y con el cortafuegos de Windows abierto para UDP local); que DMX In dé 0-255.
- **La dirección del OSC Out DAT** se llama `address` en TouchDesigner (sala_virtual v50 y fase 44 v4 la ponen así; antes iba a `netaddress`, que no existe, y la autoprueba de la sala lo decía: `osc_enlace_out address = Hostfase1 (es None)`).
- **Los puertos**: si la sala de antes sigue activa en Estratos.toe, su OSC In ocupa el 7401 y la de Sala.toe no recibe. La fase 44 v3 la para; compruébalo con la prueba del enlace.
- **`allowCooking`** apagado en la sala parada: que no cocine nada (ni sus render si queda un visor abierto). Y que al copiar la sala (Ctrl+C, Ctrl+V) entre proyectos viaje su storage (`parada_fase44`, con lo que hay que volver a poner en marcha); si no viaja, sala_virtual.py rehace la mayoría de los `active` igualmente, pero quizá tengas que encender a mano *Allow Cooking* de `/project1/SALA`.
- **El tamaño de los paquetes OSC de E** (el estado en JSON y los tramos de cada persona) y la latencia real de E (la sala dibuja con el reloj de FASE1 descontado; si E tarda más de un fotograma, la vista de demo de la sala se pone un poco después).
- **Dos ventanas, una GPU**: la ganancia real de separar (M0) se mide con `medir_sala.py` en Estratos.toe con Sala.toe abierto y cerrado.
