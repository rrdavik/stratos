# Estratos · Montaje
## El proyector: el planeta solo, flotando en la oscuridad

*`proyector.py` (proyector v4). No es una fase: no cambia el nivel ni el mundo. Monta `/project1/PROYECTOR`, al lado de FASE1, con la salida para el proyector. El proyector ilumina el planeta, con un borde suave y un poco de margen, y nada más. Fuera del disco, la imagen es negro absoluto (0, 0, 0).*

---

### Estado actual en una frase

El cuerpo 3D de FASE1 se recorta con un disco que sigue al planeta fotograma a fotograma (cuando una concha nueva lo engorda y la cámara se aleja, la máscara también se ajusta) y, separado en su máscara, se maximiza en vertical (el disco entero, de arriba abajo del cuadro) y se alinea a la derecha (v4). Lo que asoma fuera del disco (haces de la discoteca, sprites) queda en negro. **Encima de la máscara** van el marcador de la partida (los equipos arriba a la izquierda; la ronda y su reloj arriba a la derecha, al mismo margen del borde), y los títulos del juego, centrados en el cuerpo como en FASE1 (v2: en la v1 los cortaba el disco).

### Cómo usarlo

```python
exec(open('C:/Users/DareDave/Downloads/est/proyector.py').read())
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
FASE1/con_marcador ─► capa_marcador ─┬─► marcador_izq ─► marcador ─┬─► con_marcador ┘
                                      └─► marcador_der ─► ronda ────┘
```

El marcador y los títulos llegan de FASE1 en capas transparentes (fase 43 v13): `con_marcador` y `con_titulo_capa`. Con una FASE1 de antes de la fase 43 v13, `imagen` toma `FASE1/salida` entera y las capas quedan vacías (`capa_vacia`), como en la v1: relanza `fase43_ronda_genozilla.py` y después `proyector.py`.

| Nodo | Qué es |
|---|---|
| `imagen` | Select TOP: `FASE1/render`, el cuerpo 3D solo (sin la fase 43 v13, `FASE1/salida`). |
| `capa_marcador`, `capa_titulos` | Select TOP: `FASE1/con_marcador` y `FASE1/con_titulo_capa`, transparentes. |
| `mascara` | Script TOP: el disco, de `proyector_mod`, centrado (como llega el render). Se recalcula solo cuando cambia (cámara, `Encuadre`, parámetros). |
| `recorte` | Multiply TOP: imagen × máscara. |
| `cuerpo` | Transform TOP: el recorte maximizado en vertical y movido según `Alinear` (v4: su escala y su x las pone `proyector_mod`), con negro fuera. |
| `patron`, `con_patron` | El patrón de calibración (ya en el sitio del cuerpo) y el Switch TOP que lo elige (`Patron`). |
| `titulos` | Transform TOP: los títulos movidos igual que el cuerpo, para que sigan centrados en él. |
| `mitad_izq`, `mitad_der`, `marcador_izq`, `marcador_der` | v4: Script TOP con cada mitad del cuadro y Multiply TOP que parten el marcador en dos: los equipos (izquierda) y la ronda con su reloj (derecha). |
| `marcador` | Transform TOP (v3): los equipos movidos `Desplazmarcadorx`, `Desplazmarcadory` (fracción del cuadro), transparente fuera. |
| `ronda` | Transform TOP (v4): la ronda y su reloj movidos −`Desplazmarcadorx`, `Desplazmarcadory`: el mismo margen, por la derecha (con la v3 el reloj se salía del cuadro). |
| `con_marcador`, `con_titulos`, `con_capas`, `capas_si` | Over TOP: las dos mitades del marcador, y los títulos y el marcador encima; Switch TOP: con ellos (`Capas` y sin patrón) o sin ellos. |
| `encaje` | Transform TOP: `Desplazx`, `Desplazy`, `Escala`; con negro fuera (*Extend* = Zero). |
| `espejo` | Flip TOP: `Espejo` y `Volteo`. |
| `ajuste` | Fit TOP: al tamaño del proyector sin deformar (el disco sigue siendo redondo). |
| `salida_proyector` | Null TOP: lo que va al proyector. |
| `ventana` | Window COMP: `salida_proyector` a pantalla completa, sin bordes, en `Monitor`. |
| `latido_proyector`, `pulsos_proyector` | Execute DAT (cada fotograma, `tick()`) y Parameter Execute DAT (los botones). |

### Cómo sabe dónde está el planeta

Con la cámara de globo, el planeta está siempre en el centro del render. Su radio en pantalla sale de la cámara del motor, con la misma cuenta que usa el encuadre (`fraccion_cuadro`): el radio del planeta con la retícula (`Re`), la distancia real de la cámara y su ángulo de visión. La máscara es opaca hasta `radio × (1 + Margen)` y se funde a negro en `radio × Suavidad` más.

Con el `Encuadre` de siempre (0,85, 1280 × 720) el planeta mide 306 px de radio. Una formación en el límite llega a unos 373 px (1,22 radios), y el `Margen` de 0,25 la deja dentro. Lo más alto posible (la corona más larga sobre el monte) llega a unos 520 px y se corta; si alguna vez quieres verlo entero, sube `Margen`. El patrón retícula dibuja los dos anillos.

