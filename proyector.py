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

v7: todo con el mismo margen, un 3 % del alto del cuadro, y sin calculos
entre fotogramas: el marcador entero (un solo Transform TOP, con una escala
fija) y el cuerpo, lo mas grande posible. Fuera las dos mitades del marcador
(v4-v6) y su medida (v6). Escala vuelve a 1 al relanzar: con Escala > 1 todo
se amplia desde el centro y el marcador se sale por los bordes.

v8: los titulos del juego, centrados en la pantalla (ya no siguen al cuerpo:
con Alinear derecha se salian por el borde derecho y se cortaban). Dos
parametros nuevos: Margenderecho, el margen del mundo al borde derecho (o al
izquierdo, con Alinear izquierda), en fraccion del alto del cuadro (0,03 como
hasta ahora; negativo lo saca un poco por el borde), y Zoom, que amplia o
encoge solo el render (el cuerpo con su mascara), sin tocar el marcador ni los
titulos: 1 = lo mas grande que cabe de arriba abajo con el 3 % de margen.

v9: la mascara ya no corta las formaciones. Mascarahasta: hasta donde llega
como minimo (todo = lo mas alto posible, torres y coronas incluidas; limite =
el limite de las formaciones; planeta = como hasta la v8, solo Margen). Margen
la abre mas si con el se llega mas lejos. El cuerpo se sigue escalando para que
el disco quepa de arriba abajo, asi que con mas mascara el planeta sale mas
pequeno (Zoom lo agranda).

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
  titulos      Transform TOP (v2): capa_titulos; v8: quieta, los titulos
               centrados en la pantalla (en v2-v7 se movian con el cuerpo).
  marcador     Transform TOP: capa_marcador encogida lo justo (escala fija,
               v7) para que lo que en FASE1 esta a 12 px del borde quede a un
               3 % del alto del cuadro, transparente fuera.
  con_titulos, con_capas  Over TOP: los titulos y el marcador encima.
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
                        posible con un 3 % de margen (v6, v7): derecha (el borde
                        del disco a un 3 % del borde derecho), centro o
                        izquierda. Con la camara de superficie o rasante (la
                        mascara abierta) vuelve al centro y a su tamano.
  Margenderecho 0,03    v8: el margen del mundo al borde derecho (con Alinear
                        izquierda, al izquierdo), en fraccion del alto del
                        cuadro. Negativo: el disco se sale un poco del borde.
  Zoom 1                v8: amplia (>1) o encoge (<1) el render, el cuerpo con
                        su mascara, desde su sitio; el marcador y los titulos
                        no cambian. Con Alinear derecha el disco sigue pegado
                        al margen derecho mientras quepa en el ancho.
  Capas (encendido)     v2: el marcador y los titulos encima de la mascara.
  Abrirfueraglobo (encendido)  con la camara de superficie o rasante, que
                        llenan el cuadro, la mascara se abre entera durante la
                        transicion (20 s). Apagado, el disco se queda.
  Patron                apagado / disco (blanco: lo que ilumina el proyector,
                        para cortar o colocar el disco fisico) / reticula
                        (anillos del planeta, de la mascara, del limite de las
                        formaciones y de lo mas alto posible; cruz y marco).
  Escala 1              agranda o encoge la imagen entera (v7: vuelve a 1 al
                        relanzar; por encima de 1, el marcador se sale).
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
    exec(open('src/proyector.py').read())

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

VERSION = 'proyector v11  (v11: autoprueba del publico con la vista de la sala del giro de verdad, no la fija de run_test; v10: autoprueba del publico en el proyector, centro y esquina, dentro de la mascara; v9: la mascara llega a las formaciones, Mascarahasta)'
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

