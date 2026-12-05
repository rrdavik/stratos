# =============================================================================
# ESTRATOS - LAS DEMOS DE LA SALA, JUGADAS EN FASE1 (modulo de FASE1)
# =============================================================================
# Lo carga fase45_demo_sala.py en el Text DAT FASE1/demo_sala. Es el paso M3 de «La
# sala virtual en su propio proyecto»: el director de las demos (paseo, probabilidad,
# huella, llena y GENoZilla) se muda de la sala a FASE1, donde estan los datos.
#
# El director es el de siempre: esta en sala_comun.py (el Text DAT FASE1/sala_comun, el
# mismo texto que carga la sala), que este modulo ejecuta al cargarse. Aqui solo van sus
# ganchos en FASE1:
#   cfg()           la demo elegida (Demosala), el capitulo (Capitulosala), Buclesala,
#                   Guionsala y Siguecamarasala, y la sala por la que anda la gente: la
#                   que manda la sala por K (sala: Ancho, Fondo, Alto, Personas y su tabla
#                   equipos) o, sin sala, la de por defecto (8 x 6 x 4 m, 18 personas)
#   ahora()         el reloj de FASE1 (absTime.seconds): el del director y el de FASE1
#   fase1()         FASE1 misma (Fase1 de este componente: su motor, su mundo, sus parametros)
#   mandar_publico  la gente de la demo, directamente a sala_personas (enlace_sala,
#                   demo_publico), con Fuente = simulada: la demo juega aunque la sala este
#                   cerrada; al acabar, demo_suelta
# Cada fotograma (demo_tick, del Execute DAT demo_tick): el director y lo que la sala
# tiene que dibujar, por E (osc_sala_out): el estado cada E_CADA s (o ya, con otra demo
# u otro caso) y los tramos de cada persona cuando cambian (todos cada E_TODO s). Las ordenes de la sala (K) llegan por
# enlace_sala a recibir_k. motor.demo_genozilla() mira Demosala (antes, la Demo de la sala).
# =============================================================================

DEMO_SALA_VERSION = 'demo_sala v2  (lo que tarda el director cada fotograma, para diagnostico_fps.py; v1: M3)'

import math
import time as _time


def _texto_comun():
    d = parent().op('sala_comun')
    if d is None:
        raise RuntimeError('falta el Text DAT sala_comun: relanza fase45_demo_sala.py')
    return d.text


exec(compile(_texto_comun(), 'sala_comun', 'exec'), globals())

E_CADA = 0.1                # s entre dos estados por E (unas 10 veces por segundo)
E_TODO = 2.0                # s: los tramos de todos, aunque no cambien (por si se pierde alguno)
PUBLICO_CADA = 0.5          # s: la tabla se reescribe si cambia la gente; si no, cada esto se refresca
GEO_DEFECTO = dict(ancho=8.0, fondo=6.0, alto=4.0, personas=18, equipos=[])

_DS = dict(geo=None, eq=None, n_k=0, otros_k=0, ordenes=[], t_e=None, n_e=0, n_gente=0, firmas={}, t_todo=None,
           activo_visto=False, err=None, p_clave=None, t_p=None, clave_e=None)
DIAG_PARTES = ('director', 'E', 'total')
_DIAG = {}                  # v2: ms de Python de demo_tick (media y maximo), para diagnostico_fps.py


def diag_reset():
    _DIAG.clear()
    _DIAG.update(n=0, demos={})
    for q in DIAG_PARTES:
        _DIAG[q] = [0.0, 0.0]


def _diag_suma(partes, demo):
    if 'n' not in _DIAG:
        diag_reset()
    _DIAG['n'] += 1
    _DIAG['demos'][demo] = _DIAG['demos'].get(demo, 0) + 1
    for q, v in partes.items():
        a = _DIAG[q]
        a[0] += v
        a[1] = max(a[1], v)


def diag_texto():
    """Las lineas del director para diagnostico_fps.py: ms de Python por fotograma."""
    n = _DIAG.get('n', 0)
    if not n:
        return ['  (el director no ha contado fotogramas: lanza el diagnostico dos veces)']
    nombres = dict(director='el director (gz_tick: coreografia, guion, observar, P)',
                   E='E a la sala (estado y tramos)', total='TOTAL de demo_tick')
    out = ['  %d fotogramas; demo: %s' % (n, ', '.join('%s %d' % kv for kv in sorted(_DIAG['demos'].items())))]
    for q in DIAG_PARTES:
        out.append('    %-52s media %7.2f ms   maximo %8.2f ms' % (nombres[q], _DIAG[q][0] / n, _DIAG[q][1]))
    return out


def reiniciar():
    """Como recien cargado (relanzar la fase 45); la geometria de la sala se conserva."""
    _DS.update(t_e=None, n_e=0, n_gente=0, firmas={}, t_todo=None, activo_visto=bool(_GZ.get('activo')), err=None,
               p_clave=None, t_p=None, clave_e=None)


# --- los ganchos del director ------------------------------------------------------

