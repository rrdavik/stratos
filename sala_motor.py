# =============================================================================
# ESTRATOS - SALA VIRTUAL: MOTOR
# =============================================================================
# Este archivo se carga dentro del Text DAT 'sala_motor' de /project1/SALA.
# Lo carga sala_virtual.py; no se ejecuta solo. No es una fase de Estratos ni
# toca su mundo: es una maqueta de la instalacion que habla con FASE1 por los
# mismos sitios que el hardware real.
#
#   SALA        8 x 6 m y 4 de alto (Ancho, Fondo, Alto). Origen en el centro
#               del suelo; x a la derecha y z hacia la entrada, mirando desde
#               ella; y hacia arriba. La entrada, en el centro de la pared de
#               delante (z = Fondo / 2); el fondo de la sala, z = -Fondo / 2.
#   EQUIPOS     la tabla 'equipos' (nombre, tipo, posicion, a donde apunta,
#               tamano): la esfera de LEDs en una esquina del fondo, cuatro
#               altavoces colgados, el subwoofer bajo la esfera, el microfono
#               en lo alto, la camara cenital, tres focos de bano (el rider) y un
#               estroboscopio. Un foco mas es una fila mas.
#   PERSONAS    Personas visitantes que entran por la puerta, pasean entre
#               puntos de la sala, se paran y se van, sin azar: un hash de la
#               persona y del tramo decide cada paso.
#   MICROFONO   el audio que oye el microfono virtual: los pasos, las palmadas
#               y las toses de cada persona, el drone de los cuatro altavoces y
#               el subwoofer y el clic del estroboscopio, cada uno atenuado por
#               su distancia al microfono (1/d) y con su retardo (d / 343 m/s).
#               Sale por el Script CHOP 'audio_mic' (v31: con el canal 'bloque', su
#               numero) y por el Touch Out audio_enlace a FASE1 (A): FASE1 lo oye
#               con Fuentemic = chop (fase 44).
#   ENLACE      v30: el enlace con FASE1 por el contrato (contrato_sala): latido H
#               por OSC, la imagen por Spout (spout_fase1) y la luz por Art-Net
#               (dmx_in, dmx_patch; Modoluz = dmx). v31: el publico por OSC (P) y
#               el microfono por Touch (A). Ver EL ENLACE CON FASE1.
#   LUZ         cada foco y el estroboscopio es una Light COMP. Con Modoluz =
#               prueba recorren los tres estados de la fase 23 en un minuto:
#               deposito (ambar tenue que respira), tension (sube y vira a
#               blanco frio) y erosion dominante (estroboscopio blanco, como
#               mucho 3 destellos por segundo).
#   CAMARA      la vista libre (orbita alrededor de la sala) y la cenital,
#               desde la camara de la tabla, con su imagen de profundidad para
#               la fase 22.
#   v2, ESTAR EN LA SALA
#               Vista = visitante (por defecto): los ojos de un visitante, a
#               1,65 m, que pasea despacio entre el publico mirando la esfera;
#               entrada: de pie junto a la puerta; orbita (la libre de la v1)
#               y cenital. Los haces de los focos y del estrobo se ven en la
#               bruma (Bruma), la esfera ilumina la sala con el color medio de
#               lo que muestra, el publico tiene cabeza y sombra, y un plano
#               cenital y un rotulo completan el monitor (monitor_sala).
#   v3, LA SALA DIBUJADA
#               Vista = entrada (por defecto): desde detras de la puerta y por
#               encima de la gente, mirando al fondo, con la esfera en su
#               esquina. (Hasta la v6) el suelo del publico (Zonaancho x Zonafondo) se
#               delimita con una tarima, un borde claro y una reticula de
#               0,5 m; el publico se para dentro. Las aristas de la sala, el
#               umbral de la puerta y una reticula de 1 m en suelo y paredes
#               (geometria 'lineas', Constant MAT) dan la perspectiva aunque
#               la sala este a oscuras.
#   v4          la esfera, a 1 m de cada pared de su esquina; la reticula de
#               0,5 m cubre todo el suelo; el publico, sin cabeza (un tronco);
#               Demo elige la visita (paseo, grupo, llena, goteo, vacia) y
#               Luzesfera la luz de la esfera sobre la sala (0: apagada).
#   v7          sin la zona de la camara: la camara cenital ve todo el suelo
#               (fov_cenital) y el publico se para en cualquier sitio de la
#               sala, lejos de las paredes, la esfera y el estrobo.
#   v8          la esfera gira para que el planeta mire al centro de la sala
#               (giro_esfera; Girosfera lo ajusta a mano).
#   v10         ...y desde la v10 mira a la camara de la entrada, con el centro
#               de la imagen medido en la malla (uv_centro), no supuesto.
#   v11         ...y se inclina hacia la altura de esa camara (inclina_esfera;
#               Inclinasfera lo retoca): antes parecia mirar al suelo.
#   v12         la imagen de FASE1 va de frente sobre la bola (Script SOP
#               'frente' en sala_virtual), no envuelta: se ve como en FASE1.
#   v13         MONIGOTES: cada persona es un monigote de hombre (i par) o de
#               mujer (i impar), como los letreros de los aseos, de piezas
#               instanciadas (cabeza, cuerpo o vestido, brazos y piernas) con
#               la misma altura y dentro de la huella del tronco de antes; las
#               piernas se balancean al andar. Monigotes apagado vuelve al
#               tronco. Arcoquietud: un arco ambar en el suelo que se completa
#               en Tfila mientras la persona sigue quieta (el contador de la fila).
#               DEMO GENOZILLA (Demo = genozilla): el publico juega a GENoZilla
#               capitulo a capitulo, con su coreografia escrita (tramos [t,
#               persona, destino]: un punto, una celda del planeta o algo
#               relativo al monstruo, que se pasan a metros en el momento), un
#               titulo al empezar cada capitulo, un rotulo que explica lo que
#               pasa y la vista juego (la sala y la imagen de FASE1 lado a lado).
#               La sala guarda la escena de FASE1 (y su mundo) al entrar y la
#               devuelve al salir; con Guion, prepara cada capitulo con
#               guion_demo del motor de FASE1 (motor v119).
#   v14         GENoZilla anda un tercio mas lento (motor v120, fase 33 v4): los
#               capitulos que lo frenan a proposito lo frenan en proporcion
#               (Canal: Pasomonstruo 72; Relampago: 120) y el Cerco dura 2,5 s mas
#               (21,5 s): al abrirse, los otros tres se quedan donde estan (ya no lo
#               siguen) y le da tiempo a escapar; la comprobacion mira que salga de la
#               celda en la que lo acorralaron.
#   v15         EL PUBLICO A FASE1 EN TODAS LAS DEMOS (Alimentar, encendido): con la
#               sala activa, FASE1 ve al publico de cualquier demo (paseo, grupo, llena,
#               goteo...) por su sala simulada (Fuente = simulada y la tabla
#               sala_personas, como en GENoZilla), y lo marca con un anillo en el globo
#               (motor v132, Marcapublico: tambien sin Modojuego). Al apagar Alimentar o
#               Activa, FASE1 vuelve a su Fuente y a su tabla de antes.
#   v16         GENOZILLA SOBRE EL MUNDO DE FASE1 (motor v133): cada capitulo empieza en
#               el mundo con el que entro la demo (la copia que guarda entrar), no en uno
#               vacio; el guion solo despeja lo que el capitulo necesita libre. El Cerco,
#               con seis visitantes (las seis vecinas del monstruo: en un mundo lleno, las
#               dos que no cerraba el cerco de cuatro le daban de comer). Construir y
#               Aparece se comprueban por lo nuevo (coronas y brotes del capitulo). El
#               Oceano de FASE1 se respeta (se apagaba: el mundo vacio era todo mar).
#   v17         EL PISOTON, CON TRES CABEZAS SEPARADAS (sitio_pison): con tres casillas o
#               mas mirando a la celda del monstruo, uno en cada una; con dos, dos en la
#               primera (en su lado lejos de la otra, a 0,42 m entre si) y el tercero en
#               el lado lejos de la segunda; con una, un triangulo de 0,38 m de lado.
#               Antes, dos en la misma casilla a 0,37 m y el tercero a 0,38, junto a
#               Separacioncabezas (0,35, fase 24): en TouchDesigner dos cabezas se
#               fundian en una, el pisoton contaba dos y no le bajaba acum.
#   v18         LAS DEMOS, REHECHAS POR SECCIONES Y CASOS. Demo: 1 paseo (entran y
#               salen, a veces en grupo; algo de la obra los detiene y, quietos,
#               construyen), 2 probabilidad (estrato humano: la probabilidad minima, la
#               de una persona quieta y la de un grupo, medidas con una lluvia de notas
#               sobre una celda testigo y una vacia), 3 huella (la huella inevitable:
#               quietos construyen y dejan inclusiones; la fila cava tantas conchas como
#               personas, 3 y luego 5), 4 llena (la sala llena, entrando y saliendo), 5
#               genozilla (como estaba) y vacia. Todas las juega el director de GENoZilla:
#               titulo al empezar cada caso (la seccion, el caso y de que va), rotulo abajo,
#               cabecera arriba a la derecha (cabecera_texto: la seccion, el caso y lo que
#               mide FASE1 en vivo) y FASE1 guardada al entrar y devuelta al salir. Sin
#               Modojuego en las demos nuevas. LA CAMARA DE FASE1 SIGUE A LAS CELDAS donde
#               pasan las cosas (foco de cada caso: la gente quieta, la celda testigo, la
#               fila, el monstruo), sin cambiar de altura (motor v140, foco_camara;
#               Siguecamara la apaga). Fuera las demos grupo y goteo (el grupo va dentro del
#               paseo) y el parametro Llegada; Personas es la gente de la sala llena.
#   v19         LAS DEMOS DE SECCION YA NO TOCAN EL GIRO DE FASE1. Hasta la v18, cada caso
#               de paseo, probabilidad, huella y llena ponia Barsperturn 450 (el giro casi
#               parado: el giro vivo no se notaba) y la camara de globo perseguia a las
#               celdas de la gente: al ir de unas a otras, el planeta parecia girar a un
#               lado y al otro. Ahora el Barsperturn de la demo es solo de GENoZilla (como
#               en la v17) y Siguecamara viene apagado (sala_virtual v31 lo apaga una vez).
#               Y la Demo por defecto es la vacia: la v18 hizo del paseo una demo que toma
#               FASE1 (Fuente simulada, sin Modojuego, notas de la gente quieta y, al
#               salir, el mundo de antes); la huella entierra 7 conchas de una vez para
#               que la fila cave y vuelve al mundo de entrada en cada caso. Ninguna debe
#               jugar sola: se eligen a mano.
#   v20         LA SALA LLENA SE VA LLENANDO, SIN POZOS POR TODAS PARTES. La seccion fija
#               Modofila = recta, Minfila 3 y Tfila 5 mientras dura (los devuelve al salir).
#               Entran de uno en uno hasta LLENA_LLENA (55 s) y cada quieto ocupa una
#               casilla de columna y fila pares (sitios_llena): dos quietos nunca son
#               vecinos y no forman fila. Despues cambian de sitio o se van y vuelven;
#               una sola vez (LLENA_LINEA, 62-76 s) tres en linea recta abren un pozo
#               a proposito; a los 100 s se vacia. 120 s (antes 90: entraban casi a la
#               vez a una rejilla apretada y cada corrillo de tres era una escision).
#   v21         LAS DEMOS TOMAN EL MUNDO DE FASE1 DONDE ESTA Y NO TOCAN SU GIRO. Hasta la
#               v20, al entrar se guardaba el mundo y al salir se devolvia (el planeta
#               volvia atras: ciclos, conchas y lo construido durante la demo); la
#               probabilidad y la huella volvian al mundo de la entrada en cada caso
#               (mundo = 'base') y despejaban celdas; la fila de la huella enterraba 7
#               conchas de golpe; GENoZilla rehacia el mundo en cada capitulo, enterraba 6
#               conchas para sus zanjas y ponia Barsperturn 450 (45 y 9 en el primero y el
#               ultimo). Ahora ninguna demo guarda, devuelve, vacia ni entierra el mundo,
#               ni cambia Barsperturn: el planeta gira siempre con los parametros de FASE1
#               (y su giro vivo) y cierra sus ciclos con sus reglas. Los parametros de la
#               demo si se devuelven al salir. Si el mundo aun no tiene lo que un caso
#               necesita (dos celdas vacias bajo la sala para medir la probabilidad;
#               conchas debajo para que una fila o un grito caven), el caso espera: el
#               titulo dice «Esperando que el mundo evolucione» y para probar que, y lo
#               vuelve a mirar cada ESPERA_CADA s (Siguientecap lo salta).
#   v22         LA OBRA, PROYECTADA EN UNA PANTALLA. Soporte (pagina Sala): pantalla (por
#               defecto) o esfera (la de LEDs de antes). La pantalla cuelga en la pared del
#               fondo, pegada a la de la izquierda y al techo (la esquina de arriba a la
#               izquierda vista desde la entrada), con el render entero de FASE1 (16:9) y
#               Altopantalla de alto (3,6 m: 6,4 x 3,6 m; el planeta, el 85 % del alto,
#               unos 3 m: tres veces la esfera de 1 m). Un marco oscuro detras y un
#               proyector colgado del techo delante. Las vistas (entrada, visitante) miran a
#               la pantalla; la peana de la esfera no se dibuja. La fila 'esfera' de la
#               tabla equipos sigue: es el sitio que la gente deja libre junto al estrobo.
#   v23         GENOZILLA SIN NEFANYAMUTO. Con la fase 41, NefanyaMuto sale solo cuando el
#               mundo esta construido al 50 %: sobre el mundo vivo de FASE1 se colaba en los
#               capitulos (se comia el brote del Rescate). Cada capitulo de GENoZilla lo
#               apaga, como pone Umbralaparicion a 1, y al salir vuelve como estaba.
#   v24         LA PANTALLA, EN LA PARED DEL FONDO. Centrada (antes, en la esquina de arriba a
#               la izquierda), pegada al techo. La imagen de FASE1 la pone un GLSL MAT que saca
#               su coordenada de la posicion del punto (sala_virtual v40).
#   v25         GENOZILLA SIN PARTIDA LIBRE. La partida libre de las pruebas (motor v143,
#               Partidalibre: sin reloj, hasta que gana un bando) acabaria un capitulo en
#               cuanto ganara alguien. La demo GENoZilla la apaga mientras dura, como
#               enciende Modojuego, y al salir vuelve como estaba.
#   v26         EL PORQUE DE UN CASO QUE FALLA. La comprobacion de un caso de las demos de
#               seccion que no pasa dice ademas lo que devolvieron sus notas (prende, no
#               prende, cumbre...), los errores del caso y si espero; la de Quietos,
#               construyen, la ocupacion de sus cuatro celdas antes y despues.
#   v27         EL PORQUE DEL RESCATE DE GENOZILLA. Si el capitulo 4 (Rescatar un brote) no
#               pasa, su linea dice cuantas personas llego a haber encima del brote y en sus
#               vecinas (y cuantos aliados hacen falta) y cuanto duro la cuenta de Taliados.
#   v28         GENOZILLA SIN LA RONDA GENOZILLA. La ronda de la fase 43 (motor v147,
#               Rondagenozilla: empieza con el primer monstruo, acaba la partida a los
#               6 min) no casa con los capitulos de la demo, que fuerzan su fin de ronda:
#               la demo la apaga mientras dura y al salir vuelve como estaba.
#   v29         LA DEMO SIN EL GLOBO A LA DERECHA. Vista = juego es la vista de la entrada
#               (80 grados, 1280 x 720): sin FOV_JUEGO ni la sala en un cuadrado de 720 x 720
#               al lado de la imagen de FASE1 (sala_virtual v45).
#   v30         EL ENLACE CON FASE1 (M1 de «La sala virtual en su propio proyecto»): el
#               latido, la imagen por Spout y la luz de la fase 23 por DMX (Modoluz = dmx).
#   v31         LA SALA HACE DE CAMARA Y DE MICROFONO POR EL ENLACE (M2). La gente de la
#               sala va a FASE1 por OSC (P: mandar_publico, cuando cambia y cada 0,5 s) y
#               el microfono por el Touch Out audio_enlace (A). La sala ya no escribe la
#               tabla sala_personas de FASE1 ni le toca Fuente, Fuentemic ni Chopmic: lo
#               hace FASE1 (enlace_sala, fase 44) con lo que llega, y lo devuelve sola si
#               la sala calla. Fuera alimentar_entra, alimentar_sale y su pub_guardado;
#               las demos ya no ponen Fuente ni guardan la tabla.
#   v32         EL DIRECTOR DE LAS DEMOS SE VA A FASE1 (M3). Las personas, el microfono y
#               el director estan en sala_comun.py (el Text DAT sala_comun, el mismo texto
#               que carga FASE1 en la fase 45); este modulo lo ejecuta al cargarse y pone
#               sus ganchos (cfg, ahora, equipos...). Las demos las juega FASE1 (demo_sala,
#               Demosala): la sala recibe por E lo que tiene que dibujar (su gente, los
#               tramos de cada persona; el titulo, el rotulo y la cabecera ya escritos) y
#               lo pone en su _GZ (espejo_estado, espejo_gente: el mismo dibujo y el mismo
#               sonido que con el director aqui). Demo, Capitulo y Siguientecap son ordenes
#               para FASE1 (K: demo, caso, siguiente, salir); Demo y Capitulo siguen a los
#               de FASE1. La sala le manda su geometria (K sala: Ancho, Fondo, Alto,
#               Personas y la tabla equipos) para que su gente ande por esta sala. Al ver
#               una demo por E, la pagina Sala se pone en vista de demo (SALA_DEMO) y al
#               acabar vuelve. La sala ya no busca a FASE1 en el proyecto: la linea MICRO
#               del monitor llega por E. Buclecap, Guion y Siguecamara pasan a FASE1
#               (Buclesala, Guionsala, Siguecamarasala).
#   v33         LA SALA EN SU PROPIO PROYECTO (M4 y M5, Sala.toe). La imagen de FASE1
#               llega solo por Spout (spout_fase1, directo a la esfera y a la pantalla):
#               fuera imagen_indice (el Switch TOP imagen_fase1 y la imagen local, el
#               Select TOP del out_render de FASE1). alimentar_tick sin FASE1 (F).
# =============================================================================
SALA_VERSION = 'sala v35'
FPS_SALA = 30               # v34: Sala.toe es una maqueta: dibuja a esto y deja la GPU a Estratos

