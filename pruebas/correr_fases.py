"""
Ejecuta los scripts de fase en un TouchDesigner simulado y resume lo que
dicen: versiones, lineas FALLO y AUTOPRUEBA de cada uno.

    python3 pruebas/correr_fases.py            # desde cero: base y fases 3 a 42 (las que haya)
    python3 pruebas/correr_fases.py --hasta=fase24   # solo hasta esa fase
    python3 pruebas/correr_fases.py -v         # con todo el Textport

Despues de las fases simula una sesion corta (SEQ1, SEQ2 y bateria por el
camino del MIDI real, fotograma a fotograma; desde la fase 21, onsets del
microfono: palmadas de la sala virtual, que la sesion oye por su microfono
virtual) y evalua todas las expresiones.
Desde la fase 35, una partida del juego «El devorador» (fases 32 a 37, sin Godzilla ni NefanyaMuto): dos
rondas de 60 s con el monstruo, una fila de 3 que lo atrapa, una de 4 que lo
ahoga, un rescate y un brote que crece, por el mismo camino (fotogramas, MIDI y
la tabla de la sala simulada); al final, el recuento y las dos conchas con el
mal donde toca.
Con la sala virtual (sala_virtual v33), la demo GENoZilla de principio a fin
(Demo = genozilla, fotograma a fotograma): los 13 capitulos, la columna
Comprobar de cada uno y, al acabar, los parametros de FASE1 como estaban (las
armas, Fuente y Modojuego). Y las demos de secciones y casos (paseo, probabilidad,
huella y llena), igual. Durante todas, el giro de FASE1 intacto (Barsperturn y la
camara en su sitio) y (sala v21) el mundo de FASE1 sigue adelante: el mismo W, sin
volver atras (ni ciclos, ni conchas, ni escisiones menos) y sin guardarlo para
devolverlo. La fila de la huella, sin conchas, espera con el titulo «Esperando que
el mundo evolucione»; la prueba cierra ciclos (evolucionar) y la fila cava.
Luego relanza cada fase (de la 3 a la ultima) sobre el proyecto ya
avanzado, como al refrescar el motor, y comprueba que el mundo se conserva.
Con --hasta, todo eso solo hasta el corte: relanza las fases que corrio (no
las de despues, que subirian el nivel) y monta la sala (y juega la partida y
las demos) si el corte llega a la fase 40 (SALA_DESDE); antes, sin sala ni
partida, que sin ella no parten del mundo de la bateria completa.
Si existe proyector.py, monta la salida del proyector tras las fases (y la sala) y
la relanza con ellas.
Si existe sala_virtual.py, monta la maqueta de la sala tras las fases (la
sesion la oye por su microfono virtual) y la relanza con ellas. M4: la sala
va en su propio proyecto: un segundo Sim (Sala.toe) junto al de Estratos, en
la misma red (td_simulado.juntar), que solo se hablan por el contrato; en el
de Estratos, sala_virtual.py se niega a montarse.
"""

import contextlib
import io
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import td_simulado  # noqa: E402

FASES = ['fase12_base.py', 'fase3_semilla.py', 'fase4_desborde.py', 'fase5_especies.py',
         'fase6_ciclo.py', 'fase7_erosion.py', 'fase8_conchas.py', 'fase9_arqueologia.py',
         'fase10_direccion.py', 'fase11_piel.py', 'fase12_moduladores.py',
         'fase13_tejido.py', 'fase14_destructores.py', 'fase15_era.py', 'fase16_cortes.py', 'fase17_tiempo.py', 'fase18_escenas.py', 'fase19_modular.py',
         'fase21_microfono.py', 'fase22_camara.py', 'fase23_sala.py', 'fase24_personas.py',
         'fase25_huella.py', 'fase26_borrado.py', 'fase27_clasificacion.py', 'fase28_noche.py',
         'fase29_fila.py', 'fase30_relampago.py', 'fase31_historico.py',
         'fase32_juego.py', 'fase33_monstruo.py', 'fase34_zanjas.py', 'fase35_rescate.py', 'fase36_luzjuego.py',
         'fase37_armas.py', 'fase38_trumpzilla.py', 'fase39_mal.py', 'fase40_godzilla.py',
         'fase41_nefanyamuto.py', 'fase42_godzilla_azul.py', 'fase43_ronda_genozilla.py',
         'fase44_enlace_sala.py', 'fase45_demo_sala.py']
SALA = 'sala_virtual.py'           # no es una fase: la maqueta de la instalacion
RADAR = 'radar_camara.py'          # tampoco: el radar de la camara (desde la fase 24), en Estratos
# con --hasta, la sala se monta tras las fases si el corte llega a esta (sus demos juegan a
# GENoZilla con lo de las fases 32 a 40); antes no, y sin ella no se juega la partida simulada
SALA_DESDE = 'fase40_godzilla.py'
PROYECTOR = 'proyector.py'         # no es una fase: la salida del proyector (mascara del planeta)
# R6 (requerimiento de la Kinect, 16 de diciembre de 2026): los parametros de la sala fisica, con valores
# que no son los de fabrica, siguen igual tras relanzar cada script. Los de aqui y, de los demas de la
# sala (SALA_R6_OTROS), su defecto x 1,2.
SALA_R6 = {'Sensor': 'kinect', 'Alturacamara': 2.7, 'Alturamin': 0.7, 'Alturamax': 2.4, 'Anchosala': 4.5,
           'Fondosala': 4.0, 'Espejo': True, 'Archivofondo': 'fondo_sala_r6.exr'}
SALA_R6_OTROS = ('Separacioncabezas', 'Confirmapersona')
# y estos, que no son fases, despues de relanzarlas (kinect_segura respeta lo razonable)
SALA_R6_SCRIPTS = ['recargar_todo.py', 'perfil_maximo.py', 'kinect_segura.py']     # recargar antes: con el
# perfil maximo (Pradera 1.000.000...) el simulador tarda mucho


def correr(sim, archivo, verbose=False):
    buf = io.StringIO()
    err = None
    with contextlib.redirect_stdout(buf):
        try:
            sim.ejecutar(archivo)
        except Exception as e:
            import traceback
            traceback.print_exc(file=buf)
            err = e
    out = buf.getvalue()
    if verbose:
        print(out)
    lineas = out.splitlines()
    version = next((l.split('EJECUTANDO:')[1].strip() for l in lineas if 'EJECUTANDO:' in l), '?')
    fallos = [l for l in lineas if 'FALLO' in l and 'pegame' not in l]
    auto = [l.strip() for l in lineas if 'AUTOPRUEBA OK' in l or 'AUTOPRUEBA FALLIDA' in l]
    bien = err is None and not fallos and auto and all('OK' in a for a in auto)
    print('%-6s %-24s %s' % ('OK' if bien else 'FALLO', archivo, version[:60]))
    if not bien:
        for l in fallos:
            print('         ' + l.strip())
        if err is not None:
            print('         excepcion: %s' % err)
            print('\n'.join('         ' + l for l in out.splitlines()[-15:]))
        if not auto:
            print('         sin AUTOPRUEBA')
    return bien, out


