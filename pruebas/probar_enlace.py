"""
=============================================================================
ESTRATOS - LA PRUEBA DEL ENLACE CON LA SALA VIRTUAL (no es una fase)
=============================================================================
Comprueba, canal a canal, que lo que FASE1 manda a la sala virtual llega y
cuanto tarda. Se lanza en el proyecto de Estratos (el de FASE1, con la fase 44)
con la sala en marcha en su propio proyecto (Sala.toe, abierto a la vez: paso M4).

    exec(open('C:/Users/DareDave/Downloads/est/probar_enlace.py').read())

No hay que tocar nada mientras tanto (unos 30 s). Solo mira lo de FASE1: lo que
la sala recibe lo cuenta ella en su latido (rx). Al acabar deja Simbalance como
estaba y escribe una tabla:

  H  latido      llegan los de la sala y ella recibe los de FASE1; la latencia
                 (la mitad de la ida y vuelta, sin relojes comunes)
  V  imagen      la sala ve por Spout la imagen de FASE1, a su tamano
  P  personas    llegan a FASE1 los P de la sala (por el mismo OSC que el latido) y
                 FASE1 tiene la gente que la sala dice mandar, en sala_personas y con
                 Fuente = simulada (con Publicosala)
  A  oido        llegan a FASE1 los bloques del microfono de la sala (contrato v4: sus
                 16 bandas por OSC) y FASE1 los oye (Fuentemic = chop, Chopmic = sala
                 virtual (A), con Oirsala)
  E  demo        (fase 45) FASE1 cuenta a la sala la demo que juega, unas 10 veces
                 por segundo (aunque no juegue ninguna), y a la sala le llegan
  K  ordenes     la sala manda a FASE1 su geometria (cada 2 s) y sus ordenes
                 (Demo, Capitulo, Siguientecap): a FASE1 le llegan
  L  luz         con Simbalance 0,3 / 0,7 / 1,2 / 10, los canales DMX que la
                 sala recibe son los de dmx_valores, y su foco1 lleva el dimmer
                 del bano; con 10, el estrobo destella (como mucho 3 por segundo)

Copia y pega la tabla del final.
=============================================================================
"""