import math


# v32 (M3): lo comun con FASE1 (sala_comun.py, en el Text DAT sala_comun de este
# componente): las personas, el microfono y el director de las demos. Se ejecuta dentro
# de este modulo: sus funciones son de aqui y las de abajo tapan sus ganchos.
def _texto_comun():
    d = parent().op('sala_comun')
    if d is None:
        raise RuntimeError('falta el Text DAT sala_comun: relanza sala_virtual.py')
    return d.text


exec(compile(_texto_comun(), 'sala_comun', 'exec'), globals())

INST_CHANS = ['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz', 'r', 'g', 'b']
DUMMY_ROW = [0.0, -9999.0, 0.0, 0, 0, 0, 0.001, 0.001, 0.001, 0, 0, 0]

OJOS = 1.65                 # m: la altura de la camara del visitante
VEL_VISITANTE = 0.45        # m/s: el visitante pasea mas despacio que el publico
PARADA_VISITANTE = 9.0      # s que se para en cada punto
PUNTOS_VISITANTE = 6        # puntos de su paseo (vuelve a empezar)
HAZ_MAX = 8.0               # m: largo maximo de un haz de luz
HAZ_K = 0.10                # brillo de un haz con Bruma 1 y el foco a tope
COL_ESFERA_DEF = (0.35, 0.55, 0.75)     # la luz de la esfera si no se puede medir su imagen

COL_SUELO = (0.10, 0.10, 0.11)
COL_PARED = (0.17, 0.17, 0.18)
COL_ZONA = (0.10, 0.38, 0.42)
COL_PUERTA = (0.55, 0.40, 0.12)
# v3: las lineas (Constant MAT: se ven aunque la sala este a oscuras)
LIN_ARISTA = (0.55, 0.55, 0.58)         # las aristas de la sala
LIN_PARED = (0.16, 0.16, 0.18)          # la reticula de 1 m en paredes y suelo
LIN_GRID = (0.06, 0.32, 0.35)           # su reticula
GRID_ZONA = 0.5                         # m entre dos lineas de la reticula del publico
GRID_SALA = 1.0                         # m entre dos lineas de la reticula de la sala
GROSOR = 0.07                           # m: el grueso de una arista (mas que la pared, 0,05: si no, queda dentro)
PUERTA_ANCHO = 1.2
COL_EQUIPO = dict(altavoz=(0.05, 0.05, 0.06), sub=(0.05, 0.05, 0.06), micro=(0.75, 0.75, 0.78),
                  camara=(0.35, 0.35, 0.38), foco=(0.20, 0.20, 0.22), estrobo=(0.30, 0.30, 0.32),
                  esfera=(0.22, 0.22, 0.24))
TAM_EQUIPO = dict(altavoz=(0.32, 0.50, 0.30), sub=(0.60, 0.50, 0.60), micro=(0.06, 0.18, 0.06),
                  camara=(0.28, 0.08, 0.12), foco=(0.22, 0.28, 0.22), estrobo=(0.40, 0.16, 0.20))



# =============================================================================
# ADAPTADOR TOUCHDESIGNER
# =============================================================================
# Lo de aqui abajo usa parent(), op() y absTime: solo funciona dentro de
# TouchDesigner (o del simulado de pruebas/).

_SALA = dict(t0=None, frame=None, equipos=None, audio=None, t_audio=None, forzar=False, manuales=[],
             col_esfera=None, col_frame=None, rotulo=None, rotulo_frame=None)
ROTULO_CADA = 15            # v5: el rotulo se rehace cada 15 fotogramas (un cuarto de segundo)
MODOS_LUZ = ['apagado', 'prueba', 'dmx']        # v30: dmx, la de la fase 23 (por defecto)
SOPORTES = ['pantalla', 'esfera']        # v22: donde se ve la obra (la pantalla proyectada, por defecto)
SOPORTES_ETIQUETAS = ['Pantalla proyectada (en la pared del fondo)', 'Esfera de LEDs (1 m)']
PANT_ALTO = 3.6             # v22: m de alto de la pantalla (el planeta, ENCUADRE de ese alto: ~3 m)
PANT_ASPECTO = 16.0 / 9.0   # el render de FASE1, entero
PANT_MARGEN = 0.12          # m de la pantalla al techo (y a las paredes, si no cabe a lo ancho)
PANT_SEPARA = 0.06          # m de la pantalla a la pared del fondo (el marco, detras)
PANT_MARCO = 0.08           # m que el marco sobresale por cada lado
COL_MARCO = (0.03, 0.03, 0.035)
COL_PROYECTOR = (0.12, 0.12, 0.13)
VISTAS = ['visitante', 'entrada', 'orbita', 'cenital', 'juego']   # v2; hasta la v1, libre (= orbita) y cenital
# v13: juego, la sala desde la entrada a la izquierda y la imagen de FASE1 a la derecha


def _p(name, default):
    try:
        p = getattr(parent().par, name, None)
        if p is None:
            return default
        v = p.eval()
        if isinstance(default, bool):
            return bool(v)
        if isinstance(default, int):
            return int(v) if not isinstance(v, str) else v
        if isinstance(default, float):
            return float(v)
        return v
    except Exception:
        return default


def _menu(name, opciones, defecto):
    v = _p(name, opciones[defecto])
    if isinstance(v, str):
        return opciones.index(v) if v in opciones else defecto
    try:
        return int(v)
    except Exception:
        return defecto


