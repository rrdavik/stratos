"""
=============================================================================
ESTRATOS - PROYECTOR: EL PLANETA SOLO, FLOTANDO EN LA OSCURIDAD
=============================================================================
No es una fase: no cambia el nivel ni el mundo. Monta /project1/PROYECTOR, al
lado de FASE1, con la salida para el proyector: la imagen de FASE1 recortada
por una mascara circular que sigue al planeta, de modo que fuera del disco
todo es negro absoluto (0, 0, 0). Lo que se salga del planeta (haces de la
discoteca, sprites) queda fuera.

v2: el cuerpo 3D, separado en su mascara, se alinea a la derecha del cuadro
(Alinear), y ENCIMA de la mascara van el marcador de la partida (arriba a la
izquierda) y los titulos del juego, centrados en el cuerpo como en FASE1: ya
no los corta el disco. Lo toma de FASE1 por separado (fase 43 v13): el render
(render), el marcador (con_marcador) y los titulos (con_titulo_capa), los dos
ultimos en capas transparentes. Con una FASE1 de antes de la fase 43 v13, la
imagen entera (salida), como en la v1.

v3: el marcador, desplazado (Desplazmarcadorx 0,053 y Desplazmarcadory -0,05:
un poco a la derecha y abajo, en fraccion del cuadro).

v4: la ronda y su reloj (la parte derecha del marcador) ya no se cortan: el
marcador se parte en dos mitades y la derecha se mueve al reves en x, asi que
queda al mismo margen del borde derecho que el marcador del izquierdo. El
cuerpo, maximizado en vertical (el disco entero, de arriba abajo del cuadro) y
con Alinear derecha, al mismo margen del borde derecho. Fuera Desplazcuerpo.

v5: sin desplazamientos (fuera Desplazmarcadorx/y y Desplazx/y): margenes
fijos, en fraccion del alto del cuadro. El marcador entero (sus dos mitades)
a un 1 % de los bordes; el cuerpo, lo mas grande posible con un 5 % de margen
(el disco de arriba abajo menos ese 5 % y, con Alinear derecha, a un 5 % del
borde derecho).

v6: el marcador no llega de FASE1 donde se suponia (en TouchDesigner sale
unos 68 px a la izquierda y 36 px arriba de sus 12 px de margen: la v5 lo
dejaba cortado y la ronda fuera del cuadro). Ahora proyector_mod mide cada
mitad (donde hay pixeles, cada 30 fotogramas) y la lleva a un 1 % de los
bordes, venga donde venga. El cuerpo, con un 3 % de margen.

QUE MONTA
---------
  imagen       Select TOP: el render de FASE1 (FASE1/render; v1 y FASE1 sin la
               fase 43 v13: FASE1/salida).
  capa_marcador, capa_titulos   Select TOP (v2): FASE1/con_marcador y
               FASE1/con_titulo_capa, transparentes (sin ellos, capa_vacia).
  mascara      Script TOP: un disco blanco del tamano del planeta en pantalla,
               mas Margen, con el borde suavizado (Suavidad). Lo calcula
               proyector_mod con la camara del motor, fotograma a fotograma:
               si una concha nueva engorda el planeta y la camara se aleja, la
               mascara le sigue. Solo se recalcula cuando cambia.
  recorte      Multiply TOP: imagen x mascara.
  cuerpo       Transform TOP (v2): el recorte a su sitio (Alinear) y, v4,
               maximizado en vertical: su escala y su x las pone
               proyector_mod, con negro fuera.
  patron       Script TOP: el patron de calibracion (Patron), ya en su sitio.
  con_patron   Switch TOP: el cuerpo o el patron.
  titulos      Transform TOP (v2): capa_titulos movida igual que el cuerpo
               (los titulos, centrados en el cuerpo).
  mitad_izq, mitad_der  Script TOP (v4): la mitad izquierda y la derecha del
               cuadro (blancas, transparentes fuera).
  marcador_izq, marcador_der  Multiply TOP (v4): capa_marcador partida en dos:
               los equipos (izquierda) y la ronda con su reloj (derecha).
  marcador     Transform TOP: marcador_izq (los equipos) llevado a un 1 % del
               borde izquierdo y del de arriba (v6: medido), transparente fuera.
  ronda        Transform TOP (v4): marcador_der (la ronda y su reloj) llevado
               a un 1 % del borde derecho y del de arriba (v6: medido).
  con_marcador, con_titulos, con_capas  Over TOP: el marcador (v4: sus dos
               mitades), los titulos y el marcador encima.
  capas_si     Switch TOP (v2): con las capas (Capas y sin Patron) o sin ellas.
  encaje       Transform TOP: Escala, con negro fuera (v5: sin Desplazx/y).
  espejo       Flip TOP: Espejo (horizontal) y Volteo (vertical), para
               proyectar desde detras de una gasa o con el proyector colgado.
  ajuste       Fit TOP: al tamano del proyector (Anchoproyector x
               Altoproyector, 0 = el del render) sin deformar: el disco sigue
               siendo redondo aunque el proyector sea 16:10 o 4:3.
  salida_proyector  Null TOP: lo que va al proyector.
  ventana      Window COMP: salida_proyector a pantalla completa, sin bordes,
               en el monitor Monitor.

PARAMETROS (pagina Proyector)
-----------------------------
  Mascara (encendido)   apagada, la imagen entera (para comparar).
  Margen 0,25           cuanto se abre la mascara mas alla del planeta, en
                        fraccion de su radio en pantalla. 0,25 deja asomar
                        una formacion en el limite; las coronas mas largas se
                        cortan (el patron dibuja hasta donde llegan).
  Suavidad 0,06         ancho del borde suave, en fraccion del radio. Es el
                        «poco mas» alrededor del planeta: 0 = corte duro.
  Brillo 1              tope de la mascara (1 = la imagen tal cual).
  Alinear derecha       donde va el cuerpo con su mascara, lo mas grande
                        posible con un 3 % de margen (v6): derecha (el borde
                        del disco a un 3 % del borde derecho), centro o
                        izquierda. Con la camara de superficie o rasante (la
                        mascara abierta) vuelve al centro y a su tamano.
  Capas (encendido)     v2: el marcador y los titulos encima de la mascara.
  Abrirfueraglobo (encendido)  con la camara de superficie o rasante, que
                        llenan el cuadro, la mascara se abre entera durante la
                        transicion (20 s). Apagado, el disco se queda.
  Patron                apagado / disco (blanco: lo que ilumina el proyector,
                        para cortar o colocar el disco fisico) / reticula
                        (anillos del planeta, de la mascara, del limite de las
                        formaciones y de lo mas alto posible; cruz y marco).
  Escala 1              agranda o encoge la imagen entera.
  Espejo, Volteo        voltean la imagen.
  Anchoproyector, Altoproyector  0 = el tamano del render.
  Monitor 1             el monitor del proyector (0 el principal).
  Abrirventana, Cerrarventana    abren y cierran la ventana del proyector.
  Prepararfase1         pone FASE1 para proyectar: Modoactuacion encendido,
                        Modocamara = globo y, si el disco no cabe en el alto del
                        cuadro, Encuadre bajado lo justo (0,75 con Margen 0,25
                        y Suavidad 0,06; con 0,85 saldria cortado arriba y abajo).
  Fase1                 la ruta de FASE1 (/project1/FASE1).

COMO USARLO
-----------
    exec(open('C:/Users/DareDave/Downloads/est/proyector.py').read())

  1. Prepararfase1 (o a mano: Modoactuacion, Modocamara = globo).
  2. Monitor = el del proyector; Abrirventana.
  3. Patron = disco: ajusta el disco fisico (o Encuadre en FASE1, o Escala)
     hasta que coincidan. Patron = reticula para ver los margenes.
  4. Patron = apagado: el planeta, solo.

  En la sala: fondo de terciopelo o molton negro, sin bruma en el haz del
  proyector y, si se ve el gris del negro del proyector, un carton negro con
  un agujero redondo delante del objetivo. Ver docs/MONTAJE_PROYECTOR.md.

Relanzar es seguro: conserva los parametros que hayas tocado.
=============================================================================
"""

