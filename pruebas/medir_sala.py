"""
=============================================================================
ESTRATOS - M0: CUANTO CUESTA LA SALA VIRTUAL (no es una fase: no cambia nada)
=============================================================================
El primer paso del requerimiento «La sala virtual en su propio proyecto»: medir
antes de decidir. Con Estratos y la sala en el mismo proyecto, una sola vez:

    exec(open('src/pruebas/medir_sala.py').read())

Tarda algo mas de un minuto y no hay que tocar nada mientras tanto. Pasa por
cinco tramos de MEDIR segundos (despues de ASENTAR segundos para que se asiente
cada cambio):

  sin sala            /project1/SALA sin cocinar (allowCooking apagado), su latido
                      parado y FASE1 con su Fuentemic y su Fuente de antes
  vacia, entrada      la sala en marcha sin publico, Vista = entrada
  vacia, juego        lo mismo con Vista = juego
  genozilla, entrada  la demo GENoZilla, Vista = entrada
  genozilla, juego    la demo GENoZilla, Vista = juego (la de la demo)

y en cada uno escribe en el Textport los fps DE VERDAD de FASE1 (los latidos de
su motor por segundo de reloj), lo que tarda el latido del motor y lo que se
lleva la sala en CPU y en GPU (la suma de sus operadores, por fotograma). Al
acabar, una tabla con los cinco y lo que cuesta la sala: los fps de FASE1 sin
ella menos los de con ella. Deja la sala como estaba (Demo, Vista, Activa, el
latido y Fuentemic).

Si la sala cuesta poco (unos pocos fps), el requerimiento dice parar aqui y
optimizarla dentro (seccion 8.1). Si cuesta mucho, separarla compensa.

Con la sala ya en su propio proyecto (paso M4), este mismo script en Estratos.toe
mide solo FASE1, en dos tramos: sin demo y con la demo GENoZilla (su director ya
esta en FASE1, la fase 45). Lanzalo con Sala.toe abierto y con Sala.toe cerrado y
compara: lo que cambia es lo que le cuesta a FASE1 hablar con la sala.

Copia y pega la tabla del final.
=============================================================================
"""

CARPETA_MEDIR = 'src'   # relativa a la carpeta del .toe: los scripts en src/, junto a Estratos.toe y Sala.toe
try:
    import os as _os
    for _c in (project.folder + '/src', project.folder):   # TouchDesigner: la carpeta del .toe
        if _os.path.isfile(_c + '/estratos_comun.py'):
            CARPETA_MEDIR = _c.replace('\\', '/')
            break
except NameError:
    CARPETA_MEDIR = '.'   # fuera de TouchDesigner (pruebas): la carpeta del repositorio
ASENTAR = 3.0           # s de espera tras cada cambio
MEDIR = 10.0            # s de medida en cada tramo

