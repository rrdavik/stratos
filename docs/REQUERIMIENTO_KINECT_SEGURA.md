# Requerimiento · Que la Kinect no deje de ver al público sin que nadie se entere

> **Estado (16 de diciembre de 2026): implementado y probado en el simulador; falta la comprobación en la sala** (sección 6). Motor v181, comun v118, fase22 v6, fase10 v19, radar_camara v2, proyector v10 y `kinect_segura.py` (v2). Las decisiones, las propuestas de la sección 5 tal cual: D1 avisar y devolver con `Restaurarsala`; D2 franja roja en la salida de FASE1 y línea en el Textport; D3 5 s; D4 pulso `Kinectsegura`, con el script para quien lo lance a mano.
>
> **Ojo con las versiones.** Este requerimiento se escribió sobre una copia local (`motor v179`, `fase22 v5`, `proyector v9`, `kinect_segura.py`). Se implementó sobre GitHub (motor v180, fase22 v2, proyector v8) y luego se juntó con la rama `feature/multi-td-proyect`, que ya trae la fase22 v4 (`Mapeosala`, `Salaalcance`, `Alturacamara`; la autoprueba deja `Sensor` constante al probar cada aparato y le devuelve su expresión) y el proyector v9 (`Mascarahasta`). La fase22 v6 trae lo esencial de la v5 (`Sensor` por defecto `kinect` y la migración `Sensor:'femto':'kinect'`) y `kinect_segura.py` es nuevo, según la sección 2. Si la copia local tiene otra `fase22 v5` o `kinect_segura.py`, al juntarla habrá conflictos en esos archivos.
>
> Lo que sigue es la propuesta tal como se escribió, y al final (sección 7) lo hecho.

*Basado en `motor v179`, `comun v116`, `fase22 v5`, `radar_camara v1` y `proyector v9` (copia local), a 16 de diciembre de 2026.*

---

## 1. El problema

### 1.1 Lo que pasó

En la sala, con la Kinect v2 en el techo, el público dejó de aparecer en el planeta. Ni la marca de cada persona ni su efecto en la probabilidad.

La causa fue **`Sensor` = `femto`** (Femto Bolt) en lugar de `kinect`. FASE1 buscaba un aparato que no está, no leía la imagen (`sala_tick` no lee sin aparato: `camara_encontrada`) y no había personas. Los backups de `Estratos.toe` lo muestran:

| Backup | Hora | Motor | `Sensor` | Otros cambios en FASE1 |
|---|---|---|---|---|
| `Backup/stratos.23.toe` | 15 dic 19:13 | v175 | `kinect` | |
| `Backup/stratos.24.toe` | 16 dic 0:00 | v175 | `kinect` | |
| `Backup/stratos.25.toe` | 16 dic 1:36 | v175 | **defecto (`femto`)** | los 13 de calidad de `perfil_maximo.py` (`Resolucion 2160p`, `Antialias 16x`, `Variantes 8`, `Pradera 1.000.000`...) |
| `stratos.toe` | 16 dic 13:58 | v178 | **defecto (`femto`)** | |

`Sensor` se perdió en la misma sesión en la que se aplicó `perfil_maximo.py` (y, según su ayuda, después `recargar_todo.py`). **Con los scripts de hoy no se reproduce**: en el simulador, con `Sensor = kinect`, ni `perfil_maximo.py` ni `recargar_todo.py`, `radar_camara.py`, `proyector.py`, `fase22_camara.py` o `fase24_personas.py` lo cambian. La causa exacta sigue sin saberse.

### 1.2 Por qué costó tanto verlo

- **En actuación no hay ningún aviso.** El radar (`radar_camara.py`) solo se ve en la salida de FASE1 con la leyenda, **no con `Modoactuacion`**, y el proyector toma `FASE1/render`, sin leyenda ni radar. Lo que ve el operador es un planeta sin público, sin pista de qué falla.
- **El parámetro no estaba donde se buscaba.** Desde `comun v104` los parámetros van en páginas por temas: `Sensor` y `Fuente` están en la página **Sala**, sección *Camara cenital*, no en *Fase22*, que es lo que dicen la ayuda de `fase22_camara.py` y `radar_camara.py`.
- **Un parámetro en su defecto no deja rastro.** En el `.parm` del `.toe` solo se guarda lo que difiere del defecto. Que `Sensor` vuelva al defecto no se distingue de que nunca se tocara.