def _p(nombre, defecto):
    try:
        p = getattr(parent().par, nombre, None)
        if p is None:
            return defecto
        v = p.eval()
        if isinstance(defecto, bool):
            return bool(v)
        if isinstance(defecto, int):
            return int(v) if not isinstance(v, str) else v
        if isinstance(defecto, float):
            return float(v)
        return v
    except Exception:
        return defecto


def _poner(nombre, valor):
    try:
        p = getattr(parent().par, nombre, None)
        if p is not None:
            p.val = valor
            return True
    except Exception:
        pass
    return False


def _menu(nombre, opciones, defecto):
    v = _p(nombre, opciones[defecto])
    if isinstance(v, str):
        return opciones.index(v) if v in opciones else defecto
    try:
        return int(v)
    except Exception:
        return defecto


def contrato():
    d = parent().op('contrato_sala')
    try:
        return d.module if d is not None else None
    except Exception:
        return None


def enlace():
    d = parent().op('enlace_sala')
    try:
        return d.module if d is not None else None
    except Exception:
        return None


def geometria():
    """La sala por la que anda la gente: la ultima que mando la sala (K sala) o la de por
    defecto."""
    g = dict(GEO_DEFECTO)
    g.update(_DS['geo'] or {})
    return g


def cfg():
    g = geometria()
    return dict(activa=True, ancho=max(2.0, float(g['ancho'])), fondo=max(2.0, float(g['fondo'])),
                alto=max(2.0, float(g['alto'])), personas=max(0, int(g['personas'])),
                ruido_publico=0.05, reaccion=3.0, volumen_drone=0.5, modo_luz=0, hz_prueba=2.5,
                demo=_menu('Demosala', DEMOS, DEMOS.index('vacia')), capitulo=_menu('Capitulosala', CAP_NOMBRES, 0),
                buclecap=bool(_p('Buclesala', True)), guion=bool(_p('Guionsala', True)),
                sigue_camara=bool(_p('Siguecamarasala', False)), arco_quietud=True)


def ahora():
    return absTime.seconds


def fase1():
    b = parent()
    return Fase1(b) if b is not None and b.op('motor') is not None else None


def demo_elegida():
    return str(_p('Demosala', 'vacia'))


def equipos():
    """Las filas de la tabla equipos de la sala (K sala); sin ellas, equipos_o_defecto pone
    las de por defecto para sus medidas."""
    if _DS['eq'] is None:
        filas = (_DS['geo'] or {}).get('equipos') or []
        _DS['eq'] = [e for e in (fila_equipo(f) for f in filas) if e is not None]
    if not _DS['eq']:
        raise RuntimeError('la sala no ha mandado su tabla equipos')
    return _DS['eq']


def mandar_publico(c, t, ev=(), activo=True, now=None):
    """La gente de la demo en t a sala_personas (enlace_sala.demo_publico), si cambia o cada
    PUBLICO_CADA s. Devuelve lo escrito (None si no tocaba)."""
    E = enlace()
    if E is None:
        return None
    now = absTime.seconds if now is None else now
    gente = [(x, z, h) for _, x, z, h, _ in personas(c, t, ev)] if activo else []
    clave = tuple(gente)
    if clave == _DS['p_clave'] and _DS['t_p'] is not None and 0.0 <= now - _DS['t_p'] < PUBLICO_CADA:
        E.demo_publico(None, now)       # la misma: solo que sigue viva
        return None
    _DS.update(p_clave=clave, t_p=now)
    E.demo_publico(gente, now)
    return gente


# --- cada fotograma ----------------------------------------------------------------

def demo_tick(frame=None, now=None):
    """El director en el reloj de FASE1, la gente a la tabla y lo que la sala dibuja (E)."""
    now = absTime.seconds if now is None else now
    t0 = _time.perf_counter()
    demo = '?'
    try:
        c = cfg()
        demo = DEMOS[c['demo'] % len(DEMOS)]
        if not _GZ['activo'] and demo not in SECCIONES and _guardado() is None:
            _GZ['acabada'] = False      # sin demo, la que acabo ya puede volver a empezar
        else:
            gz_tick(c, now, fase1(), now)
        t1 = _time.perf_counter()
        activo = bool(_GZ.get('activo'))
        if _DS['activo_visto'] and not activo:
            E = enlace()
            if E is not None:
                E.demo_suelta(now)
            _DS['p_clave'] = None
        _DS['activo_visto'] = activo
        mandar_e(c, now)                # con otra demo u otro caso, el estado ya
        t2 = _time.perf_counter()
        _diag_suma(dict(director=(t1 - t0) * 1000.0, E=(t2 - t1) * 1000.0, total=(t2 - t0) * 1000.0), demo)
    except Exception as e:
        if _DS['err'] is None:
            _DS['err'] = repr(e)[:160]
            print('DEMO SALA  FALLO: %s' % _DS['err'])


def _mic(F):
    try:
        mc = F.W().get('mic') or {}
        if 'n' in mc:
            return dict(n=int(mc['n']), flujo=round(float(mc.get('flujo', 0.0)), 3))
    except Exception:
        pass
    return {}


