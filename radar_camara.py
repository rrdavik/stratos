"""
=============================================================================
ESTRATOS - RADAR DE LA CAMARA (diagnostico de la Kinect / Femto)
=============================================================================
No es una fase: no cambia el nivel ni el mundo. Requiere la fase 24 (las
personas). Pone encima de la salida de FASE1 (con la leyenda: no con
Modoactuacion) una ventana para ver si la camara cenital llega y que ve.

QUE ENSENA (abajo a la izquierda)
---------------------------------
  EL SUELO     (radar_plano) el suelo cubierto (Anchosala x Fondosala) visto
               desde el techo, con la pared de la pantalla arriba (linea
               blanca): en gris lo que la camara ve mas alto que el suelo
               vacio, en ambar lo que tiene altura de persona (Alturamin a
               Alturamax), en verde la densidad de cada casilla y la rejilla
               de casillas. Un ANILLO de color por cada persona que encuentra
               la fase 24 (es la misma persona que marca el anillo del globo,
               Marcapublico).
  LA BALIZA    el borde cian es lo que el aparato alcanza a ver colgado a
               Alturacamara (Kinect v2: 70,6 x 60 grados, de 0,5 a 4,5 m;
               Femto NFOV: 75 x 65, hasta 3,86 m), centrado sobre el suelo
               cubierto y con lo ancho a lo ancho de la sala. Lo que queda
               fuera sale oscuro y rayado en rojo: alli no se ve a nadie.
               Sin imagen, una cruz roja.
  EL APARATO   (radar_profundidad) a la derecha, lo que da la Kinect (o la
               Femto) antes de enderezar: amarillo cerca, rojo a media
               distancia, azul lejos (bandas cada 0,5 m); rayado granate,
               sin dato. Si aqui no hay nada, el problema es el aparato.
  EL TEXTO     encima, una linea por paso de la cadena, OK o !!:
                 Fuente     simulada = no mira la camara (y dice quien la
                            pone asi: la sala virtual por el enlace, con
                            Publicosala, o la demo de FASE1)
                 aparato    kinect1 512 x 424, o su error
                 suelo vacio  el fondo (Capturarfondo): sin el, todo a 0
                 alturas    la mas alta y cuanto suelo tiene cuerpo
                 vision     lo que ve a Alturacamara frente al suelo cubierto
                 personas   cada una: donde esta, casilla y celda del globo
                 micro      Fuentemic, el microfono y sus onsets (y si
                            oye a la sala virtual, con Oirsala)

PARAMETROS (pagina Sala, seccion Camara cenital)
------------------------------------------------
  Radarcamara (encendido)  la ventana del radar.
  Alturacamara (3 m)       del suelo a la camara (para la baliza).
  Fuente, Sensor, Alturamin, Alturamax y Capturarfondo estan en la misma
  seccion (desde la comun v104 las paginas van por temas: ya no hay pagina
  Fase22). v2: Kinectsegura, Guardarsala, Restaurarsala y Avisocamara tambien.

EN ACTUACION
------------
  El radar solo se ve con la leyenda (no con Modoactuacion) y el proyector no
  lo toma. En actuacion avisa fase22 v6: si la camara falla mas de Avisocamara
  s, una linea CAMARA !! en el Textport y una franja roja arriba a la derecha
  de la salida de FASE1.

OPERADORES (en /project1/FASE1)
-------------------------------
  radar_plano (Script TOP, lo cocina el motor con cada imagen de la camara),
  radar_profundidad (GLSL TOP, de sensor_cam), radar_texto (Text TOP),
  con_radar_plano, con_radar_prof, con_radar (Over TOP, encima de con_rotulo)
  y radar_si (Switch TOP: con_rotulo o con_radar, segun Radarcamara), que entra
  en modo. Relanzar fase10_direccion.py rehace modo: vuelve a lanzar este
  (recargar_todo.py ya lo hace si estaba montado).

PARA LA KINECT V2 (lo que mirar, en orden)
------------------------------------------
  1. Fuente = Camara y Sensor = Kinect v2 (pagina Sala, Camara cenital; o el
     pulso Kinectsegura, o kinect_segura.py). Si Sala.toe esta
     abierta, la sala virtual vuelve a poner Fuente = simulada (y Fuentemic =
     chop): cierrala o apaga Publicosala y Oirsala (pagina Salavirtual).
  2. La imagen de la derecha: si esta rayada entera, la Kinect no da
     profundidad (SDK 2.0, USB 3, Kinect Studio).
  3. La Kinect en el techo mirando al suelo. Con la sala vacia, Capturarfondo
     (que guarda tambien la sala en sala_config.json).
  4. Entra: tu anillo sale en la planta y en el globo. Si sales en el rayado,
     baja Anchosala y Fondosala a lo que ve (o sube la Kinect).

COMO USARLO
-----------
    exec(open('src/radar_camara.py').read())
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

VERSION = 'radar_camara v2  (v2: la ayuda, con la pagina Sala; v1: lo que ve la camara cenital, su alcance, las personas y que falla)'
banner(VERSION)

base = require_base(24)
motor = install_core(base, CARPETA, current_level(base))   # motor al dia, sin tocar el nivel
m = motor.module

page = get_page(base, 'Sala')          # v2: add_par lo pone en su tema (Sala, Camara cenital)
add_par(base, page, 'toggle', 'Radarcamara', 'Radar de la camara (encima de la salida, con la leyenda)', True)
add_par(base, page, 'float', 'Alturacamara', 'Altura de la camara sobre el suelo (m, para el radar)', 3.0, 0.5, 8.0,
        clamp=True)
ok('parametros del radar (pagina Sala, Camara cenital): Radarcamara (encendido) y Alturacamara 3 m')

# -----------------------------------------------------------------------------
# OPERADORES
# -----------------------------------------------------------------------------

PLANO_CB = r'''# Script TOP 'radar_plano' (radar_camara.py): el suelo cubierto visto desde el
# techo, con lo que alcanza la camara y las personas. Lo cocina el motor con cada
# imagen de la camara (sala_tick).


def onSetupParameters(scriptOp):
    return


def onCook(scriptOp):
    op('motor').module.radar_cook(scriptOp)
'''

PROF_PIXEL = r'''// GLSL TOP 'radar_profundidad' (radar_camara.py): lo que da el aparato (sensor_cam,
// la distancia en metros en el canal rojo), en color: amarillo cerca, rojo a media
// distancia, azul lejos, con una banda cada 0,5 m. Sin dato, rayado granate.
out vec4 fragColor;
void main()
{
    float z = texture(sTD2DInputs[0], vUV.st).r;
    if (!(z > 0.0 && z < 20.0)) {
        float s = mod(floor((gl_FragCoord.x + gl_FragCoord.y) / 6.0), 2.0);
        fragColor = TDOutputSwizzle(vec4(0.12 + 0.08 * s, 0.02, 0.05, 0.9));
        return;
    }
    float t = clamp((z - 0.5) / 4.0, 0.0, 1.0);
    vec3 c = mix(vec3(1.0, 0.85, 0.2), vec3(0.95, 0.25, 0.15), smoothstep(0.0, 0.35, t));
    c = mix(c, vec3(0.15, 0.35, 1.0), smoothstep(0.35, 1.0, t));
    c *= 0.8 + 0.2 * smoothstep(0.0, 0.08, fract(z * 2.0));
    fragColor = TDOutputSwizzle(vec4(c, 0.92));
}
'''

MARGEN = 16
HUECO = 12
PROF_W, PROF_H = 300, 248               # la Kinect v2 da 512 x 424
TAM = "parent().op('motor').module.radar_tam(%d, absTime.frame)"
FORMATOS_FLOAT = ['rgba32float', 'rgba16float']

X0, Y0 = 1000, -40
cb = get_or_make(base, 'textDAT', 'radar_plano_callbacks', X0, Y0 + 300)
cb.text = PLANO_CB
plano = get_or_make(base, 'scriptTOP', 'radar_plano', X0, Y0 + 160)
setp_any(plano, ['callbacks', 'callbackdat', 'dat'], 'radar_plano_callbacks')
setmenu(plano, ['format'], FORMATOS_FLOAT)

px = get_or_make(base, 'textDAT', 'radar_profundidad_pixel', X0 + 220, Y0 + 440)
px.text = PROF_PIXEL
prof = get_or_make(base, 'glslTOP', 'radar_profundidad', X0 + 220, Y0 + 300)
setp_any(prof, ['pixeldat'], 'radar_profundidad_pixel')
setmenu(prof, ['outputresolution'], ['custom'], None)
setp_any(prof, ['resolutionw'], PROF_W)
setp_any(prof, ['resolutionh'], PROF_H)
setmenu(prof, ['format'], ['rgba8fixed', 'rgba16float'])
scam = base.op('sensor_cam')
if scam is not None:
    connect(prof, scam, 0)
else:
    info('radar_profundidad: no esta sensor_cam (relanza fase22_camara.py)')

texto = get_or_make(base, 'textTOP', 'radar_texto', X0 + 220, Y0 + 160)
setmenu(texto, ['outputresolution'], ['custom'], None)
setp_any(texto, ['resolutionw'], 1280)
setp_any(texto, ['resolutionh'], 720)
setp_any(texto, ['font', 'fontfamily'], 'Consolas')
for n in ('fontsizex', 'fontsize', 'fontsizey'):
    setp(texto, n, 13)
setp_any(texto, ['alignx'], 'left')
setp_any(texto, ['aligny'], 'bottom')
setmenu(texto, ['positionunit', 'positionunits'], ['pixels'], None)
setp_any(texto, ['positionx', 'textx'], MARGEN)
setexpr(texto, 'positiony', '%d + %s' % (MARGEN + 8, TAM % 1))
for ch, v in zip('rgb', (0.92, 0.96, 1.0)):
    setp_any(texto, ['fontcolor' + ch, 'color' + ch], v)
for ch in 'rgb':
    setp_any(texto, ['bgcolor' + ch, 'backgroundcolor' + ch], 0.0)
transp = setp_any(texto, ['bgalpha', 'backgroundalpha', 'bgcolora'], 0.0)
setexpr(texto, 'text', "parent().op('motor').module.radar_texto(absTime.frame)")
if not transp:
    info('radar_texto: no pude hacer transparente su fondo; revisa bgalpha')


def enchufar_en_orden(dst, srcs):
    """Las entradas de dst, exactamente srcs y en ese orden (como en la fase 43): en
    TouchDesigner, al desenchufar una entrada las de detras se corren."""
    try:
        if hasattr(dst, 'setInputs'):
            dst.setInputs(list(srcs))
    except Exception:
        pass
    if [x.name for x in dst.inputs] == [x.name for x in srcs]:
        return
    for _ in range(8):
        if not dst.inputs:
            break
        try:
            dst.inputConnectors[0].disconnect()
        except Exception:
            break
    for i, src in enumerate(srcs):
        connect(dst, src, i)


def encima(nombre, arriba, abajo, x, y, tx=MARGEN, tx_expr=None):
    """Over TOP: 'arriba' a su tamano, abajo a la izquierda de 'abajo'."""
    o = get_or_make(base, 'overTOP', nombre, x, y)
    enchufar_en_orden(o, [arriba, abajo])
    bien = [setmenu(o, ['size', 'outputresolution'], ['input2', 'in2'], None),
            setmenu(o, ['prefit'], ['nativeres', 'native'], None),
            setmenu(o, ['justifyh'], ['left'], None),
            setmenu(o, ['justifyv'], ['bottom'], None)]
    setmenu(o, ['tunit'], ['pixels'], None)
    if tx_expr:
        setexpr(o, 'tx', tx_expr)
    else:
        setp(o, 'tx', tx)
    setp(o, 'ty', MARGEN)
    return o, all(bien)


rot = base.op('con_rotulo') or base.op('render')
c1, b1 = encima('con_radar_plano', plano, rot, X0 + 440, Y0 + 160)
c2, b2 = encima('con_radar_prof', prof, c1, X0 + 440, Y0 + 300, tx_expr='%d + %s' % (MARGEN + HUECO, TAM % 0))
c3, b3 = encima('con_radar', texto, c2, X0 + 440, Y0 + 440, tx=0)
if not (b1 and b2 and b3):
    info('con_radar: no pude fijar el tamano o la esquina de algun Over TOP (Size = Input 2, Pre-Fit = Native, '
         'abajo a la izquierda)')
si = get_or_make(base, 'switchTOP', 'radar_si', X0 + 660, Y0 + 160)
enchufar_en_orden(si, [rot, c3])
setexpr(si, 'index', '1 if parent().par.Radarcamara else 0')
modo = base.op('modo')
if modo is not None:
    try:
        modo.inputConnectors[0].disconnect()
    except Exception:
        pass
    connect(modo, si, 0)
    ok('radar: radar_plano, radar_profundidad y radar_texto encima de %s (con_radar) -> radar_si -> modo -> salida: '
       'se ve con la leyenda (no con Modoactuacion)' % rot.name)
else:
    salida = base.op('salida')
    if salida is not None:
        try:
            salida.inputConnectors[0].disconnect()
        except Exception:
            pass
        connect(salida, si, 0)
    info('radar: no esta modo (fase 10): radar_si va directo a salida')

cols, filas = m.rejilla_sala(m.cfg())
fw, fh = m.radar_huella(m.cfg())
ok('radar: suelo cubierto %g x %g m (%d x %d casillas); la camara, a %g m, ve %.1f x %.1f m'
   % (m.cfg()['ancho_sala'], m.cfg()['fondo_sala'], cols, filas, float(base.par.Alturacamara.eval()), fw, fh))
for bien, linea in m.radar_diagnostico():
    print('  %s %s' % ({True: 'OK ', False: '!! ', None: '   '}[bien], linea))

print_report()


# -----------------------------------------------------------------------------
# AUTOPRUEBA
# -----------------------------------------------------------------------------

PARS = ('Fuente', 'Sensor', 'Anchosala', 'Fondosala', 'Tamcasilla', 'Alturacamara', 'Radarcamara', 'Simcasilla')


def prueba(t):
    m = t.m
    guarda = {}
    for nm in PARS:
        try:
            guarda[nm] = getattr(base.par, nm).eval()
        except Exception:
            pass
    tb = base.op('sala_personas')
    filas0 = [[c_.val for c_ in tb.row(r)] for r in range(tb.numRows)]
    try:
        _prueba(t, m, tb)
    finally:
        for nm, v in guarda.items():
            try:
                getattr(base.par, nm).val = v
            except Exception:
                pass
        tb.clear()
        for f in filas0:
            tb.appendRow(f)
        m.sala_reset()


def _prueba(t, m, tb):
    np = m._np()
    reloj = [absTime.seconds + 300.0]

    def imagenes(n):
        W, c = m.world(), m.cfg()
        for _ in range(n):
            reloj[0] += 1.0 / m.CAM_FPS
            m._SALA['t_img'] = -99.0
            m.sala_tick(W, c, reloj[0])
        return W, c

    base.par.Fuente = 'simulada'
    base.par.Radarcamara = True
    m.sala_reset()
    tb.clear()
    tb.appendRow(list(m.SALA_COLS))
    W, c = imagenes(3)
    cols, filas = m.rejilla_sala(c)
    img = m.radar_imagen(c)
    t.check('la planta: %d x %d px (la imagen de alturas por un entero), RGBA' % (m.radar_tam(0), m.radar_tam(1)),
            img is not None and img.shape == (m.radar_tam(1), m.radar_tam(0), 4)
            and img.shape[1] == cols * m.PX_CASILLA * max(1, m.RADAR_ANCHO // (cols * m.PX_CASILLA)),
            None if img is None else str(img.shape))
    txt = m.radar_texto()
    t.check('el texto dice que con Fuente = simulada no mira la camara', '!! Fuente = simulada' in txt, txt[:200])

    # una persona: su anillo en la planta, en su sitio, y la linea de personas con su casilla y su celda
    k = 2 * cols + 3
    base.par.Simcasilla = k
    m.on_pulse('Simponer')
    W, c = imagenes(4)
    ps = m.personas_en_sala()
    img = m.radar_imagen(c)
    x, y = m.casilla_xy(c, k)
    s = m.radar_tam(0) / float(c['ancho_sala'])
    hay_anillo = False
    if ps and img is not None:
        col = np.array(m.RADAR_COLORES[int(ps[0]['id']) % len(m.RADAR_COLORES)], dtype=np.float32)
        cy, cx = int(ps[0]['y'] * s), int(ps[0]['x'] * s)
        trozo = img[max(0, cy - 12):cy + 13, max(0, cx - 12):cx + 13, :3]
        hay_anillo = bool((np.abs(trozo - col).sum(axis=-1) < 1e-3).any())
    ambar = img is not None and bool(((img[..., 0] > 0.5) & (img[..., 2] < 0.3)).any())
    txt = m.radar_texto()
    t.check('una persona en la casilla %d: su anillo en la planta (%.1f, %.1f m), el ambar de su cuerpo y la linea '
            '"personas 1 ... casilla %d -> celda"' % (k, x, y, k),
            len(ps) == 1 and hay_anillo and ambar and 'personas 1' in txt and 'casilla %d -> celda' % k in txt,
            '%d personas, anillo %s, ambar %s; %s' % (len(ps), hay_anillo, ambar, txt.splitlines()[-2:]))

    # la baliza: con la sala de fabrica (5,4 x 4,5) y la camara a 3 m no lo ve todo: rayado y aviso
    base.par.Sensor = 'kinect'
    base.par.Alturacamara = 3.0
    base.par.Anchosala, base.par.Fondosala = 5.4, 4.5
    c = m.cfg()
    fw, fh = m.radar_huella(c)
    img = m.radar_imagen(c)
    esquina = img[img.shape[0] // 2, 1, :3] if img is not None else None
    t.check('la Kinect a 3 m ve %.1f x %.1f m (unos 4,2 x 3,5): el borde de la sala sale rayado y el texto avisa'
            % (fw, fh), abs(fw - 4.25) < 0.05 and abs(fh - 3.46) < 0.05 and esquina is not None
            and float(esquina[0]) > 0.4 and 'lo rayado no lo ve' in m.radar_texto(), str(esquina))
    base.par.Anchosala, base.par.Fondosala = 4.0, 3.0
    t.check('con un suelo de 4 x 3 m cabe: la vision sale OK', 'OK vision a 3.0 m' in m.radar_texto())

    # Fuente = camara sin aparato: el texto lo dice y la planta lleva la cruz roja
    base.par.Fuente = 'camara'
    m.sala_reset()
    W, c = imagenes(2)
    txt = m.radar_texto()
    hay, _ = m.camara_encontrada(c)
    img = m.radar_imagen(c)
    cruz = img is not None and bool((np.abs(img[..., :3] - np.array((1.0, 0.2, 0.2))).sum(axis=-1) < 1e-3).any())
    if hay:
        t.check('Fuente = camara con aparato: OK aparato', 'OK aparato' in txt, txt[:300])
    else:
        t.check('Fuente = camara sin aparato: "!! aparato", "!! alturas: sin imagen" y la cruz roja en la planta',
                'OK Fuente = camara' in txt and '!! aparato' in txt and '!! alturas: sin imagen' in txt and cruz,
                txt[:400])

    # con la sala separada (fase 44): si el enlace toma el publico, el radar dice que es ella
    e = base.op('enlace_sala')
    if e is not None:
        E = e.module
        E.tomar_publico()
        try:
            txt = m.radar_texto()
        finally:
            E.soltar_publico('prueba del radar')
        t.check('la sala virtual toma la Fuente por el enlace: el radar dice que apagues Publicosala',
                '!! Fuente = simulada' in txt and 'Publicosala' in txt, txt[:300])

    # Radarcamara apagado: sin texto y radar_si en la entrada 0 (con_rotulo)
    base.par.Radarcamara = False
    t.check('Radarcamara apagado: sin texto y radar_si deja pasar con_rotulo',
            m.radar_texto() == '' and int(float(base.op('radar_si').par.index.eval())) == 0)
    base.par.Radarcamara = True
    modo = base.op('modo')
    cadena = modo is None or (modo.inputs and modo.inputs[0].name == 'radar_si')
    t.check('operadores: radar_plano, radar_profundidad, radar_texto, con_radar y radar_si en modo',
            all(base.op(n_) is not None for n_ in ('radar_plano', 'radar_profundidad', 'radar_texto', 'con_radar',
                                                   'radar_si')) and cadena)


run_test(base, prueba)
print('  Ahora: el radar sale abajo a la izquierda de la salida (con la leyenda). Con la Kinect:')
print('  Fuente = Camara, Sensor = Kinect v2, la sala vacia y Capturarfondo; luego entra tu.')
print('=' * 66)