def cfg():
    return dict(activa=bool(_p('Activa', True)),
                ancho=max(2.0, _p('Ancho', 8.0)), fondo=max(2.0, _p('Fondo', 6.0)), alto=max(2.0, _p('Alto', 4.0)),
                personas=_personas_dibujadas(),
                ruido_publico=max(0.0, _p('Ruidopublico', 0.05)), reaccion=max(0.0, _p('Reaccion', 3.0)),
                volumen_drone=max(0.0, _p('Volumendrone', 0.5)),
                modo_luz=_menu('Modoluz', MODOS_LUZ, LUZ_DMX), hz_prueba=_p('Hzprueba', 2.5),
                luz_casa=max(0.0, _p('Luzcasa', 0.06)), vista=_menu('Vista', VISTAS, 0),
                bruma=max(0.0, min(1.0, _p('Bruma', 0.5))), demo=_demo_dibujada(),
                sigue_camara=False,             # v32: Siguecamara es de FASE1 (Siguecamarasala)
                luz_esfera=max(0.0, _p('Luzesfera', 0.0)), giro_esfera=_p('Girosfera', 0.0),
                inclina_esfera=_p('Inclinasfera', 0.0),
                monigotes=bool(_p('Monigotes', True)), arco_quietud=bool(_p('Arcoquietud', False)),
                col_monigote=(_p('Colormonigoter', COL_MONIGOTE[0]), _p('Colormonigoteg', COL_MONIGOTE[1]),
                              _p('Colormonigoteb', COL_MONIGOTE[2])),
                capitulo=_menu('Capitulo', CAP_NOMBRES, 0), buclecap=True, guion=True,   # v32: de FASE1
                alimentar=bool(_p('Alimentar', True)),
                soporte=_menu('Soporte', SOPORTES, 0), alto_pantalla=_p('Altopantalla', PANT_ALTO),   # v22
                **_luz_dmx_cfg())                                       # v30: la luz por DMX


def _demo_dibujada():
    """v32: la demo cuya gente dibuja la sala: la que juega FASE1 (E); sin ella, la vacia."""
    d = _GZ.get('demo') if _GZ.get('activo') else None
    return DEMOS.index(d) if d in DEMOS else DEMOS.index('vacia')


def _personas_dibujadas():
    """v32: la gente de la sala llena: la de FASE1 (E) en su demo; si no, Personas."""
    e = _ESPEJO.get('estado') or {}
    if _GZ.get('activo') and e.get('personas') is not None:
        return max(0, int(e['personas']))
    return max(0, int(_p('Personas', 18)))


def demo_elegida():
    """v32: la Demo de la pagina Sala (la orden; la juega FASE1)."""
    return str(_p('Demo', 'vacia'))


def _luz_dmx_cfg():
    """v30: lo que la luz de Modoluz = dmx necesita en cfg (una vez por fotograma)."""
    if _ENLACE.get('dmx_frame') != absTime.frame:
        _ENLACE['dmx_frame'] = absTime.frame
        _ENLACE['dmx_cfg'] = dict(dmx=(dmx_canales(), dmx_patch()), dmx_destellos=tuple(_ENLACE['destellos']))
    return _ENLACE['dmx_cfg']


def ahora():
    """Segundos desde que se abrio la sala (Reiniciarsala la vuelve a abrir)."""
    if _SALA['t0'] is None:
        _SALA['t0'] = absTime.seconds
    return absTime.seconds - _SALA['t0']


def reiniciar(t=None):
    _SALA['t0'] = absTime.seconds if t is None else absTime.seconds - t
    _PLANES.clear()


def equipos(frame=None):
    """Las filas de la tabla 'equipos' (se releen una vez por fotograma)."""
    if _SALA['equipos'] is not None and _SALA['frame'] == absTime.frame:
        return _SALA['equipos']
    out = []
    t = parent().op('equipos')
    if t is not None:
        for r in range(1, t.numRows):
            e = fila_equipo([t[r, c].val if t[r, c] is not None else '' for c in range(len(COLS_EQUIPOS))])
            if e is not None:
                out.append(e)
    _SALA['equipos'], _SALA['frame'] = out, absTime.frame
    return out


def equipo(nombre):
    return next((e for e in equipos() if e['nombre'] == nombre), None)


def valor(nombre, que, frame=None):
    """Para las expresiones de las Light COMP y las camaras: tx ty tz rx ry
    (hacia donde apunta), cono (el angulo del foco) y r g b d (su luz)."""
    try:
        e = equipo(nombre)
        if e is None:
            return 0.0
        if que in ('tx', 'ty', 'tz'):
            return e['pos'][('tx', 'ty', 'tz').index(que)]
        if que in ('rx', 'ry'):
            return giro_hacia(e['eje'])[0 if que == 'rx' else 1]
        if que == 'cono':
            return e['tam']
        c = cfg()
        if not c['activa']:
            return 0.0
        l = luz_de(c, e, ahora())
        return l[('r', 'g', 'b', 'd').index(que)]
    except Exception:
        return 0.0


def paseo_visitante(cfg, t, evitar=()):
    """(x, z) del visitante en t: pasea a VEL_VISITANTE entre PUNTOS_VISITANTE
    puntos de la sala (lejos de la esfera y del estrobo), se para
    PARADA_VISITANTE s en cada uno y vuelve a empezar. Sin azar ni estado."""
    pts = [(0.0, 0.5 * cfg['fondo'] - 0.8)]
    pts += [_punto(cfg, 777, 0, k, evitar) for k in range(PUNTOS_VISITANTE)]
    tramos = []
    for k, p in enumerate(pts):
        q = pts[(k + 1) % len(pts)]
        tramos.append((p, p, PARADA_VISITANTE))
        tramos.append((p, q, math.hypot(q[0] - p[0], q[1] - p[1]) / VEL_VISITANTE))
    T = sum(d for _, _, d in tramos)
    u = t % T if T > 0 else 0.0
    for p, q, d in tramos:
        if u <= d or d <= 0:
            f = 0.0 if d <= 0 else u / d
            f = f * f * (3.0 - 2.0 * f)             # arranca y se para sin tirones
            return (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)
        u -= d
    return pts[0]


def es_pantalla(c=None):
    """v22: la obra se ve en la pantalla proyectada (Soporte = pantalla), no en la esfera."""
    c = c or cfg()
    return SOPORTES[c.get('soporte', 0) % len(SOPORTES)] == 'pantalla'


def pantalla_rect(c=None):
    """v22: la pantalla en la pared del fondo (v24: centrada; antes, en la esquina de la
    izquierda), pegada al techo: dict con
    x0 x1 y0 y1 (sus bordes), z (su plano), w h (ancho y alto) y cx cy (su centro). El
    alto es Altopantalla (como mucho el de la sala menos los margenes) y el ancho, 16:9;
    si no cabe a lo ancho, se encoge."""
    c = c or cfg()
    hx, hz = 0.5 * c['ancho'], 0.5 * c['fondo']
    h = max(0.5, min(float(c.get('alto_pantalla', PANT_ALTO)), c['alto'] - 2.0 * PANT_MARGEN))
    w = h * PANT_ASPECTO
    if w > c['ancho'] - 2.0 * PANT_MARGEN:
        w = c['ancho'] - 2.0 * PANT_MARGEN
        h = w / PANT_ASPECTO
    x0, y1 = -0.5 * w, c['alto'] - PANT_MARGEN          # v24: centrada en la pared del fondo
    return dict(x0=x0, x1=x0 + w, y0=y1 - h, y1=y1, z=-hz + PANT_SEPARA, w=w, h=h, cx=x0 + 0.5 * w,
                cy=y1 - 0.5 * h)


def pantalla(que, frame=None):
    """v22: para las expresiones del Geometry COMP 'pantalla' (un cuadrado de 1 x 1 en XY):
    tx ty tz (su centro) y sx sy (su ancho y su alto)."""
    try:
        c = cfg()
        if que == 'scale':                  # sin Soporte = pantalla, casi 0 (no se ve)
            return 1.0 if es_pantalla(c) else OCULTA
        r = pantalla_rect(c)
        return dict(tx=r['cx'], ty=r['cy'], tz=r['z'], sx=r['w'], sy=r['h'])[que]
    except Exception:
        return 0.0


OCULTA = 1e-4               # v22: la escala de la obra que no es el Soporte (los render la llevan igual)


def escala_esfera(frame=None):
    """v22: la escala del Geometry COMP de la esfera: 1 con Soporte = esfera; si no, casi 0."""
    try:
        return OCULTA if es_pantalla() else 1.0
    except Exception:
        return 1.0


def obra(c=None, eq=None):
    """v22: el punto donde se ve la obra: el centro de la pantalla o el de la esfera."""
    c = c or cfg()
    if es_pantalla(c):
        r = pantalla_rect(c)
        return (r['cx'], r['cy'], r['z'])
    eq = equipos() if eq is None else eq
    esf = next((e for e in eq if e['tipo'] == 'esfera'), None)
    return esf['pos'] if esf is not None else (0.0, 1.3, -0.5 * c['fondo'])


def ojos(c=None, frame=None):
    """(posicion, a donde mira) de la camara principal segun Vista."""
    c = c or cfg()
    eq = equipos()
    esf = next((e for e in eq if e['tipo'] == 'esfera'), None)
    mira = obra(c, eq)              # v22: la pantalla (o la esfera)
    modo = VISTAS[c['vista'] % len(VISTAS)]
    if modo == 'visitante':
        x, z = paseo_visitante(c, ahora(), evitar_de(eq))
        return (x, OJOS, z), mira
    if modo in ('entrada', 'juego'):          # v13: juego, desde la entrada (v29: el monitor entero)
        return vista_entrada(c, esf, modo)
    if modo == 'cenital':
        cam = next((e for e in eq if e['tipo'] == 'camara'), None)
        p = cam['pos'] if cam is not None else (0.0, 3.5, 0.0)
        return p, (p[0], 0.0, p[2] - 0.3)
    a = math.radians(_p('Orbita', 30.0))
    R = _p('Distancia', 11.0)
    return (R * math.sin(a), _p('Alturavista', 5.0), R * math.cos(a)), (0.0, 1.0, 0.0)


ENTRADA_ATRAS = 2.2         # v3: m por detras de la puerta (la pared de la entrada esta abierta)
ENTRADA_ALTO = 2.8          # m: algo por encima de los ojos, para ver la reticula del suelo


def vista_entrada(c, esf=None, modo='entrada'):
    """(posicion, a donde mira) de la vista entrada (v3): un poco por detras
    de la puerta y por encima de la gente, mirando hacia abajo y hacia el
    fondo, entre el centro del suelo del publico y la esfera. Se ven la
    reticula del publico entera, la esfera en su esquina y las paredes en
    perspectiva."""
    hz = 0.5 * c['fondo']
    p = (0.0, min(ENTRADA_ALTO, c['alto'] - 0.3), hz + ENTRADA_ATRAS)
    if es_pantalla(c):              # v22: inclinada para que quepa la pantalla entera, hasta su borde de arriba
        r = pantalla_rect(c)
        v = 2.0 * math.degrees(math.atan(math.tan(math.radians(0.5 * 80.0)) * 720.0 / 1280.0))
        arriba = math.degrees(math.atan2(r['y1'] - p[1], p[2] - r['z']))
        cab = math.radians(arriba - (0.5 * v - ENTRADA_HOLGURA))
        zm = -0.2 * hz                  # hacia el fondo, como con la esfera
        return p, (0.3 * r['cx'], p[1] + math.tan(cab) * (p[2] - zm), zm)
    if esf is None:
        return p, (0.0, 0.0, -0.25 * hz)
    return p, (0.3 * esf['x'], 0.25 * esf['y'], 0.2 * esf['z'])


ENTRADA_HOLGURA = 3.0       # v22: grados entre el borde de arriba de la pantalla y el del cuadro

CENITAL_ASPECTO = 320.0 / 288.0     # render_cenital (y la miniatura, 200 x 180, v9)


def fov_cenital(c=None, frame=None):
    """v7: el angulo horizontal (grados) de la camara cenital para que vea
    todo el suelo de la sala desde donde esta en la tabla, con 2 grados de
    holgura. Ojo: una Femto Bolt en NFOV ve unos 75 x 65 grados; a 3,5 m
    no cubre 8 x 6 m."""
    c = c or cfg()
    cam = next((e for e in equipos() if e['tipo'] == 'camara'), None)
    x, y, z = cam['pos'] if cam is not None else (0.0, 3.5, 0.0)
    y = max(0.5, y)
    medio_x = 0.5 * c['ancho'] + abs(x)
    medio_z = 0.5 * c['fondo'] + abs(z)
    h = math.atan(medio_x / y)
    v = math.atan(math.tan(math.atan(medio_z / y)) * CENITAL_ASPECTO)     # el fondo, en angulo horizontal
    return min(170.0, 2.0 * math.degrees(max(h, v)) + 2.0)


def vista(que, frame=None):
    """La camara principal (Vista): tx ty tz de su posicion, mx my mz de a
    donde mira (el Null 'mirada'), y fov."""
    try:
        c = cfg()
        p, m = ojos(c)
        if que == 'fov':
            modo = VISTAS[c['vista'] % len(VISTAS)]
            return fov_cenital(c) if modo == 'cenital' else {'entrada': 80.0, 'juego': 80.0}.get(modo, 62.0)
        if que in ('mx', 'my', 'mz'):
            return m[('mx', 'my', 'mz').index(que)]
        return p[('tx', 'ty', 'tz').index(que)]
    except Exception:
        return 0.0


