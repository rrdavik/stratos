"""
=============================================================================
ESTRATOS - FASE 22: LA CAMARA CENITAL (CASILLA PROBABLE)
=============================================================================
Requiere la fase 21. Una camara de profundidad en el techo (la Kinect v2 de la sala,
u una Orbbec Femto Bolt: Sensor) mide cuanta gente hay en cada casilla del suelo, y esa densidad inclina la
probabilidad de que cada senal que llega al planeta actue. El publico no
escribe: solo inclina donde prende lo que ya llega. Es el componente
'presencia' de la "Especificacion TouchDesigner: casilla probable", dentro de
FASE1. Sus parametros van en la pagina Sala de FASE1 (desde la comun v104 las paginas
van por temas): Fuente, Sensor, Alturamin, Alturamax, Capturarfondo y lo de la sala a
salvo, en la seccion "Camara cenital"; las casillas y el mapeo, en "El suelo y el
planeta"; Activo, Cuanto y los pesos, en la pagina Presencia.

v6 (16 de diciembre de 2026: el publico dejo de verse porque Sensor volvio a femto sin
avisar):
  - Sensor por defecto kinect (la Kinect v2 de la sala); un proyecto en femto pasa a kinect
    una vez (migracion 'Sensor:'femto':'kinect'' en el storage migraciones).
  - LA SALA A SALVO  Guardarsala guarda en sala_config.json (junto al .toe) Sensor, Fuente,
    Alturacamara, Alturamin, Alturamax, Anchosala, Fondosala, Salaalcance, Espejo,
    Archivofondo, Separacioncabezas, Confirmapersona y las esquinas de cornerpin1; tambien
    Capturarfondo la guarda. Al relanzar cualquier fase, el informe dice lo que FASE1 tiene
    distinto ('..  Sensor: femto, la sala guardada dice kinect'); Restaurarsala lo devuelve.
    No se devuelve solo: un cambio a proposito no se pisa.
  - EL AVISO DE LA CAMARA  con Fuente = camara, si la cadena falla (sin aparato, sin suelo
    vacio, alturas todo a 0) mas de Avisocamara s (5), una linea en el Textport ('CAMARA  !!
    aparato: kinect1: imagen de 128 x 128, sin aparato (Sensor = kinect)'), otra al
    recuperarse, y una franja roja arriba a la derecha de la salida de FASE1 (aviso_cam),
    tambien con Modoactuacion. El proyector no la toma (toma render y las capas). Con Fuente
    = simulada, o con la Fuente en manos de la sala virtual o de una demo, nada.
  - v8 (motor v183): LA REJILLA DE LA KINECT  Rejillakinect (encendido): en el globo,
    el contorno en cian de cada celda que mira a una casilla del suelo que lee la camara,
    y rellenas en ambar (mas cuanta mas densidad) las que tienen gente; una persona que
    encuentra la fase 24 enciende entera la celda de su casilla. Se ve en el render y en
    el proyector (geometria rejilla_kinect).
  - v11 (motor v185): LA CAMARA DE FRENTE  Montaje = frontal (la camara junto a la
    pantalla, a la altura de las rodillas, inclinada hacia el suelo). De frente, fondo
    menos ahora no es una altura: el cuerpo tapa el suelo de detras y se leia varias
    casillas mas alla. Ahora se usa la nube de puntos (nube_sala): con la sala vacia,
    Capturarfondo guarda el plano del suelo (Suelonx..Suelod; sin el, se estima solo) y
    cada punto del cuerpo cae en vertical en la casilla que pisa. Lo que cae fuera del
    suelo de juego (Anchosala x Fondosala, empezando a Distanciacamara de la camara y
    centrado con Ladocamara) no cuenta, y de la altura solo importa que asome mas de
    Alturasuelo (Alturamin y Alturamax no se usan de frente). Si sale al reves de
    izquierda a derecha, Espejo.
  - Kinectsegura: la Kinect en valores seguros (lo mismo que kinect_segura.py) y, a los
    3 s, el radar en el Textport; si sale bien, guarda la sala.
  - El ultimo bloque del informe dice el estado real: Sensor, Fuente, el aparato y el
    suelo vacio.
  - Loncentral vuelve a seguir al giro si la habia perdido: la autoprueba de la fase 33
    (antes de la comun v118) la dejaba en modo constante, y la sala caia siempre en la
    misma longitud aunque el planeta girara.

QUE HACE
--------
  LA FORMULA   P(c) = C + (1 - C) k d(c).  C = Cuanto (la probabilidad con la
               sala vacia; 0,5 como mucho, tambien en el codigo), k =
               Pesocrear o Pesoerosion, d(c) = la densidad (0-1) de la casilla
               a la que mira la celda. Con Activo apagado, P = 1: el mundo se
               comporta como antes de esta fase.
  EL SORTEO    cada nota constructora del SEQ1 o del SEQ2 (crear) y cada golpe
               de erosion u onset del microfono (erosionar) pasa por un
               sorteo, una vez por evento y en su centro. Si no sale, el
               evento se pierde sin rastro. No hay azar de software: el sorteo
               sale del mapa logistico (celda, tipo y contador de senales): la
               misma sala da el mismo resultado. El bombo y el tom (impulso) no
               se sortean (decision abierta de la especificacion).
  LA DENSIDAD  de la imagen de alturas sobre el suelo: cuerpos entre Alturamin
               y Alturamax, repartidos en un radio de Desenfoque, en casillas
               de Tamcasilla (Anchosala x Fondosala: 11 x 9); una casilla con
               Ocupacionllena de su suelo ocupado esta llena. Sube con Subida
               y baja con Bajada.
  EL MAPEO     v3 (motor v178), Mapeosala = pantalla: el suelo es lo que se ve
               del planeta en la pantalla, y no gira con el mundo. La pared de
               la pantalla, lo de arriba; la izquierda del suelo, la izquierda
               de la pantalla (Espejo lo invierte). El suelo cubierto llena el
               disco del planeta (hasta casi su borde, de canto) en perspectiva
               desde la camara de globo: el planeta gira, se inclina y se
               balancea por debajo, y quien esta quieto pisa siempre lo que
               tiene delante en la pantalla. La sala va con la camara de juego
               (cuando recentra), no con la que sigue a la gente de una demo
               ni con Siguemal. Con la camara y Salaalcance, el
               suelo es todo lo que ve el aparato colgado a Alturacamara.
               Mapeosala = latlon, como hasta la v2: la pared es el norte
               (Latnorte), el fondo el sur (Latsur) y el ancho cubre
               Anchoangular alrededor de Loncentral, que sigue al giro.
  MICROFONO    desde esta fase, un onset cae en la celda que mira a la casilla
               con mas densidad (sin nadie, como los pads), y pasa por el
               sorteo como senal erosiva.
  LEYENDA      CAMARA  femto 30 fps   casillas 4/99   densidad max 0.82
               (casilla 17 -> celda 40)   prendidas 312/598

OPERADORES (en /project1/FASE1)
-------------------------------
  orbbec1      Orbbec TOP: la Femto Bolt (profundidad en metros, NFOV binned
               320 x 288, 30 fps).
  kinect1      Kinect TOP: la Kinect v2 (nube de puntos de la profundidad,
               512 x 424, 30 fps; XYZ en metros).
  kinect_metros
               GLSL TOP: la Z de la nube de puntos (la distancia en metros),
               en el canal rojo, como da la Femto.
  sensor_cam   Switch TOP: la Femto o la Kinect (Sensor). Solo esta activo el
               TOP del aparato elegido.
  cornerpin1   Corner Pin TOP (de sensor_cam): endereza y recorta el suelo cubierto, con la
               pared de la pantalla arriba. Sus esquinas se fijan a mano en la
               calibracion (cuatro marcas en el suelo).
  fondo        Movie File In TOP: el suelo vacio (Archivofondo), que graba
               Capturarfondo de la salida de cornerpin1.
  altura_cam   GLSL TOP: la altura de cada pixel = suelo vacio - profundidad.
  sala_personas, sala_sim
               la sala simulada: una tabla de personas (x, y, altura en m) y
               el Script TOP que las dibuja como discos de 25 cm de radio en
               la MISMA imagen de alturas que da la camara.
  fuente       Switch TOP: la camara o la sala simulada (Fuente).
  alturas_sala Resolution TOP: la imagen a 10 pixeles por casilla (unos 5 cm).
               Es lo unico que pasa a Python, 30 veces por segundo; la mascara,
               el desenfoque, la rejilla y el suavizado los hace el motor con
               numpy (asi se prueban fuera de TouchDesigner, y la fase 24 lee
               las cabezas de la misma imagen sin una segunda lectura).
  densidad     Script TOP: la densidad de cada casilla (11 x 9), para mirarla.

PROBAR CON UNA KINECT V2
------------------------
  Windows, el adaptador USB 3 de la Kinect v2 y el Kinect for Windows SDK 2.0
  (comprueba con su Kinect Studio o SDK Browser que da profundidad). Pagina Sala,
  seccion Camara cenital: Sensor = Kinect y Fuente = Camara (o Kinectsegura); la leyenda dice 'kinect 30 fps' (o 'kinect (sin
  camara)' y el primer error de kinect1). Cuelgala mirando al suelo: a 3 m ve
  unos 4,2 x 3,5 m (70 x 60 grados) y mide de 0,5 a 4,5 m, asi que baja
  Anchosala y Fondosala a lo que cubra. Luego cornerpin1 y Capturarfondo (que
  guarda tambien la sala en sala_config.json).

PROBAR SIN CAMARA
-----------------
  Fuente = simulada (pagina Sala, Camara cenital). Simcasilla (pagina Sala, Probar la sala) (0 = junto a la pantalla, a la izquierda; 98 =
  al fondo, a la derecha) y Simponer: una persona en esa casilla; su densidad
  sube en unos 2 s y la leyenda dice a que celda mira. Simquitar la saca y
  Simvaciar vacia la sala. Para llenar una casilla hacen falta varias personas
  cerca (o bajar Desenfoque y Ocupacionllena).

COMO USARLO
-----------
    exec(open('src/fase22_camara.py').read())
=============================================================================
"""