CARPETA = 'C:/Users/DareDave/Downloads/est'
exec(open(CARPETA + '/estratos_comun.py', encoding='utf-8').read())

VERSION = 'proyector v6  (el marcador medido y llevado a un 1 % de los bordes; el cuerpo lo mas grande posible con un 3 % de margen)'
banner(VERSION)
PROY_PATH = '/project1/PROYECTOR'

fase1 = op(COMP_PATH)
if fase1 is None or fase1.op('motor') is None or fase1.op('salida') is None:
    raise RuntimeError('No encuentro %s con su motor y su salida. Monta antes Estratos '
                       '(fase12_base.py y las fases).' % COMP_PATH)
nivel = current_level(fase1)
if nivel < 10:
    info('FASE1 esta en la fase %d: sin la fase 10 no hay Modoactuacion ni Modocamara; '
         'la mascara funciona igual (camara de globo)' % nivel)


# -----------------------------------------------------------------------------
# EL MODULO: la geometria de la mascara, la mascara y el patron
# -----------------------------------------------------------------------------

PROYECTOR_MOD = r'''# proyector_mod (proyector v4): la mascara del planeta, el patron de calibracion, la
# escala y el sitio del cuerpo y las dos mitades del marcador.
# tick() corre cada fotograma (latido_proyector): mira la camara del motor de FASE1
# y, solo si algo cambio, recalcula la mascara y el patron y recuece sus Script TOP.

import math

import numpy

ESTADO = {'clave': None, 'mascara': None, 'patron': None, 'geo': None, 'rejilla': None}


def _p(nombre, defecto):
    try:
        return getattr(parent().par, nombre).eval()
    except Exception:
        return defecto


def fase1():
    return op(str(_p('Fase1', '/project1/FASE1')) or '/project1/FASE1')


def resolucion():
    """(ancho, alto) del render de FASE1, de sus parametros (no de su imagen)."""
    try:
        r = fase1().op('render')
        w, h = int(r.par.resolutionw.eval()), int(r.par.resolutionh.eval())
        if w > 0 and h > 0:
            return w, h
    except Exception:
        pass
    return 1280, 720


def radio_px(m, cs, R, h):
    """Radio en pixeles de una esfera de radio R centrada, vista con la camara cs, en
    una imagen de alto (lado estrecho) h. inf si la camara esta dentro."""
    fh, fv = m.fovs(cs['fov'], cs['aspect'], cs['metodo'])
    th = min(fh, fv)
    p = cs['pos']
    d = math.sqrt(p[0] ** 2 + p[1] ** 2 + p[2] ** 2)
    f = m.fraccion_cuadro(R, d, th)
    return f * h / 2.0


def radio_mascara(r, w, h, margen, suavidad, abrir):
    """(radio opaco, ancho del borde) en pixeles. abrir (0..1): cuanto se abre hasta
    cubrir el cuadro entero (camara de superficie o rasante)."""
    if not (r < 1e9):
        abrir = 1.0
        r = 0.0
    ro = max(0.0, r * (1.0 + max(0.0, margen)))
    suave = max(0.0, r * max(0.0, suavidad))
    if abrir > 0.0:
        lleno = math.hypot(w, h) / 2.0 + 2.0
        ro = ro + (lleno - ro) * min(1.0, abrir)
        suave = suave * (1.0 - min(1.0, abrir))
    return ro, suave


def geometria():
    """Lo que dibuja la mascara y el patron, en pixeles (el centro, el del cuadro)."""
    w, h = resolucion()
    f1 = fase1()
    m = f1.op('motor').module
    cs = m.camera_state()
    c = m.cfg()
    lado = min(w, h)
    r = radio_px(m, cs, cs['Re'], lado)
    lim = radio_px(m, cs, cs['Re'] + m.limit(c), lado)
    alto = radio_px(m, cs, cs['Re'] + m.altura_max(c), lado)
    abrir = 0.0
    if bool(_p('Abrirfueraglobo', True)):
        abrir = max(float(cs.get('w', 0.0)), float(cs.get('wr', 0.0)))
    margen = float(_p('Margen', 0.25))
    suavidad = float(_p('Suavidad', 0.06))
    ro, suave = radio_mascara(r, w, h, margen, suavidad, abrir)
    mascara = bool(_p('Mascara', True))
    margen = MARGEN_CUERPO * h
    s, dx = colocacion(w, h, ro, suave, abrir, str(_p('Alinear', 'derecha')), margen, mascara)
    return dict(w=w, h=h, r=r, lim=lim, alto=alto, ro=ro, suave=suave, abrir=abrir,
                modo=cs.get('modo', 'globo'), mascara=mascara, dx=dx, s=s, margen=margen,
                brillo=max(0.0, min(1.0, float(_p('Brillo', 1.0)))),
                patron=str(_p('Patron', 'apagado')))


MARGEN_CUERPO = 0.03                    # v6: el margen del cuerpo, en fraccion del alto del cuadro (v5: 0,05)
MARGEN_CAPAS = 0.01                     # v5: el del marcador (sus dos mitades), igual
MARCADOR_F1 = (12.0, 1280.0, 720.0)     # el marcador en FASE1 (fase 43): a 12 px de los bordes en 1280 x 720


def mover_marcador():
    """v5: (tx, ty) en fraccion del cuadro que lleva la mitad izquierda del marcador (los
    equipos) de sus 12 px de FASE1 a MARGEN_CAPAS x alto del borde izquierdo y del de
    arriba. La mitad derecha (la ronda y su reloj): (-tx, ty)."""
    px, w, h = MARCADOR_F1
    m = MARGEN_CAPAS * h
    return (m - px) / w, (px - m) / h


CADA_CAPAS = 30                         # v6: cada cuantos fotogramas se mide el marcador


def ajuste_capa(alfa, lado, margen=MARGEN_CAPAS, umbral=0.02):
    """v6: (tx, ty) en fraccion que lleva lo que hay en alfa (h x w, la fila 0 abajo, como
    numpyArray de TouchDesigner) a margen x alto del borde de arriba y del lado ('izq' o
    'der'). None si no hay nada."""
    ys, xs = numpy.nonzero(alfa > umbral)
    if len(xs) == 0:
        return None
    h, w = alfa.shape[:2]
    m = margen * h
    arriba = (h - 1) - int(ys.max())    # pixeles libres arriba (la fila 0, abajo)
    ty = (arriba - m) / float(h)        # + sube
    if lado == 'izq':
        tx = (m - int(xs.min())) / float(w)
    else:
        tx = ((w - 1) - int(xs.max()) - m) / float(w)
    return tx, ty


def poner_capas(forzar=False):
    """v6: cada CADA_CAPAS fotogramas, mide las dos mitades del marcador (marcador_izq y
    marcador_der, antes de moverlas) y pone marcador y ronda a un 1 % de los bordes. Si
    no se puede medir (o no hay nada), deja lo que estaba."""
    n = ESTADO.get('n_capas', 0) + 1
    ESTADO['n_capas'] = n
    if not forzar and n % CADA_CAPAS:
        return False
    hecho = False
    for fuente, destino, lado in (('marcador_izq', 'marcador', 'izq'), ('marcador_der', 'ronda', 'der')):
        try:
            a = parent().op(fuente).numpyArray()
        except Exception:
            a = None
        if a is None or getattr(a, 'ndim', 0) != 3 or a.shape[2] < 4:
            continue
        r = ajuste_capa(a[..., 3], lado)
        if r is None:
            continue
        ESTADO['capa_' + lado] = r
        o = parent().op(destino)
        if o is None:
            continue
        for pn, v in zip(('tx', 'ty'), r):
            try:
                pp = getattr(o.par, pn)
                if abs(float(pp.eval()) - v) > 0.5 / float(a.shape[0]) or pp.expr:
                    pp.expr = ''
                    pp.val = v
                    hecho = True
            except Exception:
                pass
    return hecho


def colocacion(w, h, ro, suave, abrir, alinear, margen, mascara=True):
    """v5: (escala, dx) del cuerpo. Lo mas grande posible: el disco entero (hasta el final
    del borde suave) de arriba abajo del cuadro menos margen px arriba y abajo. dx, en
    pixeles (+ a la derecha): con 'derecha', el disco a margen px del borde derecho;
    'izquierda', lo mismo al otro lado;
    'centro' o si no cabe, 0. Sin mascara, (1, 0). Con la mascara abierta (camara de
    superficie o rasante, abrir 0..1) vuelve a (1, 0)."""
    if not mascara or not (0.0 < ro + suave < 1e9):
        return 1.0, 0.0
    k = 1.0 - min(1.0, max(0.0, abrir))
    s = 1.0 + ((h / 2.0 - margen) / (ro + suave) - 1.0) * k
    if alinear not in ('derecha', 'izquierda'):
        return s, 0.0
    libre = w / 2.0 - s * (ro + suave) - margen
    if not (libre > 0.0):
        return s, 0.0
    d = libre * k
    return s, float(round(d if alinear == 'derecha' else -d))


def _distancias(w, h, dx=0.0):
    rj = ESTADO['rejilla']
    if rj is None or rj[0] != (w, h, dx):
        y, x = numpy.mgrid[0:h, 0:w].astype(numpy.float32)
        d = numpy.hypot(x + 0.5 - w / 2.0 - dx, y + 0.5 - h / 2.0).astype(numpy.float32)
        rj = ESTADO['rejilla'] = ((w, h, dx), d, x, y)
    return rj[1], rj[2], rj[3]


def disco(g, dx=0.0, s=1.0):
    """El disco (h x w, 0..1): 1 dentro de ro, borde suave (smoothstep) hasta ro + suave.
    v2: centrado en el cuadro (la mascara: el render llega centrado y se mueve despues);
    con dx y s, movido dx pixeles y escalado s (el patron, que ya va en su sitio)."""
    d, _, _ = _distancias(g['w'], g['h'], dx)
    if s != 1.0:
        d = d / s
    if not g['mascara']:
        return numpy.ones_like(d)
    if g['suave'] <= 0.5:
        return numpy.clip(g['ro'] + 0.5 - d, 0.0, 1.0)
    t = numpy.clip((d - g['ro']) / g['suave'], 0.0, 1.0)
    return 1.0 - t * t * (3.0 - 2.0 * t)


def rgba(gris, rgb=None):
    a = numpy.zeros(gris.shape + (4,), dtype=numpy.float32)
    for k in range(3):
        a[..., k] = gris if rgb is None else gris * rgb[k]
    a[..., 3] = 1.0
    return a


def mascara_array(g):
    return rgba(disco(g) * g['brillo'])


def patron_array(g):
    """disco: lo que ilumina el proyector, en blanco. reticula: el disco en gris oscuro y
    encima, en lineas de 2 px, el planeta (blanco), el limite de las formaciones
    (amarillo), lo mas alto posible (naranja), la mascara y su borde (cian), la cruz del
    centro y el marco del cuadro (rojo)."""
    dx, s = g.get('dx', 0.0), g.get('s', 1.0)
    if g['patron'] == 'disco':
        return rgba(disco(g, dx, s) * g['brillo'])
    d, x, y = _distancias(g['w'], g['h'], dx)
    img = rgba(disco(g, dx, s) * 0.12)

    def linea(sel, rgb):
        for k in range(3):
            img[..., k][sel] = rgb[k]
    w, h = g['w'], g['h']
    linea((numpy.abs(x + 0.5 - w / 2.0 - dx) < 1.0) | (numpy.abs(y + 0.5 - h / 2.0) < 1.0), (0.35, 0.35, 0.35))
    for r, col in ((g['alto'], (1.0, 0.45, 0.0)), (g['lim'], (1.0, 0.9, 0.0)),
                   (g['ro'] + g['suave'], (0.0, 0.35, 0.45)), (g['ro'], (0.0, 0.9, 1.0)),
                   (g['r'], (1.0, 1.0, 1.0))):
        if r < 1e9:
            linea(numpy.abs(d - r * s) < 1.0, col)
    linea((x < 2) | (y < 2) | (x >= w - 2) | (y >= h - 2), (1.0, 0.0, 0.0))
    return img


def clave(g):
    return (g['w'], g['h'], round(g['ro'] * 4) / 4.0, round(g['suave'] * 4) / 4.0, g['mascara'],
            round(g['brillo'], 3), g['patron'], g['dx'],
            round(min(g['r'], 1e9), 1), round(min(g['lim'], 1e9), 1), round(min(g['alto'], 1e9), 1),
            round(g['s'], 5))


def tick(forzar=False):
    """Cada fotograma: si la mascara cambia (camara, Encuadre, parametros), la recalcula
    y recuece los Script TOP. Devuelve True si recalculo."""
    try:
        g = geometria()
    except Exception as e:
        if ESTADO.get('aviso') != str(e):
            ESTADO['aviso'] = str(e)
            print('AVISO  proyector: %s' % e)
        return False
    k = clave(g)
    ESTADO['geo'] = g
    poner_capas(forzar)
    if k == ESTADO['clave'] and not forzar:
        return False
    ESTADO['clave'] = k
    poner_colocacion(g)
    ESTADO['mascara'] = mascara_array(g)
    ESTADO['patron'] = patron_array(g) if g['patron'] != 'apagado' else None
    for nm in ('mascara', 'patron', 'mitad_izq', 'mitad_der'):
        o = parent().op(nm)
        if o is not None:
            try:
                o.cook(force=True)
            except Exception:
                pass
    return True


def poner_colocacion(g):
    """v4: la escala y la x (fraccion del ancho) del cuerpo, y la x de los titulos, que le
    siguen (sin escalar), directamente en sus Transform TOP (sin Desplazcuerpo)."""
    tx = g['dx'] / float(g['w'])
    for nm, vals in (('cuerpo', (('tx', tx), ('sx', g['s']), ('sy', g['s']))), ('titulos', (('tx', tx),))):
        o = parent().op(nm)
        if o is None:
            continue
        for pn, v in vals:
            try:
                p = getattr(o.par, pn)
                if abs(float(p.eval()) - v) > 1e-9 or p.expr:
                    p.expr = ''
                    p.val = v
            except Exception:
                pass


def mitad_array(nombre):
    """v4: la mitad izquierda (mitad_izq) o derecha (mitad_der) del cuadro: 1 en los cuatro
    canales (tambien el alfa) y 0 fuera, para partir el marcador en dos."""
    w, h = resolucion()
    clave_ = (nombre, w, h)
    a = ESTADO.get(nombre)
    if a is None or ESTADO.get(nombre + '_clave') != clave_:
        a = numpy.zeros((h, w, 4), dtype=numpy.float32)
        if nombre == 'mitad_izq':
            a[:, :w // 2, :] = 1.0
        else:
            a[:, w // 2:, :] = 1.0
        ESTADO[nombre] = a
        ESTADO[nombre + '_clave'] = clave_
    return a


def cocinar(scriptOp, nombre):
    if nombre in ('mitad_izq', 'mitad_der'):
        scriptOp.copyNumpyArray(mitad_array(nombre))
        return
    a = ESTADO.get(nombre)
    if a is None and nombre == 'mascara':
        tick(forzar=True)
        a = ESTADO.get(nombre)
    if a is None:
        w, h = resolucion()
        a = rgba(numpy.zeros((h, w), dtype=numpy.float32))
    scriptOp.copyNumpyArray(a)


def abrir_ventana():
    v = parent().op('ventana')
    if v is not None:
        v.par.winopen.pulse()


def cerrar_ventana():
    v = parent().op('ventana')
    if v is not None:
        v.par.winclose.pulse()


def encuadre_max():
    """El Encuadre de FASE1 con el que el disco entero (planeta, Margen y Suavidad) cabe
    en el alto del cuadro, con un 2 % de aire: con la camara de globo, el planeta mide
    Encuadre x medio alto de radio."""
    return 0.98 / (1.0 + max(0.0, float(_p('Margen', 0.25))) + max(0.0, float(_p('Suavidad', 0.06))))


def cabe(g=None):
    """True si el disco entero (hasta el final del borde suave) cabe en el cuadro."""
    g = g or ESTADO.get('geo')
    return g is None or g['abrir'] > 0.0 or g['ro'] + g['suave'] <= min(g['w'], g['h']) / 2.0


def preparar_fase1():
    """Modoactuacion encendido (sin reticula ni leyenda), la camara de globo y, si el
    disco no cabe en el cuadro, Encuadre bajado lo justo (encuadre_max)."""
    f1 = fase1()
    hecho = []
    for nm, v in (('Modoactuacion', True), ('Modocamara', 'globo')):
        try:
            getattr(f1.par, nm).val = v
            hecho.append(nm)
        except Exception:
            pass
    try:
        k = encuadre_max()
        if float(f1.par.Encuadre.eval()) > k:
            f1.par.Encuadre.val = round(k, 3)
            hecho.append('Encuadre')
    except Exception:
        pass
    return hecho
'''

