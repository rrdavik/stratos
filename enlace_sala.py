# =============================================================================
# ESTRATOS - EL ENLACE DE FASE1 CON LA SALA VIRTUAL (modulo de FASE1)
# =============================================================================
# Lo carga fase44_enlace_sala.py en el Text DAT FASE1/enlace_sala. FASE1 habla con la
# sala virtual SOLO por los canales de contrato_sala (el Text DAT FASE1/contrato_sala):
# nunca busca el componente de la sala por su ruta. Asi la sala puede estar en este
# proyecto, en Sala.toe o en otra maquina, y con la sala cerrada FASE1 sigue como siempre.
#
#   H  latido    tick() manda uno cada LATIDO_CADA s por osc_sala_out; recibir() apunta
#                los de la sala (osc_sala_in -> osc_sala_cb). Sin latido en SIN_ENLACE s,
#                la leyenda dice SALA  sin enlace y FASE1 vuelve a su Fuente y a su
#                microfono (soltar).
#   V  imagen    spout_sala (Syphon Spout Out TOP): lo monta la fase 44.
#   L  luz       dmx_sala (DMX Out CHOP, Art-Net a Hostsala): lo monta la fase 44.
#   P  personas  (v2) recibir() las escribe en sala_personas, pasadas al suelo de FASE1
#                (a_suelo), y pone Fuente = simulada mientras la sala las mande (con
#                Publicosala). Lo de antes (la Fuente y la tabla) se guarda en el storage
#                de FASE1 (GUARDA: sobrevive a recargar el modulo) y se devuelve al perder
#                el enlace, con activo 0 o sin P en SIN_ENLACE s.
#   A  audio     (v2) audio_sala_in (Touch In CHOP) -> sala_audio (Script CHOP, audio_cook):
#                solo los bloques nuevos (el canal 'bloque'). Con Oirsala y bloques que
#                llegan, Fuentemic = chop y Chopmic = sala_audio; si dejan de llegar, el
#                microfono de antes.
#   K  ordenes   (v3, M3) las ordenes de la sala (demo, caso, siguiente, salir y su
#                geometria) van al modulo demo_sala (fase 45), si esta.
#   la demo      (v3, M3) el director de las demos juega en FASE1 (demo_sala): escribe a
#                su gente en sala_personas con demo_publico (Fuente = simulada; lo de
#                antes, guardado como con P) y, mientras juega, ni los P de la sala ni
#                perder el enlace le quitan la tabla. Al acabar (demo_suelta), FASE1
#                vuelve a lo suyo si la sala no le manda su publico.
#
# El latido de FASE1 lleva en rx lo que FASE1 recibe de la sala; el de la sala, lo que
# la sala recibe de FASE1 (la imagen y los canales DMX): la prueba del enlace los compara.
# =============================================================================

ENLACE_VERSION = ('enlace v3  (M3: las ordenes K de la sala, a demo_sala, y la gente de la demo de FASE1 en '
                  'sala_personas)')
GUARDA = 'sala_guardado'        # en el storage de FASE1: {fuente, tabla, fuentemic, chopmic}

_ENL = dict(enl=None, t_tx=None, n_tx=0, n_rx=0, f_fps=None, t_fps=None, fps=0.0, err=None, otros=0,
            n_p=0, t_p=None, p=None, tabla=None, n_a=0, t_a=None, bloque=None, bloque_visto=None, dup=0,
            n_k=0, t_demo=None)


def contrato():
    return parent().op('contrato_sala').module


def _p(nombre, defecto):
    try:
        p = getattr(parent().par, nombre, None)
        if p is None:
            return defecto
        v = p.eval()
        if isinstance(defecto, bool):
            return bool(v)
        if isinstance(defecto, int):
            return int(v)
        if isinstance(defecto, float):
            return float(v)
        return str(v)
    except Exception:
        return defecto


