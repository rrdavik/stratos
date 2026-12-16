# Estratos · Montaje
## El proyector: el planeta solo, flotando en la oscuridad

*`proyector.py` (proyector v9). No es una fase: no cambia el nivel ni el mundo. Monta `/project1/PROYECTOR`, al lado de FASE1, con la salida para el proyector. El proyector ilumina el planeta, con un borde suave y un poco de margen, y nada más. Fuera del disco, la imagen es negro absoluto (0, 0, 0).*

---

### Estado actual en una frase

El cuerpo 3D de FASE1 se recorta con un disco que sigue al planeta fotograma a fotograma (cuando una concha nueva lo engorda y la cámara se aleja, la máscara también se ajusta) y, separado en su máscara, se hace lo más grande posible con un 3 % de margen (v6: el disco de arriba abajo del cuadro menos ese 3 %) y se alinea a la derecha, a un 3 % del borde. Lo que asoma fuera del disco (haces de la discoteca, sprites) queda en negro. **Encima de la máscara** van el marcador de la partida (los equipos arriba a la izquierda; la ronda y su reloj arriba a la derecha; v7: todo a un 3 % de los bordes, el mismo margen que el cuerpo), y los títulos del juego, **centrados en la pantalla** (v8: hasta la v7 se movían con el cuerpo y, con `Alinear` = derecha, se salían por el borde derecho). v8: `Margenderecho` cambia el margen del mundo al borde derecho y `Zoom` amplía o encoge solo el render.

### Cómo usarlo

```python
exec(open('src/proyector.py').read())
```

1. **Preparar FASE1:** botón `Prepararfase1` (en la página Proyector). Enciende `Modoactuacion` (sin retícula ni leyenda) pone `Modocamara` = globo y, si el disco no cabe en el alto del cuadro, baja `Encuadre` lo justo (0,75 con los valores por defecto). Solo la cámara de globo deja el planeta entero y centrado; la de superficie y la rasante llenan el cuadro.
2. **La ventana:** `Monitor` = el del proyector (0 es el principal) y `Abrirventana`. Si el informe lo pide, revisa a mano en el Window COMP `ventana` que *Size* sea el monitor entero y el cursor no se vea.
3. **Calibrar:** `Patron` = disco proyecta en blanco exactamente lo que ilumina el proyector. Ajusta el disco físico (o `Encuadre` en FASE1, o `Escala` aquí) hasta que coincidan. `Patron` = retícula dibuja los anillos para ver los márgenes.
4. `Patron` = apagado: el planeta, solo.

Relanzar es seguro: conserva lo que hayas tocado. `recargar_todo.py` lo relanza si `PROYECTOR` ya existe.

### La cadena

```
FASE1/render ─► imagen ─┐
                        ├─► recorte ─► cuerpo ─► con_patron ─► con_titulos ─► con_capas ─► capas_si ─► encaje ─► espejo ─► ajuste ─► salida_proyector ─► ventana
         mascara ───────┘                           ▲               ▲              ▲
         patron ────────────────────────────────────┘               │              │
FASE1/con_titulo_capa ─► capa_titulos ─► titulos ───────────────────┘              │
FASE1/con_marcador ─► capa_marcador ─► marcador ──────────────────────────────────┘
```

El marcador y los títulos llegan de FASE1 en capas transparentes (fase 43 v13): `con_marcador` y `con_titulo_capa`. Con una FASE1 de antes de la fase 43 v13, `imagen` toma `FASE1/salida` entera y las capas quedan vacías (`capa_vacia`), como en la v1: relanza `fase43_ronda_genozilla.py` y después `proyector.py`.

| Nodo | Qué es |
|---|---|
| `imagen` | Select TOP: `FASE1/render`, el cuerpo 3D solo (sin la fase 43 v13, `FASE1/salida`). |
| `capa_marcador`, `capa_titulos` | Select TOP: `FASE1/con_marcador` y `FASE1/con_titulo_capa`, transparentes. |
| `mascara` | Script TOP: el disco, de `proyector_mod`, centrado (como llega el render). Se recalcula solo cuando cambia (cámara, `Encuadre`, parámetros). |
| `recorte` | Multiply TOP: imagen × máscara. |
| `cuerpo` | Transform TOP: el recorte maximizado en vertical, por `Zoom` (v8), y movido según `Alinear` y `Margenderecho` (su escala y su x las pone `proyector_mod`), con negro fuera. |
| `patron`, `con_patron` | El patrón de calibración (ya en el sitio del cuerpo) y el Switch TOP que lo elige (`Patron`). |
| `titulos` | Transform TOP: los títulos, quietos y centrados en la pantalla (v8; antes se movían con el cuerpo y se cortaban). |
| `marcador` | Transform TOP (v7): el marcador entero, encogido lo justo desde el centro (escala fija) para que quede a un 3 % del alto de los bordes, el mismo margen que el cuerpo. Sin cálculos entre fotogramas. |
| `con_titulos`, `con_capas`, `capas_si` | Over TOP: los títulos y el marcador encima; Switch TOP: con ellos (`Capas` y sin patrón) o sin ellos. |
| `encaje` | Transform TOP: `Escala`; con negro fuera (*Extend* = Zero). v5: sin `Desplazx`, `Desplazy`. |
| `espejo` | Flip TOP: `Espejo` y `Volteo`. |
| `ajuste` | Fit TOP: al tamaño del proyector sin deformar (el disco sigue siendo redondo). |
| `salida_proyector` | Null TOP: lo que va al proyector. |
| `ventana` | Window COMP: `salida_proyector` a pantalla completa, sin bordes, en `Monitor`. |
| `latido_proyector`, `pulsos_proyector` | Execute DAT (cada fotograma, `tick()`) y Parameter Execute DAT (los botones). |