MASCARA_CB = r'''# Script TOP 'mascara' (proyector v2): el disco del planeta, de proyector_mod.

def onSetupParameters(scriptOp):
    return


def onCook(scriptOp):
    op('proyector_mod').module.cocinar(scriptOp, 'mascara')
    return
'''

PATRON_CB = r'''# Script TOP 'patron' (proyector v2): el patron de calibracion, de proyector_mod.

def onSetupParameters(scriptOp):
    return


def onCook(scriptOp):
    op('proyector_mod').module.cocinar(scriptOp, 'patron')
    return
'''

MITADES_CB = r'''# Script TOP 'mitad_izq' y 'mitad_der' (proyector v4): las dos mitades del cuadro, para
# partir el marcador (los equipos a la izquierda; la ronda y su reloj a la derecha).

def onSetupParameters(scriptOp):
    return


def onCook(scriptOp):
    op('proyector_mod').module.cocinar(scriptOp, scriptOp.name)
    return
'''

LATIDO_PROYECTOR = r'''# latido_proyector (proyector v2): la mascara sigue a la camara de FASE1.

def onFrameStart(frame):
    op('proyector_mod').module.tick()
    return
'''

PULSOS_PROYECTOR = r'''# pulsos_proyector (proyector v2): los botones de la pagina Proyector.

def onPulse(par):
    m = op('proyector_mod').module
    if par.name == 'Abrirventana':
        m.abrir_ventana()
    elif par.name == 'Cerrarventana':
        m.cerrar_ventana()
    elif par.name == 'Prepararfase1':
        m.preparar_fase1()
    return
'''