def _poner(nombre, valor):
    try:
        p = getattr(parent().par, nombre, None)
        if p is not None and valor is not None:
            p.val = valor
            return True
    except Exception:
        pass
    return False


def cfg():
    k = contrato()
    return dict(activo=_p('Enlacesala', True), host=_p('Hostsala', k.HOST_SALA),
                puerto_fase1=_p('Puertofase1', k.PUERTO_FASE1), puerto_sala=_p('Puertosala', k.PUERTO_SALA),
                spout=_p('Spoutsala', k.SPOUT), universo=_p('Universosala', k.UNIVERSO),
                puerto_audio=_p('Puertoaudio', k.PUERTO_AUDIO), publico=_p('Publicosala', True),
                oir=_p('Oirsala', True))


def enlace():
    if _ENL['enl'] is None:
        _ENL['enl'] = contrato().enlace_nuevo()
    return _ENL['enl']


def reiniciar():
    """El enlace como recien abierto (relanzar la fase 44). Lo guardado no se toca."""
    _ENL.update(enl=None, t_tx=None, n_tx=0, n_rx=0, f_fps=None, t_fps=None, fps=0.0, err=None, otros=0,
                n_p=0, t_p=None, p=None, tabla=None, n_a=0, t_a=None, bloque=None, bloque_visto=None, dup=0,
                n_k=0, t_demo=None)


def vivo():
    return contrato().enlace_vivo(enlace(), absTime.seconds)


def _fps(now):
    """Los fotogramas por segundo de verdad de FASE1, entre dos latidos."""
    f = absTime.frame
    if _ENL['t_fps'] is not None and now > _ENL['t_fps']:
        _ENL['fps'] = (f - _ENL['f_fps']) / (now - _ENL['t_fps'])
    _ENL['f_fps'], _ENL['t_fps'] = f, now
    return _ENL['fps']


def rx():
    """Lo que FASE1 recibe de la sala, para el latido (la prueba del enlace)."""
    p = _ENL['p']
    return dict(H=enlace()['n'], P=len(p['personas']) if p else -1, Pn=_ENL['n_p'], A=_ENL['n_a'], K=_ENL['n_k'])


# --- lo guardado (lo que FASE1 tenia antes de ver y oir a la sala) -----------------

def guardado():
    try:
        return dict(parent().fetch(GUARDA, {}, search=False) or {})
    except Exception:
        return {}


def _guardar(g):
    try:
        if g:
            parent().store(GUARDA, g)
        else:
            parent().unstore(GUARDA)
    except Exception:
        pass


def _tabla():
    tb = parent().op('sala_personas')
    return [[c.val for c in tb.row(r)] for r in range(tb.numRows)] if tb is not None else None


def tomar_publico():
    """FASE1 ve al publico de la sala: Fuente = simulada (lo de antes, guardado)."""
    g = guardado()
    if 'fuente' not in g:
        g['fuente'] = _p('Fuente', '')
        g['tabla'] = _tabla()
        _guardar(g)
        _ENL['tabla'] = None
        print('SALA  FASE1 ve al publico de la sala virtual (Fuente = simulada; la de antes, %s)' % g['fuente'])
    if _p('Fuente', '') != 'simulada':
        _poner('Fuente', 'simulada')


def soltar_publico(porque=''):
    """FASE1 vuelve a su Fuente y a su tabla sala_personas."""
    g = guardado()
    if 'fuente' not in g:
        return False
    _poner('Fuente', g.get('fuente'))
    tb = parent().op('sala_personas')
    if tb is not None and g.get('tabla') is not None:
        tb.clear()
        for f in g['tabla']:
            tb.appendRow(f)
    try:
        parent().op('motor').module.sala_reset(cuentas=False)
    except Exception:
        pass
    g.pop('fuente', None)
    g.pop('tabla', None)
    _guardar(g)
    _ENL['tabla'] = None
    print('SALA  FASE1 vuelve a su Fuente (%s)%s' % (_p('Fuente', ''), ': ' + porque if porque else ''))
    return True