PROYECTOR_MOD = r'''# proyector_mod (proyector v8): la mascara del planeta, el patron de calibracion, la
# escala y el sitio del cuerpo (v7: sin calculos del marcador entre fotogramas).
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


def radio_mascara(r, w, h, margen, suavidad, abrir, minimo=0.0):
    """(radio opaco, ancho del borde) en pixeles. abrir (0..1): cuanto se abre hasta
    cubrir el cuadro entero (camara de superficie o rasante). v9: minimo, el radio opaco
    mas pequeno (lo mas alto de las formaciones o su limite), para no cortarlas."""
    if not (r < 1e9):
        abrir = 1.0
        r = 0.0
        minimo = 0.0
    ro = max(0.0, r * (1.0 + max(0.0, margen)), minimo if minimo < 1e9 else 0.0)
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
    hasta = str(_p('Mascarahasta', 'todo'))      # v9: la mascara, como minimo hasta las formaciones
    minimo = alto if hasta == 'todo' else (lim if hasta == 'limite' else 0.0)
    ro, suave = radio_mascara(r, w, h, margen, suavidad, abrir, minimo)
    mascara = bool(_p('Mascara', True))
    margen = MARGEN_CUERPO * h
    lado_m = float(_p('Margenderecho', MARGEN_CUERPO)) * h     # v8: el margen derecho (o izquierdo)
    zoom = max(0.05, float(_p('Zoom', 1.0)))                    # v8: el zoom del render
    s, dx = colocacion(w, h, ro, suave, abrir, str(_p('Alinear', 'derecha')), margen, mascara, zoom, lado_m)
    return dict(w=w, h=h, r=r, lim=lim, alto=alto, ro=ro, suave=suave, abrir=abrir,
                modo=cs.get('modo', 'globo'), mascara=mascara, dx=dx, s=s, margen=margen,
                margen_lado=lado_m, zoom=zoom,
                brillo=max(0.0, min(1.0, float(_p('Brillo', 1.0)))),
                patron=str(_p('Patron', 'apagado')))


MARGEN_CUERPO = 0.03                    # v6: el margen del cuerpo, en fraccion del alto del cuadro (v5: 0,05)
MARGEN_CAPAS = 0.03                     # v7: el del marcador, el mismo
MARCADOR_F1 = (12.0, 1280.0, 720.0)     # el marcador en FASE1 (fase 43): a 12 px de los bordes en 1280 x 720


def escala_marcador(margen=MARGEN_CAPAS):
    """v7: (sx, sy) fijos que encogen el marcador entero desde el centro para que lo que en
    FASE1 esta a 12 px de los bordes quede a margen x alto del cuadro de todos ellos."""
    px, w, h = MARCADOR_F1
    m = margen * h
    return (w / 2.0 - m) / (w / 2.0 - px), (h / 2.0 - m) / (h / 2.0 - px)


def colocacion(w, h, ro, suave, abrir, alinear, margen, mascara=True, zoom=1.0, margen_lado=None):
    """v5: (escala, dx) del cuerpo. Lo mas grande posible: el disco entero (hasta el final
    del borde suave) de arriba abajo del cuadro menos margen px arriba y abajo. dx, en
    pixeles (+ a la derecha): con 'derecha', el disco a margen_lado px del borde derecho
    (v8; sin el, margen); 'izquierda', lo mismo al otro lado;
    'centro' o si no cabe, 0. Sin mascara, (zoom, 0). Con la mascara abierta (camara de
    superficie o rasante, abrir 0..1) vuelve a (zoom, 0). v8: zoom multiplica la escala."""
    zoom = float(zoom)
    if margen_lado is None:
        margen_lado = margen
    if not mascara or not (0.0 < ro + suave < 1e9):
        return zoom, 0.0
    k = 1.0 - min(1.0, max(0.0, abrir))
    s = zoom * (1.0 + ((h / 2.0 - margen) / (ro + suave) - 1.0) * k)
    if alinear not in ('derecha', 'izquierda'):
        return s, 0.0
    libre = w / 2.0 - s * (ro + suave) - margen_lado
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
    if k == ESTADO['clave'] and not forzar:
        return False
    ESTADO['clave'] = k
    poner_colocacion(g)
    ESTADO['mascara'] = mascara_array(g)
    ESTADO['patron'] = patron_array(g) if g['patron'] != 'apagado' else None
    for nm in ('mascara', 'patron'):
        o = parent().op(nm)
        if o is not None:
            try:
                o.cook(force=True)
            except Exception:
                pass
    return True


def poner_colocacion(g):
    """v4: la escala y la x (fraccion del ancho) del cuerpo, directamente en su Transform
    TOP (sin Desplazcuerpo). v8: los titulos ya no le siguen: quietos, centrados."""
    tx = g['dx'] / float(g['w'])
    for nm, vals in (('cuerpo', (('tx', tx), ('sx', g['s']), ('sy', g['s']))), ('titulos', (('tx', 0.0),))):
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


def cocinar(scriptOp, nombre):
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
add_par(pr, page, 'float', 'Margenderecho', 'Margen derecho del mundo (fraccion del alto)', 0.03, -0.25, 0.5)
add_par(pr, page, 'float', 'Zoom', 'Zoom del render', 1.0, 0.25, 3.0)
add_par(pr, page, 'menu', 'Mascarahasta', 'La mascara llega hasta', 'todo', menu=['todo', 'limite', 'planeta'],
        menu_labels=['Lo mas alto posible', 'El limite de las formaciones', 'El planeta (solo Margen)'])   # v9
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
    ok('fuera los desplazamientos: %s (margenes fijos: el marcador y el cuerpo al 3 %%)' % ', '.join(quitados))
add_par(pr, page, 'menu', 'Patron', 'Patron', 'apagado', menu=['apagado', 'disco', 'reticula'],
        menu_labels=['Apagado', 'Disco (lo que ilumina)', 'Reticula (anillos y marco)'])
add_par(pr, page, 'float', 'Escala', 'Escala', 1.0, 0.25, 2.0)
try:                                    # v7: a 1; con mas, todo se amplia y el marcador se sale del cuadro
    if abs(float(pr.par.Escala.eval()) - 1.0) > 1e-9:
        ok('Escala: de %.3f a 1 (por encima de 1, el marcador y el cuerpo se salian del cuadro)'
           % float(pr.par.Escala.eval()))
        pr.par.Escala = 1.0
except Exception:
    pass
add_par(pr, page, 'toggle', 'Espejo', 'Espejo (horizontal)', False)
add_par(pr, page, 'toggle', 'Volteo', 'Volteo (vertical)', False)
add_par(pr, page, 'int', 'Anchoproyector', 'Ancho del proyector (0 = render)', 0, 0, 3840)
add_par(pr, page, 'int', 'Altoproyector', 'Alto del proyector (0 = render)', 0, 0, 2160)
add_par(pr, page, 'int', 'Monitor', 'Monitor', 1, 0, 4)
add_par(pr, page, 'pulse', 'Abrirventana', 'Abrir ventana')
add_par(pr, page, 'pulse', 'Cerrarventana', 'Cerrar ventana')
add_par(pr, page, 'pulse', 'Prepararfase1', 'Preparar FASE1')
add_par(pr, page, 'str', 'Fase1', 'FASE1', COMP_PATH)
ok('pagina Proyector: Mascara, Margen 0,25, Suavidad 0,06, Brillo, Abrirfueraglobo, Alinear (derecha), '
   'Margenderecho 0,03 y Zoom 1 (v8), Capas, '
   'Patron, encaje (Escala, Espejo, Volteo), tamano del proyector, Monitor y botones')

mod = get_or_make(pr, 'textDAT', 'proyector_mod', -400, 200)
mod.text = PROYECTOR_MOD
cbm = get_or_make(pr, 'textDAT', 'mascara_callbacks', -400, 0)
cbm.text = MASCARA_CB
cbp = get_or_make(pr, 'textDAT', 'patron_callbacks', -400, -200)
cbp.text = PATRON_CB
for viejo in ('mitad_izq', 'mitad_der', 'marcador_izq', 'marcador_der', 'ronda', 'con_marcador',
              'mitades_callbacks'):    # v7: fuera las dos mitades del marcador (v4-v6)
    o_ = pr.op(viejo)
    if o_ is not None:
        try:
            o_.destroy()
        except Exception:
            pass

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
for t_ in (mascara, patron):
    if not setmenu(t_, ['format', 'pixelformat'], ['rgba32float', '32bit float (RGBA)']):
        setp_any(t_, ['format', 'pixelformat'], 'rgba32float')

recorte = get_or_make(pr, 'multiplyTOP', 'recorte', 0, 50)
connect(recorte, imagen, 0)
connect(recorte, mascara, 1)
cuerpo = get_or_make(pr, 'transformTOP', 'cuerpo', 100, 50)     # v2: el cuerpo, a su sitio
connect(cuerpo, recorte, 0)
titulos = get_or_make(pr, 'transformTOP', 'titulos', 100, 300)  # v8: los titulos, centrados en la pantalla
connect(titulos, capa_tit, 0)
marcador = get_or_make(pr, 'transformTOP', 'marcador', 200, 400)   # v7: el marcador entero, al 3 %
connect(marcador, capa_mar, 0)
SX, SY = mod.module.escala_marcador()


def fijo(o, pn, v):
    """v4/v5: un valor fijo (sin la expresion de antes)."""
    try:
        getattr(o.par, pn).expr = ''
    except Exception:
        pass
    setp(o, pn, v)


for t_, pn_, v_ in ((cuerpo, 'tx', 0.0), (cuerpo, 'sx', 1.0), (cuerpo, 'sy', 1.0), (titulos, 'tx', 0.0),
                    (titulos, 'ty', 0.0), (titulos, 'sx', 1.0), (titulos, 'sy', 1.0),
                    (marcador, 'tx', 0.0), (marcador, 'ty', 0.0), (marcador, 'sx', SX), (marcador, 'sy', SY)):
    fijo(t_, pn_, v_)                   # cuerpo: luego lo pone proyector_mod; titulos: quietos (v8)
sin_extend = []
for t_ in (cuerpo, titulos, marcador):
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
con_capas = encima('con_capas', marcador, con_titulos, 400, 300)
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
ok('cadena: imagen x mascara -> cuerpo (maximizado, Alinear, Zoom) -> con_patron -> titulos (centrados) y '
   'marcador (al 3 %) '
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
for t_ in (mascara, patron):
    try:
        t_.cook(force=True)
    except Exception:
        pass
g = pm.ESTADO.get('geo')
if g is not None:
    ok('mascara: planeta de %.0f px de radio en %d x %d; opaca hasta %.0f px, borde hasta %.0f px; el cuerpo '
       'x %.3f (maximizado en vertical, Zoom %g) y movido %+.0f px (Alinear %s, %.0f px del borde); los '
       'titulos, centrados en la pantalla'
       % (g['r'], g['w'], g['h'], g['ro'], g['ro'] + g['suave'], g['s'], g['zoom'], g['dx'],
          pr.par.Alinear.eval(), g['margen_lado']))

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
                   ('Mascara', 'Margen', 'Suavidad', 'Brillo', 'Patron', 'Abrirfueraglobo', 'Alinear', 'Capas',
                    'Margenderecho', 'Zoom', 'Mascarahasta'))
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
    pr.par.Margenderecho = 0.03
    pr.par.Mascarahasta = 'planeta'      # v9: las cuentas de abajo, con la mascara de solo Margen
    pr.par.Zoom = 1.0

    # 1. la cadena
    t.check('la cadena: FASE1/render x mascara, cuerpo, patron, titulos y marcador encima, encaje, espejo, ajuste '
            'y la ventana con salida_proyector',
            ([nombre_op(pr.op(n).par.top.eval()) for n in ('imagen', 'capa_marcador', 'capa_titulos')]
             == (['render', 'con_marcador', 'con_titulo_capa'] if CAPAS_F1 else ['salida', 'capa_vacia', 'capa_vacia']))
            and pr.op('recorte').inputs[0] is pr.op('imagen') and pr.op('recorte').inputs[1] is pr.op('mascara')
            and pr.op('cuerpo').inputs[0] is pr.op('recorte') and pr.op('con_patron').inputs[0] is pr.op('cuerpo')
            and pr.op('titulos').inputs[0] is pr.op('capa_titulos')
            and [x.name for x in pr.op('con_titulos').inputs] == ['titulos', 'con_patron']
            and pr.op('marcador').inputs[0] is pr.op('capa_marcador')
            and [x.name for x in pr.op('con_capas').inputs] == ['marcador', 'con_titulos']
            and all(pr.op(n) is None for n in ('mitad_izq', 'mitad_der', 'marcador_izq', 'marcador_der', 'ronda'))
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
    ro_t, _ = mo.radio_mascara(100.0, 1280, 720, 0.2, 0.06, 0.0, 170.0)
    ro_p, _ = mo.radio_mascara(100.0, 1280, 720, 0.2, 0.06, 0.0, 110.0)
    pr.par.Mascarahasta = 'todo'
    mo.tick()
    gt = dict(mo.ESTADO['geo'])
    pr.par.Mascarahasta = 'limite'
    mo.tick()
    gl = dict(mo.ESTADO['geo'])
    pr.par.Mascarahasta = 'planeta'
    mo.tick()
    t.check('v9 Mascarahasta: todo, la mascara hasta lo mas alto posible; limite, hasta el limite de las '
            'formaciones; Margen la abre mas si llega mas lejos; el disco sigue cabiendo de arriba abajo',
            ro_t == 170.0 and ro_p == 120.0 and abs(gt['ro'] - max(gt['alto'], 1.2 * gt['r'])) < 1e-6
            and abs(gl['ro'] - max(gl['lim'], 1.2 * gl['r'])) < 1e-6
            and abs(gt['s'] * (gt['ro'] + gt['suave']) - (gt['h'] / 2.0 - gt['margen'])) < 1e-6,
            'todo %.0f px, limite %.0f px, planeta %.0f px (radio %.0f)' % (gt['ro'], gl['ro'], 1.2 * gt['r'], gt['r']))
    t.check('Margen 0,2 y Suavidad 0,06: opaca hasta 1,2 radios y borde de 0,06 radios',
            abs(g['ro'] - 1.2 * g['r']) < 1e-6 and abs(g['suave'] - 0.06 * g['r']) < 1e-6)

    # 3b. v6: el cuerpo lo mas grande posible con un 3 % de margen, a la derecha; los titulos con el
    margen = 0.03 * g['h']
    borde = g['w'] / 2.0 + g['dx'] + g['s'] * (g['ro'] + g['suave'])
    cu = pr.op('cuerpo')
    tx = float(cu.par.tx.eval())
    t.check('Alinear derecha: el cuerpo, lo mas grande posible con un 3 %% de margen arriba, abajo y a la '
            'derecha; v8: los titulos quietos, centrados en la pantalla; sin ningun Desplaz*',
            abs(g['s'] * (g['ro'] + g['suave']) - (g['h'] / 2.0 - margen)) < 1e-6 and g['dx'] > 0.0
            and abs(borde - (g['w'] - margen)) <= 0.5 and abs(g['margen'] - margen) < 1e-9
            and abs(tx - g['dx'] / g['w']) < 1e-9 and abs(float(cu.par.sx.eval()) - g['s']) < 1e-9
            and abs(float(cu.par.sy.eval()) - g['s']) < 1e-9
            and float(pr.op('titulos').par.tx.eval()) == 0.0
            and int(pr.op('capas_si').par.index.eval()) == 1 and not any(has_par(pr, n) for n in FUERA),
            'x %.3f, movido %+.0f px (%.3f del ancho), el disco acaba a %.1f px de %d (margen %.1f px)'
            % (g['s'], g['dx'], tx, borde, g['w'], margen))

    # 3b2. v8: Margenderecho y Zoom
    pr.par.Margenderecho = 0.1
    mo.tick()
    gm_ = mo.ESTADO['geo']
    borde_m = gm_['w'] / 2.0 + gm_['dx'] + gm_['s'] * (gm_['ro'] + gm_['suave'])
    pr.par.Margenderecho = 0.03
    pr.par.Zoom = 1.5
    mo.tick()
    gz = mo.ESTADO['geo']
    borde_z = gz['w'] / 2.0 + gz['dx'] + gz['s'] * (gz['ro'] + gz['suave'])
    tit_z = float(pr.op('titulos').par.tx.eval())
    pr.par.Zoom = 1.0
    mo.tick()
    z_abierta = mo.colocacion(1280, 720, 300.0, 20.0, 1.0, 'derecha', 36.0, True, 2.0) == (2.0, 0.0)
    z_sin = mo.colocacion(1280, 720, 300.0, 20.0, 0.0, 'derecha', 36.0, False, 0.5) == (0.5, 0.0)
    t.check('v8: Margenderecho 0,1: el disco acaba a un 10 %% del alto del borde derecho (el de arriba y abajo '
            'sigue al 3 %%); Zoom 1,5: el cuerpo x 1,5 y aun pegado a su margen derecho; los titulos, quietos; '
            'el zoom tambien con la mascara abierta o sin mascara',
            abs(borde_m - (gm_['w'] - 0.1 * gm_['h'])) <= 0.5 and abs(gm_['s'] - g['s']) < 1e-12
            and abs(gz['s'] - 1.5 * g['s']) < 1e-9 and abs(borde_z - (gz['w'] - margen)) <= 0.5
            and tit_z == 0.0 and z_abierta and z_sin and mo.ESTADO['geo']['dx'] == g['dx'],
            'Margenderecho 0,1: acaba en %.1f; Zoom 1,5: x %.3f, movido %+.0f px, acaba en %.1f'
            % (borde_m, gz['s'], gz['dx'], borde_z))

    # 3c. v7: el marcador entero, con una escala fija, al mismo 3 % de los bordes que el cuerpo
    sx, sy = mo.escala_marcador()
    mk_ = pr.op('marcador')
    t.check('el marcador entero, encogido lo justo desde el centro: lo que en FASE1 esta a 12 px de los bordes, a '
            'un 3 %% del alto del cuadro (21,6 px de 720), el mismo margen que el cuerpo; sin calculos entre '
            'fotogramas',
            abs(640.0 - sx * (640.0 - 12.0) - 21.6) < 1e-9 and abs(360.0 - sy * (360.0 - 12.0) - 21.6) < 1e-9
            and float(mk_.par.sx.eval()) == sx and float(mk_.par.sy.eval()) == sy
            and float(mk_.par.tx.eval()) == 0.0 and float(mk_.par.ty.eval()) == 0.0
            and mo.MARGEN_CAPAS == mo.MARGEN_CUERPO and not hasattr(mo, 'poner_capas'),
            'escala %.4f x %.4f' % (sx, sy))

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

    # 7. v10: el publico, tambien en el proyector (con Modoactuacion y la mascara)
    _prueba_publico(t, m, mo, _m)


PARS_PUBLICO = ('Loncentral', 'Modoactuacion', 'Modocamara', 'Fuente', 'Simcasilla', 'Marcajugador', 'Marcapublico', 'Mapeosala',
                'Salaalcance', 'Modojuego')


def anillo_en_pantalla(m, g, filas):
    """v10: [(px del centro del cuadro, visible)] de los listones de un anillo (filas de
    filas_anillo, en el planeta): con el giro del planeta (world_dir) y la camara de globo
    del motor, que mira al centro. visible: en la cara que mira a la camara."""
    import math as _m
    cs = m.camera_state()
    pos = cs['pos']
    d = _m.sqrt(sum(x * x for x in pos))
    fh, fv = m.fovs(cs['fov'], cs['aspect'], cs['metodo'])
    th = min(fh, fv)
    lado = min(g['w'], g['h'])
    giro = m._giro_planeta()
    out = []
    for f in filas:
        P = m.world_dir((f[0], f[1], f[2]), *giro)
        v = (P[0] - pos[0], P[1] - pos[1], P[2] - pos[2])
        nv = _m.sqrt(sum(x * x for x in v)) or 1e-9
        cosang = max(-1.0, min(1.0, -sum(a * b for a, b in zip(v, pos)) / (nv * d)))
        ang = _m.acos(cosang)
        px = _m.tan(ang) / _m.tan(th / 2.0) * lado / 2.0 if ang < _m.pi / 2 else float('inf')
        visible = sum(a * b for a, b in zip(P, (pos[0] - P[0], pos[1] - P[1], pos[2] - P[2]))) > 0.0
        out.append((px, visible))
    return out


def _prueba_publico(t, m, mo, _m):
    """v10 (requerimiento de la Kinect, R5): con una persona simulada en el centro del suelo y
    otra en una esquina, la marca (el anillo) esta en el render (marcas en su geometria), en una
    celda de la cara que mira a la sala y, en pantalla, dentro de la mascara del proyector.
    Con Modoactuacion (y, si los hay, Mapeosala = pantalla y Salaalcance)."""
    if m.cfg()['nivel'] < 32 or fase1.op('marcas') is None:
        t.check('el publico en el proyector: no aplica todavia (las marcas llegan con la fase 32)', True)
        return
    guarda = {}
    for nm in PARS_PUBLICO:
        if has_par(fase1, nm):
            guarda[nm] = getattr(fase1.par, nm).eval()
    tb = fase1.op('sala_personas')
    filas0 = [[c_.val for c_ in tb.row(r)] for r in range(tb.numRows)]
    # v11: run_test fija la vista de la sala sin giro (vista_fija); el render y anillo_en_pantalla van
    # con el giro de este fotograma: aqui la vista suelta, la de verdad (si no, con el planeta girado,
    # la celda de la persona del centro caia en la cara de atras: de cara 0/8)
    fija = getattr(m, '_CACHE', {}).get('vista_fija') is not None and hasattr(m, 'vista_fija')
    if fija:
        m.vista_fija(False)
    try:
        fase1.par.Modoactuacion = True
        fase1.par.Modocamara = 'globo'
        # la autoprueba tiene Loncentral quieta en 0 (comun v118): aqui, la de su expresion (sigue al giro)
        if has_par(fase1, 'Loncentral'):
            fase1.par.Loncentral = float(m.lon_central())
        fase1.par.Fuente = 'simulada'
        fase1.par.Marcajugador = True
        if has_par(fase1, 'Modojuego'):
            fase1.par.Modojuego = False
        if has_par(fase1, 'Marcapublico'):
            fase1.par.Marcapublico = True
        if has_par(fase1, 'Mapeosala'):
            fase1.par.Mapeosala = 'pantalla'
        if has_par(fase1, 'Salaalcance'):
            fase1.par.Salaalcance = True
        mo.tick(forzar=True)
        g = mo.ESTADO['geo']
        geo = str(fase1.op('render').par.geometry.val).split()
        t.check('con Modoactuacion, marcas sigue en la geometria del render (lo que toma el proyector)',
                'marcas' in geo and int(fase1.par.Modoactuacion.eval()) == 1, ' '.join(geo[:12]))
        cols, filas = m.rejilla_sala(m.cfg())
        reloj = [absTime.seconds + 500.0]
        # el centro: en cara_visible, de cara a la camara y dentro de la mascara. La esquina: dentro de la
        # mascara (lo que pide el requerimiento); con el mapeo de la fase 22 (Anchoangular 180) cae en el borde
        # del disco: cuantos listones dan a la camara y si el centro de su celda sale de cara_visible, en el
        # detalle
        for nombre, k, de_cara in (('en el centro del suelo', (filas // 2) * cols + cols // 2, True),
                                   ('en una esquina del suelo (junto a la pantalla, a la izquierda)', 0, False)):
            m.sala_reset()
            tb.clear()
            tb.appendRow(list(m.SALA_COLS))
            fase1.par.Simcasilla = k
            m.on_pulse('Simponer')
            W, c = m.world(), m.cfg()
            ps = []
            for _ in range(int(6 * m.CAM_FPS)):
                reloj[0] += 1.0 / m.CAM_FPS
                m._SALA['t_img'] = -99.0
                m.sala_tick(W, c, reloj[0])
                ps = [p_ for p_ in m.personas_en_sala() if p_.get('casilla') is not None]
                if ps:
                    break
            celda = m.celda_de_casilla(W, c, ps[0]['casilla']) if ps else None
            filas_m = m.filas_marcas(W, c)
            pant = anillo_en_pantalla(m, g, filas_m)
            dentro = [px <= g['ro'] for px, vis in pant]
            visibles = [vis for px, vis in pant]
            abierta = g['abrir'] > 0.0 or not g['mascara']
            t.check('una persona %s (casilla %d): su anillo en la celda que mira su casilla, en la cara de la sala '
                    '(cara_visible)%s y, en pantalla, dentro de la mascara del proyector'
                    % (nombre, k, ', de cara a la camara' if de_cara else ''),
                    bool(ps) and celda is not None and (celda in m.cara_visible(c) or not de_cara)
                    and len(filas_m) == m.MARCA_SEGMENTOS
                    and (all(visibles) or not de_cara) and (abierta or all(dentro)),
                    'celda %s%s; %d listones; de cara %d/%d; a %s px del centro (mascara %.0f px); camara %s, '
                    'lon_central %.1f, celda en lon/lat %s, giro %s'
                    % (celda, '' if celda in m.cara_visible(c) else ' (su centro, fuera de cara_visible)',
                       len(filas_m), sum(visibles), len(visibles),
                       ', '.join('%.0f' % px for px, _v in pant[:3]) or '-', g['ro'],
                       tuple(round(x, 1) for x in m.camera_state()['pos']), c['lon_central'],
                       None if celda is None else tuple(round(x, 1) for x in m.lonlat_celda(celda)),
                       tuple(round(x, 1) for x in m._giro_planeta())))
    finally:
        for nm, v in guarda.items():
            try:
                getattr(fase1.par, nm).val = v
            except Exception:
                pass
        tb.clear()
        for f in filas0:
            tb.appendRow(f)
        m.sala_reset()
        if fija:
            m.vista_fija(True)


run_test(fase1, prueba)
print('  Ahora: Prepararfase1, Monitor = el del proyector, Abrirventana; Patron = disco para colocar el disco.')
print('=' * 66)