# -----------------------------------------------------------------------------
# EL COMPONENTE
# -----------------------------------------------------------------------------

pr = op(PROY_PATH)
if pr is None:
    pr = mk(op('/project1'), 'baseCOMP', 'PROYECTOR', 400, -300)
    ok('PROYECTOR: componente nuevo en /project1, al lado de FASE1')
else:
    ok('PROYECTOR: ya existia; se conservan sus parametros')

page = get_page(pr, 'Proyector')
add_par(pr, page, 'toggle', 'Mascara', 'Mascara', True)
add_par(pr, page, 'float', 'Margen', 'Margen', 0.25, 0.0, 1.0, clamp=True)
add_par(pr, page, 'float', 'Suavidad', 'Suavidad', 0.06, 0.0, 0.5, clamp=True)
add_par(pr, page, 'float', 'Brillo', 'Brillo', 1.0, 0.0, 1.0, clamp=True)
add_par(pr, page, 'toggle', 'Abrirfueraglobo', 'Abrir fuera del globo', True)
add_par(pr, page, 'menu', 'Alinear', 'Alinear el cuerpo', 'derecha', menu=['derecha', 'centro', 'izquierda'],
        menu_labels=['Derecha', 'Centro', 'Izquierda'])
add_par(pr, page, 'toggle', 'Capas', 'Marcador y titulos encima de la mascara', True)
FUERA = ('Desplazcuerpo', 'Desplazmarcadorx', 'Desplazmarcadory', 'Desplazx', 'Desplazy')   # v4 y v5
quitados = []
for nm_ in FUERA:
    if has_par(pr, nm_):
        try:
            getattr(pr.par, nm_).destroy()
            quitados.append(nm_)
        except Exception as e:
            info('%s: no pude quitarlo (%s); ya no se usa' % (nm_, e))