PROBAR_ENLACE = r'''# Modulo de probar_enlace.py: la prueba del enlace FASE1 <-> sala virtual, canal a canal.
FASE1 = '/project1/FASE1'
BALANCES = (0.3, 0.7, 1.2, 10.0)
ASENTAR, MIRAR, CADA = 2.0, 3.0, 0.25
P = dict(paso=None, t0=None, res=[], muestras=[], lat=[], b=0, sim0=None, f0=0, fl0=0, d0=0, n=0, np0=0, na0=0,
         intentos=0, ne0=0, nk0=0)
VENTANA_PA = 2.0
VENTANA_EK = 2.5                # s: la sala manda su geometria (K) cada 2 s


def _b():
    return op(FASE1)


def _e():
    return _b().op('enlace_sala').module


def _k():
    return _b().op('contrato_sala').module


def _luego(nombre, seg):
    run("op('%s').module.%s()" % (me.path, nombre), delayMilliSeconds=int(seg * 1000))


def _rx():
    return _e().lo_que_recibe_la_sala()


def _apunta(canal, bien, que):
    P['res'].append((canal, bool(bien), que))
    print('PROBAR ENLACE  %s  %-6s %s' % (canal, 'OK' if bien else 'FALLO', que))


def empezar():
    b = _b()
    if b is None or b.op('enlace_sala') is None:
        print('PROBAR ENLACE  falta la fase 44 en %s (fase44_enlace_sala.py)' % FASE1)
        return
    P.update(paso='h', t0=absTime.seconds, res=[], muestras=[], lat=[], b=0, n=0,
             sim0=float(b.par.Simbalance.eval()) if hasattr(b.par, 'Simbalance') else None)
    print('PROBAR ENLACE  esperando el latido de la sala (5 s como mucho); no toques nada')
    _luego('_h', CADA)


def _h():
    e = _e()
    if not e.vivo():
        if absTime.seconds - P['t0'] > 5.0:
            _apunta('H', False, 'no llega el latido de la sala en 5 s: abre la sala (sala_virtual.py) y mira '
                    'Hostsala, Puertofase1 y Puertosala')
            return _final()
        return _luego('_h', CADA)
    P['t0'] = absTime.seconds
    _luego('_lat', CADA)


def _lat():
    lat = _e().enlace().get('latencia')
    if lat is not None:
        P['lat'].append(lat)
    if absTime.seconds - P['t0'] < 2.0:
        return _luego('_lat', CADA)
    rx = _rx()
    n_sala = int(rx.get('H', '0') or 0)
    if P['lat']:
        media = 1000.0 * sum(P['lat']) / len(P['lat'])
        _apunta('H', n_sala > 0, 'llegan los latidos de la sala y ella recibe %d de FASE1; latencia media %.1f ms '
                '(max %.1f)' % (n_sala, media, 1000.0 * max(P['lat'])))
    else:
        _apunta('H', False, 'llegan latidos de la sala, pero sin eco: no se puede medir la latencia')
    _v()


def _v():
    b = _b()
    sp = b.op('spout_sala')
    fuente = sp.inputs[0] if sp is not None and sp.inputs else None
    quiero = '%dx%d' % (int(fuente.width), int(fuente.height)) if fuente is not None else '?'
    tiene = _rx().get('V')
    _apunta('V', tiene == quiero, 'la sala ve la imagen de FASE1 por Spout: %s (FASE1 manda %s)'
            % (tiene or 'nada', quiero))
    _pa_empieza()


def _pa_empieza():
    e = _e()
    P.update(np0=e._ENL.get('n_p', 0), na0=e._ENL.get('n_a', 0), t0=absTime.seconds, intentos=0)
    _luego('_pa_mira', VENTANA_PA)


def _par(nombre, defecto=None):
    try:
        return getattr(_b().par, nombre).eval()
    except Exception:
        return defecto


def _pa_mira():
    """P y A en la ventana: los P y los bloques que han llegado a FASE1 y si los usa."""
    e, b = _e(), _b()
    rx = _rx()
    dt = max(1e-6, absTime.seconds - P['t0'])
    n_p = e._ENL.get('n_p', 0) - P['np0']
    n_a = e._ENL.get('n_a', 0) - P['na0']
    try:
        sala_p = int(float(rx.get('P', '-1') or -1))
    except Exception:
        sala_p = -1
    mio = e.rx().get('P', -1)
    tb = b.op('sala_personas')
    filas = tb.numRows - 1 if tb is not None else -1
    fuente = str(_par('Fuente', '?'))
    publico = bool(_par('Publicosala', True))
    if sala_p >= 0:
        bien_p = n_p > 0 and mio == sala_p and (not publico or (fuente == 'simulada' and filas == sala_p))
        que_p = ('%d P en %.1f s; la sala manda %d personas y FASE1 tiene %d (sala_personas %d filas, Fuente %s%s)'
                 % (n_p, dt, sala_p, mio, filas, fuente, '' if publico else ', Publicosala apagado'))
    else:
        bien_p = n_p > 0
        que_p = ('%d P en %.1f s; la sala no manda su publico (Alimentar apagado y sin demo): FASE1 con su Fuente '
                 '(%s)' % (n_p, dt, fuente))
    if not bien_p and P['intentos'] < 8:       # la gente entra y sale: otra mirada
        P['intentos'] += 1
        return _luego('_pa_mira', CADA)
    _apunta('P', bien_p, que_p)
    oir = bool(_par('Oirsala', True))
    oye = str(_par('Fuentemic', '')) == 'chop' and str(_par('Chopmic', '')) == e.mic_sala()     # v4: en bandas
    bien_a = n_a >= 10 * dt and (oye or not oir)
    que_a = ('%d bloques en %.1f s (%.0f por segundo); FASE1 %s'
             % (n_a, dt, n_a / dt,
                'los oye (Fuentemic = chop, Chopmic = %s)' % e.mic_sala() if oye else
                ('no los oye: Oirsala apagado' if not oir else 'no los oye (mira Fuentemic y Chopmic)')))
    if n_a == 0:
        que_a += '; no llega nada: Usarmic en la sala, y las dos con el contrato v4'
    _apunta('A', bien_a, que_a)
    _ek_empieza()


def _num(x, defecto=0):
    try:
        return int(float(x))
    except Exception:
        return defecto


def _ek_empieza():
    """E y K (fase 45): lo que la sala dice haber recibido de E y lo que FASE1 recibe de K."""
    P.update(ne0=_num(_rx().get('E'), -1), nk0=_e()._ENL.get('n_k', 0), t0=absTime.seconds)
    _luego('_ek_mira', VENTANA_EK)


def _ek_mira():
    b = _b()
    dt = max(1e-6, absTime.seconds - P['t0'])
    ne = _num(_rx().get('E'), -1)
    nk = _e()._ENL.get('n_k', 0) - P['nk0']
    if b.op('demo_sala') is None:
        _apunta('E', False, 'FASE1 no manda la demo a la sala: falta la fase 45 (fase45_demo_sala.py)')
    elif ne < 0 or P['ne0'] < 0:
        _apunta('E', False, 'la sala no dice cuantos E recibe (una sala de antes de la v48: relanza sala_virtual.py)')
    else:
        d = ne - P['ne0']
        _apunta('E', d >= 5 * dt, '%d E en %.1f s (%.0f por segundo; FASE1 manda unos 10): Demosala = %s'
                % (d, dt, d / dt, _par('Demosala', '?')))
    _apunta('K', nk >= 1, '%d ordenes de la sala en %.1f s (su geometria va cada 2 s)%s'
            % (nk, dt, '' if nk else ': mira que la sala sea la v48 y Puertofase1'))
    P['b'] = 0
    _l_empieza()


def _l_empieza():
    b = _b()
    v = BALANCES[P['b']]
    if P['sim0'] is not None:
        b.par.Simbalance = v
    P['muestras'] = []
    rx = _rx()
    P['fl0'] = int(rx.get('F', '0') or 0)
    P['d0'] = len(_destellos())
    P['t0'] = absTime.seconds + ASENTAR
    _luego('_l_mira', ASENTAR)


def _destellos():
    try:
        W = _b().op('motor').module.world()
        return list(W['sala'].get('destellos') or [])
    except Exception:
        return []


def _dmx_fase1():
    o = _b().op('dmx_valores')
    try:
        return [int(round(float(o[k][0]))) for k in range(o.numChans)]
    except Exception:
        return []


def _l_mira():
    k = _k()
    rx = _rx()
    sala = k.leer_resumen_dmx(rx.get('L', ''))
    mio = _dmx_fase1()
    n = min(16, len(mio), len(sala))
    if n:
        dif = max(abs(a - b) for a, b in zip(mio[:n], sala[:n]))
        d = int(rx.get('D', '-1') or -1)
        P['muestras'].append((dif, d / 1000.0, mio[0] / 255.0 if mio else 0.0))
    if absTime.seconds - P['t0'] < MIRAR:
        return _luego('_l_mira', CADA)
    v = BALANCES[P['b']]
    m = P['muestras']
    rx = _rx()
    fl = int(rx.get('F', '0') or 0) - P['fl0']
    bien_dmx = bool(m) and sum(1 for x in m if x[0] <= 4) >= 0.5 * len(m)
    bien_d = bool(m) and sum(1 for x in m if abs(x[1] - x[2]) <= 0.03) >= 0.5 * len(m)
    que = ('Simbalance %g: %d muestras, canales 1-16 iguales (+-4) en %d; el foco1 de la sala con el dimmer del bano '
           'en %d' % (v, len(m), sum(1 for x in m if x[0] <= 4), sum(1 for x in m if abs(x[1] - x[2]) <= 0.03)))
    bien = bien_dmx and bien_d
    modo = rx.get('M')
    if modo and modo != 'dmx':
        bien = False
        que += ' (la sala tiene Modoluz = %s: con dmx sus focos hacen lo que manda la fase 23)' % modo
    if v >= 10.0:
        # F llega en el latido de la sala (cada LATIDO_CADA s, en su reloj): la ventana que cuenta
        # puede ser hasta un latido mas larga que la de FASE1 (con la sala en otro proceso, M4)
        ventana = float(MIRAR + ASENTAR)
        tope = 3.0 * (ventana + k.LATIDO_CADA)
        hz = fl / ventana
        bien = bien and fl > 0 and fl <= tope + 1e-6
        que += ('; el estrobo destella en la sala: %d en %.0f s (%.1f por segundo; tope 3 por segundo: %d contando '
                'el latido de la sala)' % (fl, ventana, hz, int(tope)))
    _apunta('L', bien, que)
    P['b'] += 1
    if P['b'] < len(BALANCES):
        return _l_empieza()
    _final()


def _final():
    b = _b()
    if P['sim0'] is not None and b is not None:
        b.par.Simbalance = P['sim0']
    print('')
    print('=' * 92)
    print('PRUEBA DEL ENLACE FASE1 <-> SALA VIRTUAL   (%s)' % _k().CONTRATO)
    print('=' * 92)
    for canal, bien, que in P['res']:
        print('  %s  %-6s %s' % (canal, 'OK' if bien else 'FALLO', que))
    todo = bool(P['res']) and all(x[1] for x in P['res'])
    print('  ENLACE %s' % ('OK' if todo else 'CON FALLOS'))
    print('=' * 92)
    P['paso'] = 'fin'
'''


def _probar_enlace():
    raiz = op('/project1')
    d = raiz.op('probar_enlace')
    if d is None:
        d = raiz.create(td.textDAT, 'probar_enlace')
        try:
            d.nodeX, d.nodeY = 400, -560
        except Exception:
            pass
    if d.text != PROBAR_ENLACE:
        d.text = PROBAR_ENLACE
    d.module.empezar()


_probar_enlace()