CARPETA = 'src'   # relativa a la carpeta del .toe: los scripts en src/, junto a Estratos.toe y Sala.toe
try:
    import os as _os
    for _c in (project.folder + '/src', project.folder):   # TouchDesigner: la carpeta del .toe
        if _os.path.isfile(_c + '/estratos_comun.py'):
            CARPETA = _c.replace('\\', '/')
            break
except NameError:
    CARPETA = '.'   # fuera de TouchDesigner (pruebas): la carpeta del repositorio
exec(open(CARPETA + '/estratos_comun.py', encoding='utf-8').read())

VERSION = 'fase22 v11  (v11, motor v185: la camara de frente, Montaje = frontal: cada punto del cuerpo cae en vertical en la casilla que pisa (nube_sala, el plano del suelo al Capturarfondo), lo de fuera del suelo de juego no cuenta y la altura da igual (Alturasuelo); v10, motor v184: Tamcasilla hasta 0,2 m (antes 0,25); v9: autoprueba de la rejilla: cuenta solo los listones ambar (con la fase 24 la loseta sale del mismo ambar); v8, motor v183: la rejilla de la Kinect en el globo, Rejillakinect; v7, motor v182: el aviso de la camara tambien con la fase 45 (Demosala = vacia no es una demo); v6: Sensor kinect por defecto; la sala a salvo en sala_config.json; el aviso de la camara en actuacion; Kinectsegura; v4: autoprueba: Sensor en modo constante al probar cada aparato, y vuelve a su expresion; v3, motor v178: la sala en la pantalla, Mapeosala, y del tamano de lo que ve la camara, Salaalcance; v2: camara cenital: Femto o Kinect v2, densidad por casilla y sorteo de cada senal)'
banner(VERSION)

base = require_base(22)
motor = install_core(base, CARPETA, 22)
m = motor.module

# -----------------------------------------------------------------------------
# PARAMETROS (add_par los pone en la pagina de su tema: Sala y Presencia)
# -----------------------------------------------------------------------------

page = get_page(base, 'Fase22')
# probabilidad
add_par(base, page, 'toggle', 'Activo', 'Presencia activa (apagado: todo prende)', True)
add_par(base, page, 'float', 'Cuanto', 'Probabilidad con la sala vacia', 0.5, 0.0, 0.5, clamp=True)
add_par(base, page, 'float', 'Pesocrear', 'Peso de la presencia al construir', 1.0, 0.0, 1.0, clamp=True)
add_par(base, page, 'float', 'Pesoerosion', 'Peso de la presencia al erosionar', 1.0, 0.0, 1.0, clamp=True)
add_par(base, page, 'pulse', 'Reiniciarcuentas', 'Reiniciar contadores')
# captacion
add_par(base, page, 'menu', 'Fuente', 'De donde llega la sala', 'camara',
        menu=list(m.FUENTES_SALA), menu_labels=['Camara', 'Simulada'])
add_par(base, page, 'menu', 'Sensor', 'Camara del techo', 'kinect',
        menu=list(m.SENSORES_SALA), menu_labels=['Femto Bolt', 'Kinect v2'])
renew_default(base, 'Sensor', 'femto', 'kinect')    # v6: la Kinect v2 de la sala (una vez por proyecto)
add_par(base, page, 'float', 'Alturamin', 'Altura minima de un cuerpo (m)', 0.8, 0.0, 2.0, clamp=True)
add_par(base, page, 'float', 'Alturamax', 'Altura maxima de un cuerpo (m)', 2.2, 1.0, 3.0, clamp=True)
add_par(base, page, 'pulse', 'Capturarfondo', 'Capturar el suelo vacio')
add_par(base, page, 'str', 'Archivofondo', 'Archivo del suelo vacio', 'fondo_suelo.exr')
# v6: la sala a salvo y el aviso de la camara
add_par(base, page, 'pulse', 'Kinectsegura', 'Kinect en valores seguros')
add_par(base, page, 'pulse', 'Guardarsala', 'Guardar la sala (sala_config.json)')
add_par(base, page, 'pulse', 'Restaurarsala', 'Restaurar la sala guardada')
add_par(base, page, 'float', 'Avisocamara', 'Aviso si la camara falla mas de (s)', m.AVISO_CAMARA, 0.0, 60.0,
        clamp=True)
# v8: la rejilla de la Kinect en el globo
add_par(base, page, 'toggle', 'Rejillakinect', 'Rejilla de la Kinect en el globo', True)
# v11 (motor v185): la camara de frente (a la altura de las rodillas, inclinada hacia el suelo)
add_par(base, page, 'menu', 'Montaje', 'Donde esta la camara', 'techo', menu=list(m.MONTAJES_SALA),
        menu_labels=['En el techo, mirando abajo', 'De frente, junto a la pantalla, inclinada al suelo'])
add_par(base, page, 'float', 'Alturasuelo', 'De frente: cuenta lo que asoma del suelo mas de (m)', 0.10, 0.02, 0.6,
        clamp=True)
add_par(base, page, 'float', 'Distanciacamara', 'De frente: de la camara al borde del suelo de juego (m)', 0.5,
        -2.0, 5.0)
add_par(base, page, 'float', 'Ladocamara', 'De frente: la camara, a la derecha del centro (m)', 0.0, -5.0, 5.0)
for _nm, _lb in zip(m.SUELO_PARS, ('Plano del suelo: normal x (Capturarfondo)', 'Plano del suelo: normal y',
                                   'Plano del suelo: normal z', 'Plano del suelo: altura de la camara (m)')):
    add_par(base, page, 'float', _nm, _lb, 0.0, -10.0, 10.0)
# rejilla
add_par(base, page, 'float', 'Anchosala', 'Ancho del suelo cubierto (m)', 5.4, 1.0, 20.0)
add_par(base, page, 'float', 'Fondosala', 'Fondo del suelo cubierto (m)', 4.5, 1.0, 20.0)
add_par(base, page, 'float', 'Tamcasilla', 'Lado de casilla (m)', 0.5, m.TAM_CASILLA_MIN, 1.0, clamp=True)
try:                                    # v10: el minimo, tambien en un proyecto que ya lo tenia (0,25)
    base.par.Tamcasilla.min = base.par.Tamcasilla.normMin = m.TAM_CASILLA_MIN
    base.par.Tamcasilla.clampMin = True
except Exception:
    pass
add_par(base, page, 'float', 'Desenfoque', 'Radio de reparto (m)', 1.0, 0.0, 2.0, clamp=True)
add_par(base, page, 'float', 'Ocupacionllena', 'Suelo ocupado de una casilla llena', 0.6, 0.1, 1.0, clamp=True)
add_par(base, page, 'float', 'Subida', 'Densidad: subida (s)', 2.0, 0.0, 20.0, clamp=True)
add_par(base, page, 'float', 'Bajada', 'Densidad: bajada (s)', 5.0, 0.0, 20.0, clamp=True)
# mapeo sala -> planeta
LON_EXPR = "me.op('motor').module.lon_central(absTime.frame)"
nueva = add_par(base, page, 'float', 'Loncentral', 'Longitud central (sigue al giro)', 0.0, -180.0, 180.0)
if nueva or not en_expresion(base.par.Loncentral, 'lon_central'):
    # v6: tambien si la perdio (una autoprueba de antes de la comun v118 la dejaba en modo constante:
    # la sala no seguia al giro y el publico podia caer en la cara de atras)
    if setexpr(base, 'Loncentral', LON_EXPR) and en_expresion(base.par.Loncentral, 'lon_central'):
        ok('Loncentral: enlazada al giro del planeta (la sala cae siempre en la cara visible)'
           + ('' if nueva else ' (estaba en modo constante: otra vez con su expresion)'))
    else:
        fail('Loncentral: no pude enlazarla al giro; pon la expresion %s' % LON_EXPR)