if quitados:
    ok('fuera los desplazamientos: %s (margenes fijos: el marcador al 1 %%, el cuerpo al 5 %%)' % ', '.join(quitados))
add_par(pr, page, 'menu', 'Patron', 'Patron', 'apagado', menu=['apagado', 'disco', 'reticula'],
        menu_labels=['Apagado', 'Disco (lo que ilumina)', 'Reticula (anillos y marco)'])
add_par(pr, page, 'float', 'Escala', 'Escala', 1.0, 0.25, 2.0)
add_par(pr, page, 'toggle', 'Espejo', 'Espejo (horizontal)', False)
add_par(pr, page, 'toggle', 'Volteo', 'Volteo (vertical)', False)
add_par(pr, page, 'int', 'Anchoproyector', 'Ancho del proyector (0 = render)', 0, 0, 3840)
add_par(pr, page, 'int', 'Altoproyector', 'Alto del proyector (0 = render)', 0, 0, 2160)
add_par(pr, page, 'int', 'Monitor', 'Monitor', 1, 0, 4)
add_par(pr, page, 'pulse', 'Abrirventana', 'Abrir ventana')
add_par(pr, page, 'pulse', 'Cerrarventana', 'Cerrar ventana')
add_par(pr, page, 'pulse', 'Prepararfase1', 'Preparar FASE1')
add_par(pr, page, 'str', 'Fase1', 'FASE1', COMP_PATH)
ok('pagina Proyector: Mascara, Margen 0,25, Suavidad 0,06, Brillo, Abrirfueraglobo, Alinear (derecha), Capas, '
   'Patron, encaje (Escala, Espejo, Volteo), tamano del proyector, Monitor y botones')

mod = get_or_make(pr, 'textDAT', 'proyector_mod', -400, 200)
mod.text = PROYECTOR_MOD
cbm = get_or_make(pr, 'textDAT', 'mascara_callbacks', -400, 0)
cbm.text = MASCARA_CB
cbp = get_or_make(pr, 'textDAT', 'patron_callbacks', -400, -200)
cbp.text = PATRON_CB
cbh = get_or_make(pr, 'textDAT', 'mitades_callbacks', -400, 600)
cbh.text = MITADES_CB

# v2: con la fase 43 v13, el render solo y, aparte, el marcador y los titulos (transparentes)
CAPAS_F1 = all(fase1.op(n) is not None for n in ('render', 'con_marcador', 'con_titulo_capa'))
imagen = get_or_make(pr, 'selectTOP', 'imagen', -200, 100)
setp_any(imagen, ['top'], fase1.op('render' if CAPAS_F1 else 'salida').path)
vacia = get_or_make(pr, 'constantTOP', 'capa_vacia', -200, 400)
for ch in ('colorr', 'colorg', 'colorb'):
    setp(vacia, ch, 0.0)
setp_any(vacia, ['alpha', 'colora'], 0.0)
capa_mar = get_or_make(pr, 'selectTOP', 'capa_marcador', 0, 400)
capa_tit = get_or_make(pr, 'selectTOP', 'capa_titulos', 0, 300)
for t_, n_ in ((capa_mar, 'con_marcador'), (capa_tit, 'con_titulo_capa')):
    setp_any(t_, ['top'], fase1.op(n_).path if CAPAS_F1 else vacia.path)
if CAPAS_F1:
    ok('imagen: FASE1/render (el cuerpo); capa_marcador y capa_titulos: FASE1/con_marcador y '
       'FASE1/con_titulo_capa, encima de la mascara')
else:
    info('FASE1 sin el marcador y los titulos en capas (fase 43 v13): la imagen entera (salida), recortada '
         'por la mascara como en la v1. Relanza fase43_ronda_genozilla.py y despues este script')
mascara = get_or_make(pr, 'scriptTOP', 'mascara', -200, 0)
setp_any(mascara, ['callbacks', 'callbackdat', 'dat'], 'mascara_callbacks')
patron = get_or_make(pr, 'scriptTOP', 'patron', -200, -200)
setp_any(patron, ['callbacks', 'callbackdat', 'dat'], 'patron_callbacks')
mitad_izq = get_or_make(pr, 'scriptTOP', 'mitad_izq', 0, 600)     # v4: las dos mitades del marcador
mitad_der = get_or_make(pr, 'scriptTOP', 'mitad_der', 0, 700)
for t_ in (mitad_izq, mitad_der):
    setp_any(t_, ['callbacks', 'callbackdat', 'dat'], 'mitades_callbacks')
for t_ in (mascara, patron, mitad_izq, mitad_der):
    if not setmenu(t_, ['format', 'pixelformat'], ['rgba32float', '32bit float (RGBA)']):
        setp_any(t_, ['format', 'pixelformat'], 'rgba32float')

recorte = get_or_make(pr, 'multiplyTOP', 'recorte', 0, 50)
connect(recorte, imagen, 0)
connect(recorte, mascara, 1)
cuerpo = get_or_make(pr, 'transformTOP', 'cuerpo', 100, 50)     # v2: el cuerpo, a su sitio
connect(cuerpo, recorte, 0)
titulos = get_or_make(pr, 'transformTOP', 'titulos', 100, 300)  # los titulos, con el cuerpo
connect(titulos, capa_tit, 0)
mar_izq = get_or_make(pr, 'multiplyTOP', 'marcador_izq', 100, 600)   # v4: el marcador, partido en dos
connect(mar_izq, capa_mar, 0)
connect(mar_izq, mitad_izq, 1)
mar_der = get_or_make(pr, 'multiplyTOP', 'marcador_der', 100, 700)
connect(mar_der, capa_mar, 0)
connect(mar_der, mitad_der, 1)
marcador = get_or_make(pr, 'transformTOP', 'marcador', 200, 600)   # los equipos, a un 1 % (v5)
connect(marcador, mar_izq, 0)
ronda = get_or_make(pr, 'transformTOP', 'ronda', 200, 700)         # v4: la ronda; v5: a un 1 % por la derecha
connect(ronda, mar_der, 0)
MX, MY = mod.module.mover_marcador()


def fijo(o, pn, v):
    """v4/v5: un valor fijo (sin la expresion de antes)."""
    try:
        getattr(o.par, pn).expr = ''
    except Exception:
        pass
    setp(o, pn, v)


for t_, pn_, v_ in ((cuerpo, 'tx', 0.0), (cuerpo, 'sx', 1.0), (cuerpo, 'sy', 1.0), (titulos, 'tx', 0.0),
                    (marcador, 'tx', MX), (marcador, 'ty', MY), (ronda, 'tx', -MX), (ronda, 'ty', MY)):
    fijo(t_, pn_, v_)                   # cuerpo y titulos: luego los pone proyector_mod