def haz(e):
    """(largo, diametro) del haz de un foco o del estrobo: hasta el suelo,
    como mucho HAZ_MAX."""
    L = _largo(e['eje'])
    dy = e['eje'][1] / L if L > 1e-9 else -1.0
    largo = HAZ_MAX if dy > -0.05 else min(HAZ_MAX, e['y'] / -dy)
    return largo, 2.0 * largo * math.tan(math.radians(min(170.0, e['tam']) / 2.0))


def _media(ch):
    try:
        v = list(ch.vals)
    except Exception:
        v = [float(ch.eval())]
    return sum(v) / float(len(v)) if v else 0.0


def color_esfera(frame=None):
    """(r, g, b) medio de la imagen de la esfera, una vez por fotograma; si
    no se puede medir (o Luzesfera = 0), COL_ESFERA_DEF. v5: lo lee del TOP
    to CHOP 'esfera_color' (descarga diferida); antes, numpyArray() sobre
    'esfera_media' bajaba la textura de la GPU en el momento y paraba el
    fotograma (15 ms en luz_esfera, segun el inspector de rendimiento)."""
    if _SALA['col_esfera'] is not None and _SALA['col_frame'] == absTime.frame:
        return _SALA['col_esfera']
    col = COL_ESFERA_DEF
    if cfg()['luz_esfera'] > 0:
        try:
            ch = parent().op('esfera_color')
            if ch is not None and ch.numChans >= 3:
                col = tuple(max(0.0, min(1.0, _media(ch[k]))) for k in range(3))
        except Exception:
            pass
    _SALA['col_esfera'], _SALA['col_frame'] = col, absTime.frame
    return col


def hacia_esfera(c=None):
    """v10: el punto (x, z) al que mira el planeta: donde esta la camara de la
    vista entrada, la que mira la sala desde la puerta (antes, el centro de la
    sala, que desde la entrada lo dejaba unos 40 grados de lado)."""
    c = c or cfg()
    return (0.0, 0.5 * c['fondo'] + ENTRADA_ATRAS)


def giro_esfera(frame=None):
    """El giro (ry, grados) de la esfera para que su +Z, donde el Script SOP
    'frente' pone la imagen de FASE1 de frente (v12), mire a hacia_esfera(),
    mas Girosfera para ajustarlo a mano."""
    try:
        e = equipo('esfera')
        if e is None:
            return 0.0
        c = cfg()
        hx, hz = hacia_esfera(c)
        return math.degrees(math.atan2(hx - e['x'], hz - e['z'])) + float(c['giro_esfera'])
    except Exception:
        return 0.0


def inclina_esfera(frame=None):
    """v11: la inclinacion (rx, grados) del Transform SOP 'inclinar' de la
    esfera, para que el planeta mire hacia arriba, a la altura de la camara de
    la entrada (a 2,8 m; la esfera, a 1,3): sin ella, el centro de la imagen
    queda en el ecuador de la bola y desde la entrada parece mirar al suelo.
    Inclinasfera suma grados hacia arriba. Negativo: girar sobre X hacia
    atras levanta el +Z."""
    try:
        e = equipo('esfera')
        if e is None:
            return 0.0
        c = cfg()
        hx, hz = hacia_esfera(c)
        alto = min(ENTRADA_ALTO, c['alto'] - 0.3)
        elev = math.degrees(math.atan2(alto - e['y'], math.hypot(hx - e['x'], hz - e['z'])))
        return -(elev + float(c['inclina_esfera']))
    except Exception:
        return 0.0


def luz_esfera(que, frame=None):
    """La luz de la esfera (Light COMP luz_esfera): tx ty tz y r g b d. v22: con la
    pantalla, medio metro delante de su centro."""
    try:
        e = equipo('esfera')
        if que in ('tx', 'ty', 'tz'):
            if es_pantalla():
                x, y, z = obra()
                return (x, y, z + 0.5)[('tx', 'ty', 'tz').index(que)]
            return e['pos'][('tx', 'ty', 'tz').index(que)] if e is not None else 0.0
        if que == 'd':                      # v4: Luzesfera (0 por defecto: la mancha en la pared sobraba)
            c = cfg()
            return c['luz_esfera'] if c['activa'] else 0.0
        return color_esfera()[('r', 'g', 'b').index(que)]
    except Exception:
        return 0.0


def _filas_sala(c):
    W, F, H = c['ancho'], c['fondo'], c['alto']
    hx, hz = W / 2.0, F / 2.0
    return [[0, -0.02, 0, 0, 0, 0, W, 0.02, F] + list(COL_SUELO),
            [0, 0, -hz, 0, 0, 0, W, H, 0.05] + list(COL_PARED),
            [-hx, 0, 0, 0, 0, 0, 0.05, H, F] + list(COL_PARED),
            [hx, 0, 0, 0, 0, 0, 0.05, H, F] + list(COL_PARED),
            [0, 0, hz, 0, 0, 0, PUERTA_ANCHO, 0.01, 0.12] + list(COL_PUERTA)]


def _marcas(a, b, paso):
    """Las posiciones de a a b (incluidos) cada 'paso', centradas."""
    n = max(1, int(round((b - a) / paso)))
    return [a + (b - a) * k / float(n) for k in range(n + 1)]


def _linea(p, q, col, g=GROSOR):
    """Una linea recta de p a q, paralela a un eje: una caja fina (la caja
    tiene la base en y = 0)."""
    sx, sy, sz = (max(g, abs(q[0] - p[0])), max(g, abs(q[1] - p[1])), max(g, abs(q[2] - p[2])))
    return [0.5 * (p[0] + q[0]), min(p[1], q[1]), 0.5 * (p[2] + q[2]), 0, 0, 0, sx, sy, sz] + list(col)


def _filas_lineas(c):
    """v3: el dibujo de la sala, para leerla en perspectiva aunque este a
    oscuras: las doce aristas, el umbral de la puerta, una reticula de
    GRID_ZONA m en todo el suelo (v4; antes solo en el del publico), una de
    GRID_SALA m en las tres paredes. v7: sin la zona de la camara (la
    camara cenital ve todo el suelo)."""
    W, F, H = c['ancho'], c['fondo'], c['alto']
    hx, hz = W / 2.0, F / 2.0
    y0, yz = 0.008, 0.012           # la reticula y, encima, el umbral de la puerta
    f = []
    # v4: la reticula de GRID_ZONA m cubre todo el suelo de la sala
    for x in _marcas(-hx, hx, GRID_ZONA)[1:-1]:
        f.append(_linea((x, y0, -hz), (x, y0, hz), LIN_GRID, 0.015))
    for z in _marcas(-hz, hz, GRID_ZONA)[1:-1]:
        f.append(_linea((-hx, y0, z), (hx, y0, z), LIN_GRID, 0.015))
    # las tres paredes, cada GRID_SALA m
    for x in _marcas(-hx, hx, GRID_SALA)[1:-1]:
        f.append(_linea((x, 0.0, -hz + 0.03), (x, H, -hz + 0.03), LIN_PARED, 0.012))
    for z in _marcas(-hz, hz, GRID_SALA)[1:-1]:
        for x in (-hx + 0.03, hx - 0.03):
            f.append(_linea((x, 0.0, z), (x, H, z), LIN_PARED, 0.012))
    for y in _marcas(0.0, H, GRID_SALA)[1:-1]:
        f.append(_linea((-hx, y, -hz + 0.03), (hx, y, -hz + 0.03), LIN_PARED, 0.012))
        for x in (-hx + 0.03, hx - 0.03):
            f.append(_linea((x, y, -hz), (x, y, hz), LIN_PARED, 0.012))
    # las doce aristas
    for y in (0.0, H - GROSOR):
        f.append(_linea((-hx, y, -hz), (hx, y, -hz), LIN_ARISTA))
        f.append(_linea((-hx, y, hz), (hx, y, hz), LIN_ARISTA))
        f.append(_linea((-hx, y, -hz), (-hx, y, hz), LIN_ARISTA))
        f.append(_linea((hx, y, -hz), (hx, y, hz), LIN_ARISTA))
    for x in (-hx, hx):
        for z in (-hz, hz):
            f.append(_linea((x, 0.0, z), (x, H, z), LIN_ARISTA))
    # la puerta: su umbral en el suelo, con un tope a cada lado (sin marco
    # alto: la vista entrada mira a traves de ella y lo tendria delante)
    px = 0.5 * PUERTA_ANCHO
    f.append(_linea((-px, yz, hz - 0.06), (px, yz, hz - 0.06), COL_PUERTA, 0.06))
    for x in (-px, px):
        f.append(_linea((x, 0.0, hz - 0.06), (x, 0.25, hz - 0.06), COL_PUERTA, 0.06))
    return f


def _filas_equipos(c, eq, t):
    out = []
    for e in eq:
        if e['tipo'] == 'sub':              # v6: va dentro de la peana; dibujado, sus caras y las de la
            continue                        # peana coincidian y salian rayas bajo la esfera
        if e['tipo'] == 'esfera':           # la peana; la esfera tiene su geometria
            if es_pantalla(c):              # v22: con la pantalla, ni esfera ni peana
                continue
            alto = max(0.05, e['y'] - 0.5 * e['tam'])
            out.append([e['x'], 0.0, e['z'], 0, 0, 0, 0.6 * e['tam'], alto, 0.6 * e['tam']]
                       + list(COL_EQUIPO['esfera']))
            continue
        sx, sy, sz = TAM_EQUIPO.get(e['tipo'], (0.2, 0.2, 0.2))
        col = COL_EQUIPO.get(e['tipo'], (0.5, 0.5, 0.5))
        rx, ry = giro_hacia(e['eje']) if e['tipo'] in ('altavoz', 'foco', 'estrobo') else (0.0, 0.0)
        if e['tipo'] in ('foco', 'estrobo') and c['activa']:
            l = luz_de(c, e, t)             # el aparato se enciende con su luz
            col = tuple(max(a, b * l[3]) for a, b in zip(col, l[:3]))
        out.append([e['x'], e['y'] - 0.5 * sy, e['z'], rx, ry, 0, sx, sy, sz] + list(col))
    if es_pantalla(c):                      # v22: el marco de la pantalla y el proyector
        r = pantalla_rect(c)
        out.append([r['cx'], r['y0'] - PANT_MARCO, r['z'] - 0.5 * PANT_SEPARA, 0, 0, 0, r['w'] + 2 * PANT_MARCO,
                    r['h'] + 2 * PANT_MARCO, 0.5 * PANT_SEPARA] + list(COL_MARCO))
        out.append([r['cx'], c['alto'] - 0.45, r['z'] + PROYECTOR_A, 0, 0, 0, 0.45, 0.18, 0.40] + list(COL_PROYECTOR))
        out.append([r['cx'], c['alto'] - 0.27, r['z'] + PROYECTOR_A, 0, 0, 0, 0.04, 0.27, 0.04] + list(COL_PROYECTOR))
    return out


PROYECTOR_A = 4.2           # v22: m de la pantalla al proyector (colgado del techo, delante)


def _filas_personas(c, eq, t):
    """El cuerpo de cada persona. v13: con Monigotes, las cajas de su monigote (cuerpo,
    brazos y piernas; ver piezas_personas); sin el, un tronco de toda su altura, de ropa
    oscura (v4: sin cabeza)."""
    if c.get('monigotes', True):
        return piezas_personas(c, eq, t)['cajas']
    out = []
    for i, x, z, h, _ in personas(c, t, evitar_de(eq)):
        col = (0.10 + 0.22 * h01(i, 11), 0.10 + 0.22 * h01(i, 12), 0.10 + 0.22 * h01(i, 13))
        out.append([x, 0.0, z, 0, 0, 0, TRONCO[0], h, TRONCO[1]] + list(col))
    return out


# -----------------------------------------------------------------------------
# v13: monigotes de hombre y de mujer (los letreros de los aseos)
# -----------------------------------------------------------------------------
# Un monigote es un punado de piezas instanciadas, con la coronilla a la altura de
# la persona y dentro de la huella del tronco (TRONCO, 0,42 x 0,26 m, girado como
# ella): la camara cenital y la fase 24 los ven igual. Las medidas del encargo son
# para ALTURA_REF; lo vertical escala con la altura y lo ancho se encaje en el ancho
# del tronco (los brazos del hombre, a sus lados, sumaban 0,52 m: ANCHO_K). Las
# piernas se balancean BALANCEO grados con la fase de lo andado; quietos, rectas.

