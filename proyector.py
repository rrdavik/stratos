"""
=============================================================================
ESTRATOS - PROYECTOR: EL PLANETA SOLO, FLOTANDO EN LA OSCURIDAD
=============================================================================
No es una fase: no cambia el nivel ni el mundo. Monta /project1/PROYECTOR, al
lado de FASE1, con la salida para el proyector: la imagen de FASE1 recortada
por una mascara circular que sigue al planeta, de modo que fuera del disco
todo es negro absoluto (0, 0, 0). Lo que se salga del planeta (haces de la
discoteca, sprites, titulos, marcador) queda fuera.

QUE MONTA
---------
  imagen       Select TOP: la salida de FASE1 (FASE1/salida).
  mascara      Script TOP: un disco blanco del tamano del planeta en pantalla,
               mas Margen, con el borde suavizado (Suavidad). Lo calcula
               proyector_mod con la camara del motor, fotograma a fotograma:
               si una concha nueva engorda el planeta y la camara se aleja, la
               mascara le sigue. Solo se recalcula cuando cambia.
  recorte      Multiply TOP: imagen x mascara.
  patron       Script TOP: el patron de calibracion (Patron).
  con_patron   Switch TOP: el recorte o el patron.
  encaje       Transform TOP: Desplazx, Desplazy y Escala, con negro fuera.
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
  Abrirfueraglobo (encendido)  con la camara de superficie o rasante, que
                        llenan el cuadro, la mascara se abre entera durante la
                        transicion (20 s). Apagado, el disco se queda.
  Patron                apagado / disco (blanco: lo que ilumina el proyector,
                        para cortar o colocar el disco fisico) / reticula
                        (anillos del planeta, de la mascara, del limite de las
                        formaciones y de lo mas alto posible; cruz y marco).
  Desplazx, Desplazy    mueven la imagen (fraccion del cuadro).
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

VERSION = 'proyector v1  (el planeta solo, flotando en la oscuridad: mascara que sigue a la camara)'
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

PROYECTOR_MOD = r'''# proyector_mod (proyector v1): la mascara del planeta y el patron de calibracion.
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
    return dict(w=w, h=h, r=r, lim=lim, alto=alto, ro=ro, suave=suave, abrir=abrir,
                modo=cs.get('modo', 'globo'), mascara=bool(_p('Mascara', True)),
                brillo=max(0.0, min(1.0, float(_p('Brillo', 1.0)))),
                patron=str(_p('Patron', 'apagado')))


def _distancias(w, h):
    rj = ESTADO['rejilla']
    if rj is None or rj[0] != (w, h):
        y, x = numpy.mgrid[0:h, 0:w].astype(numpy.float32)
        d = numpy.hypot(x + 0.5 - w / 2.0, y + 0.5 - h / 2.0).astype(numpy.float32)
        rj = ESTADO['rejilla'] = ((w, h), d, x, y)
    return rj[1], rj[2], rj[3]


def disco(g):
    """El disco (h x w, 0..1): 1 dentro de ro, borde suave (smoothstep) hasta ro + suave."""
    d, _, _ = _distancias(g['w'], g['h'])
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
    if g['patron'] == 'disco':
        return mascara_array(g)
    d, x, y = _distancias(g['w'], g['h'])
    img = rgba(disco(g) * 0.12)

    def linea(sel, rgb):
        for k in range(3):
            img[..., k][sel] = rgb[k]
    w, h = g['w'], g['h']
    linea((numpy.abs(x + 0.5 - w / 2.0) < 1.0) | (numpy.abs(y + 0.5 - h / 2.0) < 1.0), (0.35, 0.35, 0.35))
    for r, col in ((g['alto'], (1.0, 0.45, 0.0)), (g['lim'], (1.0, 0.9, 0.0)),
                   (g['ro'] + g['suave'], (0.0, 0.35, 0.45)), (g['ro'], (0.0, 0.9, 1.0)),
                   (g['r'], (1.0, 1.0, 1.0))):
        if r < 1e9:
            linea(numpy.abs(d - r) < 1.0, col)
    linea((x < 2) | (y < 2) | (x >= w - 2) | (y >= h - 2), (1.0, 0.0, 0.0))
    return img


def clave(g):
    return (g['w'], g['h'], round(g['ro'] * 4) / 4.0, round(g['suave'] * 4) / 4.0, g['mascara'],
            round(g['brillo'], 3), g['patron'],
            round(min(g['r'], 1e9), 1), round(min(g['lim'], 1e9), 1), round(min(g['alto'], 1e9), 1))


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

MASCARA_CB = r'''# Script TOP 'mascara' (proyector v1): el disco del planeta, de proyector_mod.

def onSetupParameters(scriptOp):
    return


def onCook(scriptOp):
    op('proyector_mod').module.cocinar(scriptOp, 'mascara')
    return
'''

PATRON_CB = r'''# Script TOP 'patron' (proyector v1): el patron de calibracion, de proyector_mod.

def onSetupParameters(scriptOp):
    return


def onCook(scriptOp):
    op('proyector_mod').module.cocinar(scriptOp, 'patron')
    return
'''

LATIDO_PROYECTOR = r'''# latido_proyector (proyector v1): la mascara sigue a la camara de FASE1.

def onFrameStart(frame):
    op('proyector_mod').module.tick()
    return
'''

PULSOS_PROYECTOR = r'''# pulsos_proyector (proyector v1): los botones de la pagina Proyector.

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
add_par(pr, page, 'menu', 'Patron', 'Patron', 'apagado', menu=['apagado', 'disco', 'reticula'],
        menu_labels=['Apagado', 'Disco (lo que ilumina)', 'Reticula (anillos y marco)'])
add_par(pr, page, 'float', 'Desplazx', 'Desplazamiento X', 0.0, -0.5, 0.5)
add_par(pr, page, 'float', 'Desplazy', 'Desplazamiento Y', 0.0, -0.5, 0.5)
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
ok('pagina Proyector: Mascara, Margen 0,25, Suavidad 0,06, Brillo, Abrirfueraglobo, Patron, '
   'encaje (Desplazx/y, Escala, Espejo, Volteo), tamano del proyector, Monitor y botones')

mod = get_or_make(pr, 'textDAT', 'proyector_mod', -400, 200)
mod.text = PROYECTOR_MOD
cbm = get_or_make(pr, 'textDAT', 'mascara_callbacks', -400, 0)
cbm.text = MASCARA_CB
cbp = get_or_make(pr, 'textDAT', 'patron_callbacks', -400, -200)
cbp.text = PATRON_CB

imagen = get_or_make(pr, 'selectTOP', 'imagen', -200, 100)
setp_any(imagen, ['top'], fase1.op('salida').path)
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
con_patron = get_or_make(pr, 'switchTOP', 'con_patron', 200, 0)
connect(con_patron, recorte, 0)
connect(con_patron, patron, 1)
setexpr(con_patron, 'index', "0 if parent().par.Patron.eval() == 'apagado' else 1")

encaje = get_or_make(pr, 'transformTOP', 'encaje', 400, 0)
connect(encaje, con_patron, 0)
setexpr(encaje, 'tx', 'parent().par.Desplazx')
setexpr(encaje, 'ty', 'parent().par.Desplazy')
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
ok('cadena: imagen (FASE1/salida) x mascara -> con_patron -> encaje -> espejo -> ajuste -> salida_proyector')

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
    ok('mascara: planeta de %.0f px de radio en %d x %d; opaca hasta %.0f px, borde hasta %.0f px'
       % (g['r'], g['w'], g['h'], g['ro'], g['ro'] + g['suave']))

# como esta FASE1 para proyectar
avisos = []
if g is not None and not pm.cabe(g):
    avisos.append('el disco (%.0f px de radio con el borde) no cabe en el alto del cuadro (%d px): saldria '
                  'cortado arriba y abajo. Baja Encuadre a %.2f o menos (o Margen)'
                  % (g['ro'] + g['suave'], min(g['w'], g['h']) // 2, pm.encuadre_max()))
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
    ok('FASE1 lista para proyectar (Modoactuacion, camara de globo, el disco cabe en el cuadro)')

print_report()


# -----------------------------------------------------------------------------
# AUTOPRUEBA
# -----------------------------------------------------------------------------

def prueba(t):
    import math as _m
    m = t.m
    mo = pr.op('proyector_mod').module
    guardar = dict((nm, getattr(pr.par, nm).eval()) for nm in
                   ('Mascara', 'Margen', 'Suavidad', 'Brillo', 'Patron', 'Abrirfueraglobo'))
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

    # 1. la cadena
    t.check('la cadena: FASE1/salida x mascara, patron, encaje, espejo, ajuste y la ventana con salida_proyector',
            nombre_op(pr.op('imagen').par.top.eval()) == 'salida'
            and pr.op('recorte').inputs[0] is pr.op('imagen') and pr.op('recorte').inputs[1] is pr.op('mascara')
            and pr.op('salida_proyector').inputs[0] is pr.op('ajuste')
            and str(pr.op('ventana').par.winop.eval()).endswith('salida_proyector'))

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
    t.check('Patron disco: el disco blanco (lo que ilumina el proyector) y el switch en el patron',
            p is not None and p[cy, cx, 0] == 1.0 and p[0, 0, 0] == 0.0
            and int(pr.op('con_patron').par.index.eval()) == 1)
    pr.par.Patron = 'reticula'
    mo.tick()
    p = mo.ESTADO['patron']
    rr = int(round(g['r']))
    t.check('Patron reticula: el marco rojo, el anillo blanco del planeta y el cian de la mascara',
            tuple(p[0, cx // 2, :3]) == (1.0, 0.0, 0.0) and p[cy, cx + rr, 1] == 1.0
            and (cx + int(round(g['ro'])) >= w or tuple(p[cy, cx + int(round(g['ro'])), :3]) == (0.0, 0.9, 1.0)),
            'limite de las formaciones a %.0f px, lo mas alto a %.0f px' % (g['lim'], g['alto']))
    pr.par.Patron = 'apagado'
    mo.tick()
    t.check('Patron apagado: el recorte', int(pr.op('con_patron').par.index.eval()) == 0)


run_test(fase1, prueba)
print('  Ahora: Prepararfase1, Monitor = el del proyector, Abrirventana; Patron = disco para colocar el disco.')
print('=' * 66)
