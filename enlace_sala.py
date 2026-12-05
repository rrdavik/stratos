# =============================================================================
# ESTRATOS - EL ENLACE DE FASE1 CON LA SALA VIRTUAL (modulo de FASE1)
# =============================================================================
# Lo carga fase44_enlace_sala.py en el Text DAT FASE1/enlace_sala. FASE1 habla con la
# sala virtual SOLO por los canales de contrato_sala (el Text DAT FASE1/contrato_sala):
# nunca busca el componente de la sala por su ruta. Asi la sala puede estar en este proyecto, en Sala.toe o
# en otra maquina, y con la sala cerrada FASE1 sigue como siempre.
#
#   H  latido    tick() manda uno cada LATIDO_CADA s por osc_sala_out; recibir() apunta
#                los de la sala (osc_sala_in -> osc_sala_cb). Sin latido en SIN_ENLACE s,
#                la leyenda dice SALA  sin enlace (y en M2, FASE1 vuelve a su Fuente).
#   V  imagen    spout_sala (Syphon Spout Out TOP): lo monta la fase 44.
#   L  luz       dmx_sala (DMX Out CHOP, Art-Net a Hostsala): lo monta la fase 44.
#
# El latido de FASE1 lleva en rx lo que FASE1 recibe de la sala; el de la sala, lo que
# la sala recibe de FASE1 (la imagen y los canales DMX): la prueba del enlace los compara.
# =============================================================================

ENLACE_VERSION = 'enlace v1  (H: latido con eco; la leyenda SALA)'

_ENL = dict(enl=None, t_tx=None, n_tx=0, n_rx=0, f_fps=None, t_fps=None, fps=0.0, err=None, otros=0)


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


def cfg():
    k = contrato()
    return dict(activo=_p('Enlacesala', True), host=_p('Hostsala', k.HOST_SALA),
                puerto_fase1=_p('Puertofase1', k.PUERTO_FASE1), puerto_sala=_p('Puertosala', k.PUERTO_SALA),
                spout=_p('Spoutsala', k.SPOUT), universo=_p('Universosala', k.UNIVERSO))


def enlace():
    if _ENL['enl'] is None:
        _ENL['enl'] = contrato().enlace_nuevo()
    return _ENL['enl']


def reiniciar():
    """El enlace como recien abierto (relanzar la fase 44)."""
    _ENL.update(enl=None, t_tx=None, n_tx=0, n_rx=0, f_fps=None, t_fps=None, fps=0.0, err=None, otros=0)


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
    return dict(H=enlace()['n'])


def tick(frame=None):
    """Cada fotograma (latido_enlace): el latido a la sala y, si se pierde el enlace,
    FASE1 como si no hubiera sala."""
    try:
        k = contrato()
        now = absTime.seconds
        e = enlace()
        if k.enlace_mira(e, now) == 'perdido':
            perdido()
        if not cfg()['activo']:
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


def recibir(direccion, args):
    """Lo que llega por osc_sala_in (su DAT de callbacks llama aqui)."""
    k = contrato()
    now = absTime.seconds
    _ENL['n_rx'] += 1
    if direccion == k.DIR_H:
        h = k.leer_latido(args)
        if h is None or h['quien'] != 'sala':
            _ENL['otros'] += 1
            return
        if k.enlace_latido(enlace(), h, now):
            vuelto()
        return
    _ENL['otros'] += 1


def vuelto():
    """El enlace acaba de volver (o de empezar)."""
    print('SALA  enlazada con la sala virtual (contrato v%d)' % enlace()['version'])


def perdido():
    """El enlace se acaba de perder: FASE1 sigue sola."""
    print('SALA  sin enlace: la sala virtual no da latido desde hace %g s' % contrato().SIN_ENLACE)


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
            return '  SALA  sin enlace   (latido a %s:%d; FASE1 con su Fuente y su microfono)' % (
                c['host'], int(c['puerto_sala']))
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
        return txt
    except Exception as ex:
        return '  SALA  fallo en el enlace: %s' % ex