## 2. Lo que había

| Pieza | Qué hace | Dónde |
|---|---|---|
| `Sensor` (menú `femto` / `kinect`) | qué aparato lee FASE1. **`fase22 v5`: defecto `kinect`**, y un proyecto en `femto` pasa a `kinect` una vez (migración `Sensor:'femto':'kinect'` en el storage `migraciones`) | `fase22_camara.py`, `_sensor_kinect` |
| `kinect_segura.py` | pone los valores seguros (`Sensor`, `Fuente`, `Publicosala` apagado, `Demosala` vacía, `Salaalcance`, alturas 0,6 a 2,5 m, marcas y radar encendidos, `kinect1` como lo deja la fase 22) e imprime `radar_diagnostico()` a los 3 s | `src/kinect_segura.py` |
| `radar_diagnostico()` | las líneas OK / `!!`: Fuente, aparato, suelo vacío, alturas, visión, personas, micro | `estratos_motor.py` |
| `camara_encontrada()` | si el TOP del sensor da imagen de verdad (≥ 256 × 192, sin errores) | `estratos_motor.py` |
| `filas_marcas()` / `filas_anillo()` | el anillo de cada persona confirmada en la celda que mira su casilla (con `Mapeosala` = pantalla, en la cara visible) | `estratos_motor.py` |
| `Prueba.a_fabrica()` / `devolver_pars()` | durante una autoprueba, **todos** los parámetros constantes de FASE1 van a su defecto; al acabar se devuelven. Guarda **objetos `Par`**, y `devolver_pars` traga cualquier excepción (`except Exception: pass`) | `estratos_comun.py` |
| `mover_par()` / `paginas_al_dia()` | para pasar un parámetro a su página de tema, lo **destruye y lo crea** de nuevo con su valor | `estratos_comun.py` |
| `tomar_publico()` / `soltar_publico()` | con `Publicosala`, la sala virtual pone `Fuente = simulada` y guarda la de antes para devolverla | `enlace_sala.py` |

**Candidato a la causa (sin confirmar):** si un parámetro que `a_fabrica` llevó al defecto se destruye y se vuelve a crear durante la prueba (`mover_par`, o un `add_par` que lo rehace), `devolver_pars` escribe sobre un `Par` muerto, falla en silencio y el parámetro **se queda en el defecto**. Encaja con lo visto: un menú que vuelve al defecto sin ningún aviso.

## 3. Lo que se pedía

- **R1 · Que una autoprueba nunca deje un parámetro en su defecto.** `devolver_pars()` y `devolver_sala()` devuelven por nombre; si no se puede devolver uno, una línea `FALLO` con el nombre, el valor que tenía y el que tiene; prueba de regresión moviendo `Sensor` de página a mitad de prueba; buscar la causa real.
- **R2 · La configuración de la sala, a salvo.** `sala_config.json` junto al `.toe` con `Sensor`, `Fuente`, `Alturacamara`, `Alturamin`, `Alturamax`, `Anchosala`, `Fondosala`, `Salaalcance`, `Espejo`, `Archivofondo`, `Separacioncabezas`, `Confirmapersona` y las esquinas de `cornerpin1`; se guarda con `Guardarsala` y al pulsar `Capturarfondo`; al relanzar, el informe avisa de lo distinto y `Restaurarsala` lo devuelve.
- **R3 · Un aviso que se vea en actuación.** Con `Fuente = camara` y la cadena fallando más de `Avisocamara` s: una línea en el Textport por cambio de estado y un indicador fuera del proyector; sin falsos avisos con `Fuente = simulada` ni con una demo.
- **R4 · Que la ayuda diga dónde está cada cosa.** «Página **Sala**, *Camara cenital*»; el último bloque de `fase22_camara.py`, el estado real.
- **R5 · El público, también en el proyector.** Autoprueba: persona en el centro y en una esquina del suelo; `marcas` en el render, el anillo en una celda de `cara_visible()` y dentro de la máscara del proyector.
- **R6 · Comprobación en la batería del simulador.** Con valores no de fábrica en la sala, todos siguen igual tras relanzar cada script.

