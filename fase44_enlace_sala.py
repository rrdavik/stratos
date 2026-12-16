"""
=============================================================================
ESTRATOS - FASE 44: EL ENLACE CON LA SALA VIRTUAL
=============================================================================
Requiere la fase 43. Es el lado de FASE1 del requerimiento «La sala virtual en
su propio proyecto»: FASE1 deja de buscar /project1/SALA y habla con la sala
virtual SOLO por los canales del contrato (contrato_sala.py), los mismos que
el hardware de verdad. Desde el paso M4 la sala esta en su propio proyecto
(Sala.toe, sala_virtual.py) o en otra maquina; con la sala cerrada, FASE1
sigue como siempre y su leyenda dice SALA  sin enlace.

QUE MONTA (M1)
--------------
  contrato_sala  Text DAT con contrato_sala.py (lo comparten FASE1 y la sala)
  enlace_sala    Text DAT con enlace_sala.py: el latido, lo que llega y la leyenda
  osc_sala_in    OSC In DAT en Puertofase1 (7400): latidos de la sala (y en M2 y
                 M3, sus personas y sus ordenes); osc_sala_cb lo pasa al modulo
  osc_sala_out   OSC Out DAT a Hostsala:Puertosala (127.0.0.1:7401): el latido
  latido_enlace  Execute DAT: un latido cada 0,5 s (H) y vigila el enlace
  spout_sala     Syphon Spout Out TOP (Spoutsala, «Estratos FASE1»): la imagen
                 de FASE1, con el titulo de la ronda (con_titulo_juego) (V)
  dmx_sala       DMX Out CHOP, Art-Net a Hostsala, universo Universosala: lo
                 mismo que dmx_out (la fase 23), para los focos virtuales (L).
                 Asi la sala recibe la luz aunque dmx_out vaya por USB Pro.

QUE MONTA (M2: la sala hace de camara y de microfono)
-----------------------------------------------------
  P  personas    llegan por osc_sala_in: enlace_sala las pone en sala_personas,
                 en el suelo de FASE1, con Fuente = simulada (con Publicosala)
  A  oido        (v5, contrato v4) las 16 bandas de cada bloque del microfono de
                 la sala, por osc_sala_in. Con Oirsala y bloques que llegan,
                 Fuentemic = chop y Chopmic = sala virtual (A): el motor hace con
                 ellas el flujo, el onset y la erosion. Sin Touch In (v4 y antes:
                 audio_sala_in, ~50 ms por fotograma; la v5 lo borra)
  Lo de antes (Fuente y su tabla, Fuentemic y Chopmic) se guarda en el storage
  de FASE1 y vuelve solo al perder el enlace (en 2 s), al apagar Publicosala u
  Oirsala o cuando la sala deja de mandar. Relanzar la fase 44 tambien lo
  devuelve (y la sala lo vuelve a tomar en cuanto manda).

QUE LIMPIA (v3: M4 y M5, la sala en su propio proyecto)
--------------------------------------------------------
  Lo que una sala montada en este proyecto (sala_virtual v48 o antes) dejo en
  FASE1: out_render (el Out TOP de su imagen), Chopmic apuntando a su
  audio_mic (FASE1 vuelve a su microfono), lo que guardaba al alimentar
  (pub_guardado: Fuente y sala_personas) y su demo si la jugaba ella (sala v31
  o antes). Y esa sala se queda PARADA: Activa apagada, su latido, sus botones
  y sus operadores de red inactivos y sin cocinar. No se borra (lleva tu tabla
  de equipos): copiala (Ctrl+C), pegala en /project1 de Sala.toe, lanza alli
  sala_virtual.py y despues borrala de aqui. Ver docs/MONTAJE_SALA_SEPARADA.md.

PAGINA Salavirtual
------------------
  Enlacesala (encendido), Hostsala, Puertofase1, Puertosala, Spoutsala,
  Universosala, Publicosala y Oirsala (encendidos). La leyenda:
  SALA  enlazada con la sala (contrato v2)   latencia n ms ...   FASE1 ve y
  oye: 5 personas, su microfono   o SALA  sin enlace.

LA PRUEBA DEL ENLACE
--------------------
  La autoprueba de aqui prueba lo de este lado sin esperar a la red (el
  contrato, los operadores y un latido de la sala de mentira). Con la sala en
  marcha (en Sala.toe), pruebas/probar_enlace.py comprueba canal a canal que
  llega y cuanto tarda.

COMO USARLO
-----------
    exec(open('src/fase44_enlace_sala.py').read())
  y despues la sala: sala_virtual.py en su propio proyecto, Sala.toe.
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

VERSION = 'fase44 v6  (motor v178: la prueba de P mide el suelo ya con Fuente = simulada; v5: A en bandas por OSC, sin Touch In; v4: la direccion del OSC Out es address en TD; v3: M4 y M5: la sala en Sala.toe; FASE1 limpia lo que una sala de antes le dejo y la para)'
banner(VERSION)

base = require_base(44)
motor = install_core(base, CARPETA, 44)
m = motor.module

# -----------------------------------------------------------------------------
# EL CONTRATO Y EL MODULO DEL ENLACE
# -----------------------------------------------------------------------------

X0, Y0 = -1320, -900

dat_k = get_or_make(base, 'textDAT', 'contrato_sala', X0, Y0)
src = read_text(CARPETA, 'contrato_sala.py')
if dat_k.text != src:
    dat_k.text = src
try:
    K = dat_k.module
    ok('contrato_sala: %s; FASE1 escucha en %d, la sala en %d' % (K.CONTRATO, K.PUERTO_FASE1, K.PUERTO_SALA))
except Exception as e:
    raise RuntimeError('contrato_sala.py no compila: %s' % e)

dat_e = get_or_make(base, 'textDAT', 'enlace_sala', X0, Y0 - 100)
src = read_text(CARPETA, 'enlace_sala.py')
if dat_e.text != src:
    dat_e.text = src
try:
    E = dat_e.module
    E.reiniciar()
    ok('enlace_sala: %s' % E.ENLACE_VERSION)
except Exception as e:
    raise RuntimeError('enlace_sala.py no compila: %s' % e)

# -----------------------------------------------------------------------------
# PARAMETROS (pagina Salavirtual)
# -----------------------------------------------------------------------------

page = get_page(base, 'Salavirtual')
add_par(base, page, 'toggle', 'Enlacesala', 'Enlace con la sala virtual (latido, imagen y luz)', True)
add_par(base, page, 'str', 'Hostsala', 'Sala virtual: maquina (127.0.0.1, la misma)', K.HOST_SALA)
add_par(base, page, 'int', 'Puertofase1', 'Sala virtual: puerto OSC de FASE1 (lo que llega de la sala)',
        K.PUERTO_FASE1, 1, 65535, clamp=True)
add_par(base, page, 'int', 'Puertosala', 'Sala virtual: puerto OSC de la sala (lo que le manda FASE1)',
        K.PUERTO_SALA, 1, 65535, clamp=True)
add_par(base, page, 'str', 'Spoutsala', 'Sala virtual: nombre del Spout de la imagen', K.SPOUT)
add_par(base, page, 'int', 'Universosala', 'Sala virtual: universo Art-Net de la luz', K.UNIVERSO, 0, 255,
        clamp=True)
add_par(base, page, 'int', 'Puertoaudio', 'Sala virtual: puerto Touch del microfono (sin uso desde el contrato v4)',
        K.PUERTO_AUDIO,
        1, 65535, clamp=True)
add_par(base, page, 'toggle', 'Publicosala', 'FASE1 ve al publico de la sala (Fuente = simulada mientras llega)', True)
add_par(base, page, 'toggle', 'Oirsala', 'FASE1 oye el microfono de la sala (Fuentemic = chop mientras llega)', True)
ok('pagina Salavirtual: Enlacesala, Hostsala %s, Puertofase1 %d, Puertosala %d, Spoutsala «%s», Universosala %d, '
   'Publicosala y Oirsala' % (K.HOST_SALA, K.PUERTO_FASE1, K.PUERTO_SALA, K.SPOUT, K.UNIVERSO))

# -----------------------------------------------------------------------------
# OPERADORES
# -----------------------------------------------------------------------------

OSC_CB = r'''# osc_sala_cb (fase 44): lo que llega de la sala virtual por OSC, al modulo enlace_sala.
def onReceiveOSC(dat, rowIndex, message, byteData, timeStamp, address, args, peer):
    parent().op('enlace_sala').module.recibir(address, args)
    return
'''

LATIDO_ENLACE = r'''# latido_enlace (fase 44): el latido a la sala virtual y la vigilancia del enlace.
def onFrameStart(frame):
    parent().op('enlace_sala').module.tick(frame)
    return
'''

cb = get_or_make(base, 'textDAT', 'osc_sala_cb', X0 + 220, Y0)
cb.text = OSC_CB
osc_in = get_or_make(base, 'oscinDAT', 'osc_sala_in', X0 + 440, Y0)
bien_in = [setexpr(osc_in, 'port', 'parent().par.Puertofase1'),
           bool(setp_any(osc_in, ['callbacks', 'callbackdat'], 'osc_sala_cb')),
           bool(setexpr(osc_in, 'active', 'bool(parent().par.Enlacesala)'))]
setmenu(osc_in, ['protocol'], ['udp'], None)
setp_any(osc_in, ['maxlines'], 20)             # que la tabla no crezca: lo guarda el modulo
setp_any(osc_in, ['clamp'], True)
if all(bien_in):
    ok('osc_sala_in: OSC In en Puertofase1 (%d); osc_sala_cb lo pasa a enlace_sala' % K.PUERTO_FASE1)
else:
    info('osc_sala_in: revisa a mano Network Port = Puertofase1, Callbacks DAT = osc_sala_cb y Active')

osc_out = get_or_make(base, 'oscoutDAT', 'osc_sala_out', X0 + 440, Y0 - 100)
bien_out = [any(setexpr(osc_out, nm, 'parent().par.Hostsala') for nm in ('address', 'netaddress')),  # v4: en TD es address
            setexpr(osc_out, 'port', 'parent().par.Puertosala'),
            setexpr(osc_out, 'active', 'bool(parent().par.Enlacesala)')]
setmenu(osc_out, ['protocol'], ['udp'], None)
if all(bien_out):
    ok('osc_sala_out: OSC Out a Hostsala:Puertosala (%s:%d)' % (K.HOST_SALA, K.PUERTO_SALA))
else:
    info('osc_sala_out: revisa a mano Network Address = Hostsala, Network Port = Puertosala y Active')

lat = get_or_make(base, 'executeDAT', 'latido_enlace', X0 + 220, Y0 - 100)
lat.text = LATIDO_ENLACE
setp(lat, 'active', True)
setp_any(lat, ['framestart', 'onframestart'], True)
ok('latido_enlace: un latido a la sala cada %g s; sin el suyo en %g s, SALA  sin enlace'
   % (K.LATIDO_CADA, K.SIN_ENLACE))

# V: la imagen de FASE1 por Spout (la misma que out_render: el render con el titulo de la ronda)
imagen = base.op('con_titulo_juego') or base.op('render')
try:
    spout = get_or_make(base, 'syphonspoutoutTOP', 'spout_sala', X0 + 660, Y0)
except Exception as e:
    spout = None
    info('spout_sala: no pude crear el Syphon Spout Out TOP (%s); la sala no vera la imagen' % e)
if spout is not None:
    connect(spout, imagen, 0)
    con_nombre = setexpr(spout, 'sendername', 'parent().par.Spoutsala')
    setexpr(spout, 'active', 'bool(parent().par.Enlacesala)')
    if con_nombre and spout.inputs:
        ok('spout_sala: la imagen de FASE1 (%s) sale por Spout como «%s»' % (imagen.name, K.SPOUT))
    else:
        info('spout_sala: revisa a mano Sender Name = Spoutsala y su entrada (%s)' % imagen.name)

# L: la luz de la fase 23, tambien a la sala (Art-Net), aunque dmx_out vaya por USB Pro
vals = base.op('dmx_valores')
try:
    dmx_sala = get_or_make(base, 'dmxoutCHOP', 'dmx_sala', X0 + 660, Y0 - 100)
except Exception as e:
    dmx_sala = None
    info('dmx_sala: no pude crear el DMX Out CHOP (%s); la sala no tendra la luz de la fase 23' % e)
if dmx_sala is not None:
    if vals is not None:
        connect(dmx_sala, vals, 0)
    bien_dmx = [setmenu(dmx_sala, ['interface'], ['artnet'], None),
                any(setexpr(dmx_sala, nm, 'parent().par.Hostsala') for nm in ('netaddress', 'address')),
                setexpr(dmx_sala, 'universe', 'parent().par.Universosala'),
                setexpr(dmx_sala, 'active', 'bool(parent().par.Enlacesala)')]
    setp_any(dmx_sala, ['net'], 0)
    setp_any(dmx_sala, ['subnet'], 0)
    if all(bien_dmx) and vals is not None:
        ok('dmx_sala: dmx_valores por Art-Net a Hostsala, universo Universosala (%d): la luz de la fase 23 en '
           'los focos virtuales' % K.UNIVERSO)
    else:
        info('dmx_sala: revisa a mano Interface = Art-Net, Network Address = Hostsala, Universe = Universosala '
             'y que su entrada sea dmx_valores')

# A (v5, contrato v4): las bandas del microfono de la sala llegan por osc_sala_in (enlace_sala,
# recibir_a). Fuera el Touch In de antes: costaba ~50 ms por fotograma aun sin sala.
for nm in ('audio_sala_in', 'sala_audio', 'sala_audio_cb'):
    o_ = base.op(nm)
    if o_ is not None:
        try:
            o_.destroy()
            ok('%s: borrado (v5: el microfono de la sala llega en bandas por OSC, sin Touch In)' % nm)
        except Exception as e:
            info('%s: no pude borrarlo (%s); borralo a mano' % (nm, e))
ok('A: las bandas del microfono de la sala por osc_sala_in (%s); con Oirsala, FASE1 las oye' % K.DIR_A)

# lo que FASE1 tomo de la sala antes de relanzar, de vuelta: la sala lo vuelve a tomar en cuanto manda
try:
    if E.soltar_todo('relanzar la fase 44'):
        ok('lo que la sala le habia cambiado a FASE1 (Fuente, Fuentemic), devuelto; la sala lo retoma al mandar')
except Exception as e:
    info('no pude devolver lo de antes de la sala (%s)' % e)

# -----------------------------------------------------------------------------
# v3 (M4 y M5): LO QUE UNA SALA DE ANTES DEJO EN ESTE PROYECTO
# -----------------------------------------------------------------------------
# La sala va en su propio proyecto (Sala.toe). Una montada aqui con sala_virtual v48 o antes
# se queda parada (no se borra: lleva su tabla de equipos; se copia a Sala.toe) y FASE1
# recupera lo que esa sala le cambiaba. Despues de soltar_todo: lo que se devuelve ahi puede
# ser el Chopmic de una sala de antes.

TIPOS_PARAR = ('executeDAT', 'parameterexecuteDAT', 'chopexecuteDAT', 'datexecuteDAT', 'oscinDAT', 'oscoutDAT',
               'touchinCHOP', 'touchoutCHOP', 'dmxinCHOP', 'dmxoutCHOP', 'syphonspoutinTOP', 'syphonspoutoutTOP')


def salas_en(raiz):
    """Las salas montadas en raiz: un COMP con sala_motor dentro (SALA o una copia)."""
    out = []
    for o_ in raiz.children:
        try:
            if o_.isCOMP and o_.op('sala_motor') is not None:
                out.append(o_)
        except Exception:
            pass
    return out


def _de_una_sala(ruta):
    """Chopmic apunta a algo de una sala (su audio_mic), no de FASE1."""
    ruta = str(ruta or '').strip()
    if not ruta:
        return False
    try:
        o_ = base.op(ruta) or op(ruta)
    except Exception:
        o_ = None
    if o_ is None:
        return ruta.endswith('audio_mic')
    try:
        return o_.parent() is not None and o_.parent().op('sala_motor') is not None
    except Exception:
        return False


def parar_sala(s_):
    """La sala s_ se queda parada: Activa apagada, sus latidos, botones y operadores de red
    inactivos y sin cocinar. Guarda en su storage (parada_fase44) como estaba cada uno (su
    valor o su expresion), una sola vez: al copiarla a Sala.toe, sala_virtual.py lo devuelve.
    Devuelve cuantos operadores paro."""
    rec = s_.fetch('parada_fase44', None, search=False)
    if not isinstance(rec, dict):       # la primera vez (si no, ya estaba parada: lo de antes, intacto)
        rec = dict(activa=bool(s_.par.Activa.eval()) if has_par(s_, 'Activa') else None, ops={})
    if has_par(s_, 'Activa'):
        setp(s_, 'Activa', False)
    n = 0
    for x in s_.findChildren(depth=None):
        try:
            p_ = getattr(x.par, 'active', None) if x.OPType in TIPOS_PARAR else None
            if p_ is None:
                continue
            rel = x.path[len(s_.path) + 1:]
            if rel not in rec['ops']:
                modo = str(getattr(p_, 'mode', '')).upper()
                rec['ops'][rel] = dict(expr=str(p_.expr or '') if 'EXPR' in modo else '', val=bool(p_.eval()))
            if setp(x, 'active', False):
                n += 1
        except Exception:
            pass
    try:
        s_.allowCooking = False
    except Exception:
        pass
    s_.store('parada_fase44', rec)
    return n


def limpiar_sala_vieja(raiz=None):
    """Lo que una sala en este proyecto dejo en FASE1, devuelto, y esa sala, parada.
    Devuelve (lo que hizo, las salas paradas)."""
    raiz = op('/project1') if raiz is None else raiz
    hecho = []
    o_ = base.op('out_render')          # sala_virtual v3 a v48: la imagen de FASE1 para una sala aqui
    if o_ is not None:
        o_.destroy()
        hecho.append('out_render quitado de FASE1 (la sala ve la imagen por Spout: spout_sala)')
    if has_par(base, 'Chopmic') and _de_una_sala(base.par.Chopmic.eval()):
        base.par.Chopmic = ''
        if has_par(base, 'Fuentemic'):
            base.par.Fuentemic = base.par.Fuentemic.default
        hecho.append('Chopmic apuntaba a una sala: FASE1 vuelve a su microfono (Fuentemic %s); el de la sala '
                     'le llega por el enlace (A)' % (base.par.Fuentemic.eval() if has_par(base, 'Fuentemic') else '?'))
    paradas = []
    for s_ in salas_en(raiz):
        try:                            # sala v31 o antes: su director, con la demo en marcha
            vm = s_.op('sala_motor').module
            if hasattr(vm, 'salir') and not hasattr(vm, 'recibir_e') and vm._guardado() is not None:
                vm.salir(vm.fase1())
                hecho.append('%s jugaba una demo: FASE1 vuelve a como estaba (ahora la juega FASE1: Demosala)'
                             % s_.path)
        except Exception as e:
            info('%s: no pude devolver FASE1 de su demo vieja (%s)' % (s_.path, e))
        try:                            # sala v30: lo que guardaba al alimentar a FASE1
            g = s_.fetch('pub_guardado', None, search=False)
            if g:
                if g.get('fuente') is not None and has_par(base, 'Fuente'):
                    base.par.Fuente = g['fuente']
                tb_ = base.op('sala_personas')
                if tb_ is not None and g.get('tabla') is not None:
                    tb_.clear()
                    for f_ in g['tabla']:
                        tb_.appendRow(f_)
                hecho.append('la Fuente (%s) y la tabla sala_personas de antes de %s, devueltas'
                             % (g.get('fuente'), s_.path))
            s_.unstore('pub_guardado')
        except Exception as e:
            info('%s: pub_guardado (%s)' % (s_.path, e))
        n = parar_sala(s_)
        paradas.append(s_.path)
        hecho.append('%s parada (Activa apagada, %d operadores inactivos, sin cocinar)' % (s_.path, n))
    return hecho, paradas


try:
    hecho_, paradas_ = limpiar_sala_vieja()
    for h_ in hecho_:
        ok(h_)
    for p_ in paradas_:
        info('SALA DE ANTES: %s esta en el proyecto de Estratos y se queda parada (no se borra: lleva tu tabla de '
             'equipos). La sala va en su propio proyecto: copiala (Ctrl+C), pegala en /project1 de Sala.toe, lanza '
             'alli sala_virtual.py y despues borrala de aqui. Ver docs/MONTAJE_SALA_SEPARADA.md' % p_)
    if not hecho_:
        ok('ningun resto de una sala en FASE1 (la sala va en Sala.toe)')
except Exception as e:
    info('no pude limpiar lo de una sala de antes (%s)' % e)

leeme(base, 44, """FASE 44 - EL ENLACE CON LA SALA VIRTUAL
  FASE1 habla con la sala virtual solo por el contrato (contrato_sala):
  H latido (osc_sala_in / osc_sala_out, latido_enlace), V imagen (spout_sala),
  L luz (dmx_sala, Art-Net), P personas (por OSC: Fuente = simulada con
  Publicosala), A oido (v5: las bandas del microfono, por OSC: Fuentemic = chop
  con Oirsala). Pagina Salavirtual. Sin la sala, en 2 s: SALA  sin enlace y FASE1
  con su Fuente y su microfono. v3: la sala va en Sala.toe; una de antes en
  este proyecto se queda parada (copiala a Sala.toe) y FASE1 recupera lo suyo.""")

print_report()


# -----------------------------------------------------------------------------
# AUTOPRUEBA
# -----------------------------------------------------------------------------

def prueba(t):
    m = t.m
    k = base.op('contrato_sala').module
    e = base.op('enlace_sala').module
    # 1. el contrato: el latido va y vuelve; la latencia sale de la ida y vuelta, sin relojes comunes
    a = k.latido('sala', 10.0, 600, 59.5, 100.0, 0.02, dict(V='1280x720', L='255,0'))
    h = k.leer_latido(a)
    enl = k.enlace_nuevo()
    volvio = k.enlace_latido(enl, h, 100.07)     # FASE1 lo mando en 100,00 y le contestan 0,02 s despues
    t.check('contrato: el latido va y vuelve (quien, version, eco, rx) y la latencia es la mitad de la ida y '
            'vuelta sin la espera del otro (25 ms)',
            h is not None and h['quien'] == 'sala' and h['version'] == k.CONTRATO_VERSION and volvio
            and h['rx'] == dict(V='1280x720', L='255,0') and abs(enl['latencia'] - 0.025) < 1e-6
            and k.enlace_vivo(enl, 101.0) and not k.enlace_vivo(enl, 100.07 + k.SIN_ENLACE + 0.1)
            and k.enlace_mira(enl, 103.0) == 'perdido' and k.enlace_mira(enl, 104.0) is None
            and k.leer_latido(['otro', 1, 0, 0, 0]) is None,
            '%s %s' % (h, enl))
    # 2. la luz: lo que la sala saca de los canales DMX es lo que calcula la fase 23
    W, c = m.world(), m.cfg()
    filas = m.dmx_filas()
    patch_fase1 = [[f[0], f[1], f[2]] for f in filas]
    patch_sala = [[f[0], f[1], f[2].replace('bano', 'foco')] for f in patch_fase1]
    bien_luz = True
    encendidos = 0
    detalle = []
    sim0 = float(base.par.Simbalance.eval()) if has_par(base, 'Simbalance') else None
    t0 = W.get('t') or 0.0
    try:
        for j, b in enumerate((0.3, 0.7, 1.2)):
            if sim0 is not None:
                base.par.Simbalance = b
            now = t0 + 5.0 * (j + 1)            # que el bano llegue a su estado
            cf = m.cfg()
            for q in range(20):                 # el bano persigue a su estado (0,25 s por paso)
                m.sala_luz_tick(W, cf, now - 5.0 + 0.25 * (q + 1))
            canales = [0] * 512
            for f, v in zip(filas, m.valores_dmx(W, cf, now, filas)):
                canales[f[0] - 1] = max(canales[f[0] - 1], v)
            r, g, b_, dim = m.bano_valor(W, cf, now)
            luz = k.luz_dmx(canales, k.leer_patch(patch_sala), 'foco1')
            cerca = all(abs(x - y) <= 1.0 / 255 + 1e-9 for x, y in zip(luz, (r, g, b_, dim)))
            bien_luz = bien_luz and cerca
            encendidos = encendidos + (1 if dim > 0.0 else 0)
            detalle.append('%.1f: fase23 %s sala %s' % (b, tuple(round(x, 3) for x in (r, g, b_, dim)),
                                                        tuple(round(x, 3) for x in luz)))
    finally:
        if sim0 is not None:
            base.par.Simbalance = sim0
    t.check('luz: el foco1 de la sala, con los canales DMX de la fase 23 (Simbalance 0,3 / 0,7 / 1,2), sale con '
            'el color y la intensidad del bano (+-1/255)', bien_luz and len(filas) > 0 and encendidos >= 2, ' | '.join(detalle))
    estrobo = k.luz_dmx([0] * 16 + [255], k.PATCH_DEFECTO, 'estrobo')
    rgb_dentro = k.luz_dmx([0, 0, 0, 0, 255, 128, 0], [[5, 'bano_r', 'foco2'], [6, 'bano_g', 'foco2']], 'foco2')
    t.check('luz: el estrobo, blanco con su canal; bano_r/g/b llevan la intensidad en el color; sin filas, apagado',
            estrobo == (1.0, 1.0, 1.0, 1.0) and abs(rgb_dentro[3] - 1.0) < 1e-9
            and abs(rgb_dentro[1] - 128 / 255.0) < 1e-6 and k.luz_dmx([255] * 20, [], 'foco1') == (0, 0, 0, 0)
            and k.estrobo_dmx([0] * 16 + [200], k.PATCH_DEFECTO) == 200.0,
            '%s %s' % (estrobo, rgb_dentro))
    # 3. los operadores
    oi, oo = base.op('osc_sala_in'), base.op('osc_sala_out')
    sp, dm = base.op('spout_sala'), base.op('dmx_sala')
    lat_ = base.op('latido_enlace')

    def ev(o, n):
        try:
            return getattr(o.par, n).eval()
        except Exception:
            return None
    def num(v):
        try:
            return int(float(v))
        except Exception:
            return None
    dir_oo = ev(oo, 'address') or ev(oo, 'netaddress')
    partes = [  # v4: cada parte por su nombre, con su valor si falla
        ('osc_sala_in', oi is not None, oi),
        ('osc_sala_in port = Puertofase1', num(ev(oi, 'port')) == int(base.par.Puertofase1.eval()), ev(oi, 'port')),
        ('osc_sala_in callbacks = osc_sala_cb', nombre_op(ev(oi, 'callbacks')) == 'osc_sala_cb', ev(oi, 'callbacks')),
        ('osc_sala_out', oo is not None, oo),
        ('osc_sala_out address = Hostsala', str(dir_oo) == str(base.par.Hostsala.eval()), dir_oo),
        ('osc_sala_out port = Puertosala', num(ev(oo, 'port')) == int(base.par.Puertosala.eval()), ev(oo, 'port')),
        ('latido_enlace activo', lat_ is not None and bool(ev(lat_, 'active')), ev(lat_, 'active')),
        ('spout_sala con entrada', sp is not None and bool(sp.inputs), sp),
        ('spout_sala sendername = Spoutsala', str(ev(sp, 'sendername')) == str(base.par.Spoutsala.eval()),
         ev(sp, 'sendername')),
        ('dmx_sala con dmx_valores', dm is not None and bool(dm.inputs) and dm.inputs[0].name == 'dmx_valores',
         dm.inputs[0].name if dm is not None and dm.inputs else None),
        ('dmx_sala interface = artnet', str(ev(dm, 'interface')) == 'artnet', ev(dm, 'interface')),
        ('dmx_sala universe = Universosala', num(ev(dm, 'universe')) == int(base.par.Universosala.eval()),
         ev(dm, 'universe')),
    ]
    mal = ['%s (es %r)' % (n_, v_) for n_, b_, v_ in partes if not b_]
    t.check('operadores: osc_sala_in en Puertofase1 con osc_sala_cb, osc_sala_out a Hostsala:Puertosala, '
            'latido_enlace activo, spout_sala con la imagen y dmx_sala con dmx_valores (Art-Net, Universosala)',
            not mal, ('falla: ' + '; '.join(mal)) if mal else 'in %s out %s spout %s dmx %s' % (oi, oo, sp, dm))
    # 4. un latido de la sala de mentira, por el mismo camino que el de verdad (el DAT de callbacks)
    e.reiniciar()
    sin = e.texto()
    now = absTime.seconds
    falso = k.latido('sala', 5.0, 300, 60.0, -1.0, 0.0, dict(V='1280x720', L=k.resumen_dmx([255, 0, 0, 0, 200])))
    base.op('osc_sala_cb').module.onReceiveOSC(oi, 0, '', b'', now, k.DIR_H, falso, None)
    con = e.texto()
    vivo = e.vivo()
    e.reiniciar()                               # que la sala de verdad lo vuelva a abrir
    t.check('leyenda: sin latido, «SALA  sin enlace»; con uno de la sala (por osc_sala_cb), «enlazada» y lo que '
            'la sala recibe',
            sin.strip().startswith('SALA  sin enlace') and vivo and 'enlazada con la sala' in con
            and 'imagen 1280x720' in con and 'luz 2 canales' in con,
            '%s | %s' % (sin.strip(), con.strip()))
    lineas = m._legend()
    t.check('el motor pone la linea del enlace en su leyenda (nivel 44): SALA  sin enlace',
            '\n  SALA  sin enlace' in lineas, lineas[-300:])
    try:
        nada = op('/project1/SALA') is None
    except Exception:
        nada = True
    # 5. FASE1 no busca la sala: ni enlace_sala ni el contrato nombran /project1/SALA
    t.check('FASE1 no busca /project1/SALA: ni enlace_sala ni contrato_sala la nombran',
            '/project1/SALA' not in base.op('enlace_sala').text and '/project1/SALA' not in base.op('contrato_sala').text,
            'sala en este proyecto: %s' % ('no' if nada else 'si'))
    prueba_personas(t, m, k, e, oi)
    prueba_audio(t, m, k, e, oi)
    prueba_limpieza(t, m)


def prueba_limpieza(t, m):
    """v3 (M5): una sala de antes de mentira (en un COMP de prueba dentro de FASE1, que se
    borra): con su out_render en FASE1, Chopmic a su audio_mic, su pub_guardado, su latido y
    sus botones. limpiar_sala_vieja() le devuelve a FASE1 lo suyo y la deja parada."""
    if not has_par(base, 'Chopmic') or not has_par(base, 'Fuente') or base.op('sala_personas') is None:
        info('sin el microfono (fase 21) o sin la sala simulada (fase 22): no pruebo la limpieza')
        return
    tb = base.op('sala_personas')
    guarda = _guarda_pars(('Fuente', 'Fuentemic', 'Chopmic'))
    tabla0 = _tabla(tb)
    raiz = None
    try:
        vieja_ = base.op('prueba_sala_vieja')
        if vieja_ is not None:
            vieja_.destroy()
        raiz = mk(base, 'baseCOMP', 'prueba_sala_vieja', X0, Y0 - 500)
        s_ = mk(raiz, 'baseCOMP', 'SALA', 0, 0)
        add_par(s_, get_page(s_, 'Sala'), 'toggle', 'Activa', 'Sala activa', True)
        mk(s_, 'textDAT', 'sala_motor', 0, 0).text = "SALA_VERSION = 'sala v30'\n"
        lat = mk(s_, 'executeDAT', 'latido_sala', 0, -100)
        pul = mk(s_, 'parameterexecuteDAT', 'pulsos_sala', 0, -200)
        mic = mk(s_, 'constantCHOP', 'audio_mic', 0, -300)
        for x in (lat, pul):
            setp(x, 'active', True)
        s_.store('pub_guardado', dict(fuente='camara', tabla=[['x', 'y', 'altura'], ['1.0', '2.0', '1.70']]))
        mk(base, 'outTOP', 'out_render', X0, Y0 - 600)
        base.par.Fuentemic = 'chop'
        base.par.Chopmic = mic.path
        base.par.Fuente = 'simulada'
        hecho, paradas = limpiar_sala_vieja(raiz)
        tabla = _tabla(tb)
        t.check('v3 (M5): lo que una sala de antes dejo en FASE1, devuelto: sin out_render, Chopmic vacio y '
                'Fuentemic de fabrica, la Fuente y la tabla de su pub_guardado',
                base.op('out_render') is None and str(base.par.Chopmic.eval()) == ''
                and str(base.par.Fuentemic.eval()) == str(base.par.Fuentemic.default)
                and str(base.par.Fuente.eval()) == 'camara' and tabla == [['x', 'y', 'altura'], ['1.0', '2.0', '1.70']]
                and s_.fetch('pub_guardado', None, search=False) is None,
                '; '.join(hecho))
        t.check('v3 (M4): y esa sala, parada (no se borra): Activa apagada, su latido y sus botones inactivos',
                paradas == [s_.path] and not bool(s_.par.Activa.eval()) and not bool(lat.par.active.eval())
                and not bool(pul.par.active.eval()) and raiz.op('SALA') is not None
                and (s_.fetch('parada_fase44', None, search=False) or {}).get('ops', {}).get('latido_sala')
                == dict(expr='', val=True),
                'paradas %s' % paradas)
        limpiar_sala_vieja(raiz)        # otra vez (relanzar con la sala aun aqui): lo guardado, intacto
        rec = s_.fetch('parada_fase44', None, search=False) or {}
        t.check('v3 (M4): parada guarda como estaba (Activa, el latido y los botones activos) para que '
                'sala_virtual.py la ponga en marcha en Sala.toe; al pararla otra vez, lo guardado no cambia',
                rec.get('activa') is True and rec.get('ops', {}).get('pulsos_sala') == dict(expr='', val=True),
                '%s' % rec)
    finally:
        if raiz is not None:
            try:
                raiz.destroy()
            except Exception:
                pass
        if base.op('out_render') is not None:
            base.op('out_render').destroy()
        _devuelve_pars(guarda)
        tb.clear()
        for f in tabla0:
            tb.appendRow(f)


def _tabla(tb):
    return [[c.val for c in tb.row(r)] for r in range(tb.numRows)]


def _guarda_pars(nombres):
    return dict((nm, getattr(base.par, nm).eval()) for nm in nombres if has_par(base, nm))


def _devuelve_pars(g):
    for nm, v in g.items():
        try:
            getattr(base.par, nm).val = v
        except Exception:
            pass


def prueba_personas(t, m, k, e, oi):
    """v2: P, por el mismo camino que el de verdad (osc_sala_cb): la gente de la sala en
    sala_personas, en el suelo de FASE1, con Fuente = simulada; sin P en SIN_ENLACE s o
    con activo 0, FASE1 vuelve a su Fuente y a su tabla; con Publicosala apagado, nada."""
    tb = base.op('sala_personas')
    if tb is None or not has_par(base, 'Fuente') or not has_par(base, 'Publicosala'):
        info('sin la sala simulada de FASE1 (fase 22): no pruebo P')
        return
    guarda = _guarda_pars(('Fuente', 'Publicosala', 'Enlacesala'))
    e.soltar_todo()
    tabla0 = _tabla(tb)
    cb_ = base.op('osc_sala_cb').module

    def manda(t_, activo, gente):
        cb_.onReceiveOSC(oi, 0, '', b'', t_, k.DIR_P, k.personas_args(t_, activo, gente), None)

    def tick(t_):
        e._ENL['t_tx'] = t_                 # sin latidos de verdad a la sala con esta hora
        e.tick(now=t_)
    try:
        e.reiniciar()
        base.par.Publicosala = True
        base.par.Enlacesala = True
        base.par.Fuente = 'camara'
        fuente0 = str(base.par.Fuente.eval())
        now = absTime.seconds
        gente = [(0.0, 0.0, 1.7), (1.0, -0.5, 1.6)]
        manda(now, True, gente)
        c1 = m.cfg()        # v6: ya con Fuente = simulada (con la camara, Salaalcance cambia el suelo)
        quiero = [['%.3f' % (x + 0.5 * c1['ancho_sala']), '%.3f' % (z + 0.5 * c1['fondo_sala']), '%.2f' % h]
                  for x, z, h in gente]
        filas = _tabla(tb)[1:]
        si = str(base.par.Fuente.eval()) == 'simulada' and filas == quiero and 'fuente' in e.guardado()
        tick(now + 0.5 * k.SIN_ENLACE)
        sigue = str(base.par.Fuente.eval()) == 'simulada'
        rx = e.rx()
        tick(now + k.SIN_ENLACE + 0.5)
        vuelve = (str(base.par.Fuente.eval()) == fuente0 and _tabla(tb) == tabla0 and 'fuente' not in e.guardado())
        t.check('P: la gente de la sala (por osc_sala_cb) en sala_personas, en el suelo de FASE1 (x + Anchosala/2, '
                'z + Fondosala/2), con Fuente = simulada; sin P en %g s, FASE1 vuelve a su Fuente y a su tabla'
                % k.SIN_ENLACE,
                si and sigue and vuelve and rx.get('P') == 2 and rx.get('Pn') == 1,
                'filas %s (quiero %s), Fuente %s, rx %s' % (filas, quiero, base.par.Fuente.eval(), rx))
        manda(absTime.seconds, True, gente[:1])
        uno = str(base.par.Fuente.eval()) == 'simulada' and len(_tabla(tb)) == 2
        manda(absTime.seconds, False, [])
        no = str(base.par.Fuente.eval()) == fuente0 and _tabla(tb) == tabla0 and not e.guardado()
        base.par.Publicosala = False
        manda(absTime.seconds, True, gente)
        apagado = str(base.par.Fuente.eval()) == fuente0 and _tabla(tb) == tabla0
        t.check('P: con activo 0 FASE1 vuelve a su Fuente y a su tabla; con Publicosala apagado no la toma',
                uno and no and apagado, 'Fuente %s, guardado %s' % (base.par.Fuente.eval(), e.guardado()))
    finally:
        e.soltar_todo()
        _devuelve_pars(guarda)
        tb.clear()
        for f in tabla0:
            tb.appendRow(f)
        try:
            m.sala_reset(cuentas=False)
        except Exception:
            pass
        e.reiniciar()


def prueba_audio(t, m, k, e, oi):
    """v5 (contrato v4): A sin red: las bandas de un bloque llegan por osc_sala_cb; cada
    bloque una vez; con enlace, Oirsala y bloques, Fuentemic = chop y Chopmic = MIC_SALA y
    el motor las oye (una palmada da onset); al perder el enlace, el microfono de antes; con
    Oirsala apagado, nada. Y ya no estan audio_sala_in ni sala_audio."""
    if not has_par(base, 'Fuentemic') or not has_par(base, 'Oirsala') or not hasattr(k, 'DIR_A'):
        info('sin el microfono de FASE1 (fase 21) o contrato sin A por OSC: no pruebo A')
        return
    t.check('A: sin Touch In (audio_sala_in, sala_audio y sala_audio_cb borrados)',
            all(base.op(nm) is None for nm in ('audio_sala_in', 'sala_audio', 'sala_audio_cb')),
            ' '.join(nm for nm in ('audio_sala_in', 'sala_audio', 'sala_audio_cb') if base.op(nm) is not None))
    guarda = _guarda_pars(('Fuentemic', 'Chopmic', 'Oirsala', 'Enlacesala'))
    e.soltar_todo()
    cb_ = base.op('osc_sala_cb').module
    import math as _m
    rate, n = 44100.0, 735
    silencio = [0.0005 * _m.sin(i * 0.3) for i in range(n)]
    palmada = [(0.9 if (i * 7919) % 13 < 6 else -0.9) * _m.exp(-i / 120.0) for i in range(n)]

    try:
        np_ = m._np()
        ref = m.bandas_mic(np_.asarray(palmada), rate)
        mias = k.bandas(palmada, rate, np_)
        iguales = ref is not None and mias is not None and len(ref) == len(mias) == k.BANDAS == m.BANDAS_MIC \
            and max(abs(float(x) - float(y)) for x, y in zip(ref, mias)) < 1e-6
    except Exception as ex:
        iguales, ref, mias = False, repr(ex), None
    t.check('A: las bandas del contrato (las que manda la sala) son las del motor (bandas_mic)', iguales,
            'motor %s, contrato %s' % (ref, mias))

    def manda(t_, bloque, x):
        cb_.onReceiveOSC(oi, 0, '', b'', t_, k.DIR_A, k.a_args(bloque, t_, rate, n, k.bandas(x, rate)), None)

    def latido(t_):
        cb_.onReceiveOSC(oi, 0, '', b'', t_, k.DIR_H, k.latido('sala', 1.0, 60, 60.0, -1.0, 0.0, {}), None)

    def tick(t_):
        e._ENL['t_tx'] = t_
        e.tick(now=t_)
    try:
        e.reiniciar()
        base.par.Oirsala = True
        base.par.Enlacesala = True
        mic0 = (str(base.par.Fuentemic.eval()), str(base.par.Chopmic.eval()))
        now = absTime.seconds
        latido(now)
        for b in range(1, 9):
            manda(now, b, silencio)
        manda(now, 8, silencio)                 # repetido: no cuenta
        n_a, dup = e.rx().get('A', 0), e._ENL['dup']
        on0 = e._ENL.get('onsets', 0)
        res = e.recibir_a(k.a_args(9, now, rate, n, k.bandas(palmada, rate)), now)
        oye = res is not None and 'flujo' in res
        tick(now)
        toma = (str(base.par.Fuentemic.eval()) == 'chop' and str(base.par.Chopmic.eval()) == e.mic_sala()
                and n_a == 8 and dup >= 1)
        tick(now + k.SIN_ENLACE + 0.5)          # la sala calla: sin latido ni bloques
        suelta = (str(base.par.Fuentemic.eval()), str(base.par.Chopmic.eval())) == mic0 and not e.guardado()
        base.par.Oirsala = False
        latido(absTime.seconds)
        manda(absTime.seconds, 10, silencio)
        tick(absTime.seconds)
        apagado = (str(base.par.Fuentemic.eval()), str(base.par.Chopmic.eval())) == mic0
        t.check('A: las bandas por OSC, cada bloque una vez; con enlace y bloques, Fuentemic = chop y Chopmic = '
                'MIC_SALA y el motor las oye; al perder el enlace, el microfono de antes; con Oirsala apagado, nada',
                oye and toma and suelta and apagado,
                'oye %s (%s), toma %s (n_a %d, dup %d), suelta %s, Oirsala apagado %s (antes %s, ahora %s %s)'
                % (oye, res, toma, n_a, dup, suelta, apagado, mic0, base.par.Fuentemic.eval(),
                   base.par.Chopmic.eval()))
        try:
            umbral = float(m.cfg()['umbral_onset'])
        except Exception:
            umbral = None
        t.check('A: una palmada de la sala (en bandas) pasa Umbralonset en el motor (seria onset)',
                e._ENL.get('onsets', 0) > on0 or bool(res and res.get('onset'))
                or (umbral is not None and res is not None and res['flujo'] >= umbral),
                'res %s, Umbralonset %s' % (res, umbral))
    finally:
        e.soltar_todo()
        _devuelve_pars(guarda)
        e.reiniciar()


run_test(base, prueba)
print('  Ahora: la sala virtual (sala_virtual.py, aqui o en Sala.toe). La leyenda de FASE1 dice si hay enlace.')
print('  Con las dos en marcha, pruebas/probar_enlace.py comprueba canal a canal lo que llega y cuanto tarda.')
print('=' * 66)