def sala_r6_poner(base):
    """Pone los valores de SALA_R6 (y los de SALA_R6_OTROS) en FASE1. Devuelve {nombre: valor}."""
    quiero = {}
    for nm, v in SALA_R6.items():
        p = getattr(base.par, nm, None)
        if p is not None:
            p.val = v
            quiero[nm] = p.eval()
    for nm in SALA_R6_OTROS:
        p = getattr(base.par, nm, None)
        if p is not None:
            p.val = float(p.default) * 1.2
            quiero[nm] = p.eval()
    return quiero


def sala_r6_cambios(base, quiero):
    """[(nombre, ahora, el que tenia)] de los parametros de la sala que ya no tienen su valor."""
    out = []
    for nm, v in quiero.items():
        p = getattr(base.par, nm, None)
        ahora = None if p is None else p.eval()
        if isinstance(v, float) and isinstance(ahora, (int, float)):
            if abs(float(ahora) - v) < 1e-6:
                continue
        elif ahora == v:
            continue
        out.append((nm, ahora, v))
    return out


def foto_pars(base):
    """{nombre: valor} de los parametros propios de FASE1 en modo constante (para devolverlos)."""
    out = {}
    for p in list(getattr(base, 'customPars', [])):
        try:
            if getattr(p, 'isPulse', False) or getattr(p, 'readOnly', False) or getattr(p, 'expr', ''):
                continue
            out[p.name] = p.val
        except Exception:
            pass
    return out


def devolver_foto(base, foto):
    for nm, v in foto.items():
        p = getattr(base.par, nm, None)
        if p is not None and p.val != v:
            try:
                p.val = v
            except Exception:
                pass


def sala_de(sim):
    """M4: la sala virtual, en el proyecto que corre junto a sim (Sala.toe) o en sim."""
    for s_ in getattr(sim, 'grupo', [sim]):
        o = s_.op('/project1/SALA')
        if o is not None:
            return o
    return None