sin_extend = []
for t_ in (cuerpo, titulos, marcador, ronda):
    if not setmenu(t_, ['extend'], ['zero']):
        sin_extend.append(t_.name)
if sin_extend:
    info('%s: pon a mano Extend = Zero en el Transform TOP (negro fuera de la imagen)' % ', '.join(sin_extend))
con_patron = get_or_make(pr, 'switchTOP', 'con_patron', 200, 0)
connect(con_patron, cuerpo, 0)
connect(con_patron, patron, 1)
setexpr(con_patron, 'index', "0 if parent().par.Patron.eval() == 'apagado' else 1")


def encima(nombre, arriba, abajo, x, y):
    o = get_or_make(pr, 'overTOP', nombre, x, y)
    connect(o, arriba, 0)               # la 0 encima de la 1 (como en la fase 43)
    connect(o, abajo, 1)
    return o


con_titulos = encima('con_titulos', titulos, con_patron, 300, 200)
con_marcador = encima('con_marcador', ronda, marcador, 300, 650)   # v4: las dos mitades del marcador
con_capas = encima('con_capas', con_marcador, con_titulos, 400, 300)
capas_si = get_or_make(pr, 'switchTOP', 'capas_si', 400, 100)
connect(capas_si, con_patron, 0)
connect(capas_si, con_capas, 1)
setexpr(capas_si, 'index', "1 if (parent().par.Capas and parent().par.Patron.eval() == 'apagado') else 0")

encaje = get_or_make(pr, 'transformTOP', 'encaje', 500, 0)
connect(encaje, capas_si, 0)
fijo(encaje, 'tx', 0.0)                 # v5: sin Desplazx/y
fijo(encaje, 'ty', 0.0)
setexpr(encaje, 'sx', 'parent().par.Escala')
setexpr(encaje, 'sy', 'parent().par.Escala')
if not setmenu(encaje, ['extend'], ['zero']):
    info('encaje: pon a mano Extend = Zero en el Transform TOP (negro fuera de la imagen)')

espejo = get_or_make(pr, 'flipTOP', 'espejo', 600, 0)
connect(espejo, encaje, 0)
setexpr(espejo, 'flipx', 'parent().par.Espejo')
setexpr(espejo, 'flipy', 'parent().par.Volteo')

ajuste = get_or_make(pr, 'fitTOP', 'ajuste', 800, 0)
connect(ajuste, espejo, 0)
setmenu(ajuste, ['fit'], ['fitbest', 'bestfit'])
setmenu(ajuste, ['outputresolution'], ['custom'])
R1 = "op(parent().par.Fase1.eval() + '/render')"
setexpr(ajuste, 'resolutionw', "int(parent().par.Anchoproyector) or int(%s.par.resolutionw)" % R1)
setexpr(ajuste, 'resolutionh', "int(parent().par.Altoproyector) or int(%s.par.resolutionh)" % R1)

out = get_or_make(pr, 'nullTOP', 'salida_proyector', 1000, 0)
connect(out, ajuste, 0)
try:
    out.color = (0.1, 0.8, 0.9)
except Exception:
    pass
ok('cadena: imagen x mascara -> cuerpo (maximizado, Alinear) -> con_patron -> titulos y marcador (sus dos mitades) '
   'encima (capas_si) -> encaje '
   '-> espejo -> ajuste -> salida_proyector')

ventana = get_or_make(pr, 'windowCOMP', 'ventana', 1200, 0)
if not setp_any(ventana, ['winop'], out.path):
    fail('ventana: no pude poner Operator = %s; ponlo a mano en el Window COMP' % out.path)
setexpr(ventana, 'monitor', 'int(parent().par.Monitor)')
setp_any(ventana, ['borders'], False)
setp_any(ventana, ['title'], 'Estratos - proyector')
pendiente = []
if not setmenu(ventana, ['size', 'winsize'], ['fill', 'fillmonitor', 'monitor']):
    pendiente.append('Size = Fill (el monitor entero)')
if not (setmenu(ventana, ['cursorvisible'], ['never', 'off', 'hide', 'hidden'])
        or setp_any(ventana, ['cursorvisible'], False)):
    pendiente.append('Cursor Visible = Never')
setp_any(ventana, ['alwaysontop'], True)
ok('ventana: salida_proyector en el monitor Monitor, sin bordes (Abrirventana la abre)')
if pendiente:
    info('ventana: revisa a mano en el Window COMP: %s' % '; '.join(pendiente))

latido = get_or_make(pr, 'executeDAT', 'latido_proyector', -400, 400)
latido.text = LATIDO_PROYECTOR
setp(latido, 'active', True)
setp_any(latido, ['framestart', 'onframestart'], True)
pulsos = get_or_make(pr, 'parameterexecuteDAT', 'pulsos_proyector', -400, 500)
pulsos.text = PULSOS_PROYECTOR
setp(pulsos, 'active', True)
setp_any(pulsos, ['op', 'ops'], pr.path)
setp_any(pulsos, ['pars'], '*')
setp_any(pulsos, ['custom'], True)
setp_any(pulsos, ['builtin'], False)
setp_any(pulsos, ['onpulse'], True)
setp_any(pulsos, ['valuechange'], False)
ok('latido_proyector: la mascara sigue a la camara cada fotograma (solo se recalcula si cambia)')

pm = mod.module
pm.ESTADO['clave'] = None
pm.tick(forzar=True)
for t_ in (mascara, patron, mitad_izq, mitad_der):
    try:
        t_.cook(force=True)
    except Exception:
        pass
g = pm.ESTADO.get('geo')
if g is not None:
    ok('mascara: planeta de %.0f px de radio en %d x %d; opaca hasta %.0f px, borde hasta %.0f px; el cuerpo '
       'x %.3f (maximizado en vertical) y movido %+.0f px (Alinear %s, %.0f px del borde)'
       % (g['r'], g['w'], g['h'], g['ro'], g['ro'] + g['suave'], g['s'], g['dx'], pr.par.Alinear.eval(),
          g['margen']))

# como esta FASE1 para proyectar
avisos = []                             # v4: el disco siempre cabe (el cuerpo se escala al alto)
if nivel >= 10:
    try:
        if not bool(fase1.par.Modoactuacion.eval()):
            avisos.append('Modoactuacion apagado (se vera la reticula y la leyenda)')
    except Exception:
        pass
    try:
        if str(fase1.par.Modocamara.eval()) != 'globo':
            avisos.append('Modocamara = %s (para el disco, globo)' % fase1.par.Modocamara.eval())
    except Exception:
        pass
if avisos:
    info('FASE1 para proyectar: %s. Prepararfase1 lo arregla' % '; '.join(avisos))
else:
    ok('FASE1 lista para proyectar (Modoactuacion y camara de globo)')

print_report()


# -----------------------------------------------------------------------------
# AUTOPRUEBA
# -----------------------------------------------------------------------------

def prueba(t):
    import math as _m
    m = t.m
    mo = pr.op('proyector_mod').module
    guardar = dict((nm, getattr(pr.par, nm).eval()) for nm in
                   ('Mascara', 'Margen', 'Suavidad', 'Brillo', 'Patron', 'Abrirfueraglobo', 'Alinear', 'Capas'))
    try:
        _prueba(t, m, mo, _m)
    finally:
        for nm, v in guardar.items():
            getattr(pr.par, nm).val = v
        mo.tick(forzar=True)