def tomar_audio():
    """FASE1 oye el microfono de la sala: Fuentemic = chop, Chopmic = sala_audio."""
    o = parent().op('sala_audio')
    if o is None:
        return
    g = guardado()
    if 'fuentemic' not in g:
        g['fuentemic'] = _p('Fuentemic', '')
        g['chopmic'] = _p('Chopmic', '')
        _guardar(g)
        print('SALA  FASE1 oye el microfono de la sala virtual (Fuentemic = chop, Chopmic = %s)' % o.path)
    if _p('Fuentemic', '') != 'chop':
        _poner('Fuentemic', 'chop')
    if _p('Chopmic', '') != o.path:
        _poner('Chopmic', o.path)


def soltar_audio(porque=''):
    g = guardado()
    if 'fuentemic' not in g:
        return False
    _poner('Fuentemic', g.get('fuentemic'))
    _poner('Chopmic', g.get('chopmic'))
    g.pop('fuentemic', None)
    g.pop('chopmic', None)
    _guardar(g)
    print('SALA  FASE1 vuelve a su microfono (Fuentemic %s)%s' % (_p('Fuentemic', ''), ': ' + porque if porque else ''))
    return True


def soltar_todo(porque=''):
    a = soltar_publico(porque)
    b = soltar_audio(porque)
    return a or b


# --- P: las personas -------------------------------------------------------------

def personas_a_la_tabla(personas):
    """La gente de la sala (x, z, h; origen en el centro) en sala_personas, en el suelo
    de FASE1 (solo cuando cambia)."""
    tb = parent().op('sala_personas')
    if tb is None:
        return False
    k = contrato()
    m = parent().op('motor').module
    c1 = m.cfg()
    filas = []
    for x, z, h in personas:
        xf, yf = k.a_suelo(c1['ancho_sala'], c1['fondo_sala'], x, z)
        filas.append(['%.3f' % xf, '%.3f' % yf, '%.2f' % h])
    if filas == _ENL['tabla']:
        return True
    _ENL['tabla'] = filas
    tb.clear()
    tb.appendRow(list(m.SALA_COLS))
    for f in filas:
        tb.appendRow(f)
    return True


def recibir_personas(args, now=None):
    k = contrato()
    p = k.leer_personas(args)
    if p is None:
        _ENL['otros'] += 1
        return False
    _ENL['n_p'] += 1
    _ENL['p'] = p
    _ENL['t_p'] = absTime.seconds if now is None else now
    if demo_viva(_ENL['t_p']):          # v3: la tabla es de la demo de FASE1 mientras juega
        return True
    if p['activo'] and cfg()['publico']:
        tomar_publico()
        personas_a_la_tabla(p['personas'])
    else:
        soltar_publico('la sala ya no manda su publico' if not p['activo'] else 'Publicosala apagado')
    return True


# --- v3 (M3): la gente de la demo de FASE1 ---------------------------------------

def demo_viva(now=None):
    """La demo de FASE1 (demo_sala) escribe su gente en la tabla (en los ultimos SIN_ENLACE s)."""
    now = absTime.seconds if now is None else now
    return _ENL['t_demo'] is not None and 0.0 <= now - _ENL['t_demo'] <= contrato().SIN_ENLACE


def demo_publico(personas, now=None):
    """La gente de la demo (x, z, h; origen en el centro de la sala) en sala_personas, con
    Fuente = simulada (lo de antes, guardado). personas None: sigue la misma."""
    _ENL['t_demo'] = absTime.seconds if now is None else now
    tomar_publico()
    if personas is not None:
        personas_a_la_tabla(personas)
    return True