MEDIR_SALA = r'''# Modulo de pruebas/medir_sala.py (M0): mide FASE1 con y sin la sala virtual.
# Lo crea y lo lanza medir_sala.py; cada tramo se programa con run() diferido.
import time as _t

FASE1 = '/project1/FASE1'
SALA = '/project1/SALA'
TRAMOS = [('sin sala', None, None), ('vacia, entrada', 'vacia', 'entrada'), ('vacia, juego', 'vacia', 'juego'),
          ('genozilla, entrada', 'genozilla', 'entrada'), ('genozilla, juego', 'genozilla', 'juego')]
ESTADO = dict(k=0, resultados=[], antes=None, foto=None, asentar=3.0, medir=10.0)


def _num(o, attr):
    try:
        return float(getattr(o, attr))
    except Exception:
        return 0.0


def _par(o, nombre):
    p = getattr(o.par, nombre, None) if o is not None else None
    try:
        return p.eval() if p is not None else None
    except Exception:
        return None


def _poner(o, nombre, valor):
    p = getattr(o.par, nombre, None) if o is not None else None
    if p is not None and valor is not None:
        try:
            p.val = valor
        except Exception:
            pass


def _motor():
    b = op(FASE1)
    return b.op('motor').module if b is not None and b.op('motor') is not None else None


def _despues(nombre, seg):
    run("op('%s').module.%s()" % (me.path, nombre), delayMilliSeconds=int(seg * 1000))


def empezar(asentar=3.0, medir=10.0):
    sala, b = op(SALA), op(FASE1)
    if b is None:
        print('MEDIR SALA  no encuentro %s' % FASE1)
        return
    ESTADO.update(k=0, resultados=[], asentar=asentar, medir=medir)
    lat = sala.op('latido_sala') if sala is not None else None
    ESTADO['antes'] = dict(demo=_par(sala, 'Demo'), vista=_par(sala, 'Vista'), activa=_par(sala, 'Activa'),
                           latido=_par(lat, 'active'), cocina=getattr(sala, 'allowCooking', True),
                           fuentemic=_par(b, 'Fuentemic'), chopmic=_par(b, 'Chopmic'), fuente=_par(b, 'Fuente'),
                           demosala=_par(b, 'Demosala'))
    # M4: sin la sala en este proyecto (esta en Sala.toe), FASE1 sin demo y con la GENoZilla (la juega ella)
    tramos = TRAMOS if sala is not None else [('FASE1, sin demo', 'vacia', None), ('FASE1, genozilla', 'genozilla', None)]
    ESTADO['tramos'] = tramos
    print('MEDIR SALA  %d tramos de %g s (+%g s para asentarse): no toques nada hasta la tabla del final'
          % (len(tramos), medir, asentar))
    _tramo()


def _tramo():
    k = ESTADO['k']
    nombre, demo, vista = ESTADO['tramos'][k]
    sala, b = op(SALA), op(FASE1)
    a = ESTADO['antes']
    if sala is not None:
        lat = sala.op('latido_sala')
        if demo is None:                    # sin sala: que no cocine ni le quite nada a FASE1
            _poner(sala, 'Activa', False)
            # dos fotogramas para que la sala le diga a FASE1 que ya no la vea (P con activo 0) antes
            # de pararla; su microfono lo suelta FASE1 sola a los 2 s sin bloques (fase 44 v2)
            run("op('%s').module._apagar()" % me.path, delayFrames=2)
        else:
            sala.allowCooking = True
            _poner(lat, 'active', True)
            _poner(sala, 'Activa', True)
            if getattr(b.par, 'Oirsala', None) is None:     # sin la fase 44 v2: el microfono, a mano
                _poner(b, 'Fuentemic', a['fuentemic'])
                _poner(b, 'Chopmic', a['chopmic'])
            # sala v32 (M3): Demo es una orden a FASE1 (K); FASE1 la juega y la sala se pone su vista
            # de demo al verla por E (unos fotogramas despues): la Vista del tramo, despues
            if getattr(b.par, 'Demosala', None) is not None:
                _poner(b, 'Demosala', demo)
            _poner(sala, 'Demo', demo)
            run("op('%s').module._vista('%s')" % (me.path, vista), delayFrames=15)
    elif demo is not None and getattr(b.par, 'Demosala', None) is not None:
        _poner(b, 'Demosala', demo)         # M4: la sala esta en Sala.toe; la demo, en FASE1
    print('MEDIR SALA  %d/%d %s' % (k + 1, len(ESTADO['tramos']), nombre))
    _despues('_empieza', ESTADO['asentar'])


def _apagar():
    sala = op(SALA)
    _poner(sala.op('latido_sala'), 'active', False)
    sala.allowCooking = False
    b = op(FASE1)
    if (getattr(b.par, 'Oirsala', None) is None and str(_par(b, 'Fuentemic')) == 'chop'
            and SALA in str(_par(b, 'Chopmic'))):
        _poner(b, 'Fuentemic', 'microfono')


def _vista(v):
    _poner(op(SALA), 'Vista', v)


def _cuentas(raiz):
    out = {}
    if raiz is None:
        return out
    for o in raiz.findChildren():
        try:
            out[o.path] = (int(_num(o, 'totalCooks')), o.isCOMP)
        except Exception:
            pass
    return out


def _empieza():
    m = _motor()
    try:
        m.diag_reset()
    except Exception:
        pass
    ESTADO['foto'] = dict(t=_t.time(), frame=int(absTime.frame), sala=_cuentas(op(SALA)))
    _despues('_acaba', ESTADO['medir'])


def _acaba():
    m = _motor()
    f0 = ESTADO['foto']
    seg = max(1e-6, _t.time() - f0['t'])
    n = int(getattr(m, 'DIAG', {}).get('n', 0)) if m is not None else 0
    total = getattr(m, 'DIAG', {}).get('total', [0.0, 0.0]) if m is not None else [0.0, 0.0]
    fps = n / seg
    lat_media = total[0] / n if n else 0.0
    cpu = gpu = 0.0
    sala = op(SALA)
    if sala is not None and getattr(sala, 'allowCooking', True):
        fot = max(1, n)                     # los fotogramas dibujados (el latido del motor)
        for o in sala.findChildren():
            antes = f0['sala'].get(o.path)
            if antes is None or antes[1] or o.isCOMP:
                continue                    # los COMP repetirian lo de sus hijos
            veces = (int(_num(o, 'totalCooks')) - antes[0]) / float(fot)
            if veces > 0:
                cpu += veces * _num(o, 'cpuCookTime')
                gpu += veces * _num(o, 'gpuCookTime')
    nombre = ESTADO['tramos'][ESTADO['k']][0]
    ESTADO['resultados'].append((nombre, fps, lat_media, cpu, gpu, n, seg))
    print('MEDIR SALA  %-20s FASE1 %5.1f fps   latido del motor %5.1f ms   sala CPU %6.1f ms  GPU %6.1f ms'
          % (nombre, fps, lat_media, cpu, gpu))
    ESTADO['k'] += 1
    if ESTADO['k'] < len(ESTADO['tramos']):
        _tramo()
    else:
        _final()


def _final():
    a = ESTADO['antes']
    sala, b = op(SALA), op(FASE1)
    if sala is not None:
        sala.allowCooking = bool(a['cocina'])
        _poner(sala.op('latido_sala'), 'active', a['latido'])
        _poner(sala, 'Activa', a['activa'])
        _poner(sala, 'Demo', a['demo'])
        run("op('%s').module._vista('%s')" % (me.path, a['vista']), delayFrames=15)
    _poner(b, 'Demosala', a['demosala'])       # M3: la demo la juega FASE1
    _poner(b, 'Fuentemic', a['fuentemic'])
    _poner(b, 'Chopmic', a['chopmic'])
    print('')
    print('=' * 92)
    print('M0 · CUANTO CUESTA LA SALA VIRTUAL   (%s)' % getattr(_motor(), 'MOTOR_VERSION', 'motor ?'))
    print('=' * 92)
    print('  %-22s %10s %16s %12s %12s' % ('tramo', 'FASE1 fps', 'latido motor ms', 'sala CPU ms', 'sala GPU ms'))
    for nombre, fps, lat, cpu, gpu, n, seg in ESTADO['resultados']:
        print('  %-22s %10.1f %16.1f %12.1f %12.1f' % (nombre, fps, lat, cpu, gpu))
    r = ESTADO['resultados']
    if len(r) > 1 and r[0][1] > 0:
        peor = min(r[1:], key=lambda x: x[1])
        print('  %s le cuesta a FASE1 hasta %.1f fps (%.0f %%), en «%s»'
              % ('la sala' if sala is not None else 'la demo (su director, en FASE1)',
                 r[0][1] - peor[1], 100.0 * (r[0][1] - peor[1]) / r[0][1], peor[0]))
    if sala is None:
        print('  la sala esta en su propio proyecto (Sala.toe): repitelo con Sala.toe abierto y cerrado y compara')
    print('  (los ms de la sala suman sus operadores: valen para comparar tramos, no como total exacto)')
    print('=' * 92)
'''


def _medir_sala():
    raiz = op('/project1')
    d = raiz.op('medir_sala')
    if d is None:
        d = raiz.create(td.textDAT, 'medir_sala')
        try:
            d.nodeX, d.nodeY = 400, -400
        except Exception:
            pass
    if d.text != MEDIR_SALA:
        d.text = MEDIR_SALA
    d.module.empezar(ASENTAR, MEDIR)


_medir_sala()