**Maximizado y alineado a la derecha (v4).** El cuerpo y su máscara se escalan hasta que el disco entero (hasta el final del borde suave) va de arriba abajo del cuadro. Con `Alinear` = derecha (por defecto), se mueven a la derecha hasta que el disco queda al mismo margen del borde derecho que el marcador del izquierdo: 12 px de FASE1 más `Desplazmarcadorx` (unos 80 px en 1280 × 720). Los títulos se mueven con el cuerpo, sin escalar. Con la cámara de superficie o rasante, mientras la máscara se abre, el cuerpo vuelve al centro y a su tamaño.

**Que el disco quepa.** Para que flote, el disco entero (con el margen y el borde) tiene que caber en el alto del cuadro. Si no, sale cortado en recto arriba y abajo y se nota el borde del cuadro. Con 0,85 no cabe: 306 × 1,31 = 401 px frente a los 360 de medio alto. `Prepararfase1` baja `Encuadre` a `0,98 / (1 + Margen + Suavidad)`, 0,75 con los valores por defecto, Desde la v4 el disco siempre cabe (el cuerpo se escala al alto), pero cuanto más cerca de 1 sea la escala, más nítido: si se agranda mucho, se ve el pixelado del render. Encoger el planeta en pantalla no cuesta nada: el disco físico se hace a la medida del patrón, y el tamaño real lo dan la distancia y el zoom del proyector.

### Parámetros (página Proyector)

| Parámetro | Por defecto | Qué hace |
|---|---|---|
| `Mascara` | encendido | Apagada, la imagen entera (para comparar). |
| `Margen` | 0,25 | Cuánto se abre la máscara más allá del planeta, en fracción de su radio. |
| `Suavidad` | 0,06 | Ancho del borde suave, en fracción del radio: el «poco más» alrededor. 0 = corte duro. |
| `Brillo` | 1 | Tope de la máscara. Mejor bajar el brillo en el proyector (modo eco) que aquí. |
| `Abrirfueraglobo` | encendido | Con la cámara de superficie o rasante, la máscara se abre entera durante la transición (20 s). Apagado, el disco se queda. |
| `Alinear` | derecha | Dónde va el cuerpo, maximizado en vertical: derecha (al margen del marcador), centro o izquierda. |
| `Capas` | encendido | El marcador y los títulos encima de la máscara. |
| `Desplazmarcadorx`, `Desplazmarcadory` | 0,053, −0,05 | v3: cuánto se mueve el marcador, en fracción del cuadro (x a la derecha, y arriba): un poco a la derecha y abajo. v4: la ronda, lo mismo en y y al revés en x; el cuerpo toma de aquí su margen derecho. |
| `Patron` | apagado | apagado / disco (blanco: lo que ilumina) / retícula (ver abajo). |
| `Desplazx`, `Desplazy` | 0 | Mueven la imagen (fracción del cuadro). Primero, el *lens shift* del proyector. |
| `Escala` | 1 | Agranda o encoge la imagen entera (máscara incluida). |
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
4. **Lens shift y zoom, no keystone digital.** Para corregir algo fino, `Desplazx`, `Desplazy` y `Escala`.
5. **Sin bruma ni luz ambiente** en el haz del proyector (se vería el cono). El estrobo y los focos de baño, lejos del disco.

### Lo que no hace

- **No proyecta sobre una esfera física.** Para la esfera hace falta reproyectar el render sobre ella (o el mapa equirectangular 2:1, pendiente, ver `MONTAJE_FASES_21_23.md`). La máscara de aquí sirve para pared, disco plano o gasa.
- **No sigue al planeta fuera del centro del render.** Con la cámara de globo siempre está centrado; con las otras dos, la máscara se abre.

### Cómo se ha probado

En el TouchDesigner simulado (`pruebas/correr_fases.py` lo monta tras las fases y lo relanza con ellas). La autoprueba comprueba: la cadena entera hasta la ventana; que el radio sale de la cámara del motor; que la máscara es 1 en el centro y hasta el radio opaco y 0 fuera del borde y en las esquinas; `Margen` y `Suavidad`; que no recalcula sin cambios; `Brillo` y `Mascara` apagada; que se abre con la cámara de superficie o rasante (y a medias en la transición) y con la cámara dentro del planeta; que con `encuadre_max` el disco cabe en el cuadro (y con 0,9 no); v4: que el cuerpo va maximizado en vertical y con `Alinear` = derecha el disco acaba al margen del marcador del borde derecho, que los títulos se mueven igual, que no queda `Desplazcuerpo`, que el marcador se parte en dos mitades y la ronda va al revés en x, `Alinear` centro e izquierda, la vuelta al centro con la máscara abierta y `Capas` apagado; y los patrones disco, retícula y apagado. Lo que el simulado no comprueba: los nombres exactos de los parámetros del Window COMP, el Transform TOP y el Fit TOP (si alguno no se pudo poner, el informe lo dice con `..`) ni el aspecto real en el proyector.