def demo_suelta(now=None):
    """La demo acaba: si la sala no manda su publico (P con activo y Publicosala), FASE1
    vuelve ya a su Fuente y a su tabla; si lo manda, la tabla vuelve a ser suya."""
    k = contrato()
    now = absTime.seconds if now is None else now
    _ENL['t_demo'] = None
    p = _ENL['p']
    if (p is not None and p['activo'] and cfg()['publico'] and _ENL['t_p'] is not None
            and 0.0 <= now - _ENL['t_p'] <= k.SIN_ENLACE):
        personas_a_la_tabla(p['personas'])
        return False
    return soltar_publico('acaba la demo')


# --- A: el audio -----------------------------------------------------------------

def _bloque_de(o):
    """El numero del bloque que trae el Touch In (None si no trae)."""
    k = contrato()
    try:
        ch = o[k.CANAL_BLOQUE]
        return float(ch[0]) if ch is not None and len(ch) else None
    except Exception:
        return None


def bloque_nuevo(o):
    """(muestras, rate) del bloque de o (el Touch In) si es nuevo; si no (o no trae
    nada), (None, rate). Cada bloque se lee una sola vez."""
    k = contrato()
    x, rate = None, 44100.0
    b = _bloque_de(o) if o is not None else None
    if b is not None and b != _ENL['bloque']:
        try:
            ch = o[k.CANAL_AUDIO]
            x = [float(v) for v in ch.vals] if ch is not None else None
            rate = float(getattr(o, 'rate', rate) or rate)
        except Exception:
            x = None
        _ENL['bloque'] = b
    elif b is not None:
        _ENL['dup'] += 1
    return x, rate


def audio_cook(scriptOp):
    """onCook de sala_audio: el bloque nuevo del Touch In (audio_sala_in) o una muestra
    de silencio (el motor no lee bloques de menos de 32 muestras)."""
    k = contrato()
    x, rate = bloque_nuevo(parent().op('audio_sala_in'))
    try:
        scriptOp.isTimeSlice = False
    except Exception:
        pass
    scriptOp.clear()
    scriptOp.rate = rate
    if x:
        scriptOp.numSamples = len(x)
        scriptOp.appendChan(k.CANAL_AUDIO).vals = x
    else:
        scriptOp.numSamples = 1
        scriptOp.appendChan(k.CANAL_AUDIO)[0] = 0.0


def _audio_tick(now, o=None):
    """Si llegan bloques nuevos de la sala: el numero de bloques y cuando llego el ultimo."""
    o = parent().op('audio_sala_in') if o is None else o
    b = _bloque_de(o) if o is not None else None
    if b is not None and b != _ENL['bloque_visto']:
        _ENL['bloque_visto'] = b
        _ENL['n_a'] += 1
        _ENL['t_a'] = now


# --- cada fotograma ---------------------------------------------------------------

def tick(frame=None, now=None):
    """Cada fotograma (latido_enlace): el latido a la sala, el audio que llega y, si se
    pierde el enlace (o dejan de llegar las personas o el audio), FASE1 como si no
    hubiera sala. now: la hora (la autoprueba la adelanta)."""
    try:
        k = contrato()
        now = absTime.seconds if now is None else now
        e = enlace()
        c = cfg()
        if k.enlace_mira(e, now) == 'perdido':
            perdido(now)
        _audio_tick(now)
        g = guardado()
        if 'fuente' in g and not demo_viva(now) and (not c['activo'] or not c['publico'] or _ENL['t_p'] is None
                                                     or now - _ENL['t_p'] > k.SIN_ENLACE):
            soltar_publico('no llegan las personas de la sala')
        audio_vivo = _ENL['t_a'] is not None and 0.0 <= now - _ENL['t_a'] <= k.SIN_ENLACE
        if c['activo'] and c['oir'] and audio_vivo and k.enlace_vivo(e, now):
            tomar_audio()
        elif 'fuentemic' in g:
            soltar_audio('no llega el audio de la sala')
        if not c['activo']:
            return
        if _ENL['t_tx'] is None or now - _ENL['t_tx'] >= k.LATIDO_CADA - 1e-6:
            mandar_latido(now)
    except Exception as ex:
        if _ENL['err'] is None:
            _ENL['err'] = repr(ex)[:160]
            print('SALA  FALLO en el enlace: %s' % _ENL['err'])