TRONCO = (0.42, 0.26)       # m: ancho y fondo del tronco (y de la huella del monigote)
ALTURA_REF = 1.75           # m: la altura de las medidas del monigote
ANCHO_K = 0.42 / 0.52       # lo ancho, encajado en el tronco
CABEZA = 0.22
CUELLO = 0.02
CUERPO = (0.36, 0.48, 0.20)             # hombre: caja de hombros redondeados
HOMBROS = 0.10                          # alto de la elipse de los hombros
VESTIDO = (0.16, 0.42, 0.52)            # mujer: cono truncado (arriba, abajo, alto)
BRAZO = (0.08, 0.50, 0.08)
BRAZO_MUJER = 0.42
PIERNA = (0.10, 0.12)                   # hombre (ancho, fondo)
PIERNA_MUJER = (0.06, 0.08)
BALANCEO = 15.0             # grados de las piernas al andar
ZANCADA = 2.0 * PASO * VELOCIDAD        # m de una vuelta del balanceo (dos pasos)
COL_MONIGOTE = (0.93, 0.91, 0.86)
ARCO_R = 0.34               # m: radio del arco de quietud
ARCO_SEGS = 24
ARCO_ANCHO = 0.035



def _fila_pieza(px, y, pz, rx, ry, sx, sy, sz, col):
    return [px, y, pz, rx, ry, 0.0, sx, sy, sz] + list(col)


def piezas_monigote(i, x, z, h, rumbo, andado, andando, col=COL_MONIGOTE):
    """Las piezas del monigote de la persona i: dict(cajas, bolas, conos), filas de
    instancia (tx ty tz rx ry rz sx sy sz r g b). Cajas y conos con la base en ty;
    bolas centradas. Hombre si i es par; mujer si es impar."""
    s = h / ALTURA_REF
    ca, sa = math.cos(rumbo), math.sin(rumbo)
    ry = math.degrees(rumbo)

    def lado(d):                        # d metros a la derecha de la persona (su +x)
        return x + d * ca, z - d * sa
    th = BALANCEO * math.sin(2.0 * math.pi * andado / ZANCADA) if andando else 0.0
    cajas, bolas, conos = [], [], []
    cab = CABEZA * s
    bolas.append(_fila_pieza(x, h - 0.5 * cab, z, 0.0, ry, cab, cab, cab, col))
    arriba = h - cab - CUELLO * s                   # los hombros
    if i % 2 == 0:                                  # hombre
        w = CUERPO[0] * ANCHO_K
        abajo = arriba - CUERPO[1] * s              # la cadera
        cajas.append(_fila_pieza(x, abajo, z, 0.0, ry, w, arriba - abajo - 0.5 * HOMBROS * s, CUERPO[2], col))
        bolas.append(_fila_pieza(x, arriba - 0.5 * HOMBROS * s, z, 0.0, ry, w, HOMBROS * s, CUERPO[2], col))
        bw = BRAZO[0] * ANCHO_K
        for sg in (-1.0, 1.0):
            bx, bz = lado(sg * 0.5 * (w + bw))
            cajas.append(_fila_pieza(bx, arriba - 0.03 * s - BRAZO[1] * s, bz, 0.0, ry, bw, BRAZO[1] * s, BRAZO[2], col))
        pw, pf, sep = PIERNA[0] * ANCHO_K, PIERNA[1], 0.5 * w - 0.5 * PIERNA[0] * ANCHO_K - 0.01
    else:                                           # mujer: el vestido
        abajo = arriba - VESTIDO[2] * s             # el bajo del vestido
        conos.append(_fila_pieza(x, abajo, z, 0.0, ry, VESTIDO[1] * ANCHO_K, VESTIDO[2] * s,
                                 min(TRONCO[1], VESTIDO[1] * ANCHO_K), col))
        bw = BRAZO[0] * ANCHO_K
        for sg in (-1.0, 1.0):                      # los brazos salen del vestido
            bx, bz = lado(sg * (0.5 * TRONCO[0] - 0.5 * bw - 0.025))
            cajas.append(_fila_pieza(bx, arriba - 0.03 * s - BRAZO_MUJER * s, bz, 0.0, ry, bw, BRAZO_MUJER * s,
                                     BRAZO[2], col))
        pw, pf, sep = PIERNA_MUJER[0], PIERNA_MUJER[1], 0.06
    for sg in (-1.0, 1.0):                          # las piernas, del suelo a la cadera (o al bajo)
        hx, hz = lado(sg * sep)
        a = math.radians(sg * th)
        L = abajo
        fx, fz = hx - L * math.sin(a) * sa, hz - L * math.sin(a) * ca
        cajas.append(_fila_pieza(fx, abajo - L * math.cos(a), fz, sg * th, ry, pw, L, pf, col))
    return dict(cajas=cajas, bolas=bolas, conos=conos)


def filas_arco(x, z, frac, col=AMBAR):
    """El arco de quietud: ARCO_SEGS cajas finas en el suelo, alrededor de los pies,
    desde el fondo de la sala y en el sentido de las agujas del reloj (visto desde
    arriba), las que cubre frac (0-1)."""
    n = int(round(max(0.0, min(1.0, frac)) * ARCO_SEGS))
    largo = 2.0 * math.pi * ARCO_R / ARCO_SEGS * 0.92
    out = []
    for j in range(n):
        f = 2.0 * math.pi * (j + 0.5) / ARCO_SEGS
        out.append([x + ARCO_R * math.sin(f), 0.004, z - ARCO_R * math.cos(f), 0.0, -math.degrees(f), 0.0,
                    largo, 0.01, ARCO_ANCHO] + list(col))
    return out


_PIEZAS = dict(clave=None, out=None)


def piezas_personas(c, eq, t, t_arco=None):
    """Las piezas de todo el publico en t: dict(cajas, bolas, conos, arcos), una vez por
    instante. Sin Monigotes, los troncos en cajas y nada mas."""
    clave = (t, c.get('monigotes', True), c.get('arco_quietud', False), tuple(c.get('col_monigote', COL_MONIGOTE)),
             n_personas(c), c.get('demo', 0), t_arco)
    if _PIEZAS['clave'] == clave:
        return _PIEZAS['out']
    out = dict(cajas=[], bolas=[], conos=[], arcos=[])
    ev = evitar_de(eq)
    col = tuple(c.get('col_monigote', COL_MONIGOTE))
    ta = t_arco if t_arco is not None else arco_segundos(c)
    for i in range(n_personas(c)):
        e = estado_persona(c, i, t, ev)
        if e is None:
            continue
        h = altura(i)
        if c.get('monigotes', True):
            pz = piezas_monigote(i, e['x'], e['z'], h, e['rumbo'], e['andado'], e['andando'], col)
            for k in ('cajas', 'bolas', 'conos'):
                out[k] += pz[k]
        else:
            cl = (0.10 + 0.22 * h01(i, 11), 0.10 + 0.22 * h01(i, 12), 0.10 + 0.22 * h01(i, 13))
            out['cajas'].append([e['x'], 0.0, e['z'], 0, 0, 0, TRONCO[0], h, TRONCO[1]] + list(cl))
        if ta and not e['andando'] and e['quieto'] > 0.0:
            out['arcos'] += filas_arco(e['x'], e['z'], e['quieto'] / ta)
    _PIEZAS.update(clave=clave, out=out)
    return out


def _puntos_pieza(np, f, forma, px=0.02):
    """Puntos de dentro de una pieza (fila de instancia) en el mundo, cada px/2 o menos:
    caja y cono con la base en ty, bola centrada; giro rx y luego ry (el orden xyz de
    las instancias)."""
    n = [max(3, int(math.ceil(2.0 * abs(f[6 + k]) / px))) for k in range(3)]
    u = (np.arange(n[0]) + 0.5) / n[0] - 0.5
    v = (np.arange(n[1]) + 0.5) / n[1]
    w = (np.arange(n[2]) + 0.5) / n[2] - 0.5
    U, V, Wz = [a.ravel() for a in np.meshgrid(u, v, w, indexing='ij')]
    if forma == 'bola':
        V = V - 0.5
        dentro = U * U + V * V + Wz * Wz <= 0.25
        U, V, Wz = U[dentro], V[dentro], Wz[dentro]
    elif forma == 'cono':               # el radio va de 0,5 abajo a VESTIDO[0] / VESTIDO[1] x 0,5 arriba
        r = 0.5 + (0.5 * VESTIDO[0] / VESTIDO[1] - 0.5) * V
        dentro = U * U + Wz * Wz <= r * r
        U, V, Wz = U[dentro], V[dentro], Wz[dentro]
    px, py, pz = U * f[6], V * f[7], Wz * f[8]
    a, b = math.radians(f[3]), math.radians(f[4])
    py, pz = py * math.cos(a) - pz * math.sin(a), py * math.sin(a) + pz * math.cos(a)
    px, pz = px * math.cos(b) + pz * math.sin(b), -px * math.sin(b) + pz * math.cos(b)
    return px + f[0], py + f[1], pz + f[2]


def alturas_planta(np, piezas, x0, z0, ancho, fondo, px=0.02):
    """La imagen de alturas (filas: z de z0 a z0 + fondo; columnas: x de x0 a x0 + ancho)
    de las piezas {cajas, bolas, conos}: lo que ve una camara cenital de profundidad."""
    w, h = int(round(ancho / px)), int(round(fondo / px))
    img = np.zeros(h * w)
    for k, forma in (('cajas', 'caja'), ('bolas', 'bola'), ('conos', 'cono')):
        for f in piezas.get(k, ()):
            X, Y, Z = _puntos_pieza(np, f, forma, px)
            c = ((X - x0) / px).astype(int)
            r = ((Z - z0) / px).astype(int)
            ok = (c >= 0) & (c < w) & (r >= 0) & (r < h)
            np.maximum.at(img, r[ok] * w + c[ok], Y[ok])
    return img.reshape(h, w)


def _filas_haces(c, eq, t):
    """Un cono por foco y por estrobo, del color de su luz, en la bruma: la
    punta en el aparato, la base en el suelo. Sin luz (o sin Bruma), nada."""
    out = []
    if not c['activa'] or c['bruma'] <= 0:
        return out
    for e in eq:
        if e['tipo'] not in ('foco', 'estrobo'):
            continue
        r, g, b, d = luz_de(c, e, t)
        k = HAZ_K * c['bruma'] * d
        if k <= 1e-4:
            continue
        largo, diam = haz(e)
        rx, ry = giro_hacia(e['eje'])
        out.append([e['x'], e['y'], e['z'], rx, ry, 0, diam, diam, largo, r * k, g * k, b * k])
    return out


def filas(nombre):
    """Las instancias de los Script CHOP i_sala, i_equipos, i_personas,
    (v2) i_haces y (v3) i_lineas."""
    c = cfg()
    eq = equipos()
    t = ahora()
    if nombre == 'i_sala':
        return _filas_sala(c)
    if nombre == 'i_lineas':
        return _filas_lineas(c)
    if nombre == 'i_equipos':
        return _filas_equipos(c, eq, t)
    if nombre == 'i_personas':
        return _filas_personas(c, eq, t) if c['activa'] else []
    if nombre in ('i_personas_bolas', 'i_personas_conos', 'i_arcos'):     # v13: monigotes y arcos
        if not c['activa']:
            return []
        pz = piezas_personas(c, eq, t)
        return pz[{'i_personas_bolas': 'bolas', 'i_personas_conos': 'conos', 'i_arcos': 'arcos'}[nombre]]
    if nombre == 'i_haces':
        return _filas_haces(c, eq, t)
    return []


# =============================================================================
# v30: EL ENLACE CON FASE1 (contrato_sala; el requerimiento «La sala virtual en su
# propio proyecto», paso M1)
# =============================================================================
# La sala habla con FASE1 por los canales del contrato (el Text DAT contrato_sala):
#   H  latido     osc_enlace_out (a Hostfase1:Puertofase1) cada LATIDO_CADA s, con lo
#                 que la sala recibe (rx); osc_enlace_in (Puertosala) -> osc_enlace_cb
#                 -> recibir(): los latidos de FASE1
#   V  imagen     spout_fase1 (Syphon Spout In TOP, Spoutfase1), directo a la esfera
#                 y a la pantalla (v33; hasta la v32, por el Switch TOP imagen_fase1)
#   L  luz        dmx_in (DMX In CHOP, Art-Net, Universodmx) y la tabla dmx_patch
#                 (canal, funcion, aparato): con Modoluz = dmx, los focos y el estrobo
#                 hacen lo que manda la fase 23. Cada subida del canal del estrobo es un
#                 destello: su clic en el microfono virtual y la reaccion del publico.