## 5. Decisiones

| # | Pregunta | Decidido |
|---|---|---|
| **D1** | Si FASE1 difiere de `sala_config.json` al relanzar, ¿avisar o devolver solo? | **avisar** y devolver con `Restaurarsala` |
| **D2** | ¿Dónde va el aviso de cámara en actuación? | franja roja con el texto corto arriba a la derecha de la salida de FASE1 **y** la línea en el Textport |
| **D3** | `Avisocamara` | 5 s |
| **D4** | ¿`kinect_segura.py` pasa a ser un pulso? | sí, `Kinectsegura` en la página Sala; el script sigue para lanzarlo a mano |

## 6. Cómo se verifica

**En el simulador** (`python3 pruebas/correr_fases.py`): la batería entera en OK, con las pruebas nuevas de R1 (fase 22), R5 (proyector) y R6 (la batería).

**En la sala** (no se puede en la nube: hace falta la Kinect):

1. Relanzar `fase22_camara.py` (o `recargar_todo.py`) y comprobar que `Sensor` sigue en `kinect`.
2. Con `Modoactuacion`, desenchufar la Kinect: a los 5 s, el aviso en la salida de FASE1 y en el Textport; enchufarla: el aviso se va.
3. Entrar en la sala: el recuadro en el globo y por el proyector, en el centro y en una esquina del suelo.
4. `Guardarsala`, cambiar `Sensor` a mano, relanzar una fase: el aviso dice la diferencia; `Restaurarsala` la devuelve.

## 7. Lo hecho

