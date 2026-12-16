"""
=============================================================================
ESTRATOS - FASE 45: LAS DEMOS DE LA SALA, EN FASE1
=============================================================================
Requiere la fase 44. Es el paso M3 de «La sala virtual en su propio proyecto»:
el director de las demos (1 paseo, 2 probabilidad, 3 huella, 4 llena y 5
GENoZilla) se muda de la sala virtual a FASE1, donde estan los datos (el mundo,
el juego, los parametros). La sala solo dibuja lo que FASE1 le cuenta (E) y le
pide cosas (K), como lo haria una sala de verdad con su consola.

QUE MONTA
---------
  sala_comun  Text DAT con sala_comun.py: las personas, el microfono y el director
              de las demos. El mismo texto que carga la sala (su sala_comun)
  demo_sala   Text DAT con demo_sala.py: los ganchos del director en FASE1, E y K
  demo_tick   Execute DAT: cada fotograma, el director (demo_sala.demo_tick)
  PAGINA Salavirtual (grupo «Las demos de la sala»):
    Demosala         la demo (vacia por defecto): la eliges aqui o en la Demo de la sala
    Capitulosala     GENoZilla: el capitulo inicial (o el caso, desde la sala)
    Siguientesala    al caso siguiente (tambien Siguientecap en la sala)
    Buclesala        al acabar el ultimo caso, vuelve al primero (encendido)
    Guionsala        GENoZilla: el guion prepara FASE1 en cada capitulo (encendido)
    Siguecamarasala  la camara de FASE1 sigue a las celdas donde pasan las cosas

COMO VA
-------
  La demo juega en FASE1 aunque la sala este cerrada: su gente va directa a
  sala_personas, con Fuente = simulada (lo de antes vuelve al acabar). La sala la
  ve por E (osc_sala_out): unas 10 veces por segundo el estado (la demo, el caso,
  los titulos, el rotulo y la cabecera ya escritos) y los tramos de cada persona
  cuando cambian; la dibuja igual que antes y se pone en vista de demo. Desde la
  sala, Demo, Capitulo y Siguientecap llegan aqui por K (demo, caso, siguiente,
  salir), y la sala manda su geometria (K sala: medidas, Personas y equipos) para
  que la gente de la demo ande por ella. La palmada no es una orden: la oye FASE1
  por el microfono de la sala (A).

COMO USARLO
-----------
    exec(open('src/fase45_demo_sala.py').read())
  y despues la sala: sala_virtual.py en su propio proyecto, Sala.toe.

  v2 (M4): lo que FASE1 oye del microfono de la sala (el drone sin onsets, una
  palmada junto al micro con su onset) se prueba aqui, con el mismo sala_comun
  que la sala y el detector del motor: la sala ya no tiene el motor de FASE1.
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

VERSION = 'fase45 v8  (motor v178: con la sala en la pantalla, la camara de juego recentra cuando el monstruo llega al borde del suelo y, centrado, se queda quieta; v7: motor v167: en el juego, la camara recentra al monstruo del mal en la cara oscura y se queda quieta; la sala va con ella; v6: la camara persigue al monstruo del mal; v5: El grito no espera conchas; v4: Cebo y zanja trampa no espera: una concha mas y hasta el agua; v3: acaba la demo que hubiera en marcha al recargar; v2, M4: lo que FASE1 oye del microfono de la sala se prueba aqui; la sala, en Sala.toe)'
banner(VERSION)

base = require_base(45)
motor = install_core(base, CARPETA, 45)
m = motor.module

X0, Y0 = -1320, -1260

# -----------------------------------------------------------------------------
# LO COMUN CON LA SALA Y EL MODULO DE LAS DEMOS
# -----------------------------------------------------------------------------

import hashlib

comun_src = read_text(CARPETA, 'sala_comun.py')
dat_c = get_or_make(base, 'textDAT', 'sala_comun', X0, Y0)
if dat_c.text != comun_src:
    dat_c.text = comun_src
huella_comun = hashlib.sha1(comun_src.encode('utf-8')).hexdigest()[:12]

dat_d = get_or_make(base, 'textDAT', 'demo_sala', X0, Y0 - 100)
# la huella de sala_comun, al final: si cambia lo comun, el modulo se vuelve a compilar
src = read_text(CARPETA, 'demo_sala.py') + '\n# sala_comun %s\n' % huella_comun
if dat_d.text != src:
    dat_d.text = src
try:
    dm = dat_d.module
    dm.reiniciar()
    ok('demo_sala: %s; con %s' % (dm.DEMO_SALA_VERSION, dm.COMUN_VERSION))
except Exception as e:
    raise RuntimeError('demo_sala.py (o sala_comun.py) no compila: %s' % e)

# -----------------------------------------------------------------------------
# PARAMETROS (pagina Salavirtual)
# -----------------------------------------------------------------------------

page = get_page(base, 'Salavirtual')
add_par(base, page, 'menu', 'Demosala', 'Demo de la sala (la juega FASE1)', 'vacia', menu=dm.DEMOS,
        menu_labels=dm.DEMOS_ETIQUETAS)
add_par(base, page, 'menu', 'Capitulosala', 'Demo de la sala: GENoZilla, capitulo inicial', dm.CAP_NOMBRES[0],
        menu=dm.CAP_NOMBRES, menu_labels=dm.CAP_ETIQUETAS)
add_par(base, page, 'pulse', 'Siguientesala', 'Demo de la sala: saltar al caso siguiente')
add_par(base, page, 'toggle', 'Buclesala', 'Demo de la sala: al acabar el ultimo caso, volver al primero', True)
add_par(base, page, 'toggle', 'Guionsala', 'Demo de la sala: GENoZilla, el guion prepara FASE1 en cada capitulo',
        True)
add_par(base, page, 'toggle', 'Siguecamarasala', 'Demo de la sala: la camara de FASE1 sigue a las celdas', False)


def menu_al_dia(nombre, nombres, etiquetas):
    """Un menu que ya existia toma las opciones nuevas y conserva lo elegido."""
    try:
        p_ = getattr(base.par, nombre)
        if list(p_.menuNames) != list(nombres) or list(p_.menuLabels) != list(etiquetas):
            antes_ = str(p_.eval())
            p_.menuNames = list(nombres)
            p_.menuLabels = list(etiquetas)
            if antes_ in nombres:
                p_.val = antes_
            return True
    except Exception as e:
        info('%s: no pude poner sus opciones nuevas (%s)' % (nombre, e))
    return False


menu_al_dia('Demosala', dm.DEMOS, dm.DEMOS_ETIQUETAS)
menu_al_dia('Capitulosala', dm.CAP_NOMBRES, dm.CAP_ETIQUETAS)
ok('pagina Salavirtual: Demosala (%s), Capitulosala, Siguientesala, Buclesala, Guionsala y Siguecamarasala'
   % base.par.Demosala.eval())

# v3: una demo en marcha al recargar (o lo que guardo al entrar, con el modulo recien compilado):
# se acaba ya, como al elegir Demosala = vacia, y FASE1 vuelve a lo de antes de esa demo. Si no,
# la autoprueba devolveria al salir de su demo lo guardado por la de antes (Modojuego encendido...)
try:
    _gd = dm._guardado()
    if dm._GZ.get('activo') or _gd is not None:
        _eleg = str(base.par.Demosala.eval())
        base.par.Demosala = 'vacia'
        dm.salir(dm.Fase1(base))
        try:
            base.op('enlace_sala').module.demo_suelta()
        except Exception:
            pass
        dm.reiniciar()
        ok('habia una demo en marcha (%s): acabada; FASE1, como antes de ella (%s), y Demosala = vacia'
           % (_eleg, ', '.join('%s %s' % kv for kv in sorted(((_gd or {}).get('pars') or {}).items())
                               if kv[0] in ('Modojuego', 'Fuente', 'Partidalibre', 'Rondagenozilla')) or 'nada guardado'))
except Exception as e:
    info('no pude acabar la demo que habia en marcha (%s): pon Demosala = vacia y relanza' % e)

# -----------------------------------------------------------------------------
# EL DIRECTOR, CADA FOTOGRAMA
# -----------------------------------------------------------------------------

DEMO_TICK = r'''# demo_tick (fase 45): el director de las demos de la sala, cada fotograma (demo_sala).
def onFrameStart(frame):
    parent().op('demo_sala').module.demo_tick(frame)
    return
'''

dt_ = get_or_make(base, 'executeDAT', 'demo_tick', X0 + 220, Y0 - 100)
dt_.text = DEMO_TICK
setp(dt_, 'active', True)
setp_any(dt_, ['framestart', 'onframestart'], True)
ok('demo_tick: el director juega la demo elegida (Demosala) y se la cuenta a la sala por E (%g veces por '
   'segundo)' % (1.0 / dm.E_CADA))

leeme(base, 45, """FASE 45 - LAS DEMOS DE LA SALA, EN FASE1
  El director de las demos (paseo, probabilidad, huella, llena, GENoZilla)
  juega en FASE1 (sala_comun + demo_sala, demo_tick): Demosala, Capitulosala,
  Siguientesala, Buclesala, Guionsala y Siguecamarasala (pagina Salavirtual).
  Su gente va directa a sala_personas (Fuente = simulada mientras juega). La
  sala la dibuja con lo que FASE1 le cuenta por E y le pide cosas por K (demo,
  caso, siguiente, salir y su geometria).""")

print_report()


# -----------------------------------------------------------------------------
# AUTOPRUEBA
# -----------------------------------------------------------------------------

import math


def _guarda_pars(nombres):
    return dict((nm, getattr(base.par, nm).eval()) for nm in nombres if has_par(base, nm))


def _devuelve_pars(g):
    for nm, v in g.items():
        try:
            getattr(base.par, nm).val = v
        except Exception:
            pass


def _tabla(tb):
    return [[c.val for c in tb.row(r)] for r in range(tb.numRows)]


class _Salida(object):
    """Hace de osc_sala_out: guarda lo que se manda."""

    def __init__(self):
        self.msgs = []

    def sendOSC(self, direccion, args):
        self.msgs.append((direccion, list(args)))


def prueba(t):
    m = t.m
    k = base.op('contrato_sala').module
    e = base.op('enlace_sala').module
    dm = base.op('demo_sala').module
    guarda = _guarda_pars(('Demosala', 'Capitulosala', 'Buclesala', 'Guionsala', 'Siguecamarasala', 'Fuente',
                           'Publicosala', 'Enlacesala'))
    geo0, eq0 = dm._DS.get('geo'), dm._DS.get('eq')
    import copy
    # el estado de sala del motor (personas, densidad y los contadores del sorteo de la
    # presencia), como estaba: la prueba mueve gente y juega las demos, y el sorteo de lo que
    # venga despues no debe depender de ella
    sala1 = copy.deepcopy(dict(m._SALA))
    try:
        prueba_montaje(t, m, k, dm)
        prueba_e(t, m, k, dm)
        prueba_k(t, k, e, dm)
        prueba_publico(t, m, e, dm)
        prueba_genozilla(t, m, dm)
        prueba_demos(t, m, dm)
        prueba_oido(t, m, dm)
    finally:
        _devuelve_pars(guarda)
        dm._DS.update(geo=geo0, eq=eq0)
        e.soltar_todo()
        e.reiniciar()
        dm.reiniciar()
        m._SALA.clear()
        m._SALA.update(sala1)
        m.mic_reset()


def prueba_oido(t, m, dm):
    """v2 (M4): el sonido de la sala (sala_comun.bloque_audio, el mismo texto que la sala) por
    el detector de FASE1 (mic_bloque): el drone de los altavoces y el sub no da onsets; una
    palmada junto al micro da uno y llega con mas flujo que una al otro lado de la sala.
    Hasta la v48 de la sala lo probaba ella con el motor de FASE1 en su proyecto."""
    c = dict(dm.cfg(), volumen_drone=0.5)
    eq = dm.equipos_o_defecto(c)        # sin la sala abierta, los equipos de por defecto
    mic = next((e_['pos'] for e_ in eq if e_['tipo'] == 'micro'), None)
    if mic is None:
        t.check('v2: la sala tiene su micro (equipos)', False)
        return
    hx, hz = c['ancho'] / 2.0, c['fondo'] / 2.0
    R, n = dm.RATE, 735

    def flujos(evs, bloques=60, desde=0.0):
        m.mic_reset()
        W = m.new_world()
        cm = m.cfg()
        fl, ons = [], 0
        for k_ in range(bloques):
            ta = desde + k_ * n / float(R)
            x = dm.bloque_audio(c, eq, ta, n, R, [e_ for e_ in evs if ta - 0.5 <= e_[0] < ta + n / float(R)])
            r = m.mic_bloque(W, cm, x, R, 1000.0 + ta)
            fl.append(r['flujo'])
            ons += 1 if r['onset'] else 0
        return fl, ons
    try:
        _, solo_drone = flujos([], bloques=300)
        cerca = (mic[0] + 0.5, dm.BOCA, mic[2])
        lejos_p = (-hx + 0.8, dm.BOCA, -hz + 1.8)          # al otro lado, junto a la esfera
        fc, oc = flujos([(0.5, 'palmada', cerca, 1)])
        fl_, ol = flujos([(0.5, 'palmada', lejos_p, 1)])
    finally:
        m.mic_reset()
    t.check('v2 (M4): el microfono de la sala, en el detector de FASE1: el drone de los altavoces y el sub (5 s) no '
            'da onsets', solo_drone == 0, '%d onsets' % solo_drone)
    t.check('v2 (M4): una palmada junto al micro de la sala da un onset en FASE1 y llega con mas flujo que una al '
            'otro lado de la sala', oc == 1 and max(fc) > max(fl_),
            '%.2f cerca, %.2f lejos (%.1f m)' % (max(fc), max(fl_), dm.distancia(lejos_p, mic)))


def _sorteo_desde_cero(m):
    """Antes de cada demo simulada: el sorteo de la presencia desde su primera senal y el
    microfono sin historia. Lo que prende depende de cuantas senales lleva FASE1 (un
    proyecto que lleva horas no es uno recien montado): asi la prueba da siempre lo mismo."""
    m._SALA['senales'] = 0
    m.mic_reset()


def prueba_montaje(t, m, k, dm):
    dt_ = base.op('demo_tick')

    def ev(o, n):
        try:
            return getattr(o.par, n).eval()
        except Exception:
            return None
    t.check('sala_comun (el mismo texto que la sala) y demo_sala cargados; demo_tick activo cada fotograma',
            base.op('sala_comun') is not None and base.op('sala_comun').text == read_text(CARPETA, 'sala_comun.py')
            and dm.DEMO_SALA_VERSION.startswith('demo_sala') and dm.COMUN_VERSION.startswith('sala_comun')
            and dt_ is not None and bool(ev(dt_, 'active')) and 'demo_tick' in dt_.text,
            '%s / %s' % (dm.DEMO_SALA_VERSION, dm.COMUN_VERSION))
    t.check('Demosala vacia, Buclesala y Guionsala encendidos y Siguecamarasala apagado por defecto (las demos '
            'toman FASE1: se eligen a mano)',
            base.par.Demosala.default == 'vacia' and bool(base.par.Buclesala.default)
            and bool(base.par.Guionsala.default) and not base.par.Siguecamarasala.default
            and list(base.par.Demosala.menuNames) == list(dm.DEMOS)
            and list(base.par.Capitulosala.menuNames) == list(dm.CAP_NOMBRES),
            'Demosala %s' % base.par.Demosala.default)
    textos = dict((n_, (base.op(n_).text if base.op(n_) is not None else ''))
                  for n_ in ('motor', 'demo_sala', 'sala_comun', 'enlace_sala', 'contrato_sala'))
    t.check("FASE1 no busca la sala en el proyecto: ni el motor ni demo_sala, sala_comun, enlace_sala o "
            "contrato_sala tienen op('/project1/SALA'); el motor mira Demosala",
            all("op('/project1/SALA')" not in x for x in textos.values())
            and "op('/project1/FASE1')" not in textos['sala_comun'],
            ', '.join(n_ for n_, x in textos.items() if "op('/project1/SALA')" in x))
    antes = str(base.par.Demosala.eval())
    try:
        base.par.Demosala = 'genozilla'
        si = m.demo_genozilla()
        base.par.Demosala = 'paseo'
        no = m.demo_genozilla()
    finally:
        base.par.Demosala = antes
    t.check('motor v155: demo_genozilla() es Demosala = genozilla (antes, la Demo de la sala)', si and not no,
            '%s %s' % (si, no))
    lineas = m._legend()
    t.check('el motor pone la linea de las demos en su leyenda (nivel 45): DEMO  ninguna',
            '\n  DEMO  ninguna' in lineas, lineas[-300:])


def prueba_e(t, m, k, dm):
    """E sin red: lo que FASE1 manda a la sala (con una salida de mentira) y que la sala,
    con lo recibido y su reloj, pone a cada persona donde la tiene el director."""
    tr = [[0.0, 5.0, (1.0, 2.0), (1.0, 2.0), True, False], [5.0, 9.0, (1.0, 2.0), (1.0, 2.0), True, False],
          [9.0, 11.0, (1.0, 2.0), (3.0, 2.0), True, True], [11.0, 5000.0, (3.0, 2.0), (3.0, 2.0), True, False]]
    e_ = dm.tramos_a_e(tr)
    de = dm.tramos_de_e(e_, 100.0)
    t.check('E: los tramos de una persona, juntos los quietos seguidos en el mismo sitio, y el ultimo sin fin '
            '(t1 None) si dura mas de %g s; de vuelta, en el reloj de la sala' % dm.E_ABIERTO,
            len(e_) == 3 and e_[0][:2] == [0.0, 9.0] and e_[-1][1] is None and de[1][0] == 109.0
            and de[1][3] == (3.0, 2.0) and de[2][1] >= 111.0 + 3600.0 - 1e-6
            and len(dm.tramos_a_e([[float(j), j + 1.0, (float(j), 0.0), (j + 1.0, 0.0), True, True]
                                    for j in range(40)])) == dm.E_TRAMOS,
            '%s' % e_)
    sal = _Salida()
    now = absTime.seconds
    c0 = dm.cfg()
    dm._DS.update(t_e=None, clave_e=None)
    n0 = dm.mandar_e(c0, now, forzar=True, salida=sal)
    sin = k.leer_e(sal.msgs[0][1]) if sal.msgs else None
    t.check('E: sin demo, un estado (activo 0, la demo elegida y lo que oye el microfono) por %s' % k.DIR_E,
            n0 == 1 and sal.msgs[0][0] == k.DIR_E and sin is not None and sin[0] == 'estado'
            and not sin[1]['activo'] and sin[1]['elegida'] == str(base.par.Demosala.eval()),
            '%s' % (sin,))
    off = 1000.0

    def mira(cc):
        ev = dm.evitar_de(dm.equipos_o_defecto(cc))
        hasta = 20.0
        quiero = dm.personas(cc, hasta, ev)
        tit = (dm.alfa_titulo(hasta), dm.titulo_texto('nombre'))
        s2 = _Salida()
        dm._DS.update(t_e=None, t_todo=None, firmas={}, clave_e=None)
        n = dm.mandar_e(cc, hasta, forzar=True, salida=s2)
        pronto = dm.mandar_e(cc, hasta + 0.5 * dm.E_CADA, salida=s2)
        luego = dm.mandar_e(cc, hasta + dm.E_CADA, salida=s2)          # nadie ha cambiado: solo el estado
        dm._GZ['tramos'][0] = dm._GZ['tramos'].get(0, [])[:-1] + [[hasta, hasta + 50.0, (0.5, 0.5), (0.5, 0.5),
                                                                   True, False]]
        cambia = dm.mandar_e(cc, hasta + 1.5 * dm.E_CADA, salida=s2)   # la persona 0, ya (sin el estado)
        ultimo = k.leer_e(s2.msgs[-1][1])
        leidos = [k.leer_e(a) for _, a in s2.msgs[:n]]
        est = leidos[0][1] if leidos and leidos[0] else {}
        dm.espejo_estado(est, off)                       # lo que haria la sala con lo recibido
        for x in leidos[1:]:
            if x is not None and x[0] == 'gente':
                dm.espejo_gente(x[2], x[3], off)
        veo = dm.personas(cc, hasta + off, ev)
        tit2 = (dm.alfa_titulo(hasta + off), est.get('nombre'))
        return quiero, veo, n, pronto, luego, (cambia, ultimo), est, tit, tit2
    quiero, veo, n, pronto, luego, (cambia, ultimo), est, tit, tit2 = dm.ensayo(c0, 'paseo', 20.0, mira)
    cerca = len(quiero) == len(veo) and all(a[0] == b[0] and abs(a[1] - b[1]) < 1e-3 and abs(a[2] - b[2]) < 1e-3
                                            for a, b in zip(quiero, veo))
    npers = dm.n_personas(dict(c0, demo=dm.DEMOS.index('paseo')))
    t.check('E: con demo (paseo a los 20 s), el estado y los tramos de cada persona; con ellos y otro reloj (+%g s) '
            'la sala ve a cada persona donde la tiene el director, y el mismo titulo' % off,
            cerca and n == 1 + npers and est.get('activo') and est.get('demo') == 'paseo' and est.get('cap') == 0
            and tit2 == tit and len(quiero) > 0,
            '%d mensajes (%d personas), %d dentro; director %s, sala %s' % (n, npers, len(quiero), quiero[:2],
                                                                             veo[:2]))
    t.check('E: el estado cada %g s; los tramos de una persona solo cuando cambian, pero en ese mismo fotograma '
            '(todos cada %g s)' % (dm.E_CADA, dm.E_TODO),
            pronto == 0 and luego == 1 and cambia == 1 and ultimo is not None and ultimo[0] == 'gente'
            and ultimo[2] == 0 and ultimo[3][-1][2:4] == [0.5, 0.5],
            'antes de tiempo %d, sin cambios %d, con la persona 0 nueva %d (%s)' % (pronto, luego, cambia, ultimo))
    dm._DS.update(t_e=None, t_todo=None, firmas={}, clave_e=None)


def prueba_k(t, k, e, dm):
    """K por el mismo camino que la de verdad (osc_sala_cb -> enlace_sala -> demo_sala)."""
    oi = base.op('osc_sala_in')
    cb_ = base.op('osc_sala_cb').module
    e.reiniciar()
    geo0, eq0 = dm._DS.get('geo'), dm._DS.get('eq')
    try:
        _prueba_k(t, k, e, dm, oi, cb_)
    finally:
        dm._DS.update(geo=geo0, eq=eq0)     # la sala de antes (las demos de despues andan por ella)
        e.reiniciar()


def _prueba_k(t, k, e, dm, oi, cb_):

    def manda(*a):
        cb_.onReceiveOSC(oi, 0, '', b'', absTime.seconds, k.DIR_K, k.k_args(*a), None)
    manda('demo', 'huella')
    d1 = str(base.par.Demosala.eval())
    manda('caso', 'pisoton')
    c1 = str(base.par.Capitulosala.eval())
    manda('salir')
    d2 = str(base.par.Demosala.eval())
    manda('demo', 'no_existe')
    d3 = str(base.par.Demosala.eval())
    sig = dm.siguiente()
    geo = dict(ancho=10.0, fondo=7.0, alto=4.5, personas=12,
               equipos=[['esfera1', 'esfera', -4.0, 1.0, -2.5, 0, 0, 0, 1.0, '']])
    manda('sala', k.json_corto(geo))
    c = dm.cfg()
    eq = dm.equipos()
    t.check('K: demo, caso y salir (por osc_sala_cb) cambian Demosala y Capitulosala; una demo que no existe, no; '
            'siguiente sin demo no hace nada; enlace_sala las cuenta',
            d1 == 'huella' and c1 == 'pisoton' and d2 == 'vacia' and d3 == 'vacia' and not sig
            and e.rx().get('K') == 5,
            'demo %s, caso %s, salir %s, rx %s' % (d1, c1, d2, e.rx()))
    t.check('K sala: la gente de la demo anda por la sala de la sala (sus medidas, Personas y su tabla equipos)',
            c['ancho'] == 10.0 and c['fondo'] == 7.0 and c['personas'] == 12 and len(eq) == 1
            and eq[0]['tipo'] == 'esfera' and abs(eq[0]['x'] + 4.0) < 1e-9,
            '%s %s' % (dict((n_, c[n_]) for n_ in ('ancho', 'fondo', 'alto', 'personas')), eq))


def prueba_publico(t, m, e, dm):
    """La gente de la demo, directa a sala_personas (Fuente = simulada); al acabar, FASE1
    como estaba (aunque la sala este cerrada)."""
    tb = base.op('sala_personas')
    if tb is None or not has_par(base, 'Fuente'):
        info('sin la sala simulada de FASE1 (fase 22): no pruebo la gente de la demo')
        return
    e.soltar_todo()
    e.reiniciar()
    tabla0 = _tabla(tb)
    base.par.Fuente = 'camara'
    base.par.Publicosala = False            # la gente de la demo es de FASE1: no depende de Publicosala

    def mira(cc):
        ev = dm.evitar_de(dm.equipos_o_defecto(cc))
        now = absTime.seconds
        dm._DS.update(p_clave=None, t_p=None)
        gente = dm.mandar_publico(cc, 20.0, ev, now=now)
        filas = _tabla(tb)[1:]
        fuente = str(base.par.Fuente.eval())
        otra = dm.mandar_publico(cc, 20.0, ev, now=now + 0.1)           # la misma gente: no reescribe
        viva = e.demo_viva(now + 0.1)
        e._ENL['t_tx'] = now + 1.0
        e.tick(now=now + 1.0)                   # sin la sala: la demo sigue con su gente
        sigue = str(base.par.Fuente.eval()) == 'simulada'
        e.demo_suelta(now + 1.5)
        return gente, filas, fuente, otra, viva, sigue
    try:
        gente, filas, fuente, otra, viva, sigue = dm.ensayo(dm.cfg(), 'paseo', 20.0, mira)
        vuelve = str(base.par.Fuente.eval()) == 'camara' and _tabla(tb) == tabla0 and 'fuente' not in e.guardado()
    finally:
        e.soltar_todo()
        tb.clear()
        for f in tabla0:
            tb.appendRow(f)
        dm._DS.update(p_clave=None, t_p=None)
        e.reiniciar()
    t.check('la gente de la demo, directa a sala_personas con Fuente = simulada (sin la sala ni Publicosala); '
            'la misma gente no reescribe la tabla; al acabar la demo, FASE1 vuelve a su Fuente y a su tabla',
            gente and len(filas) == len(gente) and fuente == 'simulada' and otra is None and viva and sigue
            and vuelve,
            '%d personas, %d filas, Fuente %s, al acabar %s' % (len(gente or ()), len(filas), fuente,
                                                                base.par.Fuente.eval()))


# --- las demos en tiempo simulado (antes, en la autoprueba de la sala) ---------------

COMPRUEBA = ['marca de jugador en la celda de cada persona', 'ocupacion en las celdas con gente y una corona',
             'un brote del mal y el monstruo en forma grande', 'el brote crece y desborda a sus vecinas',
             'rescatado: geologia o arquitectura con su ocupacion', 'cae (acum 0) y la zanja queda fijada',
             'con agua se ahoga y aparece otro; con 3 conchas o mas, zanja seca', 'acorralado pierde acum; si alguien se va, se escapa',
             'el pisoton le baja acum de 8', 'petrificado', 'el grito abre un pozo en su celda y cae',
             'aturdido y un relampago', 'un resultado de ronda y la noche']


def evolucionar(m, conchas):
    """El mundo de FASE1 como si hubiera evolucionado hasta tener al menos 'conchas'
    losetas debajo de cada celda (lo que harian sus ciclos con el tiempo), con la misma
    superficie (_demo_conchas del motor). Solo para la autoprueba (que luego devuelve el
    mundo). Devuelve las conchas enterradas."""
    W = m.world()
    n = m._demo_conchas(W, dict(m.cfg(), presencia_activa=False), W.get('t') or 0.0, conchas, range(m.N))
    if n:
        for k_ in ('inst', 'tiles', 'frame'):
            m._CACHE[k_] = None
    return n


def evoluciona(F, demo, k, que):
    """Para simular_demo, que juega sin el giro del planeta ni sus ciclos: un caso que
    espera ve evolucionar la copia del mundo de la autoprueba como la veria en la sala
    (conchas nuevas debajo; celdas vacias que el giro trae bajo la sala)."""
    m = F.m
    if 'conchas' in que:
        evolucionar(m, len(m.world()['shells']) + 6)
        return
    W, c1 = F.W(), F.cfg()
    centro = m.celda_de_casilla(W, c1, m.demo_casilla(c1, 6.0, 4.0))
    lejos = m.celda_de_casilla(W, c1, m.demo_casilla(c1, 1.0, 7.0))
    celdas = [x for x in [centro, lejos] + list(m.NEIGH[centro] if centro is not None else ()) if x is not None]
    m._demo_despejar(W, dict(c1, presencia_activa=False), celdas)
    for k_ in ('inst', 'tiles', 'frame'):
        m._CACHE[k_] = None


def componer_mundo(m, minimo=12):
    """Si el mundo de FASE1 tiene menos de 'minimo' celdas ocupadas, siembra una de
    cada tres (ocupacion 1 a 6, las dos especies). Devuelve si lo hizo."""
    W = m.world()
    if m.occupied(W) >= minimo:
        return False
    c = dict(m.cfg(), presencia_activa=False)
    now = W.get('t') or 0.0
    for i in range(0, m.N, 3):
        for _ in range(1 + (i // 3) % 6):
            m.subir_escalon(W, c, m.GEO if i % 2 else m.ARQ, i, 100, now)
    W['dirty'] = True
    return True


def _cfg_demo(dm, demo, personas=None):
    """La configuracion de la demo para simular_demo, con Demosala = demo (lo que mira el
    motor, demo_genozilla)."""
    base.par.Demosala = demo
    c = dm.cfg()
    if personas is not None:
        c['personas'] = personas
    return c


def prueba_genozilla(t, m, dm):
    """La demo GENoZilla en tiempo simulado, capitulo a capitulo; al acabar, FASE1 como
    estaba."""
    import copy
    caps = dm.CAPITULOS
    t.check('GENoZilla: 13 capitulos (unos 3 min 50 s); en los de las armas, solo la suya',
            len(caps) == 13 and 220.0 <= sum(cp['dur'] for cp in caps) <= 240.0
            and all([a for a in dm.ARMAS if caps[k]['pars'].get(a)] == [dm.ARMAS[k - 7]] for k in range(7, 12))
            and not any(caps[k]['pars'].get(a) for k in list(range(7)) + [12] for a in dm.ARMAS),
            '%.0f s' % sum(cp['dur'] for cp in caps))
    base.par.Guionsala = True
    motor_ = base.op('motor')
    # la demo juega sobre el mundo de FASE1; si esta casi vacio (un proyecto recien montado),
    # uno compuesto para la prueba; y evolucionado hasta tener conchas para sus zanjas. Al
    # acabar, FASE1 vuelve a su mundo.
    Worig = copy.deepcopy(motor_.fetch('W', None))
    cambiado = False
    try:
        cambiado = componer_mundo(m)
        cambiado = evolucionar(m, 14) > 0 or cambiado
        _prueba_genozilla(t, m, dm, copy, caps, motor_)
    finally:
        base.par.Demosala = 'vacia'
        if cambiado:
            motor_.store('W', Worig)
            for k_ in ('inst', 'tiles', 'frame'):
                m._CACHE[k_] = None


def _prueba_genozilla(t, m, dm, copy, caps, motor_):
    W0 = copy.deepcopy(motor_.fetch('W', None))
    antes = dict((nm, getattr(base.par, nm).eval()) for nm in dm.ARMAS + ('Fuente', 'Modojuego', 'Tfila',
                                                                          'Barsperturn'))
    F = dm.Fase1(base)
    c = _cfg_demo(dm, 'genozilla')
    _sorteo_desde_cero(m)
    res = dm.simular_demo(c, F, evoluciona=evoluciona)
    for k, bien, que in res:
        t.check('GENoZilla %d %s: %s' % (k, caps[k]['nombre'], COMPRUEBA[k]), bien, que)
    t.check('GENoZilla: se juegan los 13 capitulos', len(res) == 13, '%d' % len(res))
    cons = list(dm._GZ.get('conservas') or [])
    t.check('cada capitulo empieza en el mundo de FASE1: sus celdas ocupadas (menos las que despeja) siguen con su '
            'ocupacion o mas',
            len(cons) == 13 and all(n > 0 and si >= 0.8 * n for _, si, n in cons),
            ' '.join('%d:%d/%d' % x for x in cons))
    base.par.Demosala = 'vacia'
    W1 = motor_.fetch('W', None)
    despues = dict((nm, getattr(base.par, nm).eval()) for nm in antes)
    tb = base.op('escenas')
    hueco = [r for r in range(tb.numRows) if tb[r, 0].val == dm.GZ_HUECO] if tb is not None else []
    t.check('al salir de la demo FASE1 queda como estaba: el mismo mundo (Guardarescena / Cargarescena en '
            'antes_demo), las armas, Fuente, Modojuego, Tfila y el giro',
            W1 == W0 and despues == antes and not hueco and dm._guardado() is None,
            '' if despues == antes else 'antes %s, despues %s' % (antes, despues))
    g = dict(dm._GZ)
    try:
        dm._GZ.update(activo=True, cap=5, demo='genozilla', t_titulo=100.0, t0=100.0 + dm.TITULO)
        alfas = [dm.alfa_titulo(100.0 + u) for u in (0.1, 1.0, 2.6, 3.0)]
        rot = dm.rotulo_texto(100.0 + dm.TITULO + 3.5, F)
        ante = dm.titulo_texto('ante')
    finally:
        dm._GZ.clear()
        dm._GZ.update(g)
    t.check('el titulo de cada capitulo: 2,8 s con fundido de entrada y de salida, y su antetitulo',
            0.0 < alfas[0] < 0.5 and alfas[1] == 1.0 and 0.0 < alfas[2] < 1.0 and alfas[3] == 0.0
            and ante == 'FORMA DE JUGAR 5 / 11', '%s  %s' % (['%.2f' % a for a in alfas], ante))
    t.check('el rotulo explica lo que pasa, con los tiempos de FASE1 (Tfila)',
            ('%g segundos' % base.par.Tfila.eval()) in rot, rot)


def prueba_demos(t, m, dm):
    """Las demos de secciones y casos en tiempo simulado, con FASE1 de verdad: cada caso
    hace lo que cuenta su rotulo; al salir, FASE1 como estaba. Y la camara que sigue a las
    celdas sin cambiar de altura."""
    import copy
    motor_ = base.op('motor')
    Worig = copy.deepcopy(motor_.fetch('W', None))
    cambiado = False
    try:
        cambiado = componer_mundo(m)
        _prueba_espera(t, m, dm)                # antes de evolucionar (con las conchas que haya)
        cambiado = evolucionar(m, 6) > 0 or cambiado
        _prueba_demos(t, m, dm, copy, motor_)
    finally:
        base.par.Demosala = 'vacia'
        if cambiado:
            motor_.store('W', Worig)
            for k_ in ('inst', 'tiles', 'frame'):
                m._CACHE[k_] = None
        m.foco_camara(None)
        m._CACHE.pop('foco_dir', None)


def _prueba_espera(t, m, dm):
    """Ninguna demo toca el giro; y un caso al que le falta algo del mundo espera, con el
    titulo que lo dice."""
    con_giro = [cp['nombre'] for sec in dm.SECCIONES.values() for cp in sec['casos'] if 'Barsperturn' in cp['pars']]
    t.check('ninguna demo cambia Barsperturn (el planeta gira con los parametros de FASE1) ni guarda el mundo para '
            'devolverlo',
            not con_giro and 'Barsperturn' not in dm.PARS_CAPITULO and not hasattr(dm, 'GIRO_DEMO')
            and not any('Barsperturn' in sec['pars'] for sec in dm.SECCIONES.values())
            and 'W' not in (dm._guardado() or {}),
            ', '.join(con_giro))
    F = dm.Fase1(base)
    c = dm.cfg()
    W, c1 = F.W(), dict(F.cfg(fresca=True), conchas_persona=1)
    lib = dm.casillas_libres(c, c1, m, dm.evitar_de(dm.equipos_o_defecto(c)))
    refs = dm.refs_caso('huella', 1, c1, F, W, lib)
    hay = m.losetas_bajo(W, refs['fila_celdas'])
    falta = dm.falta_caso('huella', 1, F, c1, W, refs)
    t.check('La fila cava pide 5 conchas debajo de la fila; sin ellas, espera (y no las entierra)',
            (falta is None) == (hay >= 5) and (falta is None or 'conchas' in falta)
            and m.losetas_bajo(F.W(), refs['fila_celdas']) == hay,
            'hay %d: %s' % (hay, falta or 'puede cavar'))
    # v4 (sala_comun v4, motor v161): Cebo y zanja trampa (GENoZilla, caso 5) no espera: al empezar,
    # el guion entierra una concha completa mas bajo todo el mundo (sumada a las que haya)
    r5 = m.demo_refs(W, c1, 5, lib) or {}
    falta5 = dm.falta_caso('genozilla', 5, F, c1, W, r5)
    import copy as _cp
    Wc = _cp.deepcopy(W)
    antes5 = [len(x) for x in Wc['cols']]
    occ5 = list(Wc['occ'])
    n5 = m._demo_enterrar(Wc, c1, 0.0, m.CEBO_CONCHAS)
    t.check('Cebo y zanja trampa no espera: el guion entierra %d concha completa mas bajo cada celda (sumada a '
            'las que haya) y la superficie sigue igual' % m.CEBO_CONCHAS,
            falta5 is None and n5 == m.CEBO_CONCHAS
            and all(len(x) == a + m.CEBO_CONCHAS for x, a in zip(Wc['cols'], antes5)) and Wc['occ'] == occ5,
            'falta %s, enterradas %s, conchas %s -> %s' % (falta5, n5, sorted(set(antes5))[:4],
                                                          sorted(set(len(x) for x in Wc['cols']))[:4]))
    r10 = m.demo_refs(W, c1, 10, lib) or {}
    falta10 = dm.falta_caso('genozilla', 10, F, c1, W, r10)
    t.check('El grito (GENoZilla, caso 10) no espera conchas: cava 2 y, si no las hay, encuentra el agua',
            falta10 is None, 'falta %s' % falta10)
    g = dict(dm._GZ)
    try:
        dm._GZ.update(activo=True, cap=1, demo='huella', t_titulo=100.0, t0=100.0 + dm.TITULO, cabecera=None,
                      espera=dict(cap=1, que='hacen falta 5 conchas debajo para que la fila cave (hay 2)',
                                  desde=100.0, revisa=102.0))
        txt = (dm.titulo_texto('nombre'), dm.titulo_texto('sub'), dm.alfa_titulo(130.0), dm.rotulo_texto(130.0),
               dm.cabecera_lineas(F))
    finally:
        dm._GZ.clear()
        dm._GZ.update(g)
    t.check('mientras espera, el titulo lo dice entero (Esperando que el mundo evolucione) para probar el caso y '
            'que le falta',
            txt[0] == 'Esperando que el mundo evolucione' and txt[1].startswith('para probar La fila cava: hacen falta')
            and txt[2] == 1.0 and txt[3] == '' and 'esperando que el mundo evolucione' in txt[4],
            ' | '.join(str(x) for x in txt).replace(chr(10), ' / '))


def _prueba_demos(t, m, dm, copy, motor_):
    F = dm.Fase1(base)
    nombres = sorted(set(dm.PARS_CAPITULO) | set(dm.PARS_SECCION))
    for demo in ('paseo', 'probabilidad', 'huella', 'llena'):
        W0 = copy.deepcopy(motor_.fetch('W', None))
        antes = dict((nm, F.par(nm)) for nm in nombres if F.par(nm) is not None)
        c = _cfg_demo(dm, demo, personas=14)
        _sorteo_desde_cero(m)
        res = dm.simular_demo(c, F, demo=demo, evoluciona=evoluciona)
        base.par.Demosala = 'vacia'
        cs = dm.casos(demo)
        for k, bien, que in res:
            t.check('demo %s, caso %d %s' % (demo, k + 1, cs[k]['nombre']), bien, que)
        W1 = motor_.fetch('W', None)
        despues = dict((nm, F.par(nm)) for nm in antes)
        t.check('demo %s: se juegan sus %d casos y al salir FASE1 queda como estaba (la autoprueba devuelve el '
                'mundo; los parametros)' % (demo, len(cs)),
                len(res) == len(cs) and W1 == W0 and despues == antes and dm._guardado() is None,
                '' if despues == antes else 'antes %s, despues %s' % (
                    dict((k_, v) for k_, v in antes.items() if despues.get(k_) != v),
                    dict((k_, v) for k_, v in despues.items() if antes.get(k_) != v)))
    # el titulo y la cabecera de cada seccion y caso
    g = dict(dm._GZ)
    try:
        dm._GZ.update(activo=True, cap=1, demo='probabilidad', t_titulo=100.0, t0=100.0 + dm.TITULO,
                      reg=dict(p_ahora=0.43, p_control=0.2, llueve=dict(testigo=[10, 4], control=[10, 2])),
                      cabecera=None)
        ante = dm.titulo_texto('ante')
        nom = dm.titulo_texto('nombre')
        cab = dm.cabecera_lineas(F)
        dm._GZ.update(cap=0, demo='paseo')
        ante1 = dm.titulo_texto('ante')
    finally:
        dm._GZ.clear()
        dm._GZ.update(g)
    t.check('cada caso con su titulo (la seccion y el caso) y la cabecera con la seccion, el caso y la '
            'probabilidad medida',
            # el punto medio, escapado (\u00b7): exec(open(...).read()) lee este archivo en cp1252
            # en Windows y un punto medio literal llegaria mal (sala_comun se lee en utf-8)
            ante == u'STRATOS \u00b7 2 \u00b7 ESTRATO HUMANO \u00b7 CASO 2 / 3' and nom == 'Una persona quieta'
            and ante1 == u'STRATOS \u00b7 1 \u00b7 PASEO' and cab.startswith(u'2 \u00b7 ESTRATO HUMANO')
            and 'P 0,43' in cab and 'prenden 4/10' in cab,
            '%s | %s | %s' % (ante, ante1, cab.replace(chr(10), ' / ')))
    # (motor v140): la camara sigue a las celdas, a la misma distancia (con un reloj a mano)
    m._CACHE.pop('foco_dir', None)
    giro_p = m._giro_planeta()
    dots = [(m._dot(m._norm(m.world_dir(m.NORMALS[i], *giro_p)), m.CAM_DIR), i) for i in range(m.N)]
    lejos = min((d_, i) for d_, i in dots if d_ > 0.35)[1]      # a unos 65 grados del frente
    now, dt = 5000.0, 1.0 / 30.0
    for k in range(240):
        m.foco_camara([lejos], t=now)
        now += dt
        cur = m._dir_foco(dt, now)
    obj = m.foco_objetivo(now)
    ang = math.degrees(math.acos(max(-1.0, min(1.0, m._dot(cur, obj)))))
    giro = math.degrees(math.acos(max(-1.0, min(1.0, m._dot(cur, m.CAM_DIR)))))
    m._CACHE.pop('cam_frame', None)
    st = m.camera_state()
    dist = math.sqrt(sum(v * v for v in st['pos']))
    t.check('(motor v140) con foco, la camara de globo gira hacia la celda (a menos de 3 grados en 8 s; como mucho '
            '%g grados del frente) a la misma distancia del planeta' % m.FOCO_MAX,
            ang < 3.0 and 5.0 < giro <= m.FOCO_MAX + 0.5
            and (st['w'] > 0.0 or st['wr'] > 0.0 or abs(dist - st['d']) < 1e-6),
            'a %.1f grados del objetivo, %.1f del frente, distancia %.3f (d %.3f)' % (ang, giro, dist, st['d']))
    m.foco_camara(None)
    sm0 = base.par.Siguemal.eval() if has_par(base, 'Siguemal') else None
    if sm0 is not None:
        base.par.Siguemal = False       # motor v163: sin perseguir al monstruo del mal
    try:
        for k in range(400):
            now += dt
            cur = m._dir_foco(dt, now)
        giro = math.degrees(math.acos(max(-1.0, min(1.0, m._dot(cur, m.CAM_DIR)))))
        apagada = m.foco_objetivo(now, mal=[lejos])
    finally:
        if sm0 is not None:
            base.par.Siguemal = sm0
    t.check('(motor v140) sin foco, la camara vuelve a su sitio', giro < 1.0, '%.2f grados' % giro)
    # motor v163: sin foco de la sala, persigue al monstruo del mal (Siguemal), hasta Siguemalmax grados
    if sm0 is not None:
        base.par.Siguemal = True
    try:
        sigue = m.foco_objetivo(now, mal=[lejos])
        g_mal = math.degrees(math.acos(max(-1.0, min(1.0, m._dot(sigue, m.CAM_DIR)))))
        tope = float(base.par.Siguemalmax.eval()) if has_par(base, 'Siguemalmax') else m.SIGUE_MAL_MAX
    finally:
        if sm0 is not None:
            base.par.Siguemal = sm0
    t.check('(motor v163) sin foco de la sala, la camara persigue al monstruo del mal (como mucho Siguemalmax '
            'grados); con Siguemal apagado, no',
            has_par(base, 'Siguemal') and 5.0 < g_mal <= tope + 0.5 and apagada == m.CAM_DIR,
            '%.1f grados (tope %g), apagada %s' % (g_mal, tope, apagada == m.CAM_DIR))
    m._CACHE.pop('foco_dir', None)
    m._CACHE.pop('cam_frame', None)
    prueba_recentra(t)


def prueba_recentra(t):
    """Motor v167: en el juego, la camara recentra al monstruo del mal cuando se pierde en la
    cara oscura y se queda quieta. Con un reloj y un giro del planeta a mano (base)."""
    rc0 = m._CACHE.pop('rc', None)
    foco0 = m._CACHE.pop('foco', None)
    m._CACHE.pop('foco_dir', None)
    # v8 (motor v178): esto es la camara de juego con Mapeosala = latlon (la de antes), con su espera
    mapeo0 = str(base.par.Mapeosala.eval()) if has_par(base, 'Mapeosala') else None
    espera0 = float(base.par.Recentraespera.eval()) if has_par(base, 'Recentraespera') else None
    if mapeo0 is not None:
        base.par.Mapeosala = 'latlon'
    if espera0 is not None:
        base.par.Recentraespera = 1.5
    dt = 1.0 / 30.0
    ang = float(base.par.Recentraang.eval()) if has_par(base, 'Recentraang') else m.RECENTRA_ANG
    centro = float(base.par.Recentracentro.eval()) if has_par(base, 'Recentracentro') else m.RECENTRA_CENTRO
    espera = float(base.par.Recentraespera.eval()) if has_par(base, 'Recentraespera') else m.RECENTRA_ESPERA
    s = dict(now=9000.0, b=0.0)
    J = dict(t0=1.0, ronda=1)
    Wj = dict(juego=J)

    def celda_a(lon):
        return m.celda_de_lonlat(0.0, lon)

    def corre(segs, mal, giro=0.0, activo=True, cambios=None):
        rc = None
        for _ in range(int(round(segs / dt))):
            s['now'] += dt
            s['b'] = m._wrap180(s['b'] + giro * dt)
            antes = (m._CACHE.get('rc') or {}).get('estado')
            rc = m.recentra_paso(dt, s['now'], W=Wj, c={}, mal=mal, activo=activo, base=s['b'])
            if cambios is not None and rc is not None and antes == 'recentra' and rc['estado'] == 'quieta':
                cambios.append(rc['dl'])
        return rc

    try:
        # 1. con el monstruo de frente (30 grados), quieta: no se mueve
        c30 = celda_a(30.0)
        rc = corre(2.0, [c30])
        t.check('(motor v167) recentra: con el monstruo a 30 grados del centro, la camara de juego esta quieta '
                '(no lo persigue)', rc['estado'] == 'quieta' and rc['d'] == 0.0 and rc['n'] == 0,
                '%s, girada %.1f' % (rc['estado'], rc['d']))
        # 2. en la cara oscura menos que la espera: nada
        c110 = celda_a(110.0)
        rc = corre(max(0.1, espera * 0.6), [c110])
        t.check('(motor v167) recentra: en la cara oscura menos de Recentraespera (%g s) no recentra' % espera,
                rc['estado'] == 'quieta' and rc['d'] == 0.0 and abs(rc['dl']) > ang, '%s, monstruo a %.0f'
                % (rc['estado'], rc['dl']))
        # 3. pasada la espera, recentra y acaba centrado y quieto
        cambios = []
        rc = corre(espera + 8.0, [c110], cambios=cambios)
        t.check('(motor v167) recentra: pasada la espera, la camara gira hasta tenerlo a menos de Recentracentro '
                '(%g) grados y se queda quieta' % centro,
                rc['estado'] == 'quieta' and rc['n'] == 1 and abs(rc['dl']) < centro and abs(rc['d']) > 60.0
                and len(cambios) == 1, '%s, girada %.1f, monstruo a %.1f, recentrados %d'
                % (rc['estado'], rc['d'], rc['dl'], rc['n']))
        # 4. la sala va con la camara: Loncentral suma lo girado, y la camara mira a esa cara
        d0 = rc['d']
        off = m._wrap180(m.lon_central() - m._lon_base())
        giro_p = m._giro_planeta()
        bb = m._lon_base()
        L = math.radians(bb + d0)
        cara = m._norm(m.world_dir((math.cos(L), 0.0, math.sin(L)), *giro_p))
        L0 = math.radians(bb)
        cara0 = m._norm(m.world_dir((math.cos(L0), 0.0, math.sin(L0)), *giro_p))
        dr = m._dir_recentra(d0, giro_p, bb)

        def acimut(v):
            return math.degrees(math.atan2(v[0], v[2]))
        a_new = m._wrap180(acimut(cara) - acimut(dr))
        a_old = m._wrap180(acimut(cara0) - acimut(m.CAM_DIR))
        t.check('(motor v167) recentra: la sala va con la camara (Loncentral suma lo girado) y la camara mira a la '
                'cara de esa longitud como antes a la de siempre (en acimut)',
                abs(m._wrap180(off - d0)) < 0.01 and abs(a_new - a_old) < 1.0,
                'Loncentral +%.1f (girada %.1f); la camara a %.1f grados de su cara (antes %.1f)'
                % (off, d0, a_new, a_old))
        # 5. ya centrado, el planeta gira y la camara no le sigue (quieta en el mundo)
        rc = corre(8.0, [c110])         # deja de girar con el (w -> 0) con suavidad
        d0 = rc['d']
        rc = corre(3.0, [c110], giro=10.0)
        t.check('(motor v167) recentra: ya centrado, el planeta gira (10 grados/s) y la camara no lo sigue',
                rc['estado'] == 'quieta' and abs(rc['d'] - d0) < 0.5 and abs(rc['dl']) > 20.0,
                'girada %.1f (antes %.1f), monstruo a %.1f' % (rc['d'], d0, rc['dl']))
        # 6. el planeta se lo lleva otra vez a la cara oscura: vuelve a recentrar, girando con el planeta
        cambios = []
        rc = corre(40.0, [c110], giro=10.0, cambios=cambios)
        t.check('(motor v167) recentra: con el planeta girando, cada vez que se pierde en la cara oscura lo vuelve '
                'a centrar (a menos de %g grados) y se queda quieta' % centro,
                rc['n'] >= 2 and cambios and all(abs(x) < centro for x in cambios),
                'recentrados %d, al centrar a %s grados' % (rc['n'], ', '.join('%.1f' % x for x in cambios)))
        # 7. ronda nueva: vuelve despacio a CAM_DIR
        J['ronda'] = 2
        rc = corre(0.2, [])
        medio = rc['estado'] == 'vuelve' and abs(rc['d']) > 1.0
        rc = corre(12.0, [])
        t.check('(motor v167) recentra: en una ronda nueva vuelve despacio a la camara de siempre',
                medio and rc['estado'] == 'quieta' and rc['d'] == 0.0, 'girada %.2f, %s' % (rc['d'], rc['estado']))
        # 8. con el foco de una demo, el recentrado se congela; fuera del juego, vuelve y todo como antes
        rc = m._rc_estado()
        rc.update(d=40.0, estado='quieta', lock=False)
        ahora = s['now']
        for _ in range(30):
            ahora += dt
            m.foco_camara([c30], t=ahora)
            m._dir_foco(dt, ahora)
        congelada = m._CACHE['rc']['d'] == 40.0
        m.foco_camara(None)
        ultimo = None
        for _ in range(int(12.0 / dt)):
            s['b'] = m._lon_base()
            ultimo = m.recentra_paso(dt, ahora, W=Wj, c={}, mal=[], activo=False)
            ahora += dt
        t.check('(motor v167) recentra: con el foco de una demo se congela; fuera del juego vuelve a la camara de '
                'siempre y deja de mandar (Siguemal y las demos, como antes)',
                congelada and ultimo is None and m._CACHE['rc']['d'] == 0.0,
                'congelada %s, girada al final %.2f' % (congelada, m._CACHE['rc']['d']))
        t.check('(motor v167) recentra: sus parametros (Recentra, Recentraang, Recentraespera, Recentracentro, '
                'Recentravel)', all(has_par(base, nm) for nm in ('Recentra', 'Recentraang', 'Recentraespera',
                                                                  'Recentracentro', 'Recentravel')))
    finally:
        m._CACHE.pop('rc', None)
        if rc0 is not None:
            m._CACHE['rc'] = rc0
        m._CACHE.pop('foco', None)
        if foco0 is not None:
            m._CACHE['foco'] = foco0
        m._CACHE.pop('foco_dir', None)
        m._CACHE.pop('cam_frame', None)
        if mapeo0 is not None:
            base.par.Mapeosala = mapeo0
        if espera0 is not None:
            base.par.Recentraespera = espera0
    if hasattr(m, 'recentra_pantalla'):
        prueba_recentra_pantalla(t)


def prueba_recentra_pantalla(t):
    """v8 (motor v178): con la sala en la pantalla, la camara de juego esta quieta (el planeta gira,
    se inclina y se balancea debajo) y recentra cuando el monstruo llega a un borde del suelo; centrado,
    se queda quieta. La sala no gira con el mundo: cada punto del suelo, en el mismo sitio de la
    pantalla. Con un giro del planeta a mano (giro, inclinacion, balanceo)."""
    rc0 = m._CACHE.pop('rc', None)
    m._CACHE.pop('foco_dir', None)
    espera0 = float(base.par.Recentraespera.eval()) if has_par(base, 'Recentraespera') else None
    if espera0 is not None:
        base.par.Recentraespera = 0.0
    dt = 1.0 / 30.0
    centro = float(base.par.Recentracentro.eval()) if has_par(base, 'Recentracentro') else m.RECENTRA_CENTRO
    s = dict(now=9500.0, g=[0.0, 20.0, 10.0])
    J = dict(t0=1.0, ronda=1)
    Wj = dict(juego=J)
    cv = dict(dist_vista=3.5)

    def giro():
        return tuple(s['g'])

    def mundo(i):
        return m._norm(m.world_dir(m.NORMALS[i], *giro()))

    def corre(segs, mal, vel=0.0, activo=True, cambios=None, alto=None):
        rc = None
        for _ in range(int(round(segs / dt))):
            s['now'] += dt
            s['g'][0] = (s['g'][0] + vel * dt) % 360.0
            antes = (m._CACHE.get('rc') or {}).get('estado')
            rc = m.recentra_paso(dt, s['now'], W=Wj, c=cv, mal=mal, activo=activo, giro=giro(), pantalla=True)
            if cambios is not None and rc is not None and antes != rc['estado']:
                cambios.append((rc['estado'], m.en_borde_sala(rc['dir'], giro(), 3.5, mundo(mal[0]))
                                if mal else None, rc['dl']))
            if alto is not None and alto(rc):
                break
        return rc

    try:
        # la celda mas de frente (la del centro de la pantalla)
        cen = max(range(m.N), key=lambda i: m._dot(mundo(i), m.CAM_DIR))
        rc = corre(1.0, [cen])
        t.check('(motor v178) sala en la pantalla: con el monstruo de frente, la camara de juego esta quieta en la '
                'de siempre', rc['estado'] == 'quieta' and rc['dir'] == m.CAM_DIR and rc['n'] == 0,
                '%s, %s' % (rc['estado'], rc['dir']))
        # el planeta gira (20 grados/s): hasta el borde, quieta; en el borde, recentra
        dentro = []
        rc = corre(30.0, [cen], vel=20.0, alto=lambda r: r['estado'] == 'recentra' or
                   dentro.append(r['dir'] == m.CAM_DIR))
        borde = m.en_borde_sala(m.CAM_DIR, giro(), 3.5, mundo(cen))
        lejos = m._angulo(m.CAM_DIR, mundo(cen))
        t.check('(motor v178) recentra: mientras el monstruo no llega al borde del suelo la camara no se mueve; al '
                'llegar (Recentraborde %.2f), recentra sin esperar' % m._p('Recentraborde', m.RECENTRA_BORDE),
                rc['estado'] == 'recentra' and rc['n'] == 1 and borde and len(dentro) > 10 and all(dentro)
                and 30.0 < lejos < 75.0,
                '%s tras %d fotogramas quieta; en el borde %s, a %.1f grados del centro' % (rc['estado'], len(dentro),
                                                                                          borde, lejos))
        cambios = []
        rc = corre(20.0, [cen], vel=20.0, cambios=cambios, alto=lambda r: r['estado'] == 'quieta')
        t.check('(motor v178) recentra: la camara va hacia el (con el planeta girando) hasta tenerlo a menos de '
                'Recentracentro (%g) grados y se queda quieta' % centro,
                rc['estado'] == 'quieta' and rc['dl'] is not None and rc['dl'] < centro + 1.0
                and not m.en_borde_sala(rc['dir'], giro(), 3.5, mundo(cen)),
                '%s, monstruo a %.1f grados del centro' % (rc['estado'], rc['dl'] or -1))
        # centrado y quieta: el planeta se lo lleva y la camara no lo sigue hasta el borde
        d0 = rc['dir']
        rc = corre(1.0, [cen], vel=20.0)
        t.check('(motor v178) recentra: ya centrado, el planeta gira y la camara no lo sigue (quieta en el mundo)',
                rc['estado'] == 'quieta' and m._angulo(rc['dir'], d0) < 1e-6 and rc['dl'] > centro,
                'monstruo a %.1f grados' % rc['dl'])
        # la sala no gira con el mundo: un punto del suelo cae en el mismo sitio de la pantalla con
        # cualquier giro, inclinacion y balanceo, y tambien despues de recentrar
        def en_pantalla(cdir, g, u, v):
            lat, lon, rollo, D = m.vista_de(cdir, g, 3.5)
            cf = dict(mapeo_sala='pantalla', lat_central=lat, lon_central=lon, rollo_sala=rollo, dist_vista=D,
                      espejo=0)
            p = m.world_dir(m._dir_lonlat(*m.lonlat_de_uv(cf, u, v)), *g)
            der, up = m.ejes_pantalla(cdir)
            return (round(m._dot(p, der), 6), round(m._dot(p, up), 6), round(m._dot(p, cdir), 6))
        sitios = set()
        for cdir in (m.CAM_DIR, rc['dir']):
            for g in ((0.0, 0.0, 0.0), (75.0, 20.0, -40.0), (230.0, 20.0, 55.0)):
                sitios.add(en_pantalla(cdir, g, 0.2, 0.3))
        t.check('(motor v178) la sala no gira con el mundo: un punto del suelo se ve en el mismo sitio de la '
                'pantalla con cualquier giro, inclinacion y balanceo, antes y despues de recentrar',
                len(sitios) == 1, '%d sitios distintos' % len(sitios))
        # la izquierda del suelo, a la izquierda de la pantalla; la pared de la pantalla, arriba
        izq, arr = en_pantalla(m.CAM_DIR, giro(), 0.1, 0.5), en_pantalla(m.CAM_DIR, giro(), 0.5, 0.1)
        t.check('(motor v178) la izquierda del suelo se ve a la izquierda; lo de junto a la pantalla, arriba',
                izq[0] < -0.3 and abs(izq[1]) < 0.05 and arr[1] > 0.3 and abs(arr[0]) < 0.05, '%s %s' % (izq, arr))
        # sin el juego, vuelve a la de siempre y deja de mandar
        ultimo = corre(15.0, [], activo=False)
        t.check('(motor v178) fuera del juego, la camara vuelve a la de siempre y deja de mandar',
                ultimo is None and m._CACHE['rc']['dir'] == m.CAM_DIR, '%s' % (m._CACHE['rc'].get('dir'),))
        t.check('(motor v178) sus parametros: Mapeosala (pantalla), Salaalcance y Recentraborde',
                all(has_par(base, nm) for nm in ('Mapeosala', 'Salaalcance', 'Recentraborde'))
                and str(base.par.Mapeosala.eval()) == 'pantalla')
    finally:
        m._CACHE.pop('rc', None)
        if rc0 is not None:
            m._CACHE['rc'] = rc0
        m._CACHE.pop('foco_dir', None)
        m._CACHE.pop('cam_frame', None)
        if espera0 is not None:
            base.par.Recentraespera = espera0


run_test(base, prueba)
print('  Demosala: 1 paseo, 2 probabilidad (estrato humano), 3 huella, 4 llena, 5 genozilla. La juega FASE1')
print('  (su gente, en sala_personas); la sala la dibuja con lo que le llega por E. Demosala = vacia por')
print('  defecto. Ninguna demo reinicia el mundo ni toca el giro: si a un caso le falta algo, su titulo dice')
print('  Esperando que el mundo evolucione. Ahora: la sala virtual (sala_virtual.py, aqui o en Sala.toe).')
print('=' * 66)