#   P  personas   v31: mandar_publico, por osc_enlace_out: la gente de la sala (x, z, altura;
#                 origen en el centro del suelo) cuando cambia y cada LATIDO_CADA s, con
#                 activo 0 si la sala no quiere que FASE1 la vea (Alimentar apagado y sin
#                 demo). FASE1 la pasa a su suelo y pone Fuente = simulada.
#   A  oido       v35 (contrato v4): mandar_a, por osc_enlace_out: las 16 bandas de cada
#                 bloque del microfono virtual (bloque_mic), con su numero, con Usarmic y
#                 enlace. FASE1 hace con ellas el flujo, el onset y la erosion. Hasta la v34,
#                 el audio entero por Touch Out (audio_enlace): el Touch In de FASE1 costaba
#                 ~50 ms por fotograma.

_ENLACE = dict(enl=None, t_tx=None, n_tx=0, destellos=[], n_destellos=0, estrobo_on=False, dmx_frame=None,
               dmx_cfg=None, patch_frame=None, patch=(), err=None, f_fps=None, t_fps=None, fps=0.0,
               p_clave=None, t_p=None, n_p=0, p_n=-1, eco_p=None, a_ult=None, n_a=0, eco_a=None)


def contrato():
    """El modulo del contrato (Text DAT contrato_sala), o None."""
    d = parent().op('contrato_sala')
    try:
        return d.module if d is not None else None
    except Exception:
        return None


def _enl():
    k = contrato()
    if _ENLACE['enl'] is None and k is not None:
        _ENLACE['enl'] = k.enlace_nuevo()
    return _ENLACE['enl'] or {}


def enlace_reiniciar():
    _ENLACE.update(enl=None, t_tx=None, n_tx=0, destellos=[], n_destellos=0, estrobo_on=False, dmx_frame=None,
                   dmx_cfg=None, patch_frame=None, err=None, f_fps=None, t_fps=None, fps=0.0,
                   p_clave=None, t_p=None, n_p=0, p_n=-1)


def enlace_vivo():
    k = contrato()
    return k is not None and k.enlace_vivo(_enl(), absTime.seconds)


def dmx_canales():
    """Los canales que llegan por dmx_in (canales[0] es el canal 1), 0-255."""
    o = parent().op('dmx_in')
    if o is None:
        return ()
    try:
        a = o.numpyArray()
        if a is None or not len(a):
            return ()
        return tuple(float(x[-1]) for x in a)
    except Exception:
        return ()


def dmx_patch():
    """Las filas [canal, funcion, aparato] de la tabla dmx_patch (una vez por fotograma)."""
    if _ENLACE['patch_frame'] == absTime.frame:
        return _ENLACE['patch']
    k = contrato()
    t = parent().op('dmx_patch')
    filas = []
    if t is not None and k is not None:
        for r in range(1, t.numRows):
            filas.append([t[r, c].val if t[r, c] is not None else '' for c in range(min(3, t.numCols))])
        filas = k.leer_patch(filas)
    _ENLACE['patch'] = tuple(tuple(f) for f in filas)
    _ENLACE['patch_frame'] = absTime.frame if t is not None else None     # sin la tabla, no se guarda
    return _ENLACE['patch']


def patch_defecto():
    k = contrato()
    return [list(k.COLS_PATCH)] + [[str(x) for x in f] for f in k.PATCH_DEFECTO] if k is not None else []


def _top_vivo(o):
    try:
        return o is not None and int(o.width) > 0 and not o.errors()
    except Exception:
        return False


def _fps(now):
    f = absTime.frame
    if _ENLACE['t_fps'] is not None and now > _ENLACE['t_fps']:
        _ENLACE['fps'] = (f - _ENLACE['f_fps']) / (now - _ENLACE['t_fps'])
    _ENLACE['f_fps'], _ENLACE['t_fps'] = f, now
    return _ENLACE['fps']


def rx():
    """Lo que la sala recibe de FASE1, para su latido: la imagen (V), los 24 primeros
    canales DMX (L), los destellos (F), el dimmer del foco1 por mil (D) y Modoluz (M).
    v31: y lo que manda: las personas del ultimo P (P, -1 con activo 0), cuantos P (Pn)
    y el numero del ultimo bloque de audio (A). v32: cuantos E han llegado (E) y cuantas
    ordenes K ha mandado (K)."""
    k = contrato()
    out = dict(H=_enl().get('n', 0), F=_ENLACE['n_destellos'], P=_ENLACE['p_n'], Pn=_ENLACE['n_p'],
               A=_SALA.get('n_bloque', 0), E=_ESPEJO['n_e'], K=_ESPEJO['n_k'])
    sp = parent().op('spout_fase1')
    if _top_vivo(sp):
        out['V'] = '%dx%d' % (int(sp.width), int(sp.height))
    canales = dmx_canales()
    if canales and k is not None:
        out['L'] = k.resumen_dmx(canales)
    try:
        c = cfg()
        out['M'] = MODOS_LUZ[c['modo_luz']]
        f1 = equipo('foco1')
        if f1 is not None:
            out['D'] = int(round(1000.0 * luz_de(c, f1, ahora())[3]))
    except Exception:
        pass
    return out


def mandar_latido(now=None):
    k = contrato()
    o = parent().op('osc_enlace_out')
    if k is None or o is None:
        return False
    now = absTime.seconds if now is None else now
    eco_t, espera = k.eco_de(_enl(), now)
    o.sendOSC(k.DIR_H, k.latido('sala', now, absTime.frame, _fps(now), eco_t, espera, rx()))
    _ENLACE['t_tx'] = now
    _ENLACE['n_tx'] += 1
    return True


def mandar_publico(c, t, ev=(), activo=True, now=None):
    """v31 (P): la gente de la sala en t a FASE1, por osc_enlace_out, si cambia o cada
    LATIDO_CADA s; activo False: que FASE1 no la vea (vuelve a su Fuente). Devuelve los
    argumentos mandados (None si no tocaba). Con _ENLACE['eco_p'] (las autopruebas) se
    los da a esa funcion en lugar de a la red: la sala de la prueba no llega a FASE1."""
    k = contrato()
    if k is None:
        return None
    now = absTime.seconds if now is None else now
    gente = [(x, z, h) for _, x, z, h, _ in personas(c, t, ev)] if activo else []
    args = k.personas_args(now, activo, gente)
    clave = tuple(args[1:])
    if (clave == _ENLACE['p_clave'] and _ENLACE['t_p'] is not None
            and 0.0 <= now - _ENLACE['t_p'] < k.LATIDO_CADA - 1e-6):
        return None
    _ENLACE.update(p_clave=clave, t_p=now, n_p=_ENLACE['n_p'] + 1, p_n=len(gente) if activo else -1)
    if _ENLACE.get('eco_p') is not None:
        _ENLACE['eco_p'](k.DIR_P, args)
        return args
    o = parent().op('osc_enlace_out')
    if o is not None:
        o.sendOSC(k.DIR_P, args)
    return args


def recibir(direccion, args):
    """Lo que llega por osc_enlace_in (su DAT de callbacks llama aqui)."""
    k = contrato()
    if k is None:
        return
    if direccion == k.DIR_H:
        h = k.leer_latido(args)
        if h is not None and h['quien'] == 'fase1':
            if k.enlace_latido(_enl(), h, absTime.seconds):
                print('SALA  enlazada con FASE1 (contrato v%d)' % h['version'])
    elif direccion == k.DIR_E:          # v32: la demo de FASE1
        recibir_e(args)


def _destellos_tick():
    """Cada subida del canal del estrobo por DMX es un destello (en el reloj de la sala)."""
    k = contrato()
    if k is None:
        return
    on = k.estrobo_dmx(dmx_canales(), dmx_patch()) >= k.UMBRAL_DESTELLO
    t = ahora()
    if on and not _ENLACE['estrobo_on']:
        _ENLACE['destellos'].append(t)
        _ENLACE['n_destellos'] += 1
    _ENLACE['estrobo_on'] = on
    _ENLACE['destellos'] = [d for d in _ENLACE['destellos'] if 0.0 <= t - d <= 10.0]
    _ENLACE['dmx_frame'] = None             # que cfg() vea los de este fotograma


def enlace_tick():
    """Cada fotograma (frame_tick): el latido a FASE1, los destellos del DMX y si el
    enlace se ha perdido."""
    k = contrato()
    if k is None:
        return
    now = absTime.seconds
    if k.enlace_mira(_enl(), now) == 'perdido':
        print('SALA  sin enlace con FASE1: no llega su latido desde hace %g s' % k.SIN_ENLACE)
    _destellos_tick()
    if _ENLACE['t_tx'] is None or now - _ENLACE['t_tx'] >= k.LATIDO_CADA - 1e-6:
        mandar_latido(now)


def texto_publico():
    """v31: PUBLICO: lo que la sala manda a FASE1 (P y A) y lo que FASE1 dice que le llega
    (el rx de su latido)."""
    r = {}
    if enlace_vivo():
        r = dict((_enl().get('h') or {}).get('rx') or {})
    if _ENLACE['p_n'] < 0:
        txt = 'PUBLICO  no se manda a FASE1 (Alimentar apagado y sin demo)'
    else:
        txt = 'PUBLICO  a FASE1 por P: %d personas' % _ENLACE['p_n']
        if r:
            try:
                n = int(float(r.get('P', -1)))
            except Exception:
                n = -1
            txt += ('   FASE1 las ve (%d)' % n) if n >= 0 else '   FASE1 no las toma (Publicosala)'
    if r:
        txt += '   microfono: FASE1 ha oido %s bloques' % r.get('A', '0')
    return txt


def texto_enlace():
    """ENLACE: el enlace con FASE1, para el rotulo del monitor."""
    k = contrato()
    if k is None:
        return 'ENLACE  sin contrato_sala: relanza sala_virtual.py'
    return 'ENLACE  ' + k.enlace_texto(_enl(), absTime.seconds, 'FASE1')


def poner_sombra(luz, si):
    """v34: la sombra de una Light COMP: suave con si, ninguna sin (la primera opcion del
    menu). Devuelve si la cambio."""
    p = getattr(luz.par, 'shadowtype', None) if luz is not None else None
    if p is None:
        return False
    try:
        nombres = list(p.menuNames)
        quiero = next((n for n in ('soft', 'soft2d', 'hard', 'hard2d') if n in nombres), None) if si else \
            next((n for n in ('off', 'none') if n in nombres), nombres[0] if nombres else None)
        if quiero is None or str(p.eval()) == quiero:
            return False
        p.val = quiero
        return True
    except Exception:
        return False


def rendimiento_tick():
    """v34: Sala.toe a Fpssala fotogramas por segundo (project.cookRate) y las sombras de
    los focos solo con Sombras: la sala y Estratos comparten la GPU. Devuelve los fps."""
    fps = int(_p('Fpssala', FPS_SALA))
    try:
        if fps > 0 and abs(float(project.cookRate) - fps) > 0.5:
            project.cookRate = fps
    except Exception:
        pass
    si = bool(_p('Sombras', False))
    for o in parent().children:
        if o.name.startswith('luz_') and o.OPType == 'lightCOMP':
            poner_sombra(o, si)
    return fps