def mandar_latido(now=None):
    k = contrato()
    now = absTime.seconds if now is None else now
    o = parent().op('osc_sala_out')
    if o is None:
        return False
    eco_t, espera = k.eco_de(enlace(), now)
    o.sendOSC(k.DIR_H, k.latido('fase1', now, absTime.frame, _fps(now), eco_t, espera, rx()))
    _ENL['t_tx'] = now
    _ENL['n_tx'] += 1
    return True


def recibir(direccion, args, now=None):
    """Lo que llega por osc_sala_in (su DAT de callbacks llama aqui)."""
    k = contrato()
    now = absTime.seconds if now is None else now
    _ENL['n_rx'] += 1
    if direccion == k.DIR_H:
        h = k.leer_latido(args)
        if h is None or h['quien'] != 'sala':
            _ENL['otros'] += 1
            return
        if k.enlace_latido(enlace(), h, now):
            vuelto()
        return
    if direccion == k.DIR_P:
        recibir_personas(args, now)
        return
    if direccion == k.DIR_K:            # v3 (M3): las ordenes de la sala, a la demo de FASE1
        _ENL['n_k'] += 1
        d = parent().op('demo_sala')
        if d is not None:
            d.module.recibir_k(args, now)
        return
    _ENL['otros'] += 1


def vuelto():
    """El enlace acaba de volver (o de empezar)."""
    print('SALA  enlazada con la sala virtual (contrato v%d)' % enlace()['version'])


def perdido(now=None):
    """El enlace se acaba de perder: FASE1 sigue sola, con su Fuente y su microfono."""
    print('SALA  sin enlace: la sala virtual no da latido desde hace %g s' % contrato().SIN_ENLACE)
    if demo_viva(now):                     # v3: la demo de FASE1 sigue con su gente; el microfono, si
        soltar_audio('sin enlace')
    else:
        soltar_todo('sin enlace')


def lo_que_recibe_la_sala():
    """dict del rx del ultimo latido de la sala ({} sin enlace)."""
    e = enlace()
    if not vivo() or e.get('h') is None:
        return {}
    return dict(e['h'].get('rx') or {})


def texto(frame=None):
    """La linea de la leyenda de FASE1 (motor, fase 44)."""
    try:
        c = cfg()
        if not c['activo']:
            return '  SALA  enlace apagado (Enlacesala): FASE1 no habla con la sala virtual'
        k = contrato()
        e = enlace()
        now = absTime.seconds
        if not k.enlace_vivo(e, now):
            return '  SALA  sin enlace   (latido a %s:%d; FASE1 con %s y su microfono)' % (
                c['host'], int(c['puerto_sala']), 'la gente de la demo' if demo_viva(now) else 'su Fuente')
        txt = '  SALA  ' + k.enlace_texto(e, now, 'la sala')
        r = lo_que_recibe_la_sala()
        partes = []
        if r.get('V'):
            partes.append('imagen %s' % r['V'])
        if r.get('L'):
            n = sum(1 for v in k.leer_resumen_dmx(r['L']) if v > 0)
            partes.append('luz %d canales encendidos' % n)
        if partes:
            txt += '   la sala recibe: ' + ', '.join(partes)
        g = guardado()
        de = []
        if 'fuente' in g and demo_viva(now):
            de.append('la gente de la demo')
        elif 'fuente' in g and _ENL['p'] is not None:
            de.append('%d personas' % len(_ENL['p']['personas']))
        if 'fuentemic' in g:
            de.append('su microfono')
        if de:
            txt += '   FASE1 ve y oye: ' + ', '.join(de)
        return txt
    except Exception as ex:
        return '  SALA  fallo en el enlace: %s' % ex