### Cómo sabe dónde está el planeta

Con la cámara de globo, el planeta está siempre en el centro del render. Su radio en pantalla sale de la cámara del motor, con la misma cuenta que usa el encuadre (`fraccion_cuadro`): el radio del planeta con la retícula (`Re`), la distancia real de la cámara y su ángulo de visión. La máscara es opaca hasta `radio × (1 + Margen)` y se funde a negro en `radio × Suavidad` más.

Con el `Encuadre` de siempre (0,85, 1280 × 720) el planeta mide 306 px de radio. Una formación en el límite llega a unos 373 px (1,22 radios), y el `Margen` de 0,25 la deja dentro. Lo más alto posible (la corona más larga sobre el monte) llega a unos 520 px y se corta; si alguna vez quieres verlo entero, sube `Margen`. El patrón retícula dibuja los dos anillos.

**Lo más grande posible y a la derecha (v6).** El cuerpo y su máscara se escalan hasta que el disco entero (hasta el final del borde suave) va de arriba abajo del cuadro dejando un 3 % del alto de margen (22 px en 1280 × 720). Con `Alinear` = derecha (por defecto), se mueven a la derecha hasta que el disco queda a ese mismo 3 % del borde derecho. Sin parámetros de desplazamiento. v8: el margen lateral lo da `Margenderecho` (por defecto el mismo 3 %) y `Zoom` multiplica la escala del cuerpo; con `Alinear` = derecha el disco sigue pegado a su margen mientras quepa en el ancho (si no, se centra). Los títulos ya no se mueven: centrados en la pantalla. Con la cámara de superficie o rasante, mientras la máscara se abre, el cuerpo vuelve al centro y a su tamaño.

**Que el disco quepa.** Para que flote, el disco entero (con el margen y el borde) tiene que caber en el alto del cuadro. Si no, sale cortado en recto arriba y abajo y se nota el borde del cuadro. Con 0,85 no cabe: 306 × 1,31 = 401 px frente a los 360 de medio alto. `Prepararfase1` baja `Encuadre` a `0,98 / (1 + Margen + Suavidad)`, 0,75 con los valores por defecto, Desde la v4 el disco siempre cabe (el cuerpo se escala al alto), pero cuanto más cerca de 1 sea la escala, más nítido: si se agranda mucho, se ve el pixelado del render. Encoger el planeta en pantalla no cuesta nada: el disco físico se hace a la medida del patrón, y el tamaño real lo dan la distancia y el zoom del proyector.

### Parámetros (página Proyector)