def frame_tick():
    """Cada fotograma (latido_sala): v30, el enlace con FASE1; la demo (v13; v32: el
    espejo de la de FASE1 y las ordenes K), el publico a FASE1 (v15), y las personas y los
    aparatos se redibujan. v34: Fpssala y Sombras."""
    try:
        rendimiento_tick()
    except Exception:
        pass
    try:
        enlace_tick()
    except Exception as e:
        if _ENLACE.get('err') is None:
            _ENLACE['err'] = repr(e)[:160]
            print('SALA  FALLO en el enlace con FASE1: %s' % _ENLACE['err'])
    try:
        demo_tick()
    except Exception as e:
        if not _SALA.get('err_demo'):
            _SALA['err_demo'] = True
            print('SALA  FALLO en la demo: %s' % e)
    try:
        mandar_a()                      # v35: el oido de la sala a FASE1, en bandas (A)
    except Exception as e:
        if not _SALA.get('err_a'):
            _SALA['err_a'] = True
            print('SALA  FALLO al mandar el microfono a FASE1: %s' % e)
    try:
        alimentar_tick()
    except Exception as e:
        if not _SALA.get('err_pub'):
            _SALA['err_pub'] = True
            print('SALA  FALLO al pasar el publico a FASE1: %s' % e)
    if not _p('Activa', True):
        return
    for nm in ('i_personas', 'i_personas_bolas', 'i_personas_conos', 'i_arcos', 'i_equipos', 'i_haces'):
        o = parent().op(nm)
        if o is not None:
            o.cook(force=True)