add_par(base, page, 'float', 'Anchoangular', 'Longitudes que cubre el ancho de la sala', 180.0, 0.0, 360.0,
        clamp=True)
add_par(base, page, 'float', 'Latnorte', 'Latitud de la pared de la pantalla', 90.0, -90.0, 90.0, clamp=True)
add_par(base, page, 'float', 'Latsur', 'Latitud del fondo de la sala', -90.0, -90.0, 90.0, clamp=True)
add_par(base, page, 'toggle', 'Espejo', 'Invertir izquierda y derecha', False)
sala_pantalla_al_dia(base)              # v3: Mapeosala (pantalla), Salaalcance y Alturacamara
# sala simulada
add_par(base, page, 'int', 'Simcasilla', 'Probar: casilla (0 = pantalla, izquierda)', 0, 0, 98)
add_par(base, page, 'pulse', 'Simponer', 'Probar: poner una persona')
add_par(base, page, 'pulse', 'Simquitar', 'Probar: quitarla')
add_par(base, page, 'pulse', 'Simvaciar', 'Probar: vaciar la sala')
ok('parametros de la fase 22: Activo, Cuanto 0,5 (tope 0,5), Pesocrear 1, Pesoerosion 1, Reiniciarcuentas; '
   'Fuente (camara), Sensor (kinect o femto), Kinectsegura, Guardarsala, Restaurarsala, Avisocamara 5, Alturamin 0,8, Alturamax 2,2, Capturarfondo, Archivofondo; Anchosala 5,4, '
   'Fondosala 4,5, Tamcasilla 0,5, Desenfoque 1, Ocupacionllena 0,6, Subida 2, Bajada 5; Loncentral '
   '(giro), Anchoangular 180, Latnorte 90, Latsur -90, Espejo; Simcasilla, Simponer, Simquitar, Simvaciar')

# -----------------------------------------------------------------------------
# OPERADORES
# -----------------------------------------------------------------------------

KINECT_PIXEL = r'''// GLSL TOP 'kinect_metros' (fase 22): la distancia en metros de la Kinect v2.
// Entrada 0: kinect1 en nube de puntos (XYZ en metros, la camara mirando a +Z).
// Sale la Z en el canal rojo, como la profundidad de la Femto; sin dato, 0.
out vec4 fragColor;
void main()
{
    float z = texture(sTD2DInputs[0], vUV.st).b;
    if (!(z > 0.0 && z < 20.0))
        z = 0.0;
    fragColor = TDOutputSwizzle(vec4(z, z, z, 1.0));
}
'''

ALTURA_PIXEL = r'''// GLSL TOP 'altura_cam' (fase 22): la altura sobre el suelo de cada pixel.
// Entrada 0: la profundidad enderezada (cornerpin1, en metros). Entrada 1: el
// suelo vacio (fondo). La Femto Bolt da la profundidad en Z, asi que con la
// camara en vertical la resta es la altura de lo que hay encima. Los pixeles
// sin dato valen 0 y se descartan.
out vec4 fragColor;
void main()
{
    float cur = texture(sTD2DInputs[0], vUV.st).r;
    float bg  = texture(sTD2DInputs[1], vUV.st).r;
    float h = (cur > 0.0 && bg > 0.0) ? max(0.0, bg - cur) : 0.0;
    fragColor = TDOutputSwizzle(vec4(h, h, h, 1.0));
}
'''

SALA_SIM_CB = r'''# Script TOP 'sala_sim' (fase 22): la sala simulada. Dibuja las personas de la
# tabla sala_personas (x, y, altura en metros) como discos en la misma imagen
# de alturas que da la camara (el motor: sala_sim_cook).


def onSetupParameters(scriptOp):
    return


def onCook(scriptOp):
    op('motor').module.sala_sim_cook(scriptOp)
'''

DENSIDAD_CB = r'''# Script TOP 'densidad' (fase 22): la densidad (0-1) de cada casilla, para
# mirarla. La fila de arriba es la pared de la pantalla.


def onSetupParameters(scriptOp):
    return


def onCook(scriptOp):
    op('motor').module.densidad_cook(scriptOp)
'''

FORMATOS_FLOAT = ['mono32float', 'r32float', 'rgba32float']


def intenta(optype, name, x, y):
    """Como get_or_make, pero si esta version de TouchDesigner no tiene el
    operador devuelve None (y el informe lo dice)."""
    try:
        return get_or_make(base, optype, name, x, y)
    except Exception as e:
        info('%s: no pude crear un %s (%s)' % (name, optype, e))
        return None


X0, Y0 = -1320, 1100
orbbec = intenta('orbbecTOP', 'orbbec1', X0, Y0)
if orbbec is not None:
    setp_any(orbbec, ['active'], True)
    if not setmenu(orbbec, ['image'], ['depth']):
        info('orbbec1: no pude elegir la imagen de profundidad; pon Image = Depth')
    if not setmenu(orbbec, ['depthres', 'depthmode', 'depthresolution'],
                   ['nfov2x2binned', 'nfov_2x2binned', 'nfovbinned', '320x288']):
        info('orbbec1: elige a mano la profundidad NFOV binned (320 x 288)')
    setp_any(orbbec, ['fps'], 30)
    setexpr(orbbec, 'active', "parent().par.Sensor == 'femto'")

# la Kinect v2: nube de puntos (metros) -> kinect_metros (la Z en el canal rojo)
kinect = intenta('kinectTOP', 'kinect1', X0, Y0 + 300)
if kinect is not None:
    setp_any(kinect, ['active'], True)
    setexpr(kinect, 'active', "parent().par.Sensor == 'kinect'")
    if not setmenu(kinect, ['hwversion', 'hardwareversion', 'version'],
                   ['version2', 'kinect2', 'v2', 'kinectv2', '2']):
        info('kinect1: elige a mano Hardware Version = Kinect 2')
    if not setmenu(kinect, ['image'], ['depthpointcloud', 'pointclouddepth', 'pointcloud']):
        info('kinect1: no pude elegir la nube de puntos; pon Image = Depth Point Cloud (sin remapear a color)')
    setp_any(kinect, ['remap', 'remapimage', 'cameraremap', 'cameraremapdepth'], False)
    setmenu(kinect, ['format'], FORMATOS_FLOAT[::-1])
kpx = get_or_make(base, 'textDAT', 'kinect_metros_pixel', X0 + 220, Y0 + 440)
kpx.text = KINECT_PIXEL
kmet = intenta('glslTOP', 'kinect_metros', X0 + 220, Y0 + 300)
if kmet is not None:
    setp_any(kmet, ['pixeldat'], 'kinect_metros_pixel')
    setmenu(kmet, ['format'], FORMATOS_FLOAT)
    if kinect is not None:
        connect(kmet, kinect, 0)

# sensor_cam: la Femto (0) o la Kinect (1), segun Sensor
scam = get_or_make(base, 'switchTOP', 'sensor_cam', X0 + 220, Y0 + 150)
if orbbec is not None:
    connect(scam, orbbec, 0)
if kmet is not None:
    connect(scam, kmet, 1 if orbbec is not None else 0)
if orbbec is not None and kmet is not None:
    setexpr(scam, 'index', "parent().par.Sensor.menuIndex")
elif kmet is not None:
    info('sin orbbec1: sensor_cam solo tiene la Kinect')

pin = intenta('cornerpinTOP', 'cornerpin1', X0 + 440, Y0 + 150)
if pin is not None:
    connect(pin, scam, 0)
    setmenu(pin, ['format'], FORMATOS_FLOAT)
fondo = intenta('moviefileinTOP', 'fondo', X0 + 440, Y0)
if fondo is not None:
    setexpr(fondo, 'file', "parent().par.Archivofondo")