| | Qué | Dónde |
|---|---|---|
| **R1** | `Prueba` guarda los nombres; `devolver_pars` y `devolver_sala` devuelven con `devolver_par()` (busca el parámetro **por su nombre** al devolver y comprueba que se queda con el valor); si no puede, `FALLO  devolver Sensor al acabar la prueba (tenía 'femto', tiene 'kinect')`. Durante una autoprueba, `sala_config.json` va a la carpeta temporal (lo que la prueba guarde no pisa la sala). | comun v118 |
| R1, prueba | La fase 22 v6 pone `Sensor` en lo que no es su defecto, abre una autoprueba, mueve `Sensor` a otra página y de vuelta (`mover_par`: destruirlo y crearlo) y la cierra: tiene que quedar como estaba. Con el `devolver_pars` de antes esta prueba **falla** (se comprobó con una copia del repositorio). El simulador hace ahora lo que TouchDesigner: escribir en el `Par` de un parámetro quitado da error. | fase22 v6, `pruebas/td_simulado.py` |
| R1, la causa | No se ha podido confirmar: ningún script de hoy mueve `Sensor` a mitad de una autoprueba. Lo que sí se encontró, del mismo tipo: **`Loncentral` (la longitud de la sala, que sigue al giro) perdía su expresión.** `guardar_sala` guardaba su valor evaluado y `devolver_sala` lo escribía con `.val`, que en TouchDesigner pone el parámetro en modo constante. Tras la autoprueba de la fase 33 (`PARS33` lleva `Loncentral`), la sala ya no seguía al giro: según girara el planeta, los anillos del público podían caer en la cara de atrás. Ahora `guardar_sala` guarda la expresión (`ExprGuardada`) y `devolver_par` se la devuelve; la fase 22 v6 se la vuelve a poner al relanzarla si la había perdido. Durante una autoprueba `Loncentral` se queda quieta en su valor de ese momento (`a_fabrica`) y al acabar vuelve su expresión: con la expresión viva, el recentrado de la cámara del juego movía la sala a mitad de las partidas de prueba (la de la fase 42 no comía nada), y hasta ahora todas las autopruebas desde la fase 33 corrían, sin saberlo, con `Loncentral` congelada. **En un proyecto real, `Loncentral` puede estar en modo constante desde la primera vez que corrió la autoprueba de la fase 33: relanzar `fase22_camara.py` (o `recargar_todo.py`) se la devuelve.** | comun v118, fase22 v6 |
| **R2** | `sala_config_guardar` / `_leer` / `_diferencias` / `_lineas` / `_restaurar` en el motor; `Guardarsala`, `Restaurarsala` (página Sala, *Camara cenital*); `Capturarfondo` también guarda. Las esquinas de `cornerpin1`: sus parámetros `extract*` y `pin*`. `print_report` dice, al relanzar cualquier fase, `..  Sensor: femto, la sala guardada dice kinect` (una vez por fotograma: `recargar_todo.py` lo dice una vez). `Fuente` no se guarda ni se compara mientras la tienen la sala virtual o una demo. | motor v181, comun v118, fase22 v6 |
| **R3** | `sala_tick` → `camara_falla` (sin aparato, sin suelo vacío, alturas sin imagen o todo a 0) → `aviso_camara_tick` (histéresis con `Avisocamara`, 5 s). `CAMARA  !! aparato: kinect1: imagen de 128 x 128, sin aparato (Sensor = kinect)` una vez por cambio; `CAMARA  OK  sin aviso: ...` al recuperarse. La franja: `aviso_cam` (Text TOP rojo) → `con_aviso_cam` (arriba a la derecha) → `aviso_si` (solo con un aviso en pie) → `salida`, detrás de `modo`: se ve con `Modoactuacion` y el proyector no la toma (toma `render`, `con_marcador` y `con_titulo_capa`). La fase 10 v19 la vuelve a enchufar si se relanza (rehace `modo`). | motor v181, comun v118, fase22 v6, fase10 v19 |
| **R4** | La ayuda de `fase22_camara.py`, `radar_camara.py`, `kinect_segura.py`, los textos del radar (`radar_diagnostico`) y `MONTAJE_FASES_21_23.md`: página **Sala**, *Camara cenital*. `Radarcamara` y `Alturacamara` pasan también a esa sección (antes se quedaban en una página Fase22 suelta). El último bloque de `fase22_camara.py`: `ESTADO DE LA CAMARA` con `Sensor`, `Fuente`, el aparato, el suelo vacío y la sala guardada. | fase22 v6, radar_camara v2, motor v181 |
| D4 | `Kinectsegura` y `kinect_segura.py` llaman a `kinect_segura()` del motor: `Publicosala` apagado, `Demosala` vacía, `Sensor` kinect, `Fuente` cámara, `Salaalcance`, `Marcajugador`, `Marcapublico` y `Radarcamara` (los que haya), las alturas a 0,6 y 2,5 m **solo si están fuera de lo razonable** (0,3–1 y 1,8–2,8 m: así no pisa lo ajustado a mano), y `kinect1` como lo deja la fase 22. A los 3 s, el radar; si la cámara, el suelo y las alturas salen bien, guarda la sala. | motor v181, `kinect_segura.py` |
| **R5** | Autoprueba del proyector v10: con `Modoactuacion`, la cámara de globo y una persona simulada en el centro del suelo y otra en una esquina (casilla 0), `marcas` en la geometría del render, el anillo en la celda de su casilla, en `cara_visible()`, de cara a la cámara y, proyectado con la cámara del motor y el giro del planeta, dentro del radio opaco de la máscara. La esquina, dentro de la máscara (lo que pide R5), pero **con el mapeo del repositorio (`Anchoangular` 180, sin `Mapeosala` ni `Salaalcance`) cae en el borde del disco**: según el giro, sus listones dan o no a la cámara, y la celda más cercana a la casilla 0 puede tener su centro justo fuera de la franja de la sala (fuera de `cara_visible()`). La prueba exige para la esquina solo lo que pide R5 (dentro de la máscara) y el detalle dice lo demás. (La prueba *Patron reticula* que fallaba en la v9 local no falla en la v8 del repositorio.) | proyector v10 |
| **R6** | `pruebas/correr_fases.py`: antes de relanzar, la sala con valores que no son los de fábrica (`Sensor` kinect, `Alturacamara` 2,7, `Alturamin` 0,7, `Alturamax` 2,4, `Anchosala` 4,5, `Fondosala` 4, `Espejo`, `Archivofondo`, `Separacioncabezas` y `Confirmapersona` × 1,2); después de cada fase, la sala, el proyector, el radar, `recargar_todo.py`, `perfil_maximo.py` y `kinect_segura.py`, todos igual, y `Loncentral` con su expresión. Si no, `FALLO` con el script y el parámetro. Al acabar se devuelven todos los parámetros de FASE1. | `pruebas/correr_fases.py` |