| Parámetro | Por defecto | Qué hace |
|---|---|---|
| `Mascara` | encendido | Apagada, la imagen entera (para comparar). |
| `Margen` | 0,25 | Cuánto se abre la máscara más allá del planeta, en fracción de su radio. |
| `Suavidad` | 0,06 | Ancho del borde suave, en fracción del radio: el «poco más» alrededor. 0 = corte duro. |
| `Brillo` | 1 | Tope de la máscara. Mejor bajar el brillo en el proyector (modo eco) que aquí. |
| `Abrirfueraglobo` | encendido | Con la cámara de superficie o rasante, la máscara se abre entera durante la transición (20 s). Apagado, el disco se queda. |
| `Alinear` | derecha | Dónde va el cuerpo, lo más grande posible con un 3 % de margen: derecha, centro o izquierda. |
| `Margenderecho` | 0,03 | v8: margen del mundo al borde derecho (con `Alinear` = izquierda, al izquierdo), en fracción del alto del cuadro. Negativo: el disco se sale un poco. |
| `Zoom` | 1 | v8: amplía (> 1) o encoge (< 1) solo el render (el cuerpo con su máscara), sin tocar el marcador ni los títulos. También con la máscara abierta. |
| `Mascarahasta` | lo más alto posible | v9: hasta dónde llega la máscara como mínimo: lo más alto posible (torres y coronas incluidas: no se corta nada), el límite de las formaciones, o el planeta (solo `Margen`, como hasta la v8). `Margen` la abre más si llega más lejos. Con más máscara el planeta sale más pequeño, porque el disco cabe de arriba abajo; `Zoom` lo agranda. |
| `Capas` | encendido | El marcador y los títulos encima de la máscara. |
| `Patron` | apagado | apagado / disco (blanco: lo que ilumina) / retícula (ver abajo). |
| `Escala` | 1 | Agranda o encoge la imagen entera (máscara incluida). v7: vuelve a 1 al relanzar (por encima de 1, el marcador se sale del cuadro). |
| `Espejo`, `Volteo` | apagados | Para proyectar desde detrás de una gasa (`Espejo`) o con el proyector colgado del revés (los dos, si el proyector no lo hace solo). |
| `Anchoproyector`, `Altoproyector` | 0 | Tamaño de la salida; 0 = el del render. Ponlo con la proporción del proyector (16:10: 1280 × 800) para que no se deforme. Con licencia no comercial, como mucho 1280 × 720. |
| `Monitor` | 1 | El monitor del proyector. |
| `Abrirventana`, `Cerrarventana` | — | Abren y cierran la ventana. |
| `Prepararfase1` | — | `Modoactuacion` encendido, `Modocamara` = globo y, si el disco no cabe, `Encuadre` bajado lo justo en FASE1. |
| `Fase1` | `/project1/FASE1` | La ruta de FASE1. |

**Patrón retícula:** el disco en gris muy oscuro y, encima, el planeta (blanco), el límite de las formaciones (amarillo), lo más alto posible (naranja), la máscara (cian) y el final de su borde (cian oscuro), la cruz del centro (gris) y el marco del cuadro (rojo, para ver dónde cae el rectángulo entero del proyector).

### En la sala: que el negro no se vea gris

Ningún proyector da negro de verdad: el «negro» es un rectángulo gris tenue y es lo que delata el truco. Por orden de impacto:

1. **Superficie solo donde va el planeta.** Un disco (o una esfera) de la medida del patrón disco, colgado delante de un fondo de terciopelo o molton negro, a un metro o más. El sobrante cae en el terciopelo y desaparece. Con gasa holográfica, lo mismo, y `Espejo` si se proyecta desde detrás.
2. **Máscara física en el objetivo.** Un cartón negro o *cinefoil* con un agujero redondo delante de la lente. Desenfocado, pero quita casi todo el gris fuera del disco.
3. **Proyector de buen contraste nativo** (láser DLP, D-ILA) y el brillo bajado en el proyector.
4. **Lens shift y zoom, no keystone digital.** Para corregir algo fino, `Escala` (v5: ya no hay `Desplazx` ni `Desplazy`).
5. **Sin bruma ni luz ambiente** en el haz del proyector (se vería el cono). El estrobo y los focos de baño, lejos del disco.

### Lo que no hace

- **No proyecta sobre una esfera física.** Para la esfera hace falta reproyectar el render sobre ella (o el mapa equirectangular 2:1, pendiente, ver `MONTAJE_FASES_21_23.md`). La máscara de aquí sirve para pared, disco plano o gasa.
- **No sigue al planeta fuera del centro del render.** Con la cámara de globo siempre está centrado; con las otras dos, la máscara se abre.

### Cómo se ha probado

En el TouchDesigner simulado (`pruebas/correr_fases.py` lo monta tras las fases y lo relanza con ellas). La autoprueba comprueba: la cadena entera hasta la ventana; que el radio sale de la cámara del motor; que la máscara es 1 en el centro y hasta el radio opaco y 0 fuera del borde y en las esquinas; `Margen` y `Suavidad`; que no recalcula sin cambios; `Brillo` y `Mascara` apagada; que se abre con la cámara de superficie o rasante (y a medias en la transición) y con la cámara dentro del planeta; que con `encuadre_max` el disco cabe en el cuadro (y con 0,9 no); v6: que el cuerpo va lo más grande posible con un 3 % de margen y con `Alinear` = derecha el disco acaba a un 3 % del borde derecho, que los títulos se mueven igual, que no queda ningún parámetro de desplazamiento, v7: que el marcador entero queda a un 3 % de los bordes con una escala fija, `Alinear` centro e izquierda, la vuelta al centro con la máscara abierta y `Capas` apagado; y los patrones disco, retícula y apagado. Lo que el simulado no comprueba: los nombres exactos de los parámetros del Window COMP, el Transform TOP y el Fit TOP (si alguno no se pudo poner, el informe lo dice con `..`) ni el aspecto real en el proyector.