px = get_or_make(base, 'textDAT', 'altura_cam_pixel', X0 + 660, Y0 + 290)
px.text = ALTURA_PIXEL
alt = intenta('glslTOP', 'altura_cam', X0 + 660, Y0 + 150)
if alt is not None:
    setp_any(alt, ['pixeldat'], 'altura_cam_pixel')
    setmenu(alt, ['format'], FORMATOS_FLOAT)
    if pin is not None:
        connect(alt, pin, 0)
    if fondo is not None:
        connect(alt, fondo, 1)

tabla = get_or_make(base, 'tableDAT', 'sala_personas', X0 + 220, Y0 - 300)
if tabla.numRows == 0:
    tabla.appendRow(list(m.SALA_COLS))
cb = get_or_make(base, 'textDAT', 'sala_sim_callbacks', X0 + 440, Y0 - 440)
cb.text = SALA_SIM_CB
sim = get_or_make(base, 'scriptTOP', 'sala_sim', X0 + 440, Y0 - 300)
setp_any(sim, ['callbacks', 'callbackdat', 'dat'], 'sala_sim_callbacks')
setmenu(sim, ['format'], FORMATOS_FLOAT)

fuente = get_or_make(base, 'switchTOP', 'fuente', X0 + 660, Y0)
if alt is not None:
    connect(fuente, alt, 0)
connect(fuente, sim, 1 if alt is not None else 0)
if alt is not None:
    setexpr(fuente, 'index', "parent().par.Fuente.menuIndex")
else:
    info('sin altura_cam: fuente solo tiene la sala simulada')

res = get_or_make(base, 'resolutionTOP', 'alturas_sala', X0 + 880, Y0)
connect(res, fuente, 0)
if not setmenu(res, ['outputresolution'], ['custom']):
    info('alturas_sala: pon Output Resolution = Custom')
setp_any(res, ['resmult'], False)
bien = setexpr(res, 'resolutionw', "parent().op('motor').module.px_sala(0, absTime.frame)")
bien = setexpr(res, 'resolutionh', "parent().op('motor').module.px_sala(1, absTime.frame)") and bien
if not bien:
    info('alturas_sala: no pude fijar la resolucion (10 pixeles por casilla)')
if not setmenu(res, ['inputfiltertype'], ['mipmap']):
    info('alturas_sala: pon Input Smoothness = Mipmap Pixels')
setmenu(res, ['format'], FORMATOS_FLOAT)

# v11 (motor v185): la nube de puntos para la camara de frente (el motor la lee con Montaje = frontal):
# la de kinect1 (x, y, z) o, con la Femto, su profundidad (sensor_cam); a 256 x 212, sin mezclar puntos
nfu = get_or_make(base, 'switchTOP', 'nube_fuente', X0 + 440, Y0 + 450)
connect(nfu, scam, 0)
if kinect is not None:
    connect(nfu, kinect, 1)
    setexpr(nfu, 'index', "1 if parent().par.Sensor == 'kinect' else 0")
nube = get_or_make(base, 'resolutionTOP', 'nube_sala', X0 + 660, Y0 + 450)
connect(nube, nfu, 0)
if not setmenu(nube, ['outputresolution'], ['custom']):
    info('nube_sala: pon Output Resolution = Custom')
setp_any(nube, ['resmult'], False)
setp_any(nube, ['resolutionw'], 256)
setp_any(nube, ['resolutionh'], 212)
if not setmenu(nube, ['inputfiltertype'], ['nearest', 'nearestpixel']):
    info('nube_sala: pon Input Smoothness = Nearest Pixel (no mezclar puntos)')
setmenu(nube, ['format'], FORMATOS_FLOAT[::-1])
ok('v11: kinect1 (o sensor_cam) -> nube_fuente -> nube_sala (256 x 212): con Montaje = frontal el motor proyecta '
   'cada punto en vertical sobre el plano del suelo')

cb = get_or_make(base, 'textDAT', 'densidad_callbacks', X0 + 1100, Y0 + 140)
cb.text = DENSIDAD_CB
dens = get_or_make(base, 'scriptTOP', 'densidad', X0 + 1100, Y0)
setp_any(dens, ['callbacks', 'callbackdat', 'dat'], 'densidad_callbacks')
setmenu(dens, ['format'], FORMATOS_FLOAT)
ok('orbbec1 (o kinect1 -> kinect_metros) -> sensor_cam -> cornerpin1 -> altura_cam (con fondo) -> fuente (o sala_sim) -> alturas_sala: '
   'el motor lee la imagen de alturas 30 veces por segundo; densidad la ensena')

if aviso_camara_al_dia(base):
    ok('aviso de la camara: aviso_cam (franja roja arriba a la derecha) -> con_aviso_cam -> aviso_si -> salida: '
       'se ve tambien con Modoactuacion; el proyector no lo toma')
else:
    fail('aviso de la camara: no pude enchufar aviso_si a salida')

# v8 (motor v183): la rejilla de la Kinect en el globo, con el material de las marcas del publico
if base.op('mat_piel_plastico') is not None:
    geo_rk = make_instanced(base, 'rejilla_kinect', X0 + 1320, Y0 - 300, 'mat_piel_plastico')
    setp_any(geo_rk, ['instancea'], 'a')
    if has_par(base, 'Materialrespaldo'):
        setexpr(geo_rk, 'material', "'mat_respaldo' if parent().par.Materialrespaldo else 'mat_piel_plastico'")
    ok('rejilla_kinect: en el globo, las celdas que lee la camara (cian) y las que tienen gente (ambar); '
       'Rejillakinect la enciende')
else:
    fail('rejilla_kinect: falta mat_piel_plastico (el shader de la piel es de la fase 12)')

set_render(base)

leeme(base, 22, """FASE 22 - LA CAMARA CENITAL (CASILLA PROBABLE)
  La densidad de gente de cada casilla del suelo inclina la probabilidad de
  que cada senal actue: P = Cuanto + (1 - Cuanto) x peso x densidad. Cada nota
  constructora y cada golpe de erosion u onset pasa por el sorteo (mapa
  logistico, sin azar); si no sale, se pierde. Activo apagado: todo prende.
  orbbec1 (Femto) o kinect1 -> kinect_metros (Kinect v2), segun Sensor ->
  sensor_cam -> cornerpin1 -> altura_cam (suelo vacio - profundidad) ->
  fuente (o sala_sim) -> alturas_sala; el motor saca la densidad (Alturamin,
  Alturamax, Desenfoque, Tamcasilla, Ocupacionllena, Subida, Bajada).
  Mapeo: pantalla = norte, fondo = sur, ancho = Anchoangular alrededor de
  Loncentral (sigue al giro); Espejo invierte izquierda y derecha.
  El microfono va a la celda de la casilla mas densa. Capturarfondo graba el
  suelo vacio. Sin camara: Fuente = simulada, Simcasilla y Simponer.""")

print_report()


def estado_camara():
    """v6: el estado real de la cadena (en vez de 'Ahora: sin camara...')."""
    c = m.cfg()
    cols, filas = m.rejilla_sala(c)
    nombre, nop = m.sensor_sala(c)
    print('ESTADO DE LA CAMARA  (pagina Sala, seccion Camara cenital)')
    print('-' * 66)
    fuente = m.FUENTES_SALA[c['fuente_sala']] if 0 <= c['fuente_sala'] < len(m.FUENTES_SALA) else '?'
    pub = m._sala_virtual_manda()[0]
    print('  %s  Sensor = %s (%s)' % ('OK ' if nombre == 'kinect' else '.. ', nombre, nop)
          + ('' if nombre == 'kinect' else '   la sala tiene una Kinect v2: Sensor = kinect o Kinectsegura'))
    print('  %s  Fuente = %s' % ('OK ' if fuente == 'camara' else '!! ', fuente)
          + ('   (la tiene %s)' % pub if pub else '' if fuente == 'camara' else '   FASE1 no mira la camara'))
    hay, texto = m.camara_encontrada(c)
    print('  %s  aparato: %s' % ('OK ' if hay else '!! ', texto if hay else texto + ': sin aparato no hay personas'))
    fb, ft = m._fondo_estado(c)
    print('  %s  suelo vacio: %s' % ('OK ' if fb else '!! ', ft if fb else
                                    ft + ': con la sala vacia, Capturarfondo'))
    print('  ..   rejilla de %d x %d casillas; sala guardada: %s' % (
        cols, filas, m.sala_config_ruta() if m.sala_config_leer() else 'ninguna todavia (Guardarsala)'))
    print()



# -----------------------------------------------------------------------------
# AUTOPRUEBA
# -----------------------------------------------------------------------------