def bloque_mic():
    """v35: el bloque del microfono virtual de este fotograma (las muestras desde el
    anterior). Dos llamadas en el mismo fotograma dan el mismo bloque (Palmada fuerza uno
    nuevo); cada bloque nuevo, un numero nuevo (_SALA['n_bloque'])."""
    np = _np()
    if (_SALA['audio'] is not None and _SALA.get('audio_frame') == absTime.frame
            and not _SALA['forzar']):
        x = _SALA['audio']
    else:
        c = cfg()
        t = ahora()
        tl = _SALA['t_audio']
        dt = t - tl if tl is not None and t > tl else 1.0 / 60.0
        n = max(32, min(RATE // 4, int(round(dt * RATE))))
        ta = t - n / float(RATE)
        eq = equipos()
        _SALA['manuales'] = [m for m in _SALA['manuales'] if m[0] is None or m[0] > t - 1.0]
        if _SALA['forzar']:
            _SALA['manuales'] = [(ta + 0.002,) + tuple(m[1:]) if m[0] is None else m
                                 for m in _SALA['manuales']]
        evs = []
        if c['activa']:
            atras = ta - 0.5                # las colas de lo que empezo antes
            evs = eventos(c, atras, t, evitar_de(eq))
            est = [e for e in eq if e['tipo'] == 'estrobo']
            if est:
                evs += [(d, 'clic', est[0]['pos'], int(d * 1000)) for d in destellos(c, atras, t)]
            evs += [m for m in _SALA['manuales'] if m[0] is not None and m[0] >= atras]
        x = bloque_audio(c, eq, ta, n, RATE, evs) if c['activa'] else np.zeros(n)
        _SALA.update(audio=x, audio_frame=absTime.frame, t_audio=t, forzar=False,
                     n_bloque=_SALA.get('n_bloque', 0) + 1)
    return x


def audio_cook(scriptOp):
    """onCook del Script CHOP audio_mic: el bloque del fotograma (bloque_mic), para
    verlo y oirlo en la sala. v31: dos canales, 'mic' (las muestras) y 'bloque' (su numero).
    v35: a FASE1 ya no va por aqui (Touch Out) sino en bandas por A (mandar_a)."""
    x = bloque_mic()
    k = contrato()
    scriptOp.clear()
    scriptOp.rate = RATE
    scriptOp.numSamples = len(x)
    scriptOp.appendChan(k.CANAL_AUDIO if k is not None else 'mic').vals = [float(v) for v in x]
    scriptOp.appendChan(k.CANAL_BLOQUE if k is not None else 'bloque').vals = [float(_SALA.get('n_bloque', 0) % 1000000)] * len(x)   # float32 exacto


def mandar_a(now=None, forzar=False):
    """v35 (A, contrato v4): el bloque del microfono virtual de este fotograma a FASE1, en
    16 bandas (contrato.bandas, la cuenta del motor), por osc_enlace_out (o por
    _ENLACE['eco_a'], para la autoprueba). Cada bloque una vez; con Usarmic y enlace (o
    forzar). Devuelve los args mandados o None."""
    k = contrato()
    if k is None or not hasattr(k, 'DIR_A'):
        return None
    now = absTime.seconds if now is None else now
    if not forzar and (not _p('Usarmic', True) or not enlace_vivo()):
        return None
    x = bloque_mic()
    n = _SALA.get('n_bloque', 0)
    if n == _ENLACE['a_ult']:
        return None
    bs = k.bandas(x, RATE, _np())
    _ENLACE['a_ult'] = n
    if bs is None:
        return None
    args = k.a_args(n, now, RATE, len(x), bs)
    eco = _ENLACE.get('eco_a')
    if eco is not None:
        eco(k.DIR_A, args)
    else:
        o = parent().op('osc_enlace_out')
        if o is None:
            return None
        o.sendOSC(k.DIR_A, args)
    _ENLACE['n_a'] += 1
    return args


def palmada(donde=None):
    """Una palmada en el proximo bloque: donde (x, y, z) o, si no, la de la
    persona mas cercana al microfono (o en el centro de la sala)."""
    if donde is None:
        c = cfg()
        eq = equipos()
        m = next((e for e in eq if e['tipo'] == 'micro'), None)
        ps = personas(c, ahora(), evitar_de(eq))
        if ps and m is not None:
            i, x, z, h, _ = min(ps, key=lambda q: math.hypot(q[1] - m['x'], q[2] - m['z']))
            donde = (x, BOCA, z)
        else:
            donde = (0.0, BOCA, 0.0)
    _SALA['manuales'].append((None, 'palmada', tuple(donde), len(_SALA['manuales']) + 1))
    _SALA['forzar'] = True
    return donde


def margen_esfera(c=None, eq=None):
    """(a la pared del fondo, a la de su lado) en m, de la superficie de la
    esfera a cada pared; None si no hay esfera."""
    c = c or cfg()
    eq = equipos() if eq is None else eq
    esf = next((e for e in eq if e['tipo'] == 'esfera'), None)
    if esf is None:
        return None
    r = 0.5 * esf['tam']
    return (esf['z'] + 0.5 * c['fondo'] - r, 0.5 * c['ancho'] - abs(esf['x']) - r)


def esfera_en_esquina(c=None, eq=None):
    """La esfera esta en una esquina del fondo de la sala, a ESFERA_MARGEN
    (1 m, v4) de cada pared, con 20 cm de tolerancia."""
    m = margen_esfera(c, eq)
    return m is not None and all(abs(d - ESFERA_MARGEN) <= 0.2 for d in m)


def recolocar():
    """Rehace la tabla 'equipos' con las medidas de ahora (Ancho, Fondo, Alto)."""
    t = parent().op('equipos')
    if t is None:
        return 0
    c = cfg()
    t.clear()
    t.appendRow(COLS_EQUIPOS)
    for f in equipos_defecto(c['ancho'], c['fondo'], c['alto']):
        t.appendRow(f)
    _SALA['equipos'] = None
    _PLANES.clear()
    return t.numRows - 1


def on_pulse(nombre):
    if nombre == 'Recolocar':
        n = recolocar()
        print('SALA  equipos recolocados para %gx%gx%g m (%d filas). Si cambia el numero de focos, '
              'relanza sala_virtual.py para sus luces' % (cfg()['ancho'], cfg()['fondo'], cfg()['alto'], n))
    elif nombre == 'Palmada':
        p = palmada()
        print('SALA  palmada en (%.1f, %.1f) m' % (p[0], p[2]))
    elif nombre == 'Reiniciarsala':
        reiniciar()
        print('SALA  abierta de nuevo: las personas vuelven a entrar')
    elif nombre == 'Siguientecap':              # v13; v32: la orden a FASE1 (K siguiente)
        mandar_k('siguiente')
        print('SALA  demo: FASE1, al caso siguiente' if _GZ.get('activo') else
              'SALA  Siguientecap: FASE1 no juega ninguna demo (Demo vacia)')


def texto_monitor(frame=None):
    """El rotulo del monitor (v2): la sala, la luz y lo que oye FASE1. v5:
    se rehace cada ROTULO_CADA fotogramas; entre medias, el mismo texto (el
    Text TOP no se vuelve a dibujar)."""
    f = absTime.frame
    if _SALA['rotulo'] is not None and _SALA['rotulo_frame'] is not None \
            and 0 <= f - _SALA['rotulo_frame'] < ROTULO_CADA:
        return _SALA['rotulo']
    _SALA['rotulo'], _SALA['rotulo_frame'] = _texto_monitor(), f
    return _SALA['rotulo']


def luces_render(extra=''):
    """v5: la lista de luces de los render de la sala; luz_esfera solo con
    Luzesfera > 0 (una luz a 0 se sigue calculando en cada pixel)."""
    try:
        nombres = [o.name for o in parent().children if o.name.startswith('luz_')]
    except Exception:
        nombres = []
    if cfg()['luz_esfera'] <= 0:
        nombres = [n for n in nombres if n != 'luz_esfera']
    return ' '.join(sorted(nombres) + ([extra] if extra else []))


def _texto_monitor():
    lineas = [legend()]
    try:
        c = cfg()
        modo = VISTAS[c['vista'] % len(VISTAS)]
        t = ahora()
        if c['modo_luz'] == 1:
            est, u = estado_prueba(t)
            luz = 'LUZ  %s (%d%%)   %s' % (est, int(u * 100), {
                'deposito': 'ambar tenue que respira', 'tension': 'sube y vira a blanco frio',
                'erosion': 'estrobo blanco %.1f Hz' % hz_estrobo(c)}[est])
        elif c['modo_luz'] == LUZ_DMX:          # v30
            luz = 'LUZ  dmx de FASE1 (fase 23)   %s' % luz_dmx_texto(c, t)
        else:
            luz = 'LUZ  apagada (Modoluz)'
        lineas.append('%s   bruma %d%%   vista %s' % (luz, int(c['bruma'] * 100), modo))
    except Exception:
        pass
    try:
        lineas.append(texto_enlace())           # v30
    except Exception:
        pass
    try:
        lineas.append(texto_demo())             # v13: la demo (v18: cualquiera; v32: la de FASE1)
    except Exception:
        pass
    try:
        lineas.append(texto_publico())          # v31: P y A
    except Exception:
        pass
    try:                                        # v32: lo que oye FASE1, por E (antes, de su motor)
        mc = (_ESPEJO.get('estado') or {}).get('mic') or {}
        if 'n' in mc:
            lineas.append('MICRO  FASE1: onsets %d   flujo %.2f' % (mc['n'], mc.get('flujo', 0.0)))
    except Exception:
        pass
    return '\n'.join(lineas)


def luz_dmx_texto(c, t):
    """v30: lo que hacen los focos con el DMX que llega."""
    canales = (c.get('dmx') or ((), ()))[0]
    if not canales:
        return 'no llega nada por dmx_in (FASE1 sin enlace o sin la fase 44)'
    eq = [e for e in equipos() if e['tipo'] in ('foco', 'estrobo')]
    partes = ['%s %d%%' % (e['nombre'], int(round(100 * luz_de(c, e, t)[3]))) for e in eq]
    return '  '.join(partes) + '   destellos %d' % _ENLACE['n_destellos']


def legend(frame=None):
    """Una linea para el Textport o un Text TOP."""
    try:
        c = cfg()
        t = ahora()
        eq = equipos()
        ps = personas(c, t, evitar_de(eq))
        est = estado_prueba(t)[0] if c['modo_luz'] == 1 else ('dmx' if c['modo_luz'] == LUZ_DMX else 'apagada')
        return ('SALA  %gx%g m   personas %d/%d   luz %s%s   %d focos   microfono %s'
                % (c['ancho'], c['fondo'], len(ps), n_personas(c), est,
                   ' (estrobo %.1f Hz)' % hz_estrobo(c) if est == 'erosion' else '',
                   sum(1 for e in eq if e['tipo'] == 'foco'),
                   'si' if any(e['tipo'] == 'micro' for e in eq) else 'no'))
    except Exception as e:
        return 'SALA  fallo en la leyenda: %s' % e


# =============================================================================
# v32: LA DEMO LA JUEGA FASE1 (M3): EL ESPEJO (E) Y LAS ORDENES (K)
# =============================================================================
# El director de las demos vive en FASE1 (demo_sala, fase 45). La sala:
#   E  recibe   el estado de la demo (unas 10 veces por segundo) y los tramos de cada
#               persona (cuando cambian): recibir_e los pone en su _GZ con los tiempos en
#               su reloj (_ESPEJO['off']: el reloj de la sala menos el del director, del
#               ultimo estado; se rehace si salta mas de OFF_SALTO). Asi plan(), personas(),
#               eventos() y alfa_titulo() hacen lo mismo que con el director aqui. Sin E en
#               SIN_ENLACE s, sin demo (la gente se va).
#   K  manda    las ordenes de la pagina Sala: Demo (demo <nombre>; la vacia, salir),
#               Capitulo (caso <nombre>) y Siguientecap (siguiente); y su geometria (sala:
#               Ancho, Fondo, Alto, Personas y la tabla equipos) cuando cambia y cada
#               K_SALA_CADA s, para que el director mueva a la gente por esta sala. Demo y
#               Capitulo siguen a los de FASE1 (lo que dice E), salvo justo despues de
#               mandar una orden (K_ESPERA s: E aun trae lo de antes).
#   SALA_DEMO   al ver una demo por E, la pagina Sala se pone en vista de demo (la vista
#               juego, el arco de quietud y la luz de casa en lugar de la de prueba: su
#               estrobo daria onsets que erosionan) y al acabar vuelve a lo de antes
#               (guardado en el storage de la sala: sobrevive a recargar el modulo).

OFF_SALTO = 0.25            # s: el reloj del director se vuelve a medir si salta mas
K_ESPERA = 1.5              # s tras una orden en los que E aun puede traer lo de antes
K_SALA_CADA = 2.0           # s entre dos geometrias (K sala) aunque no cambie
GUARDA_DEMO = 'sala_demo_guardado'      # la pagina Sala de antes de la demo (storage de la sala)
SALA_DEMO = dict(Vista='juego', Arcoquietud=True, Modoluz='apagado', Luzcasa=('min', 0.35))

_ESPEJO = dict(estado=None, t_e=None, n_e=0, off=None, gente={}, otros=0, n_k=0, demo_par=None, t_k_demo=None,
               cap_par=None, t_k_cap=None, activa=None, sala_clave=None, t_sala=None, salida=None)


def espejo_reiniciar():
    _ESPEJO.update(estado=None, t_e=None, n_e=0, off=None, gente={}, otros=0, n_k=0, demo_par=None,
                   t_k_demo=None, cap_par=None, t_k_cap=None, activa=None, sala_clave=None, t_sala=None)
    espejo_estado(dict(activo=False), 0.0)


def _sala_par(nombre, valor):
    try:
        p = getattr(parent().par, nombre, None)
        if p is not None:
            p.val = valor
            return True
    except Exception:
        pass
    return False


def _valor_sala(nombre, valor):
    if isinstance(valor, tuple) and valor and valor[0] == 'min':
        try:
            return max(float(_p(nombre, 0.0)), float(valor[1]))
        except Exception:
            return valor[1]
    return valor


def _guardado_demo():
    try:
        return parent().fetch(GUARDA_DEMO, None, search=False)
    except Exception:
        return None


def sala_demo_tick():
    """Con demo (E), la pagina Sala en vista de demo (SALA_DEMO, lo de antes guardado); sin
    ella, lo de antes. Devuelve si esta en vista de demo."""
    g = _guardado_demo()
    if _GZ.get('activo'):
        if g is None:
            g = dict((k, _p(k, None)) for k in SALA_DEMO)
            try:
                parent().store(GUARDA_DEMO, g)
            except Exception:
                pass
            for k, v in SALA_DEMO.items():
                _sala_par(k, _valor_sala(k, v))
        return True
    if g is not None:
        for k, v in g.items():
            if v is not None:
                _sala_par(k, v)
        try:
            parent().unstore(GUARDA_DEMO)
        except Exception:
            pass
    return False


def _reshift():
    """Los tramos y el estado de E otra vez en el reloj de la sala (off nuevo)."""
    off = _ESPEJO['off'] or 0.0
    if _ESPEJO['estado'] is not None:
        espejo_estado(_ESPEJO['estado'], off)
    for i, lista in _ESPEJO['gente'].items():
        espejo_gente(i, lista, off)


def recibir_e(args, now=None):
    """E: lo que llega de la demo de FASE1 (estado o la gente de una persona)."""
    k = contrato()
    m = k.leer_e(args) if k is not None else None
    if m is None:
        _ESPEJO['otros'] += 1
        return None
    now = absTime.seconds if now is None else now
    _ESPEJO['n_e'] += 1
    _ESPEJO['t_e'] = now
    if m[0] == 'estado':
        d = m[1]
        off = ahora() - float(d.get('ahora', 0.0))
        if _ESPEJO['off'] is None or abs(off - _ESPEJO['off']) > OFF_SALTO:
            _ESPEJO['off'] = off
            _reshift()
        demo_antes = _GZ.get('demo') if _GZ.get('activo') else None
        _ESPEJO['estado'] = d
        if not espejo_estado(d, _ESPEJO['off']) or d.get('demo') != demo_antes:
            _ESPEJO['gente'] = {}
        n = n_personas(cfg())
        for i in [i for i in _ESPEJO['gente'] if i >= n]:
            del _ESPEJO['gente'][i]
            _GZ['tramos'].pop(i, None)
        if _GZ.get('activo') != bool(demo_antes):
            print('SALA  demo de FASE1: %s' % (('%s (la sala la dibuja)' % _GZ['demo']) if _GZ.get('activo')
                                               else 'ninguna'))
        sala_demo_tick()
        _sigue_a_fase1(d, now)
        return 'estado'
    _, demo, i, lista = m
    if not _GZ.get('activo') or demo != _GZ.get('demo'):
        return None                     # de otra demo (su estado llega antes que su gente)
    _ESPEJO['gente'][i] = lista
    espejo_gente(i, lista, _ESPEJO['off'] or 0.0)
    return 'gente'


def _sigue_a_fase1(d, now):
    """Demo y Capitulo de la pagina Sala, como los de FASE1 (salvo justo tras una orden)."""
    el = d.get('elegida')
    if el in DEMOS and el != str(_p('Demo', 'vacia')) and (
            _ESPEJO['t_k_demo'] is None or not 0.0 <= now - _ESPEJO['t_k_demo'] < K_ESPERA):
        if _sala_par('Demo', el):
            _ESPEJO['demo_par'] = el
    cp = d.get('capitulo')
    if cp in CAP_NOMBRES and cp != str(_p('Capitulo', CAP_NOMBRES[0])) and (
            _ESPEJO['t_k_cap'] is None or not 0.0 <= now - _ESPEJO['t_k_cap'] < K_ESPERA):
        if _sala_par('Capitulo', cp):
            _ESPEJO['cap_par'] = cp


def mandar_k(orden, *vals):
    """K: una orden a FASE1 por osc_enlace_out (o por _ESPEJO['salida'], algo con sendOSC:
    la autoprueba, que no manda ordenes a FASE1). Devuelve los argumentos mandados."""
    k = contrato()
    o = _ESPEJO['salida'] if _ESPEJO.get('salida') is not None else parent().op('osc_enlace_out')
    if k is None:
        return None
    args = k.k_args(orden, *vals)
    if o is not None:
        o.sendOSC(k.DIR_K, args)
    _ESPEJO['n_k'] += 1
    return args


def geometria(c=None):
    """K sala: lo que el director necesita de esta sala (medidas, Personas y equipos)."""
    c = cfg() if c is None else c
    filas = []
    t = parent().op('equipos')
    if t is not None:
        filas = [[t[r, j].val if t[r, j] is not None else '' for j in range(len(COLS_EQUIPOS))]
                 for r in range(1, t.numRows)]
    return dict(ancho=c['ancho'], fondo=c['fondo'], alto=c['alto'], personas=int(_p('Personas', 18)), equipos=filas)


def ordenes_tick(now=None):
    """Cada fotograma: las ordenes de la pagina Sala que han cambiado (Demo, Capitulo) y la
    geometria si cambia o cada K_SALA_CADA s."""
    now = absTime.seconds if now is None else now
    out = []
    v = str(_p('Demo', 'vacia'))
    if _ESPEJO['demo_par'] is None:
        _ESPEJO['demo_par'] = v          # al cargar: la que hay (FASE1 dice la suya por E)
    elif v != _ESPEJO['demo_par']:
        _ESPEJO['demo_par'], _ESPEJO['t_k_demo'] = v, now
        out.append(mandar_k('salir') if v == 'vacia' else mandar_k('demo', v))
    cp = str(_p('Capitulo', CAP_NOMBRES[0]))
    if _ESPEJO['cap_par'] is None:
        _ESPEJO['cap_par'] = cp
    elif cp != _ESPEJO['cap_par']:
        _ESPEJO['cap_par'], _ESPEJO['t_k_cap'] = cp, now
        out.append(mandar_k('caso', cp))
    g = geometria()
    clave = repr(sorted(g.items()))
    if clave != _ESPEJO['sala_clave'] or _ESPEJO['t_sala'] is None or now - _ESPEJO['t_sala'] >= K_SALA_CADA:
        k = contrato()
        if k is not None:
            out.append(mandar_k('sala', k.json_corto(g)))
            _ESPEJO.update(sala_clave=clave, t_sala=now)
    return out


def demo_tick():
    """v32: desde frame_tick. La demo la juega FASE1: aqui, el espejo sin E en SIN_ENLACE s
    (sin demo), la vista de demo de la pagina Sala y las ordenes K."""
    k = contrato()
    now = absTime.seconds
    if _GZ.get('activo') and (_ESPEJO['t_e'] is None or now - _ESPEJO['t_e'] > (k.SIN_ENLACE if k else 2.0)):
        espejo_estado(dict(activo=False), 0.0)
        _ESPEJO.update(estado=None, gente={})
        print('SALA  sin E de FASE1 desde hace %g s: la gente de la demo se va' % (k.SIN_ENLACE if k else 2.0))
    sala_demo_tick()
    ordenes_tick(now)


def alimentar_tick(c=None, t=None):
    """Cada fotograma: con Activa y Alimentar, la gente de la sala a FASE1 (P); si no,
    P con activo 0. Devuelve si la sala alimenta a FASE1. v32: tambien en las demos (la
    gente que dibuja, la de FASE1: FASE1 la tiene ya y no la toma mientras juega)."""
    c = cfg() if c is None else c
    t = ahora() if t is None else t
    quiere = bool(c['activa'] and c['alimentar'])
    mandar_publico(c, t, evitar_de(equipos_o_defecto(c)) if quiere else (), quiere)
    return quiere


# --- v32: el titulo, el rotulo, la cabecera y la leyenda de la demo, de E ---------

def _e(clave, defecto=''):
    d = _ESPEJO.get('estado') or {}
    if not _GZ.get('activo'):
        return defecto
    v = d.get(clave)
    return defecto if v is None else v


def titulo_texto(que, frame=None):
    """Las tres lineas del titulo ('ante', 'nombre' y 'sub'), como las escribe FASE1."""
    return str(_e(que))


def titulo_alfa(frame=None):
    """La opacidad del titulo (Level TOP titulo_fundido), ahora."""
    try:
        return alfa_titulo(ahora())
    except Exception:
        return 0.0


def rotulo_demo(frame=None):
    """El Text TOP rotulo_demo (lo escribe FASE1)."""
    return str(_e('rotulo'))


def rotulo_alfa(frame=None):
    return 1.0 if rotulo_demo(frame) else 0.0


def cabecera_texto(frame=None):
    """El Text TOP cabecera_demo (lo escribe FASE1)."""
    return str(_e('cabecera'))


def cabecera_alfa(frame=None):
    return 1.0 if cabecera_texto(frame) else 0.0


def legend_demo():
    return str(_e('legend', 'DEMO  -'))


def arco_segundos(c):
    """Los segundos del arco de quietud (None: sin arcos): los del caso de la demo de FASE1
    (E) o, sin demo, su Tfila (4 s si no llega)."""
    if not c.get('arco_quietud'):
        return None
    d = _ESPEJO.get('estado') or {}
    if _GZ.get('activo'):
        a = d.get('arco')
        return None if a is None else max(0.5, float(a))
    try:
        return max(0.5, float(d.get('tfila', 4.0)))
    except Exception:
        return 4.0


def texto_demo():
    """v32: DEMO: lo que llega de FASE1 por E, para el monitor."""
    if _ESPEJO['t_e'] is None:
        return 'DEMO  no llega E de FASE1 (sin la fase 45 o sin enlace): elige la demo en Demo y la juega FASE1'
    if not _GZ.get('activo'):
        return 'DEMO  FASE1 no juega ninguna (Demo = %s)' % _p('Demo', 'vacia')
    return legend_demo()