def _prueba(t, m, mo, _m):
    pr.par.Mascara = True
    pr.par.Margen = 0.2
    pr.par.Suavidad = 0.06
    pr.par.Brillo = 1.0
    pr.par.Patron = 'apagado'
    pr.par.Abrirfueraglobo = True
    pr.par.Alinear = 'derecha'
    pr.par.Capas = True

    # 1. la cadena
    t.check('la cadena: FASE1/render x mascara, cuerpo, patron, titulos y marcador encima, encaje, espejo, ajuste '
            'y la ventana con salida_proyector',
            ([nombre_op(pr.op(n).par.top.eval()) for n in ('imagen', 'capa_marcador', 'capa_titulos')]
             == (['render', 'con_marcador', 'con_titulo_capa'] if CAPAS_F1 else ['salida', 'capa_vacia', 'capa_vacia']))
            and pr.op('recorte').inputs[0] is pr.op('imagen') and pr.op('recorte').inputs[1] is pr.op('mascara')
            and pr.op('cuerpo').inputs[0] is pr.op('recorte') and pr.op('con_patron').inputs[0] is pr.op('cuerpo')
            and pr.op('titulos').inputs[0] is pr.op('capa_titulos')
            and [x.name for x in pr.op('con_titulos').inputs] == ['titulos', 'con_patron']
            and [x.name for x in pr.op('marcador_izq').inputs] == ['capa_marcador', 'mitad_izq']
            and [x.name for x in pr.op('marcador_der').inputs] == ['capa_marcador', 'mitad_der']
            and pr.op('marcador').inputs[0] is pr.op('marcador_izq') and pr.op('ronda').inputs[0] is pr.op('marcador_der')
            and [x.name for x in pr.op('con_marcador').inputs] == ['ronda', 'marcador']
            and [x.name for x in pr.op('con_capas').inputs] == ['con_marcador', 'con_titulos']
            and pr.op('encaje').inputs[0] is pr.op('capas_si')
            and pr.op('salida_proyector').inputs[0] is pr.op('ajuste')
            and str(pr.op('ventana').par.winop.eval()).endswith('salida_proyector'),
            'imagen %s, capas %s y %s' % (pr.op('imagen').par.top.eval(), pr.op('capa_marcador').par.top.eval(),
                                          pr.op('capa_titulos').par.top.eval()))

    # 2. el radio sale de la camara del motor
    mo.tick(forzar=True)
    g = mo.ESTADO['geo']
    cs = m.camera_state()
    fh, fv = m.fovs(cs['fov'], cs['aspect'], cs['metodo'])
    d = _m.sqrt(sum(x * x for x in cs['pos']))
    esperado = m.fraccion_cuadro(cs['Re'], d, min(fh, fv)) * min(g['w'], g['h']) / 2.0
    t.check('el radio del planeta en pantalla sale de la camara del motor (fraccion_cuadro)',
            abs(g['r'] - esperado) < 0.01 and 0.0 < g['r'] < min(g['w'], g['h']),
            '%.1f px (Encuadre %.2f de %d px: %.1f)' % (g['r'], cs['encuadre'], g['h'], cs['encuadre'] * g['h'] / 2.0))

    # 3. la mascara: negro absoluto fuera, entera dentro, el borde donde toca
    a = mo.ESTADO['mascara']
    h, w = a.shape[:2]
    cy, cx = h // 2, w // 2
    fuera = int(_m.ceil(g['ro'] + g['suave'])) + 2
    dentro = int(g['ro']) - 2
    t.check('la mascara: %d x %d, 1 en el centro y hasta el radio opaco, 0 (negro absoluto) fuera del borde y '
            'en las esquinas' % (w, h),
            (w, h) == (g['w'], g['h']) and a[cy, cx, 0] == 1.0 and a[cy, cx + dentro, 0] > 0.999
            and (cx + fuera >= w or a[cy, cx + fuera, 0] == 0.0) and a[0, 0, 0] == 0.0 and a[h - 1, w - 1, 2] == 0.0
            and float(a[..., 3].min()) == 1.0,
            'opaca hasta %d px, negra desde %d px' % (dentro, fuera))
    t.check('Margen 0,2 y Suavidad 0,06: opaca hasta 1,2 radios y borde de 0,06 radios',
            abs(g['ro'] - 1.2 * g['r']) < 1e-6 and abs(g['suave'] - 0.06 * g['r']) < 1e-6)

    # 3b. v6: el cuerpo lo mas grande posible con un 3 % de margen, a la derecha; los titulos con el
    margen = 0.03 * g['h']
    borde = g['w'] / 2.0 + g['dx'] + g['s'] * (g['ro'] + g['suave'])
    cu = pr.op('cuerpo')
    tx = float(cu.par.tx.eval())
    t.check('Alinear derecha: el cuerpo, lo mas grande posible con un 3 %% de margen arriba, abajo y a la '
            'derecha; los titulos se mueven igual; sin ningun Desplaz*',
            abs(g['s'] * (g['ro'] + g['suave']) - (g['h'] / 2.0 - margen)) < 1e-6 and g['dx'] > 0.0
            and abs(borde - (g['w'] - margen)) <= 0.5 and abs(g['margen'] - margen) < 1e-9
            and abs(tx - g['dx'] / g['w']) < 1e-9 and abs(float(cu.par.sx.eval()) - g['s']) < 1e-9
            and abs(float(cu.par.sy.eval()) - g['s']) < 1e-9
            and abs(float(pr.op('titulos').par.tx.eval()) - tx) < 1e-9
            and int(pr.op('capas_si').par.index.eval()) == 1 and not any(has_par(pr, n) for n in FUERA),
            'x %.3f, movido %+.0f px (%.3f del ancho), el disco acaba a %.1f px de %d (margen %.1f px)'
            % (g['s'], g['dx'], tx, borde, g['w'], margen))

    # 3c. v6: el marcador partido y medido: cada mitad, a un 1 % del borde de arriba y de su lado
    import numpy as _np
    al = _np.zeros((720, 1280), dtype=_np.float32)
    al[720 - 1 - 60:720 - 50, 100:201] = 1.0          # de 50 a 60 px desde arriba, de 100 a 200 px
    ri = mo.ajuste_capa(al, 'izq')
    rd = mo.ajuste_capa(al, 'der')
    al_1 = (ri is not None and abs(ri[0] - (7.2 - 100) / 1280.0) < 1e-9 and abs(ri[1] - (50 - 7.2) / 720.0) < 1e-9
            and abs(rd[0] - (1279 - 200 - 7.2) / 1280.0) < 1e-9 and rd[1] == ri[1]
            and mo.ajuste_capa(al * 0.0, 'izq') is None)
    mo.poner_capas(forzar=True)
    mx, my = mo.ESTADO.get('capa_izq') or mo.mover_marcador()
    rx, ry = mo.ESTADO.get('capa_der') or (-mx, my)
    iz, de = mo.mitad_array('mitad_izq'), mo.mitad_array('mitad_der')
    hh, ww = iz.shape[:2]
    mitades = (float(iz[:, :ww // 2].min()) == 1.0 and float(iz[:, ww // 2:].max()) == 0.0
               and float(de[:, :ww // 2].max()) == 0.0 and float(de[:, ww // 2:].min()) == 1.0)

    def alfa(nm, x0, x1):
        try:
            return float(pr.op(nm).numpyArray()[:, x0:x1, 3].max())
        except Exception:
            return None
    w_ = int(pr.op('marcador_izq').width or ww)
    a_izq, a_der = alfa('marcador_izq', w_ // 2 + 2, w_), alfa('marcador_der', 0, w_ // 2 - 2)
    t.check('el marcador partido en dos y medido: lo que haya en cada mitad, a un 1 %% del borde de arriba y de '
            'su lado (los equipos a la izquierda; la ronda y su reloj a la derecha); cada mitad, transparente en '
            'la otra',
            al_1 and mitades and float(pr.op('marcador').par.tx.eval()) == mx and float(pr.op('marcador').par.ty.eval()) == my
            and float(pr.op('ronda').par.tx.eval()) == rx and float(pr.op('ronda').par.ty.eval()) == ry
            and a_izq in (None, 0.0) and a_der in (None, 0.0),
            'alfa fuera de su mitad: %s y %s' % (a_izq, a_der))

    pr.par.Alinear = 'centro'
    mo.tick()
    gc = mo.ESTADO['geo']
    centro = gc['dx'] == 0.0 and gc['s'] == g['s'] and float(cu.par.tx.eval()) == 0.0
    pr.par.Alinear = 'izquierda'
    mo.tick()
    izq = mo.ESTADO['geo']['dx'] == -g['dx']
    pr.par.Alinear = 'derecha'
    mo.tick()
    abierta = mo.colocacion(1280, 720, 300.0, 20.0, 1.0, 'derecha', 36.0) == (1.0, 0.0)
    media = mo.colocacion(1280, 720, 300.0, 20.0, 0.5, 'derecha', 36.0)
    entera = mo.colocacion(1280, 720, 300.0, 20.0, 0.0, 'derecha', 36.0)
    pr.par.Capas = False
    sin_capas = int(pr.op('capas_si').par.index.eval()) == 0
    pr.par.Capas = True
    t.check('Alinear centro: centrado y maximizado; izquierda: lo mismo al otro lado; con la mascara abierta '
            'vuelve al centro y a su tamano (a medias en la transicion); Capas apagado: sin marcador ni titulos',
            centro and izq and abierta and abs(entera[0] - 324.0 / 320.0) < 1e-12 and entera[1] == 280.0
            and abs(media[0] - (1.0 + (324.0 / 320.0 - 1.0) / 2.0)) < 1e-12 and media[1] == 141.0
            and sin_capas and mo.ESTADO['geo']['dx'] == g['dx'])

    # 4. sin recalcular si nada cambia; Brillo y Mascara apagada
    t.check('sin cambios, no se recalcula', mo.tick() is False)
    pr.par.Brillo = 0.5
    t.check('Brillo 0,5: la mascara topa en 0,5', mo.tick() is True and abs(mo.ESTADO['mascara'][cy, cx, 0] - 0.5) < 1e-6)
    pr.par.Brillo = 1.0
    pr.par.Mascara = False
    mo.tick()
    t.check('Mascara apagada: la imagen entera', float(mo.ESTADO['mascara'][..., 0].min()) == 1.0)
    pr.par.Mascara = True

    # 5. fuera del globo se abre
    ro, su = mo.radio_mascara(100.0, 1280, 720, 0.2, 0.06, 1.0)
    ro0, _ = mo.radio_mascara(100.0, 1280, 720, 0.2, 0.06, 0.0)
    ro5, _ = mo.radio_mascara(100.0, 1280, 720, 0.2, 0.06, 0.5)
    t.check('con la camara de superficie o rasante la mascara se abre hasta las esquinas (y a medias en la '
            'transicion)', ro >= _m.hypot(1280, 720) / 2.0 and su == 0.0 and ro0 == 120.0 and ro0 < ro5 < ro)
    t.check('con la camara dentro del planeta, abierta', mo.radio_mascara(float('inf'), 1280, 720, 0.2, 0.06, 0.0)[0]
            >= _m.hypot(1280, 720) / 2.0)

    # 5b. el disco cabe con encuadre_max
    k = mo.encuadre_max()
    gk = dict(g, r=k * g['h'] / 2.0)
    gk['ro'], gk['suave'] = mo.radio_mascara(gk['r'], g['w'], g['h'], float(pr.par.Margen), float(pr.par.Suavidad), 0.0)
    gm = dict(gk, r=0.9 * g['h'] / 2.0)
    gm['ro'], gm['suave'] = mo.radio_mascara(gm['r'], g['w'], g['h'], float(pr.par.Margen), float(pr.par.Suavidad), 0.0)
    t.check('con Encuadre = encuadre_max el disco entero cabe en el alto del cuadro; con 0,9 no',
            mo.cabe(gk) and not mo.cabe(gm), 'encuadre_max %.3f' % k)

    # 6. el patron
    pr.par.Patron = 'disco'
    mo.tick()
    p = mo.ESTADO['patron']
    cxd = cx + int(g['dx'])             # v2: el patron, ya en su sitio (con el cuerpo; v4: y su escala)
    t.check('Patron disco: el disco blanco (lo que ilumina el proyector), donde va el cuerpo; el switch en el '
            'patron y sin capas',
            p is not None and p[cy, cxd, 0] == 1.0 and p[0, 0, 0] == 0.0
            and (g['dx'] == 0.0 or p[cy, cxd - int(g['s'] * (g['ro'] + g['suave'])) - 3, 0] == 0.0)
            and int(pr.op('con_patron').par.index.eval()) == 1 and int(pr.op('capas_si').par.index.eval()) == 0)
    pr.par.Patron = 'reticula'
    mo.tick()
    p = mo.ESTADO['patron']
    rr, rro = int(round(g['r'] * g['s'])), int(round(g['ro'] * g['s']))
    t.check('Patron reticula: el marco rojo, el anillo blanco del planeta y el cian de la mascara (con su escala)',
            tuple(p[0, cx // 2, :3]) == (1.0, 0.0, 0.0) and p[cy, cxd + rr, 1] == 1.0
            and (cxd + rro >= w or tuple(p[cy, cxd + rro, :3]) == (0.0, 0.9, 1.0)),
            'limite de las formaciones a %.0f px, lo mas alto a %.0f px' % (g['lim'], g['alto']))
    pr.par.Patron = 'apagado'
    mo.tick()
    t.check('Patron apagado: el recorte', int(pr.op('con_patron').par.index.eval()) == 0)


run_test(fase1, prueba)
print('  Ahora: Prepararfase1, Monitor = el del proyector, Abrirventana; Patron = disco para colocar el disco.')
print('=' * 66)