PARS22 = ('Rejillakinect', 'Activo', 'Cuanto', 'Pesocrear', 'Pesoerosion', 'Fuente', 'Sensor', 'Alturamin', 'Alturamax', 'Anchosala',
          'Fondosala', 'Tamcasilla', 'Desenfoque', 'Ocupacionllena', 'Subida', 'Bajada', 'Anchoangular',
          'Latnorte', 'Latsur', 'Espejo', 'Simcasilla', 'Nota', 'Velprueba', 'Objetivo', 'Umbraldensidad',
          'Mapeosala', 'Salaalcance', 'Alturacamara',
          'Avisocamara', 'Publicosala', 'Demosala', 'Marcajugador', 'Marcapublico', 'Radarcamara',
          'Montaje', 'Alturasuelo', 'Distanciacamara', 'Ladocamara') + tuple(m.SUELO_PARS)


def prueba(t):
    m = t.m
    guarda = {}
    modos = {}                          # v4: el modo y la expresion (o el enlace) de cada uno
    for nm in PARS22:
        try:
            p = getattr(base.par, nm)
            guarda[nm] = p.eval()
            modos[nm] = (p.mode, getattr(p, 'expr', ''), getattr(p, 'bindExpr', ''))
        except Exception:
            pass
    tb = base.op('sala_personas')
    filas0 = [[c.val for c in tb.row(r)] for r in range(tb.numRows)]
    try:
        _prueba(t, m)
    finally:
        for nm, v in guarda.items():
            try:
                getattr(base.par, nm).val = v
            except Exception:
                pass
            modo, ex, bx = modos.get(nm, (None, '', ''))
            nombre = getattr(modo, 'name', str(modo))      # por nombre: ParMode.EXPRESSION
            try:
                p = getattr(base.par, nm)
                if nombre == 'EXPRESSION' and ex:
                    p.expr = ex
                elif nombre == 'BIND' and bx:
                    p.bindExpr = bx
                if modo is not None:
                    p.mode = modo
            except Exception:
                pass
        tb.clear()
        for f in filas0:
            tb.appendRow(f)
        m.sala_reset()
        m.mic_reset()
        m.aviso_reset()