def estado(c=None, now=None):
    """El estado de E de ahora (estado_e de sala_comun y lo de FASE1: la demo y el
    capitulo elegidos y lo que oye su microfono)."""
    c = cfg() if c is None else c
    now = absTime.seconds if now is None else now
    F = fase1()
    d = estado_e(c, now, F)
    d.update(elegida=demo_elegida(), capitulo=str(_p('Capitulosala', CAP_NOMBRES[0])), mic=_mic(F))
    return d


def mandar_e(c=None, now=None, forzar=False, salida=None):
    """E por osc_sala_out (o por salida, algo con sendOSC: la autoprueba): el estado cada
    E_CADA s, o ya si cambia la demo o el caso (o con forzar); y, en cada fotograma, los
    tramos de cada persona que han cambiado (todos con el estado cada E_TODO s): la sala
    los tiene un fotograma despues, antes de que se note. Devuelve cuantos mensajes."""
    k, E = contrato(), enlace()
    o = salida if salida is not None else parent().op('osc_sala_out')
    if k is None or o is None or (salida is None and E is not None and not E.cfg()['activo']):
        return 0
    now = absTime.seconds if now is None else now
    c = cfg() if c is None else c
    vivo = bool(_GZ.get('activo')) and _GZ.get('cap') is not None
    clave = (_GZ.get('demo'), _GZ.get('cap')) if vivo else None
    n = 0
    toca = (forzar or clave != _DS['clave_e'] or _DS['t_e'] is None
            or not 0.0 <= now - _DS['t_e'] < E_CADA - 1e-6)
    if toca:
        d = estado(c, now)
        o.sendOSC(k.DIR_E, k.e_estado_args(d))
        _DS.update(t_e=now, n_e=_DS['n_e'] + 1, clave_e=clave)
        n = 1
    if clave is None or clave != _DS['clave_e']:
        _DS['firmas'] = {}
        return n
    todo = toca and (_DS['t_todo'] is None or not 0.0 <= now - _DS['t_todo'] < E_TODO)
    if todo:
        _DS['t_todo'] = now
    demo = clave[0]
    for i in range(n_personas(dict(c, demo=DEMOS.index(demo)))):
        lista = tramos_a_e(_GZ['tramos'].get(i))
        firma = (demo, repr(lista))
        if todo or _DS['firmas'].get(i) != firma:
            o.sendOSC(k.DIR_E, k.e_gente_args(demo, i, lista))
            _DS['firmas'][i] = firma
            _DS['n_gente'] += 1
            n += 1
    return n


# --- K: las ordenes de la sala -----------------------------------------------------

def recibir_k(args, now=None):
    """Una orden de la sala (llega por enlace_sala): demo, caso, siguiente, salir o sala."""
    k = contrato()
    m = k.leer_k(args) if k is not None else None
    if m is None:
        _DS['otros_k'] += 1
        return None
    _DS['n_k'] += 1
    orden, v = m
    if orden == 'sala':
        geo = dict(GEO_DEFECTO)
        try:
            for nm in ('ancho', 'fondo', 'alto'):
                geo[nm] = float(v.get(nm, geo[nm]))
            geo['personas'] = int(v.get('personas', geo['personas']))
            geo['equipos'] = [list(f) for f in v.get('equipos') or [] if isinstance(f, (list, tuple))]
        except Exception:
            _DS['otros_k'] += 1
            return None
        if geo != _DS['geo']:
            _DS.update(geo=geo, eq=None)
        return orden
    hecho = False
    if orden == 'demo' and v in DEMOS:
        hecho = _poner('Demosala', v)
    elif orden == 'salir':
        hecho = _poner('Demosala', 'vacia')
    elif orden == 'caso' and v in CAP_NOMBRES:
        hecho = _poner('Capitulosala', v)
    elif orden == 'siguiente':
        hecho = siguiente()
    _DS['ordenes'] = (_DS['ordenes'] + ['%s %s' % (orden, v or '')])[-5:]
    print('DEMO SALA  orden de la sala: %s%s%s' % (orden, (' ' + v) if v else '', '' if hecho else ' (no se puede)'))
    return orden


def siguiente():
    """Al caso siguiente (Siguientesala o la orden siguiente de la sala)."""
    if not _GZ.get('activo'):
        return False
    _GZ['saltar'] = True
    return True


def on_pulse(nombre):
    if nombre == 'Siguientesala':
        print('DEMO SALA  al caso siguiente' if siguiente() else
              'DEMO SALA  Siguientesala: no hay ninguna demo en marcha (Demosala = vacia)')


def texto(frame=None):
    """La linea de la leyenda de FASE1 (fase 45)."""
    try:
        if _GZ.get('activo'):
            return '  ' + legend_demo()
        g = 'con la sala que manda la sala' if _DS['geo'] else 'sala por defecto, 8 x 6 m'
        return '  DEMO  ninguna (Demosala = %s; %s)' % (demo_elegida(), g)
    except Exception as e:
        return '  DEMO  fallo: %s' % e