def sesion(sim, compases=48, fps=30.0):
    """SEQ1 en semicorcheas, SEQ2 cada 3 pasos y bateria en negras, por los
    bytes MIDI, fotograma a fotograma a 120 BPM. Con la sala virtual, una
    palmada (Palmada) cada dos negras, por su microfono virtual y la cadena
    del microfono (hasta la fase 21 v3, un clic de Simonset). M4: la sala en su
    proyecto; FASE1 la oye por el enlace (A)."""
    base = sim.op('/project1/FASE1')
    sala = sala_de(sim)
    palmada = getattr(sala.par, 'Palmada', None) if sala is not None else None
    mm = base.op('midi_callbacks').module
    paso = 60.0 / 120.0 / 4
    fpp = fps * paso
    notas1 = [60, 62, 64, 60, 67, 64, 62, 60]
    notas2 = [48, 50, 53]
    k = 0
    pend = []
    for f in range(int(compases * 16 * fpp)):
        sim.fotograma(1.0 / fps)
        p = int(f / fpp)
        if p != k or f == 0:
            k = p
            for b in pend:
                mm.onReceiveMIDI(None, 0, 'raw', 0, 0, 0, True, bytes(b))
            pend = []
            n1 = notas1[p % len(notas1)]
            mm.onReceiveMIDI(None, 0, 'raw', 0, 0, 0, True, bytes([0x9C, n1, 90 + p % 30]))
            pend.append([0x8C, n1, 0])
            if p % 3 == 0:
                n2 = notas2[(p // 3) % len(notas2)]
                mm.onReceiveMIDI(None, 0, 'raw', 0, 0, 0, True, bytes([0x9D, n2, 70]))
                pend.append([0x8D, n2, 0])
            if p % 8 == 2 and palmada is not None:
                palmada.pulse()
            if p % 16 == 4 and (p // 64) % 2 == 1:
                mm.onReceiveMIDI(None, 0, 'raw', 0, 0, 0, True, bytes([0x9F, 36 + (p // 16) % 4, 100]))
    return sum((s_.expresiones() for s_ in getattr(sim, 'grupo', [sim])), [])


def partida(sim, fps=30.0, ronda=60.0):
    """La partida de dos rondas. Un director mira el estado del juego y pone a las
    personas en la tabla sala_personas: una fila de 3 sobre la celda del monstruo
    (cae), luego una de 4 (se llena de agua y se ahoga), un rescate de un brote y
    notas del SEQ1 en otro brote (crece). Devuelve lo que paso."""
    base = sim.op('/project1/FASE1')
    m = base.op('motor').module
    mm = base.op('midi_callbacks').module
    tb = base.op('sala_personas')
    base.par.Fuente = 'simulada'
    base.par.Probllegada = 0.0
    base.par.Duracionronda = ronda
    base.par.Rondas = 2
    rgz = getattr(base.par, 'Rondagenozilla', None)     # la partida de dos rondas, sin la ronda GENoZilla
    rgz0 = rgz.eval() if rgz is not None else None
    if rgz is not None:
        rgz.val = False
    base.par.Modojuego = True
    # motor v178: el director pone filas de 3 y 4 casillas contando una celda por casilla, como la
    # sala hasta el motor v177 (Mapeosala = latlon); con la sala en la pantalla, en el centro dos
    # casillas miran a la misma celda. Al acabar, como estaba
    mapeo = getattr(base.par, 'Mapeosala', None)
    mapeo0 = str(mapeo.eval()) if mapeo is not None else None
    if mapeo is not None:
        mapeo.val = 'latlon'
    # comun v118: tras las autopruebas Loncentral ya vuelve a su expresion (sigue al giro); hasta
    # entonces se quedaba en constante y la partida se jugaba con la sala quieta, que es para lo que
    # estan medidas sus filas: quieta mientras dura (en su valor de ahora) y al acabar, su expresion
    lonc = getattr(base.par, 'Loncentral', None)
    lon_e = lonc.expr if lonc is not None and lonc.expr and 'EXPRESSION' in str(lonc.mode) else ''
    if lon_e:
        lonc.val = float(lonc.eval())
    tfila = base.par.Tfila.eval()
    base.par.Tfila = 1.0                # las filas cavan al segundo: el monstruo sigue en su celda
    godz = getattr(base.par, 'Godzilla', None)      # la partida prueba a Trumpzilla solo, como las
    godz0 = godz.eval() if godz is not None else None   # autopruebas de las fases 32 a 39 (comun v91)
    if godz is not None:
        godz.val = False
    nefa = getattr(base.par, 'Nefanyamuto', None)   # y sin NefanyaMuto (fase 41)
    nefa0 = nefa.eval() if nefa is not None else None
    if nefa is not None:
        nefa.val = False
    paso = 60.0 / 120.0 / 4
    fpp = fps * paso
    notas = [60, 62, 64, 65, 67, 69, 71, 72, 74, 76]
    hechos = dict(caidas=0, muertes=0, rescates=0, crece=0, cuatro=0, tres=0, conchas_mal=[])
    fase = ['espera']
    t_fase = [0.0]
    pend = []
    brote_crece = [None, 0]

    def poner(casillas):
        tb.clear()
        tb.appendRow(list(m.SALA_COLS))
        c = m.cfg()
        for k in casillas:
            x, y = m.casilla_xy(c, k)
            tb.appendRow(['%.3f' % x, '%.3f' % y, '1.70'])

    def fila_en(c, W, celda, n):
        k0 = m.casilla_de_celda(c, celda)
        if k0 is None:
            return None
        cols, filas = m.rejilla_sala(c)
        col, fil = k0 % cols, k0 // cols
        ks = [fil * cols + min(cols - 1, max(0, col + d)) for d in range(-(n // 2), n - n // 2)]
        return sorted(set(ks)) if len(set(ks)) == n else None

    poner([])
    n_frames = int(2 * ronda * fps) + int(fps)
    for f in range(n_frames):
        for b in pend:
            mm.onReceiveMIDI(None, 0, 'raw', 0, 0, 0, True, bytes(b))
        pend = []
        if f % int(fpp) == 0:
            p = f // int(fpp)
            n1 = notas[p % len(notas)]
            mm.onReceiveMIDI(None, 0, 'raw', 0, 0, 0, True, bytes([0x9C, n1, 100]))
            pend.append([0x8C, n1, 0])
        sim.fotograma(1.0 / fps)
        W, c = m.world(), m.cfg()
        J = W.get('juego')
        if not J:
            continue
        now = W.get('t') or 0.0
        mo = J['mon']
        vivo = mo['estado'] not in ('espera', 'muere') and mo['celda'] is not None
        libre = vivo and mo['estado'] == 'devora' and mo['celda'] not in J['zanjas'] \
            and mo['celda'] not in (W.get('bloqueadas') or {}) and m.casilla_de_celda(c, mo['celda']) is not None
        brotes = [i for i in range(m.N) if W['occ'][i] > 0 and W['sp'][i] == m.MAL
                  and m.casilla_de_celda(c, i) is not None and i not in J['zanjas']]
        if J['estado'] != 'juego':
            fase[0] = 'acabada'
        elif fase[0] == 'espera' and vivo:     # ya aparecio solo (Umbralaparicion)
            fase[0] = 'tres'
            t_fase[0] = now
        elif fase[0] in ('espera', 'reaparece', 'fin') and not vivo and now - J['t0'] > 4.0 \
                and mo['estado'] == 'espera' and m.celda_aparicion(W, c) is not None:
            base.par.Simceldamon = m.celda_aparicion(W, c)      # vacia, fuera de las zanjas
            base.par.Simmonstruo.pulse()
            fase[0] = 'tres' if fase[0] == 'espera' else 'fin'
            t_fase[0] = now
        elif fase[0] in ('tres', 'cuatro') and libre and now - t_fase[0] > 1.0 \
                and (mo.get('comidos', 0) >= 3 or fase[0] == 'cuatro'):    # v137: antes ha dejado algun brote
            n = 3 if fase[0] == 'tres' else 4
            ks = fila_en(c, W, mo['celda'], n)
            if ks:
                poner(ks)
                hechos[fase[0]] += 1
                fase[0] = 'fila%d' % n
                t_fase[0] = now
        elif fase[0] == 'fila3' and now - t_fase[0] > c['t_fila'] + 1.0:
            poner([])
            fase[0] = 'rescate'
            t_fase[0] = now
        elif fase[0] == 'rescate' and brotes and now - t_fase[0] > 1.0:
            b = brotes[0]
            k0 = m.casilla_de_celda(c, b)
            ks = [k0] + m.casillas_hacia(W, c, m.NEIGH[b], evitar=[k0])[:int(c['aliados'])]
            base.par.Tfila = 60.0           # los cuatro del rescate no cavan
            poner(ks)
            hechos.setdefault('log', []).append(('rescate', round(now - J['t0'], 1), b, ks,
                                                 [m.celda_de_casilla(W, c, k) for k in ks]))
            fase[0] = 'rescatando'
            t_fase[0] = now
        elif fase[0] == 'rescatando' and now - t_fase[0] > c['t_aliados'] + 1.0:
            poner([])
            base.par.Tfila = 1.0
            fase[0] = 'cuatro'
            t_fase[0] = now
        elif fase[0] == 'fila4' and (mo['estado'] == 'muere' or now - t_fase[0] > c['t_fila'] + 8.0):
            poner([])
            fase[0] = 'reaparece'
            t_fase[0] = now
        if brote_crece[0] is None and brotes and fase[0] not in ('rescate', 'rescatando'):
            brote_crece[0], brote_crece[1] = brotes[-1], W['occ'][brotes[-1]]
        if brote_crece[0] is not None and f % int(fpp) == 1:
            x = brote_crece[0]
            if W['sp'][x] == m.MAL and W['occ'][x] > 0:
                mm.onReceiveMIDI(None, 0, 'raw', 0, 0, 0, True, bytes([0x9C, m.cell_note(x), 100]))
                pend.append([0x8C, m.cell_note(x), 0])
                hechos['crece'] = max(hechos['crece'], W['occ'][x] - brote_crece[1])
            else:
                brote_crece[0] = None
        hechos['caidas'] = max(hechos['caidas'], mo.get('caidas', 0))
        if mo['estado'] == 'muere' and mo.get('t_muerte') == now:
            hechos['muertes'] += 1
        hechos['rescates'] = J['rescatados']
        if J['ev'].get('ronda') and J['ev']['ronda'].get('t') == now:
            fase[0] = 'espera'
            brote_crece[0] = None
            poner([])
            base.par.Tfila = 1.0
            hechos['conchas_mal'].append(sorted(i for i, x in enumerate(W['shells'][-1]['sp'])
                                                if x == m.MAL and W['shells'][-1]['occ'][i] > 0))
    W = m.world()
    J = W['juego']
    hechos['resultados'] = [dict(r) for r in J['resultados']]
    hechos['estado'] = J['estado']
    base.par.Modojuego = False
    base.par.Tfila = tfila
    if mapeo is not None:
        mapeo.val = mapeo0
    if lon_e:
        lonc.expr = lon_e               # td_simulado: dar la expresion la pone en modo expresion
    if rgz is not None:
        rgz.val = rgz0
    if godz is not None:
        godz.val = godz0
    if nefa is not None:
        nefa.val = nefa0
    poner([])
    for _ in range(int((base.par.Noche.eval() + 1.0) * fps)):     # que acabe la noche del ultimo entierro
        sim.fotograma(1.0 / fps)
    m.sala_reset()                      # la sala, como estaba: sin densidad ni personas de la partida
    m._SALA['t_img'] = -99.0
    return hechos


def evolucionar(sim, conchas, fps=30.0):
    """sala v21: el mundo de FASE1 como si hubiera evolucionado hasta tener al menos
    'conchas' losetas debajo de cada celda (lo que harian sus ciclos con el tiempo), con la
    misma superficie (_demo_conchas del motor: la prueba, no la demo). Devuelve las
    conchas enterradas."""
    base = sim.op('/project1/FASE1')
    m = base.op('motor').module
    W = m.world()
    n = m._demo_conchas(W, dict(m.cfg(), presencia_activa=False), W.get('t') or 0.0, conchas, range(m.N))
    m._CACHE['inst'] = m._CACHE['tiles'] = m._CACHE['frame'] = None
    sim.fotograma(1.0 / fps)
    return n


class Giro(object):
    """sala v21: lo que una demo no puede hacer al planeta, fotograma a fotograma: cambiar
    Barsperturn, mover la camara (sin Siguecamara), cambiar el mundo por otro (guardarlo y
    devolverlo, o rehacerlo: otro W) ni hacerlo volver atras (menos ciclos, menos conchas,
    menos escisiones)."""

    def __init__(self, base, m):
        self.base, self.m = base, m
        W = m.world()
        self.bpt0, self.W0 = base.par.Barsperturn.eval(), id(W)
        self.prev = self.firma()
        self.fallos = []
        # motor v163: si la camara aun vuelve de perseguir al monstruo del mal, unos segundos
        self.mal = 600 if m._CACHE.get('foco_dir') not in (None, m.CAM_DIR) else 0

    def firma(self):
        W = self.m.world()
        return (W.get('ciclo_n') or 0, len(W['shells']), len(W.get('escisiones', [])))

    def mira(self):
        W = self.m.world()
        f = self.firma()
        if self.base.par.Barsperturn.eval() != self.bpt0:
            self.fallos.append('Barsperturn %s' % self.base.par.Barsperturn.eval())
        # motor v163: la camara persigue al monstruo del mal (Siguemal) mientras esta en escena
        # y unos segundos despues, mientras vuelve a su sitio
        sigue = getattr(self.m, 'celdas_monstruo_mal', None)
        rc = self.m._CACHE.get('rc')        # motor v167: la camara de juego recentra (y vuelve)
        if sigue is not None and sigue() and self.m._p('Siguemal', True):
            self.mal = 600
        elif rc and (rc.get('estado') != 'quieta' or abs(rc.get('d', 0.0)) > 0.0):
            self.mal = 600
        else:
            self.mal = getattr(self, 'mal', 0) - 1
        if self.m._CACHE.get('foco_dir') not in (None, self.m.CAM_DIR) and self.mal <= 0:
            self.fallos.append('camara movida')
        if id(W) != self.W0:
            self.fallos.append('otro mundo (W cambiado por otro)')
        if any(b < a for a, b in zip(self.prev, f)):
            self.fallos.append('vuelve atras: ciclo/conchas/escisiones %s -> %s' % (self.prev, f))
        self.prev = f

    def bien(self):
        return not self.fallos

    def que(self):
        return ('el giro de FASE1 intacto (Barsperturn %s, la camara en su sitio) y el mundo sigue adelante (ciclo '
                '%d, %d conchas)%s' % (self.bpt0, self.prev[0], self.prev[1],
                                       '' if not self.fallos else ' (FALLO: %s)' % '; '.join(sorted(set(self.fallos)))))


class Espejo(object):
    """M3 (fase 45): la demo la juega FASE1 y la sala la dibuja con lo que le llega por E.
    Fotograma a fotograma, la gente que dibuja la sala es la del director de FASE1 (un
    fotograma despues: _ESPEJO['off'] lo descuenta), en el mismo sitio (+-5 cm), y la
    sala esta en vista de demo (Vista = juego)."""

    def __init__(self, sim, demo):
        self.sala = sala_de(sim)
        self.base = sim.op('/project1/FASE1')
        self.dm = self.base.op('demo_sala').module
        self.sm = self.sala.op('sala_motor').module if self.sala is not None else None
        self.demo = demo
        self.n = self.bien = self.gente = self.vista = 0
        self.peor = (0.0, '')

    def mira(self):
        sm, dm = self.sm, self.dm
        if sm is None or not dm._GZ.get('activo') or dm._GZ.get('demo') != self.demo or dm._GZ.get('cap') is None:
            return
        if not sm._GZ.get('activo') or sm._ESPEJO.get('off') is None:
            return                      # la sala aun no lo sabe (su E llega en el fotograma siguiente)
        self.n += 1
        cs = sm.cfg()
        ts = sm.ahora()
        ve = dict((i, (x, z)) for i, x, z, _, _ in sm.personas(cs, ts))
        cd = dict(dm.cfg(), demo=dm.DEMOS.index(self.demo))
        quiere = dict((i, (x, z)) for i, x, z, _, _ in dm.personas(cd, ts - sm._ESPEJO['off']))
        dif = max([0.0] + [math.hypot(ve[i][0] - quiere[i][0], ve[i][1] - quiere[i][1])
                           for i in ve if i in quiere])
        igual = set(ve) == set(quiere) and dif <= 0.05
        self.bien += 1 if igual else 0
        self.gente += len(ve)
        self.vista += 1 if str(self.sala.par.Vista.eval()) == 'juego' else 0
        if not igual and (dif > self.peor[0] or not self.peor[1]):
            self.peor = (dif, 'en %.2f s: la sala dibuja %d, FASE1 tiene %d (a %.2f m)'
                         % (ts, len(ve), len(quiere), dif))

    def resultado(self):
        bien = self.n > 0 and self.bien >= 0.98 * self.n and self.gente > 0 and self.vista == self.n
        return bien, ('la sala dibuja a la gente de FASE1 (E): %d/%d fotogramas iguales, %d personas dibujadas, '
                      'Vista = juego en %d%s' % (self.bien, self.n, self.gente, self.vista,
                                                 '' if bien or not self.peor[1] else ' (peor: %s)' % self.peor[1]))


def genozilla(sim, fps=30.0, fps_mic=60.0):
    """La demo GENoZilla de principio a fin, fotograma a fotograma (el microfono a fps_mic
    en Estatuas y Grito, como en TouchDesigner). Devuelve (resultados [(capitulo, bien,
    que)], parametros de FASE1 como estaban, antes, despues). sala v21: sobre el mundo de
    FASE1 (que antes evoluciona hasta tener conchas que cavar) y sin tocar su giro: al
    salir, el mundo no vuelve atras. M3 (fase 45): la juega FASE1 (Demosala) y la sala la
    dibuja (Espejo)."""
    sala = sala_de(sim)
    base = sim.op('/project1/FASE1')
    dm = base.op('demo_sala').module
    m = base.op('motor').module
    pars = list(dm.ARMAS) + ['Fuente', 'Modojuego', 'Tfila', 'Barsperturn', 'Pasomonstruo', 'Noche', 'Oceano']
    evolucionar(sim, 14)                # v21: conchas para las zanjas, el canal, el grito y la fila (se suman)

    def sala_pars():
        return (str(sala.par.Vista.eval()), str(sala.par.Modoluz.eval())) if sala is not None else ()
    antes = (dict((k, getattr(base.par, k).eval()) for k in pars), sala_pars())
    demo0, bucle0 = str(base.par.Demosala.eval()), bool(base.par.Buclesala.eval())
    base.par.Buclesala = False
    base.par.Guionsala = True
    base.par.Capitulosala = dm.CAP_NOMBRES[0]
    giro = Giro(base, m)
    espejo = Espejo(sim, 'genozilla')
    base.par.Demosala = 'genozilla'
    tope = int((sum(c['dur'] for c in dm.CAPITULOS) + len(dm.CAPITULOS) * dm.TITULO + 10.0) * fps_mic)
    for _ in range(tope):
        dt = 1.0 / (fps_mic if dm._GZ.get('cap') in dm.MIC_CAPS else fps)
        sim.fotograma(dt)
        giro.mira()
        espejo.mira()
        if dm._GZ.get('acabada'):
            break
    res = list(dm._GZ.get('resultados') or [])
    res.append((len(res), giro.bien() and dm._guardado() is None, giro.que()))
    if sala is not None:
        res.append((len(res),) + espejo.resultado())
    sim.fotograma(1.0 / fps)            # M3: la sala ve por E que acabo y vuelve a su pagina Sala
    despues = (dict((k, getattr(base.par, k).eval()) for k in pars), sala_pars())
    base.par.Demosala = demo0
    base.par.Buclesala = bucle0
    sim.fotograma(1.0 / fps)
    return res, antes == despues, antes, despues


def demos_sala(sim, fps=30.0):
    """sala_virtual v30: cada demo de secciones y casos (paseo, probabilidad, huella, llena)
    de principio a fin, fotograma a fotograma. Devuelve {demo: (resultados, parametros de
    FASE1 como estaban, antes, despues)}. sala v21: sobre el mundo de FASE1 tal como esta;
    el giro intacto y el mundo sin volver atras (Giro). La fila de la huella necesita 5
    conchas: primero espera (el titulo lo dice) y, cuando el mundo evoluciona, cava. M3
    (fase 45): la juega FASE1 (Demosala) y la sala la dibuja (Espejo), con el titulo de la
    espera que le llega por E."""
    sala = sala_de(sim)
    base = sim.op('/project1/FASE1')
    dm = base.op('demo_sala').module
    sm = sala.op('sala_motor').module if sala is not None else None
    m = base.op('motor').module
    pars = sorted(set(dm.PARS_CAPITULO) | set(dm.PARS_SECCION))
    out = {}
    demo0, bucle0 = str(base.par.Demosala.eval()), bool(base.par.Buclesala.eval())
    base.par.Buclesala = False
    for demo in ('huella', 'paseo', 'probabilidad', 'llena'):     # v21: la huella primero (pocas conchas)
        base.par.Demosala = 'vacia'
        sim.fotograma(1.0 / fps)
        antes = (dict((k, getattr(base.par, k).eval()) for k in pars if getattr(base.par, k, None) is not None),
                 str(sala.par.Vista.eval()) if sala is not None else None)
        giro = Giro(base, m)
        espejo = Espejo(sim, demo)
        espera = None
        base.par.Demosala = demo
        tope = int((sum(c['dur'] for c in dm.casos(demo)) + len(dm.casos(demo)) * dm.TITULO + 20.0) * fps)
        for _ in range(tope):
            sim.fotograma(1.0 / fps)
            giro.mira()
            espejo.mira()
            if demo == 'huella' and dm._GZ.get('espera') is not None and espera is None:
                # la fila espera a tener conchas que cavar: el titulo lo dice, entero (en FASE1 y,
                # un fotograma despues, en la sala)
                espera = (dm.titulo_texto('nombre'), dm.titulo_texto('sub'), dm.alfa_titulo(dm.ahora()),
                          dm.cabecera_lineas(dm.fase1()))
                sim.fotograma(1.0 / fps)
                en_sala = ((sm.titulo_texto('nombre'), sm.titulo_texto('sub'), sm.titulo_alfa(),
                            sm.cabecera_texto()) if sm is not None else None)
                evolucionar(sim, 6)     # el mundo evoluciona: en la proxima mirada, la fila cava
            if dm._GZ.get('acabada'):
                break
        res = list(dm._GZ.get('resultados') or [])
        res.append((len(res), giro.bien() and dm._guardado() is None, giro.que()))
        if sala is not None:
            res.append((len(res),) + espejo.resultado())
        if demo == 'huella':
            bien_e = (espera is not None and espera[0] == dm.ESPERA_TITULO and 'La fila cava' in espera[1]
                      and 'conchas' in espera[1] and espera[2] == 1.0 and dm.ESPERA_TITULO.lower() in espera[3]
                      and (sm is None or (en_sala[:2] == espera[:2] and en_sala[2] == 1.0
                                          and dm.ESPERA_TITULO.lower() in en_sala[3])))
            res.append((len(res), bien_e, 'sin conchas, La fila cava espera con el titulo %s%s' % (
                ' / '.join(str(x) for x in espera[:3]) if espera else '(no espero)',
                ' (y la sala lo dice igual)' if bien_e and sm is not None else '')))
        base.par.Demosala = 'vacia'
        sim.fotograma(1.0 / fps)
        sim.fotograma(1.0 / fps)        # M3: la sala ve por E que acabo y vuelve a su pagina Sala
        despues = (dict((k, getattr(base.par, k).eval()) for k in pars if getattr(base.par, k, None) is not None),
                   str(sala.par.Vista.eval()) if sala is not None else None)
        out[demo] = (res, antes == despues, antes, despues)
    base.par.Demosala = demo0
    base.par.Buclesala = bucle0
    sim.fotograma(1.0 / fps)
    return out


def duplicados():
    """Funciones de nivel de modulo definidas dos veces en el motor o en comun. Python se
    queda con la ultima sin avisar: al fusionar dos ramas, una funcion nueva con el nombre
    de otra la tapa (motor v115: las dos inundar). [(archivo, nombre, lineas)]"""
    import ast
    out = []
    for f in ('estratos_motor.py', 'estratos_comun.py'):
        with open(os.path.join(REPO, f), encoding='utf-8') as fh:
            arbol = ast.parse(fh.read())
        vistas = {}
        for n in arbol.body:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
                vistas.setdefault(n.name, []).append(n.lineno)
        out += [(f, k, v) for k, v in sorted(vistas.items()) if len(v) > 1]
    return out


def sala_en_estratos(sim):
    """M4: en el proyecto de Estratos (con FASE1), sala_virtual.py se niega a montarse, dice
    que va en Sala.toe y no deja nada (ni /project1/SALA ni nada nuevo en FASE1)."""
    antes = sorted(o_.name for o_ in sim.op('/project1').children)
    antes1 = sorted(o_.name for o_ in sim.op('/project1/FASE1').children)
    buf = io.StringIO()
    err = None
    with contextlib.redirect_stdout(buf):
        try:
            sim.ejecutar(SALA)
        except Exception as e:
            err = e
    despues = sorted(o_.name for o_ in sim.op('/project1').children)
    despues1 = sorted(o_.name for o_ in sim.op('/project1/FASE1').children)
    bien = err is not None and 'Sala.toe' in str(err) and antes == despues and antes1 == despues1
    print('%-6s sala_virtual.py no se monta en el proyecto de Estratos (va en Sala.toe)%s'
          % ('OK' if bien else 'FALLO', '' if bien else ': %s' % (err or 'se monto')))
    return bien


def parar_como_fase44(sala):
    """M4: la sala como llega a Sala.toe desde Estratos.toe: parada por la fase 44 v3 (su
    parar_sala, la de verdad, sacada del script con has_par y setp del comun). Devuelve lo que
    guardo (parada_fase44), copiado."""
    import ast
    import copy
    g = {}
    for archivo, nombres in (('estratos_comun.py', ('has_par', 'setp')),
                             ('fase44_enlace_sala.py', ('TIPOS_PARAR', 'parar_sala'))):
        with open(os.path.join(REPO, archivo), encoding='utf-8') as f:
            arbol = ast.parse(f.read())
        nodos = [n for n in arbol.body
                 if (isinstance(n, ast.FunctionDef) and n.name in nombres)
                 or (isinstance(n, ast.Assign) and any(getattr(t, 'id', None) in nombres for t in n.targets))]
        exec(compile(ast.Module(body=nodos, type_ignores=[]), archivo, 'exec'), g)
    g['parar_sala'](sala)
    return copy.deepcopy(sala.fetch('parada_fase44', None, search=False))


def en_marcha(sala, rec):
    """Tras relanzar sala_virtual.py sobre la sala parada: Allow Cooking, Activa y cada
    operador que paro la fase 44, como estaban. Devuelve (bien, que)."""
    mal = []
    for rel, v in sorted((rec.get('ops') or {}).items()):
        x = sala.op(rel)
        p_ = getattr(x.par, 'active', None) if x is not None else None
        if p_ is None:
            continue
        if v.get('expr'):
            if str(p_.expr) != v['expr'] or 'EXPR' not in str(p_.mode).upper():
                mal.append(rel)
        elif bool(p_.eval()) != bool(v.get('val')):
            mal.append(rel)
    bien = (bool(sala.allowCooking) and bool(sala.par.Activa.eval()) == bool(rec.get('activa', True))
            and sala.fetch('parada_fase44', None, search=False) is None and not mal and bool(rec.get('ops')))
    return bien, ('%d operadores (%s); Activa %s, Allow Cooking %s%s'
                  % (len(rec.get('ops') or {}), ', '.join(sorted(rec.get('ops') or {})), sala.par.Activa.eval(),
                     sala.allowCooking, '; no vuelven: %s' % ', '.join(mal) if mal else ''))


def enlace(sim, frames=3000):
    """La prueba del enlace FASE1 <-> sala virtual (fase 44 y sala_virtual v46): lanza
    pruebas/probar_enlace.py como desde el Textport y corre fotogramas hasta su tabla.
    Devuelve [(canal, bien, que)] y lo que escribio."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sim.ejecutar('pruebas/probar_enlace.py')
        for _ in range(frames):
            sim.fotograma()
            d = sim.op('/project1/probar_enlace')
            if d is not None and d.module.P.get('paso') == 'fin':
                break
    d = sim.op('/project1/probar_enlace')
    return (list(d.module.P['res']) if d is not None else []), buf.getvalue()


def cerrar_sala(sim, fps=60.0):
    """sala_virtual v47 (M2): con la sala cerrada (sin latido, sin P ni microfono), FASE1
    vuelve en SIN_ENLACE s a su Fuente y a su microfono y su leyenda dice SALA  sin enlace;
    al abrirla, se enlaza sola y vuelve a tomar lo que tomaba. M4: se cierra Sala.toe (su
    Sim sale de la red y no avanza) y se vuelve a abrir. Devuelve [(bien, que)]."""
    sala = sala_de(sim)
    sal = sala.sim
    base = sim.op('/project1/FASE1')
    e = base.op('enlace_sala').module
    k = base.op('contrato_sala').module
    m = base.op('motor').module
    lat = sala.op('latido_sala')

    def pars():
        return tuple(str(getattr(base.par, nm).eval()) for nm in ('Fuente', 'Fuentemic', 'Chopmic'))
    g0 = e.guardado()
    tomado = pars()
    antes = (g0.get('fuente', tomado[0]), g0.get('fuentemic', tomado[1]), g0.get('chopmic', tomado[2]))
    out = []
    if sal is not sim:
        sal.cerrar()                    # M4: Sala.toe cerrado: ni su latido, ni su gente, ni su microfono
    else:
        usar0 = bool(sala.par.Usarmic.eval())
        lat.par.active = False
        sala.par.Usarmic = False
    t0 = sim.absTime.seconds
    vuelta = None
    for _ in range(int((k.SIN_ENLACE + 1.0) * fps)):
        sim.fotograma(1.0 / fps)
        if vuelta is None and not e.guardado():
            vuelta = sim.absTime.seconds - t0
    leyenda = m._legend()
    bien = (vuelta is not None and vuelta <= k.SIN_ENLACE + 0.1 and pars() == antes and not e.vivo()
            and '\n  SALA  sin enlace' in leyenda)
    out.append((bien, 'sala cerrada: FASE1 vuelve a lo suyo (Fuente %s, Fuentemic %s, Chopmic %s) en %s s y su '
                      'leyenda dice SALA  sin enlace%s'
                % (pars() + ('%.2f' % vuelta if vuelta is not None else 'nunca',
                             '' if '\n  SALA  sin enlace' in leyenda else ' (no lo dice)'))))
    if sal is not sim:
        sal.abrir()
    else:
        lat.par.active = True
        sala.par.Usarmic = usar0
    t0 = sim.absTime.seconds
    otra = None
    for _ in range(int(2.0 * fps)):
        sim.fotograma(1.0 / fps)
        if otra is None and e.vivo() and pars() == tomado:
            otra = sim.absTime.seconds - t0
    out.append((otra is not None, 'sala abierta otra vez: se enlaza sola y FASE1 vuelve a tomar lo de la sala '
                                  '(Fuente %s, Fuentemic %s, Chopmic %s) en %s s'
                % (pars() + ('%.2f' % otra if otra is not None else 'mas de 2',))))
    return out


def main():
    # las rutas de los scripts son relativas a la raiz del proyecto (CARPETA = '.'): lo que
    # alguno cree fuera del open simulado (la carpeta historico de la fase 31) cae en una
    # carpeta temporal, no en el repositorio
    import tempfile
    os.chdir(tempfile.mkdtemp(prefix='estratos_pruebas_'))
    verbose = '-v' in sys.argv
    hasta = None
    for a in sys.argv[1:]:
        if a.startswith('--hasta='):
            hasta = a.split('=')[1]
    sim = td_simulado.Sim(REPO)
    todo = True
    dup = duplicados()
    print('%-6s funciones definidas dos veces en el motor y en comun: %d' % ('OK' if not dup else 'FALLO', len(dup)))
    for f, k, v in dup:
        print('         %s: %s (lineas %s)' % (f, k, ', '.join(str(x) for x in v)))
    todo = todo and not dup
    corridas = []
    for f in FASES:
        if not os.path.exists(os.path.join(REPO, f)):
            continue
        bien, _ = correr(sim, f, verbose)
        todo = todo and bien
        corridas.append(f)
        if hasta and f.startswith(hasta):
            break
    # la sala, tras las fases, tambien con --hasta si el corte llega a SALA_DESDE: la sesion la
    # oye por su microfono y la partida y las demos parten del mundo que deja, el mismo que
    # en la bateria completa (sin ella, la partida daba otro resultado: un falso FALLO)
    con_sala = os.path.exists(os.path.join(REPO, SALA)) and (not hasta or SALA_DESDE in corridas)
    modoluz0 = alimentar0 = None
    sal = None
    if con_sala:
        # M4: la sala va en su propio proyecto. En el de Estratos, sala_virtual.py se niega; en uno
        # nuevo (Sala.toe), junto al de Estratos en la misma red, se monta y solo habla por el contrato
        bien = sala_en_estratos(sim)
        todo = todo and bien
        sal = td_simulado.Sim(REPO)
        sim.juntar(sal)
        bien, _ = correr(sal, SALA, verbose)
        todo = todo and bien
        # sala_virtual v27: la sala alimenta a FASE1 con su publico (Alimentar; lo prueba su
        # autoprueba). La sesion y la partida son de FASE1, con su propia gente: sin el
        sala = sal.op('/project1/SALA')
        if sala is not None and getattr(sala.par, 'Alimentar', None) is not None:
            alimentar0 = bool(sala.par.Alimentar.eval())
            sala.par.Alimentar = False
        # sala_virtual v30: todas las demos (menos la vacia) toman FASE1 mientras duran; la sesion
        # y la partida son de FASE1 sola: la sala, vacia
        if sala is not None and 'vacia' in list(getattr(sala.par.Demo, 'menuNames', ['vacia'])):
            sala.par.Demo = 'vacia'
        b0 = sim.op('/project1/FASE1')
        if b0 is not None and getattr(b0.par, 'Demosala', None) is not None:     # M3: la juega FASE1
            b0.par.Demosala = 'vacia'
        # sala_virtual v46 (M1): la luz de la sala por defecto es la de la fase 23 por DMX; en la
        # sesion, el microfono virtual oye los clics del estrobo de prueba, como siempre
        if sala is not None and 'prueba' in list(getattr(getattr(sala.par, 'Modoluz', None), 'menuNames', ())):
            modoluz0 = str(sala.par.Modoluz.eval())
            sala.par.Modoluz = 'prueba'
        # M4: FASE1 oye el microfono de la sala por el enlace (A: contrato v4, sus bandas por OSC), como
        # en la instalacion; ya no puede leer audio_mic de otro proyecto. Un fotograma para que la
        # sala vea Alimentar apagado y se enlacen
        sim.fotograma()
    # el proyector va en el proyecto de Estratos (con FASE1), no en Sala.toe
    if os.path.exists(os.path.join(REPO, PROYECTOR)):
        bien, _ = correr(sim, PROYECTOR, verbose)
        todo = todo and bien
    con_radar = os.path.exists(os.path.join(REPO, RADAR)) and 'fase24_personas.py' in corridas
    if con_radar:                       # el radar, en el proyecto de Estratos (con FASE1)
        bien, _ = correr(sim, RADAR, verbose)
        todo = todo and bien
    with contextlib.redirect_stdout(io.StringIO()):
        malas = sesion(sim)
    m = sim.op('/project1/FASE1/motor').module
    W = m.world()
    print('       mundo tras la sesion: %d celdas ocupadas, %d conchas, nivel %d%s'
          % (m.occupied(W), m.n_shells(W), m.cfg()['nivel'],
             ', %d onsets del microfono' % W['mic']['n'] if m.cfg()['nivel'] >= 21 else ''))
    print('%-6s sesion simulada: %d expresiones con error' % ('OK' if not malas else 'FALLO', len(malas)))
    for m_ in malas[:10]:
        print('         %s.%s: %s' % m_)
    if m.cfg()['nivel'] >= 35 and not con_sala and os.path.exists(os.path.join(REPO, SALA)):
        print('       partida simulada: no se juega (--hasta corta antes de %s: sin la sala, su mundo no es '
              'el de la bateria completa)' % SALA_DESDE)
    elif m.cfg()['nivel'] >= 35:        # fases 32 a 37: una partida de dos rondas
        with contextlib.redirect_stdout(io.StringIO()):
            h = partida(sim)
        rs = h['resultados']
        bien = (h['estado'] == 'espera' and len(rs) == 2 and h['tres'] and h['cuatro'] and h['caidas'] >= 1
                and h['muertes'] >= 1 and h['rescates'] >= 1 and h['crece'] >= 1 and len(h['conchas_mal']) == 2
                # motor v162: que una ronda acabe sin mal depende de la partida (el agua de las
                # excavaciones la cambia): basta con que alguna lo tenga y cada concha guarde el suyo
                and all(len(x) == r['mal'] for x, r in zip(h['conchas_mal'], rs)) and any(r['mal'] > 0 for r in rs))
        todo = todo and bien
        print('%-6s partida simulada: %s   caidas %d, ahogados %d, rescates %d, brote +%d, conchas con mal %s'
              % ('OK' if bien else 'FALLO', '  '.join('ronda %d publico %d mal %d (%s)' % (
                  r['ronda'], r['publico'], r['mal'], r['gana']) for r in rs) or 'sin rondas',
                 h['caidas'], h['muertes'], h['rescates'], h['crece'],
                 '/'.join(str(len(x)) for x in h['conchas_mal'])))
        if not bien:
            print('         %s' % dict((k, v) for k, v in h.items() if k != 'resultados'))
        W = m.world()
    sala = sala_de(sim)
    # M3 (fase 45): las demos las juega FASE1 (demo_sala) y la sala, si esta, las dibuja (E): con
    # --hasta antes de la 45, ni demos. sala v21: primero las demos de seccion (la fila de la huella,
    # aun sin conchas, espera); GENoZilla despues (la prueba deja que el mundo evolucione hasta tener
    # conchas para sus zanjas)
    d_demo = sim.op('/project1/FASE1/demo_sala')
    con_demos = con_sala and d_demo is not None
    if con_demos:
        dm = d_demo.module
        with contextlib.redirect_stdout(io.StringIO()):
            r_demos = demos_sala(sim)
        for demo, (res, igual, antes, despues) in r_demos.items():
            # sala v19: y el giro intacto; v21: y el mundo sin volver atras (y la huella, la espera); M3: y
            # la sala la dibuja igual (Espejo)
            n = len(dm.casos(demo)) + (2 if demo == 'huella' else 1) + (1 if sala is not None else 0)
            bien = len(res) == n and all(r[1] for r in res) and igual
            todo = todo and bien
            print('%-6s demo %s (FASE1, en la sala virtual): %d/%d casos comprobados, parametros de FASE1 %s al salir'
                  % ('OK' if bien else 'FALLO', demo, sum(1 for r in res if r[1]), len(res),
                     'como estaban' if igual else 'CAMBIADOS'))
            for k, b, que in res:
                print('         caso %d: %s%s' % (k + 1, '' if b else 'FALLO  ', que))
            if not igual:
                print('         antes   %s' % (antes,))
                print('         despues %s' % (despues,))
        W = m.world()
    if con_demos:
        with contextlib.redirect_stdout(io.StringIO()):
            res, igual, antes, despues = genozilla(sim)
        bien = len(res) == 14 + (1 if sala is not None else 0) and all(r[1] for r in res) and igual
        todo = todo and bien
        print('%-6s demo GENoZilla (FASE1, en la sala virtual): %d/%d capitulos comprobados, parametros de FASE1 %s '
              'al salir' % ('OK' if bien else 'FALLO', sum(1 for r in res if r[1]), len(res),
                            'como estaban' if igual else 'CAMBIADOS'))
        for k, b, que in res:
            if not b or k >= 13:
                print('         %s: %s%s' % ('capitulo %d' % k if k < 13 else ('el giro' if k == 13 else 'la sala'),
                                            '' if b else 'FALLO  ', que))
        if not igual:
            print('         antes   %s' % (antes,))
            print('         despues %s' % (despues,))
        W = m.world()
    # la sala separada (M1, fase 44): canal a canal, lo que FASE1 manda a la sala llega
    if con_sala and sim.op('/project1/FASE1/enlace_sala') is not None:
        sala = sala_de(sim)
        if sala is not None and modoluz0 is not None:
            sala.par.Modoluz = modoluz0     # la luz de la sala, la de la fase 23 otra vez (dmx)
        if sala is not None and alimentar0 is not None:
            sala.par.Alimentar = alimentar0     # la sala alimenta a FASE1 otra vez (P)
        res, _ = enlace(sim)
        for canal, b, que in res:
            print('%-6s enlace %s: %s' % ('OK' if b else 'FALLO', canal, que))
        if not res:
            print('FALLO  enlace: la prueba no acabo')
        todo = todo and bool(res) and all(r[1] for r in res)
        if getattr(sim.op('/project1/FASE1').par, 'Oirsala', None) is not None:
            with contextlib.redirect_stdout(io.StringIO()):
                cierre = cerrar_sala(sim)
            for b, que in cierre:
                print('%-6s %s' % ('OK' if b else 'FALLO', que))
            todo = todo and all(x[0] for x in cierre)
        W = m.world()
    # relanzar sobre el proyecto avanzado: el mundo no se pierde
    antes = (m.occupied(W), list(W['occ']))
    print('relanzando las fases sobre el proyecto en el nivel %d' % m.cfg()['nivel'])
    # sala_virtual v31: con_titulo con el cableado de antes de la v30 (con_rotulo_demo en la
    # entrada 2, donde va con_cabecera): al relanzar, la sala lo vuelve a enchufar bien
    sala = sala_de(sim)
    if sala is not None and sala.op('con_titulo') is not None and sala.op('con_rotulo_demo') is not None:
        sala.op('con_titulo').inputConnectors[1].connect(sala.op('con_rotulo_demo'))
    # M4: la sala, como llega a Sala.toe si se copia de Estratos.toe despues de la fase 44 v3 (que
    # la para): al relanzar sala_virtual.py tiene que andar otra vez
    parada = parar_como_fase44(sala) if con_sala and sala is not None else None
    # solo lo que se corrio: con --hasta, ni las fases de despues del corte (subirian el nivel
    # del proyecto) ni la sala si no se monto (M4: en su proyecto, Sala.toe)
    b1 = sim.op('/project1/FASE1')
    foto = foto_pars(b1)
    r6 = sala_r6_poner(b1)          # R6: la sala con valores que no son los de fabrica
    r6_mal = []

    def r6_mira(script):
        b_ = sim.op('/project1/FASE1')
        for nm, ahora, antes in sala_r6_cambios(b_, r6):
            r6_mal.append((script, nm, ahora, antes))
        p_ = getattr(b_.par, 'Loncentral', None)       # y Loncentral, con su expresion (sigue al giro)
        if p_ is not None and not ('lon_central' in (p_.expr or '') and 'EXPRESSION' in str(p_.mode).upper()):
            r6_mal.append((script, 'Loncentral', 'modo %s' % p_.mode, 'su expresion'))
    for f in corridas[1:] + ([SALA] if con_sala else []):
        if not os.path.exists(os.path.join(REPO, f)):
            continue
        bien, _ = correr(sal if f == SALA else sim, f, verbose)
        todo = todo and bien
        r6_mira(f)
    if os.path.exists(os.path.join(REPO, PROYECTOR)):        # el proyector, en Estratos
        bien, _ = correr(sim, PROYECTOR, verbose)
        todo = todo and bien
        r6_mira(PROYECTOR)
    if con_radar:                       # el radar, al final (relanzar la fase 10 rehace modo)
        bien, _ = correr(sim, RADAR, verbose)
        todo = todo and bien
        r6_mira(RADAR)
    for f in SALA_R6_SCRIPTS:           # R6: los que no son fases (sin autoprueba: solo que no fallen)
        if not os.path.exists(os.path.join(REPO, f)) or (f == 'kinect_segura.py' and 'fase22_camara.py' not in corridas):
            continue
        buf = io.StringIO()
        err = None
        with contextlib.redirect_stdout(buf):
            try:
                sim.ejecutar(f)
                for _ in range(int(sim.fps * 3.5)):         # kinect_segura: su informe, a los 3 s
                    sim.fotograma()
            except Exception as e:
                err = e
        fl = [x for x in buf.getvalue().splitlines() if 'FALLO' in x and 'pegame' not in x]
        bien = err is None and not fl
        print('%-6s %-24s relanzado%s' % ('OK' if bien else 'FALLO', f, '' if err is None else ': %s' % err))
        for x in fl[:8]:
            print('         ' + x.strip()[:300])
        todo = todo and bien
        r6_mira(f)
    print('%-6s la sala (%s) sigue igual tras relanzar cada script (fases, proyector, radar, %s)'
          % ('OK' if not r6_mal else 'FALLO', ', '.join('%s %s' % (k, v) for k, v in sorted(r6.items())),
             ', '.join(SALA_R6_SCRIPTS)))
    for script, nm, ahora, antes in r6_mal[:12]:
        print('         FALLO  %s cambia %s: %r -> %r' % (script, nm, antes, ahora))
    todo = todo and not r6_mal
    devolver_foto(sim.op('/project1/FASE1'), foto)
    if con_sala:
        hay = [o_.path for o_ in sim.op('/project1').children if o_.isCOMP and o_.op('sala_motor') is not None]
        print('%-6s Estratos sin la sala dentro (%s); la sala, en su proyecto (%s)'
              % ('OK' if not hay and sala_de(sim) is not None and sala_de(sim).sim is sal else 'FALLO',
                 ', '.join(hay) or 'ninguna', sala_de(sim).path if sala_de(sim) is not None else 'no esta'))
        todo = todo and not hay
    if parada is not None:
        bien, que = en_marcha(sala_de(sim), parada)
        print('%-6s la sala que la fase 44 paro en Estratos.toe, copiada a Sala.toe: al relanzar sala_virtual.py '
              'anda otra vez como estaba   (%s)' % ('OK' if bien else 'FALLO', que))
        todo = todo and bien
    m = sim.op('/project1/FASE1/motor').module
    W = m.world()
    igual = list(W['occ']) == antes[1]
    print('%-6s el mundo se conserva al relanzar (%d celdas ocupadas)' % ('OK' if igual else 'FALLO', antes[0]))
    with contextlib.redirect_stdout(io.StringIO()):
        malas2 = sesion(sim, compases=4)
    print('%-6s sesion tras relanzar: %d expresiones con error' % ('OK' if not malas2 else 'FALLO', len(malas2)))
    avisos = sorted(set(sim.avisos + (sal.avisos if sal is not None else [])))
    print('%-6s avisos de TouchDesigner: %d' % ('OK' if not avisos else 'FALLO', len(avisos)))
    for ruta, texto in avisos[:10]:
        print('         %s: %s' % (ruta, texto))
    return 0 if todo and not malas and not malas2 and igual and not avisos else 1


if __name__ == '__main__':
    sys.exit(main())