def _prueba(t, m):
    np = m._np()
    base.par.Activo = True
    base.par.Fuente = 'simulada'
    base.par.Velprueba = 100
    base.par.Umbraldensidad = 0.95
    base.par.Objetivo = 'seq1'
    reloj = [absTime.seconds + 200.0]
    tb = base.op('sala_personas')

    def vaciar():
        tb.clear()
        tb.appendRow(list(m.SALA_COLS))

    def nuevo():
        m.reset_world()
        m.sala_reset()
        m.mic_reset()
        vaciar()
        return m.world(), m.cfg()

    def imagenes(W, c, seg):
        """seg segundos de camara (30 imagenes por segundo) por la cadena
        sala_sim -> fuente -> alturas_sala -> motor."""
        d = None
        for _ in range(max(1, int(round(seg * m.CAM_FPS)))):
            reloj[0] += 1.0 / m.CAM_FPS
            m._SALA['t_img'] = -99.0
            d = m.sala_tick(W, c, reloj[0])
        return d

    W, c = nuevo()
    cols, filas = m.rejilla_sala(c)
    t.check('rejilla: 5,4 x 4,5 m en casillas de 0,5 m son 11 x 9', (cols, filas) == (11, 9), '%d x %d' % (cols, filas))

    # 1. una persona junto a la pantalla, en el centro: fila 0, columna central
    centro = cols // 2
    base.par.Simcasilla = centro
    m.on_pulse('Simponer')
    d = imagenes(W, m.cfg(), 3.0)
    k = int(d.argmax()) if d is not None else -1
    t.check('Simponer llega por la imagen de sala_sim (no escribiendo densidades): una persona junto a la '
            'pantalla, en el centro, da densidad en la fila 0 y la columna central',
            d is not None and tb.numRows == 2 and k // cols == 0 and k % cols == centro and d.max() > 0.01
            and m._SALA['alt'] is not None and m._SALA['alt'].shape == (filas * m.PX_CASILLA, cols * m.PX_CASILLA),
            'casilla %d, densidad %.3f' % (k, d.max() if d is not None else 0))

    # 2. izquierda de la sala -> izquierda de la cara visible; con Espejo, derecha
    def lado(casilla):
        cf = m.cfg()
        i = m.celda_de_casilla(m.world(), cf, casilla)
        ry = cf['lon_central'] - 90.0
        return m.world_dir(m.normal_i(i), ry, 0.0)[0], i       # x en el mundo: < 0 a la izquierda de la camara
    izq = (filas // 2) * cols + 1                               # a media sala, a la izquierda
    der = (filas // 2) * cols + cols - 2
    xi, ci = lado(izq)
    xd, cd = lado(der)
    base.par.Espejo = True
    xi2, _ = lado(izq)
    base.par.Espejo = False
    t.check('una persona a la izquierda de la sala cae en la mitad izquierda de la cara visible; a la '
            'derecha, en la derecha; con Espejo, al reves',
            xi < -0.1 and xd > 0.1 and xi2 > 0.1, 'x %.2f y %.2f; con Espejo %.2f' % (xi, xd, xi2))
    cf = m.cfg()
    vuelta = m.casilla_de_celda(cf, ci)
    t.check('la celda que mira a una casilla vuelve a una casilla de su zona',
            vuelta is not None and abs(vuelta % cols - izq % cols) <= 2 and abs(vuelta // cols - izq // cols) <= 2,
            'casilla %d -> celda %d -> casilla %s' % (izq, ci, vuelta))
    lon0 = cf['lon_central']
    cf2 = dict(cf)
    cf2['lon_central'] = lon0 + 90.0
    t.check('Loncentral sigue al giro: con el planeta girado, la misma casilla mira a otra celda',
            m.celda_de_casilla(W, cf2, izq) != ci and 'lon_central' in base.par.Loncentral.expr,
            'expresion: %s' % base.par.Loncentral.expr)

    # 3. sala vacia: P = Cuanto en cualquier celda; casilla llena y peso 1: P = 1 en sus celdas
    W, c = nuevo()
    imagenes(W, c, 0.2)
    ps = [m.presencia_prob(W, c, i, tp) for i in range(m.N) for tp in m.TIPOS_SENAL]
    t.check('con la sala vacia la probabilidad es Cuanto (0,5) en cualquier celda',
            all(abs(p - 0.5) < 1e-9 for p in ps))
    celda = next(i for i in range(m.N) if m.casilla_de_celda(c, i) is not None)
    kc = m.casilla_de_celda(c, celda)
    m._SALA['dens'] = np.zeros((filas, cols))
    m._SALA['dens'][kc // cols, kc % cols] = 1.0
    otra = next(i for i in range(m.N) if m.casilla_de_celda(c, i) not in (None, kc))
    base.par.Pesocrear = 0.5
    cm = m.cfg()
    t.check('con una casilla llena y peso 1 la probabilidad es 1 en sus celdas (con peso 0,5: 0,75), y '
            'Cuanto en las demas',
            abs(m.presencia_prob(W, c, celda, 'crear') - 1.0) < 1e-9
            and abs(m.presencia_prob(W, cm, celda, 'crear') - 0.75) < 1e-9
            and abs(m.presencia_prob(W, cm, celda, 'erosionar') - 1.0) < 1e-9
            and abs(m.presencia_prob(W, c, otra, 'crear') - 0.5) < 1e-9)
    base.par.Pesocrear = 1.0

    # 4. Cuanto no pasa de 0,5
    base.par.Cuanto = 0.8
    c8 = dict(m.cfg())
    en_par = float(base.par.Cuanto.eval())
    c8['cuanto'] = 0.8
    m.sala_reset()
    t.check('Cuanto 0,8 se queda en 0,5, en el parametro y en el codigo',
            abs(en_par - 0.5) < 1e-9 and abs(m.presencia_prob(W, c8, 0, 'crear') - 0.5) < 1e-9, '%.2f' % en_par)
    base.par.Cuanto = 0.5

    # 5. el sorteo: ronda Cuanto con la sala vacia, y la misma sala da lo mismo
    def tanda(cf, n=600):
        m.sala_reset()
        return [m.presencia_sortear(W, cf, (7 * j) % m.N, m.TIPOS_SENAL[j % 2]) for j in range(n)]
    c = m.cfg()
    a, b = tanda(c), tanda(c)
    frac = sum(a) / float(len(a))
    cu = m._SALA['cuentas']
    t.check('tras 600 senales con la sala vacia las prendidas rondan Cuanto (0,45 a 0,55); la misma sala da '
            'el mismo resultado; los contadores las cuentan',
            0.45 <= frac <= 0.55 and a == b and cu['crear'][0] + cu['erosionar'][0] == 600
            and cu['crear'][1] + cu['erosionar'][1] == sum(a), 'prendidas %.3f' % frac)
    base.par.Cuanto = 0.2
    f2 = sum(tanda(m.cfg())) / 600.0
    base.par.Cuanto = 0.5
    base.par.Activo = False
    f3 = sum(tanda(m.cfg())) / 600.0
    rec_off = m._SALA['cuentas']['crear'][0]
    base.par.Activo = True
    t.check('con Cuanto 0,2 prende en torno al 20 %; con Activo apagado, todo (y no cuenta)',
            0.15 <= f2 <= 0.25 and f3 == 1.0 and rec_off == 0, '%.3f y %.3f' % (f2, f3))
    m.on_pulse('Reiniciarcuentas')
    t.check('Reiniciarcuentas pone los contadores a cero',
            m._SALA['cuentas'] == dict(crear=[0, 0], erosionar=[0, 0]) and m._SALA['senales'] == 0)

    # 6. subida y bajada (sin desenfoque: una persona llena su casilla)
    W, c = nuevo()
    base.par.Desenfoque = 0.0
    base.par.Simcasilla = 2 * cols + 3
    m.on_pulse('Simponer')
    c = m.cfg()
    d1 = imagenes(W, c, 2.0)[2, 3]                  # tras Subida s: 1 - 1/e
    d2 = imagenes(W, c, 12.0)[2, 3]
    m.on_pulse('Simquitar')
    d3 = imagenes(W, c, 5.0)[2, 3]                  # tras Bajada s: 1/e
    d4 = imagenes(W, c, 60.0)[2, 3]
    t.check('al entrar una persona su casilla sube en torno a Subida (2 s); al irse, baja en torno a Bajada (5 s)',
            0.55 <= d1 <= 0.72 and d2 > 0.98 and 0.28 <= d3 <= 0.45 and d4 == 0.0 and tb.numRows == 1,
            '%.2f a los 2 s, %.2f; %.2f a los 5 s de irse, %.2f' % (d1, d2, d3, d4))
    bajo = m.sala_sim_imagen(c, [[1.0, 1.0, 0.6], [3.0, 1.0, 2.6]])
    t.check('lo que no llega a Alturamin (una mochila) o pasa de Alturamax (una lampara) no cuenta',
            float(m.ocupacion_sala(np, c, bajo).max()) == 0.0)
    base.par.Desenfoque = 1.0

    # 7. el sorteo envuelve las notas y los golpes de erosion; el bombo no
    W, c = nuevo()
    imagenes(W, c, 0.2)
    base.par.Nota = 64
    celda = m.note_cell(64)
    n = 200
    for _ in range(n):
        m.note_on(W, c, m.GEO, 64, 100, reloj[0])
    notas = m._SALA['cuentas']['crear']
    base.par.Activo = False
    W2, c2 = nuevo()
    for _ in range(n):
        m.note_on(W2, c2, m.GEO, 64, 100, reloj[0])
    occ_todo = W2['occ'][celda]
    base.par.Activo = True
    W = m.world()
    t.check('cada nota constructora pasa por el sorteo: con la sala vacia prende la mitad y el mundo crece '
            'menos; con Activo apagado, como antes',
            notas[0] == n and 0.4 * n <= notas[1] <= 0.6 * n and occ_todo > 0,
            'prendidas %d de %d; ocupacion con todo %d' % (notas[1], n, occ_todo))
    W, c = nuevo()
    imagenes(W, c, 0.2)
    for _ in range(30):
        m.on_pulse('Sembrar')
    W = m.world()
    c = m.cfg()
    m.reiniciar_cuentas()
    pads_e = [k for k in range(8) if not m.es_impulso(c, k)]
    pads_i = [k for k in range(8) if m.es_impulso(c, k)]
    evs = [m.erosion(W, c, pads_e[0], 100, reloj[0]) for _ in range(100)]
    perdidos = sum(1 for e in evs if e.get('prende') is False)
    ero = list(m._SALA['cuentas']['erosionar'])
    for _ in range(20):
        m.erosion(W, c, pads_i[0], 100, reloj[0])
    t.check('cada golpe de erosion pasa por el sorteo, una vez (si no prende, no quita nada); el bombo '
            '(impulso) no se sortea',
            ero[0] == 100 and perdidos == 100 - ero[1] and 35 <= perdidos <= 65
            and all(e['quitado'] == 0 for e in evs if e.get('prende') is False)
            and m._SALA['cuentas']['erosionar'] == ero, 'perdidos %d de 100' % perdidos)

    # 8. el microfono, a la celda de la casilla mas densa
    W, c = nuevo()
    base.par.Simcasilla = 4 * cols + 8
    m.on_pulse('Simponer')
    c = m.cfg()
    imagenes(W, c, 3.0)
    kd, dd = m.casilla_mas_densa(c)
    esperada = m.celda_de_casilla(W, c, kd)
    base.par.Cuanto = 0.5
    ev = None
    for _ in range(12):
        ev = m.erosion_mic(W, c, reloj[0], 1.0)
        if ev.get('prende') is not False:
            break
    t.check('desde la fase 22 un onset cae en la celda que mira a la casilla con mas densidad',
            kd == 4 * cols + 8 and ev is not None and ev['celda'] == esperada,
            'casilla %s -> celda %s; onset en %s' % (kd, esperada, ev['celda'] if ev else '-'))
    leg = m.legend()
    t.check('leyenda CAMARA', 'CAMARA   simulada' in leg and 'densidad max' in leg and 'prendidas' in leg
            and 'casilla %d -> celda %d' % (kd, esperada) in leg)
    # Fuente = camara: sin aparato, densidad 0 y 'sin camara'; con el aparato
    # enchufado (la Femto o la Kinect de verdad), la leyenda dice el sensor y sus fps
    base.par.Fuente = 'camara'
    for sensor in m.SENSORES_SALA:
        # v4: Sensor en modo constante (con una expresion o un enlace, dar el valor no lo
        # cambia: el motor seguia leyendo la Kinect con Sensor = femto); la prueba lo deja como estaba
        ps = base.par.Sensor
        try:
            ps.expr = ''
        except Exception:
            pass
        try:
            ps.mode = ParMode.CONSTANT
        except Exception:
            pass
        ps.val = sensor
        W, c = nuevo()
        leido = m.sensor_sala(m.cfg())[0]
        t.check('Sensor = %s: el motor lee %s' % (sensor, leido), leido == sensor,
                'Sensor eval %r, modo %s' % (ps.eval(), ps.mode))
        hay, texto = m.camara_encontrada(m.cfg())
        d = imagenes(W, m.cfg(), 0.5)
        leg = m.legend()
        if hay:
            t.check('con camara (Sensor = %s, %s): la leyenda dice %s %g fps' % (sensor, texto, sensor, m.CAM_FPS),
                    d is not None and '%s %g fps' % (sensor, m.CAM_FPS) in leg, texto)
        else:
            t.check('sin camara (Sensor = %s y ningun aparato): densidad 0 y la leyenda lo dice' % sensor,
                    d is not None and float(d.max()) == 0.0 and '%s (sin camara)' % sensor in leg,
                    'densidad max %s; %s' % (None if d is None else float(d.max()), texto))
    # v3 (motor v178): con la camara y Salaalcance, el suelo es todo lo que ve el aparato
    # colgado a Alturacamara; sin Salaalcance, Anchosala x Fondosala
    base.par.Salaalcance = True
    base.par.Alturacamara = 3.0
    c = m.cfg()
    ah, fh = m.radar_huella(c)
    base.par.Salaalcance = False
    c0 = m.cfg()
    base.par.Salaalcance = True
    t.check('Salaalcance: con la camara el suelo es lo que ve a %g m (%.2f x %.2f m); sin el, Anchosala x Fondosala'
            % (3.0, ah, fh), abs(c['ancho_sala'] - max(0.5, ah)) < 1e-6 and abs(c['fondo_sala'] - max(0.5, fh)) < 1e-6
            and abs(c0['ancho_sala'] - float(base.par.Anchosala)) < 1e-6,
            '%s x %s; sin: %s' % (c['ancho_sala'], c['fondo_sala'], c0['ancho_sala']))
    base.par.Fuente = 'simulada'
    # Mapeosala = pantalla: el centro del suelo es el punto del planeta en el centro de la
    # pantalla, y un punto del suelo va y vuelve (uv -> latitud, longitud -> uv)
    base.par.Mapeosala = 'pantalla'
    c = m.cfg()
    lat_c, lon_c, _r, _d = m.vista_sala()
    la, lo = m.lonlat_de_uv(c, 0.5, 0.5)
    err = 0.0
    for u, v in ((0.1, 0.2), (0.5, 0.5), (0.8, 0.9), (0.95, 0.05)):
        uv = m.uv_de_lonlat(c, *m.lonlat_de_uv(c, u, v))
        err = max(err, 9.0 if uv is None else abs(uv[0] - u) + abs(uv[1] - v))
    t.check('Mapeosala = pantalla: el centro del suelo, el centro de lo que se ve (%.1f, %.1f), y vuelve' % (la, lo),
            abs(la - lat_c) < 0.5 and abs((lo - lon_c + 180.0) % 360.0 - 180.0) < 0.5 and err < 1e-6,
            'centro %.2f %.2f; vista %.2f %.2f; error %.2g' % (la, lo, lat_c, lon_c, err))
    m.on_pulse('Capturarfondo')
    _prueba_v6(t, m, nuevo, imagenes)
    _prueba_rejilla(t, m, nuevo, imagenes, vaciar)
    _prueba_frontal(t, m)
    t.check('operadores: sensor_cam, sala_sim, fuente, alturas_sala y densidad',
            all(base.op(nm) is not None for nm in ('sensor_cam', 'sala_sim', 'fuente', 'alturas_sala', 'densidad',
                                                   'sala_personas')))


def _prueba_rejilla(t, m, nuevo, imagenes, vaciar):
    """v8 (motor v183): la rejilla de la Kinect en el globo."""
    base.par.Fuente = 'simulada'
    base.par.Rejillakinect = True
    W, c = nuevo()
    vaciar()
    cols, filas = m.rejilla_sala(m.cfg())
    k = (filas // 2) * cols + cols // 2
    base.par.Simcasilla = k
    m.on_pulse('Simponer')
    imagenes(W, m.cfg(), 3.0)
    c = m.cfg()
    cel = m.celdas_kinect(W, c)
    todas = set(x for x in (m.celda_de_casilla(W, c, q) for q in range(cols * filas)) if x is not None)
    gente = m.celda_de_casilla(W, c, k)
    filas_r = m.build_instances(W, c, absTime.seconds).get('rejilla_kinect', [])
    luz = [x for x, v in cel.items() if v >= m.REJILLA_GENTE_MIN]
    # los listones (alto 0,02; la loseta, 0,012): con una persona de la fase 24 la loseta sale del mismo ambar
    ambar = sum(1 for r in filas_r if tuple(r[9:12]) == tuple(m.REJILLA_GENTE_COL) and abs(r[7] - 0.02) < 1e-9)
    t.check('v8: Rejillakinect: cuatro listones cian por celda que lee la camara (las que miran a una casilla) '
            'y, con una persona en el centro del suelo, su celda encendida en ambar',
            set(cel) == todas and gente in luz and len(filas_r) == 4 * len(cel) + len(luz)
            and ambar == 4 * len(luz) and all(len(r) == 13 for r in filas_r),
            '%d celdas, %d con gente (la del centro, %s: %s), %d filas' % (
                len(cel), len(luz), gente, 'si' if gente in luz else 'no', len(filas_r)))
    base.par.Rejillakinect = False
    sin = m.build_instances(W, m.cfg(), absTime.seconds).get('rejilla_kinect', None)
    base.par.Rejillakinect = True
    # v10: las casillas, hasta 0,2 m
    tam0 = float(base.par.Tamcasilla.eval())
    base.par.Tamcasilla = 0.2
    c2 = m.cfg()
    cr = m.rejilla_sala(c2)
    base.par.Tamcasilla = tam0
    t.check('v10: Tamcasilla baja hasta 0,2 m (su minimo y el del motor): %.1f x %.1f m en %d x %d casillas'
            % (c2['ancho_sala'], c2['fondo_sala'], cr[0], cr[1]),
            abs(c2['tam_casilla'] - 0.2) < 1e-9 and float(base.par.Tamcasilla.min) <= 0.2 + 1e-9
            and cr == (int(round(c2['ancho_sala'] / 0.2)), int(round(c2['fondo_sala'] / 0.2))),
            'tam %.3f, minimo %s' % (c2['tam_casilla'], base.par.Tamcasilla.min))
    t.check('v8: Rejillakinect apagado, sin rejilla; la geometria rejilla_kinect esta en el render',
            sin == [] and base.op('rejilla_kinect') is not None
            and 'rejilla_kinect' in str(base.op('render').par.geometry.val).split(), '%r' % (sin,))
    vaciar()


def nube_frontal(alto=0.5, incl=35.0, personas=(), ancho_cam=(-3.0, 3.0), lejos=6.0, paso=0.04):
    """Una nube de puntos de prueba (N x 3, la camara mirando a +Z, Y arriba): una camara a
    alto metros, inclinada incl grados hacia el suelo, ve el suelo (de 0,3 a lejos metros
    delante) y, de cada persona (delante, a la derecha, altura), la cara de su cuerpo que
    mira a la camara (un cilindro de 0,2 m de radio)."""
    import math as _m
    import numpy as np
    pts = []
    for f in np.arange(0.3, lejos, paso):
        for r in np.arange(ancho_cam[0], ancho_cam[1], paso):
            pts.append((r, 0.0, f))
    for (f0, r0, h) in personas:
        for z in np.arange(0.0, h, paso):
            for a in np.linspace(-1.3, 1.3, 14):
                pts.append((r0 + 0.2 * _m.sin(a), z, f0 - 0.2 * _m.cos(a)))
    P = np.array(pts, dtype=float)
    # de la sala (derecha, arriba, delante) a la camara: subir alto y girar incl grados
    P[:, 1] -= alto
    c, s = _m.cos(_m.radians(incl)), _m.sin(_m.radians(incl))
    y = P[:, 1] * c + P[:, 2] * s
    z = -P[:, 1] * s + P[:, 2] * c
    return np.stack([P[:, 0], y, z], axis=1)


def _prueba_frontal(t, m):
    """v11 (motor v185): la camara de frente. Una camara a 0,5 m inclinada 35 grados; una
    persona de 1,8 m a 3 m de la camara: con la imagen de frente (fondo menos ahora) se leeria
    varias casillas detras; proyectada sobre el plano del suelo, cae en su casilla."""
    import numpy as np
    base.par.Fuente = 'simulada'
    base.par.Tamcasilla = 0.5
    base.par.Distanciacamara = 0.5
    base.par.Ladocamara = 0.0
    base.par.Alturasuelo = 0.1
    vacia = nube_frontal()
    pl = m.plano_suelo(np, vacia, iters=200)
    incl = np.degrees(np.arcsin(-pl[2])) if pl else 0.0
    t.check('v11: el plano del suelo de la sala vacia: la camara a %.2f m, inclinada %.0f grados (0,5 m y 35)'
            % (pl[3] if pl else 0.0, incl), pl is not None and abs(pl[3] - 0.5) < 0.02 and abs(incl - 35.0) < 1.0)
    base.par.Montaje = 'frontal'
    base.par.Fuente = 'camara'
    c = m.cfg()
    cols, filas = m.rejilla_sala(c)
    # la persona: 3 m delante de la camara (2,5 m dentro del suelo), 1 m a la derecha del centro
    gente = nube_frontal(personas=[(3.0, 1.0, 1.8)])
    a = m.planta_frontal(np, c, gente, pl)
    occ = m.ocupacion_sala(np, c, a)
    k = int(np.argmax(occ))
    fila, col = divmod(k, cols)
    yq, xq = int(2.5 / (c['fondo_sala'] / filas)), int((0.5 * c['ancho_sala'] + 1.0) / (c['ancho_sala'] / cols))
    t.check('v11: Montaje = frontal: una persona de 1,8 m a 3 m de la camara y 1 m a la derecha cae en su casilla '
            '(fila %d, columna %d), no detras' % (yq, xq),
            c['altura_min'] == 0.1 and abs(fila - yq) <= 1 and abs(col - xq) <= 1 and float(occ.max()) > 0,
            'la mas ocupada: fila %d, columna %d (%.2f); altura_min %.2f' % (fila, col, float(occ.max()),
                                                                          c['altura_min']))
    # la misma persona y otra fuera del suelo de juego (a 8 m): la de fuera no cuenta
    lejos = nube_frontal(personas=[(8.0, 0.0, 1.8)], lejos=9.0)
    a2 = m.planta_frontal(np, c, lejos, pl)
    t.check('v11: lo de fuera del suelo de juego (una persona a 8 m) y el suelo vacio no cuentan',
            float(a2.max()) == 0.0 and float(m.planta_frontal(np, c, vacia, pl).max()) == 0.0,
            'max %.2f' % float(a2.max()))
    # la de 1 m de alto (un nino) cuenta igual: la altura da igual
    nino = m.planta_frontal(np, c, nube_frontal(personas=[(3.0, 1.0, 1.0)]), pl)
    o2 = m.ocupacion_sala(np, c, nino)
    t.check('v11: una persona de 1 m (por debajo de Alturamin) cuenta igual de frente',
            int(np.argmax(o2)) == k and float(o2.max()) > 0.5 * float(occ.max()),
            '%.2f frente a %.2f' % (float(o2.max()), float(occ.max())))
    base.par.Montaje = 'techo'
    base.par.Fuente = 'simulada'


def _prueba_v6(t, m, nuevo, imagenes):
    """v6: el aviso de la camara, la sala a salvo, Kinectsegura y que una autoprueba no deje
    Sensor en su defecto aunque lo muevan de pagina a mitad de prueba (comun v118)."""
    import contextlib
    import io

    # 9. Sensor: la Kinect por defecto
    t.check('Sensor: por defecto kinect (la Kinect v2 de la sala)', base.par.Sensor.default == 'kinect',
            base.par.Sensor.default)

    # 10. el aviso de la camara: solo con Fuente = camara, tras Avisocamara s, y se va al recuperarse
    base.par.Avisocamara = 5.0
    if has_par(base, 'Demosala'):       # v7: sin demo ('vacia', no ''): con una demo elegida no se avisa
        base.par.Demosala = 'vacia'
    base.par.Sensor = 'kinect'
    base.par.Fuente = 'camara'
    W, c = nuevo()
    m.aviso_reset()
    hay = m.camara_encontrada(m.cfg())[0]
    pub = m._sala_virtual_manda()[0]
    if pub:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            imagenes(W, m.cfg(), 7.0)
        t.check('con la Fuente en manos de la sala virtual o de la demo (%s) no avisa' % pub.split(' (')[0],
                not m.aviso_camara() and 'CAMARA  !!' not in out.getvalue())
    elif not hay:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            imagenes(W, m.cfg(), 4.0)
            a4 = m.aviso_camara()
            imagenes(W, m.cfg(), 1.5)
            a6 = m.aviso_camara()
            imagenes(W, m.cfg(), 3.0)
        lineas = [x for x in out.getvalue().splitlines() if x.startswith('CAMARA  !!')]
        t.check('sin aparato y Fuente = camara: a los 4 s sin aviso; a los 5,5 s, el aviso (aparato, kinect1), '
                'una sola linea CAMARA !! en el Textport',
                not a4 and 'aparato' in a6 and 'kinect1' in a6 and len(lineas) == 1,
                '%r / %r; %d lineas' % (a4, a6, len(lineas)))
        txt = m.aviso_camara_texto()
        si = base.op('aviso_si')
        t.check('el indicador: aviso_si pasa a con_aviso_cam (franja roja con el texto) entre modo y salida',
                'CAMARA !!' in txt and si is not None and int(si.par.index.eval()) == 1
                and [x.name for x in base.op('salida').inputs] == ['aviso_si']
                and [x.name for x in si.inputs][1:] == ['con_aviso_cam'], txt)
        base.par.Fuente = 'simulada'
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            imagenes(W, m.cfg(), 0.2)
        t.check('con Fuente = simulada el aviso se va (y lo dice una vez); aviso_si vuelve a modo',
                not m.aviso_camara() and 'CAMARA  OK' in out.getvalue() and int(si.par.index.eval()) == 0,
                out.getvalue().strip()[:120])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            imagenes(W, m.cfg(), 8.0)
        t.check('con Fuente = simulada nunca avisa', not m.aviso_camara() and 'CAMARA  !!' not in out.getvalue())
        if has_par(base, 'Demosala'):
            base.par.Fuente = 'camara'
            base.par.Demosala = 'paseo'
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                m.aviso_reset()
                for _ in range(8):
                    m.aviso_camara_tick(m.cfg(), 100.0 + _, m.camara_falla(m.cfg(), None, False))
            base.par.Demosala = 'vacia'
            t.check('con una demo de la sala (Demosala) no avisa', not m.aviso_camara())
    else:
        t.check('con el aparato enchufado (%s) no hay aviso' % m.camara_encontrada(m.cfg())[1],
                not m.aviso_camara())
    base.par.Fuente = 'simulada'
    m.aviso_reset()

    # 11. la sala a salvo: guardar, la diferencia en el informe, Restaurarsala
    base.par.Sensor = 'kinect'
    base.par.Alturamax = 2.4
    with contextlib.redirect_stdout(io.StringIO()):
        m.on_pulse('Guardarsala')
    g = m.sala_config_leer() or {}
    base.par.Sensor = 'femto'
    lineas = m.sala_config_lineas()
    t.check('Guardarsala: sala_config.json con Sensor, Alturamax y lo demas de la sala; con Sensor cambiado, '
            'el informe dice "Sensor: femto, la sala guardada dice kinect"',
            (g.get('pars') or {}).get('Sensor') == 'kinect' and abs((g.get('pars') or {}).get('Alturamax', 0) - 2.4)
            < 1e-6 and lineas == ['Sensor: femto, la sala guardada dice kinect'],
            '; '.join(lineas) or 'sin diferencias')
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        m.on_pulse('Restaurarsala')
    t.check('Restaurarsala devuelve Sensor a kinect y ya no hay diferencias',
            base.par.Sensor.eval() == 'kinect' and not m.sala_config_diferencias(), out.getvalue().strip()[:120])
    base.par.Alturamax = 2.3
    with contextlib.redirect_stdout(io.StringIO()):
        m.on_pulse('Capturarfondo')
    g2 = m.sala_config_leer() or {}
    t.check('Capturarfondo tambien guarda la sala (Alturamax 2,3)',
            abs((g2.get('pars') or {}).get('Alturamax', 0) - 2.3) < 1e-6 and g2.get('porque') == 'Capturarfondo')

    # 12. Kinectsegura: los valores seguros; lo razonable no lo toca
    base.par.Sensor = 'femto'
    base.par.Fuente = 'simulada'
    base.par.Alturamin = 1.5
    base.par.Alturamax = 2.4
    cambios = m.kinect_segura()
    t.check('Kinectsegura: Sensor kinect, Fuente camara, Alturamin 1,5 -> 0,6 (Alturamax 2,4 se queda)',
            base.par.Sensor.eval() == 'kinect' and base.par.Fuente.eval() == 'camara'
            and abs(float(base.par.Alturamin.eval()) - 0.6) < 1e-6
            and abs(float(base.par.Alturamax.eval()) - 2.4) < 1e-6, '; '.join(cambios))
    base.par.Fuente = 'simulada'

    # 13b. comun v118: guardar_sala / devolver_sala dejan Loncentral con su expresion (sigue al giro)
    lon0 = float(base.par.Loncentral.eval())        # la prueba la tiene quieta (Prueba.a_fabrica)
    setexpr(base, 'Loncentral', LON_EXPR)
    g_, f_ = guardar_sala(base, ['Loncentral', 'Sensor'])
    base.par.Loncentral = 12.0
    with contextlib.redirect_stdout(io.StringIO()):
        devolver_sala(base, m, g_, f_)
    t.check('devolver_sala le devuelve a Loncentral su expresion (no su valor de ese momento en modo constante)',
            en_expresion(base.par.Loncentral, 'lon_central'), '%s %r' % (base.par.Loncentral.mode,
                                                                       base.par.Loncentral.expr))
    base.par.Loncentral = lon0

    # 13. comun v118: una autoprueba devuelve Sensor aunque lo destruyan y lo creen de nuevo a mitad
    otro = [x for x in m.SENSORES_SALA if x != base.par.Sensor.default][0]
    base.par.Sensor = otro
    pg = base.par.Sensor.page.name
    with contextlib.redirect_stdout(io.StringIO()):
        t2 = Prueba(base)
        en_prueba = base.par.Sensor.eval()
        movido = mover_par(base, 'Sensor', get_page(base, 'Fase22')) and mover_par(base, 'Sensor', get_page(base, pg))
        t2.finish()
    t._cfg_foto(True)
    fallos = [lb for b_, lb, _d in t2.checks if not b_]
    t.check('una autoprueba que mueve Sensor de pagina a mitad (destruirlo y crearlo) lo devuelve a %s, no al '
            'defecto (16 de diciembre de 2026)' % otro,
            en_prueba == base.par.Sensor.default and movido and base.par.Sensor.eval() == otro and not fallos,
            'durante %s, despues %s%s' % (en_prueba, base.par.Sensor.eval(), '; ' + ', '.join(fallos) if fallos else ''))


run_test(base, prueba)
estado_camara()         # v6: el estado real (Sensor, Fuente, aparato, suelo vacio), lo ultimo
print('=' * 66)
