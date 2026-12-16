"""
=============================================================================
ESTRATOS - FASE 17: TIEMPO (TEMPO, TRANSPORTE Y CAMBIO DE PATTERN)
=============================================================================
Requiere la fase 16. Las senales de tiempo dejan de ser solo reloj y se ven
en el paisaje.

QUE HACE
--------
  PULSO        un contador de beats que avanza con el tempo del proyecto y
               se pone a 0 con el START del BeatStep. Con Masterbeat (la ruta
               de un CHOP, por ejemplo master_beat) sigue su primer canal.
               Todo lo que respira va en fase con el, a saltos de
               stop-motion:
                 naturaleza  el dosel se balancea (Swaymax grados, un vaiven
                             cada dos beats) y las esporas derivan sobre los
                             bosques ramificados;
                 ciudad      trafico de puntos por las carreteras de la fase
                             13 (Trafico por tramo, un tramo cada dos beats:
                             con mas BPM, mas deprisa; faros claros a la ida,
                             pilotos rojos a la vuelta) y ventanas que
                             parpadean en cada beat.
  TRANSPORTE   con la linea de tiempo parada o tras un STOP del BeatStep, el
               pulso se congela: el mundo queda quieto pero visible. PLAY o
               START lo reanudan.
  FRENTE       un cambio de pattern (el aviso de la fase 6: All Notes Off
               sin STOP) lanza una banda de polo sur a polo norte en
               Pasosfrente pasos. Naturaleza: frente meteorologico, una
               banda de nubes que dobla los arboles a su paso y tine la luz.
               Ciudad: una ola de ventanas que se encienden o se apagan.
  BIBLIOTECA   cada pattern deja su firma (las notas de un compas) y su
               estacion (tinte de la luz y ventanas). A mitad del frente se
               compara lo que ya ha sonado: si lo reconoce, el frente
               devuelve el tinte que tuvo la ultima vez (la estacion que
               vuelve); si no, estrena uno.
  LEYENDA      TIEMPO   120 bpm   beat 2/4   frente 6/16   pattern B (conocido)

PROBAR SIN BEATSTEP
-------------------
  Pulsa Frenteprueba: el frente recorre el planeta. Cambia el tempo del
  proyecto y mira el trafico de una ciudad con carreteras. Para la linea de
  tiempo: todo se queda quieto.

LA MEZCLA DE ESPECIES (motor v121, fase 11 v22)
-----------------------------------------------
  Balanceo (naturaleza), trafico (carreteras de la ciudad) y trenes (vias de la
  industria), cada uno en sus celdas del mismo globo.

COMO USARLO
-----------
    exec(open('src/fase17_tiempo.py').read())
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

VERSION = 'fase17 v6  (autoprueba del dosel: un dibujo antes, para que el presupuesto de hojas sea el del mundo de la prueba)'
banner(VERSION)

base = require_base(17)
motor = install_core(base, CARPETA, 17)
m = motor.module

# -----------------------------------------------------------------------------
# PARAMETROS (pagina Fase17)
# -----------------------------------------------------------------------------

page = get_page(base, 'Fase17')
add_par(base, page, 'float', 'Swaymax', 'Balanceo maximo del dosel (grados)', 6.0, 0.0, 30.0)
add_par(base, page, 'int', 'Trafico', 'Puntos de trafico por tramo de carretera', 2, 0, 8, clamp=True)
add_par(base, page, 'int', 'Pasosfrente', 'Pasos que tarda el frente de polo a polo', 16, 1, 128, clamp=True)
add_par(base, page, 'str', 'Masterbeat', 'CHOP de master_beat (vacio: el pulso lo cuenta el motor)', '')
add_par(base, page, 'pulse', 'Frenteprueba', 'Cambio de pattern de prueba: lanza el frente')
add_par(base, page, 'toggle', 'Turno', 'Industria: el frente es un cambio de turno (ola de focos de sodio)', True)
ok('parametros de la fase 17: Swaymax 6, Trafico 2, Pasosfrente 16, Masterbeat, Frenteprueba; v3: Turno')

# la luz cenital, tenida por la estacion; las ventanas de la ciudad, encendidas
if tiempo_al_dia(base):
    ok('luz_principal: su color lo da el motor (la luz fria de la fase 10, tenida por la estacion)')
else:
    info('no pude enlazar el color de luz_principal (cr cg cb): la luz no se tine')
piel_al_dia(base, m)
set_render(base)

leeme(base, 17, """FASE 17 - TIEMPO
  v3, industria: los balancines bombean, las poleas giran y los trenes
  circulan al tempo; el humo sale a bocanadas y la red late. STOP es una
  huelga (todo quieto, el humo tambien). El frente de pattern es un cambio
  de turno: los focos de sodio se encienden o se apagan en ola (Turno).
  Pulso: beats con el tempo, a 0 con el START (o Masterbeat). Naturaleza:
  el dosel se balancea (Swaymax) y las esporas derivan. Ciudad: trafico por
  las carreteras (Trafico por tramo, un tramo cada dos beats) y ventanas que
  parpadean. STOP o la linea de tiempo parada lo congelan.
  Cambio de pattern (All Notes Off sin STOP, o Frenteprueba): un frente de
  polo a polo en Pasosfrente pasos; nubes que doblan los arboles y tinen la
  luz, u ola de ventanas. Biblioteca: el pattern conocido trae su tinte.""")

print_report()


# -----------------------------------------------------------------------------
# AUTOPRUEBA
# -----------------------------------------------------------------------------

def prueba(t):
    m = t.m
    guarda = {}
    for nm in ('Tema', 'Nota', 'Nota2', 'Velprueba', 'Temaenciclo', 'Swaymax', 'Trafico', 'Pasosfrente',
               'Masterbeat', 'Cambioentierra', 'Carreteras'):
        try:
            guarda[nm] = getattr(base.par, nm).eval()
        except Exception:
            pass
    try:
        _prueba(t, m)
        _prueba_mezcla(t, m)        # motor v121: la mezcla de especies
        _prueba_industria(t, m)
    finally:
        for nm, v in guarda.items():
            try:
                getattr(base.par, nm).val = v
            except Exception:
                pass
        m._CACHE['tinte'] = None


def _prueba(t, m):
    import math
    base.par.Velprueba = 100
    base.par.Temaenciclo = False
    base.par.Swaymax = 6.0
    base.par.Trafico = 2
    base.par.Pasosfrente = 16
    base.par.Masterbeat = ''
    base.par.Cambioentierra = False
    base.par.Carreteras = True
    reloj = [absTime.seconds + 100.0]

    def correr(seg, tempo=120.0, playing=True):
        W, c = m.world(), m.cfg()
        for _ in range(int(round(seg * 30))):
            reloj[0] += 1.0 / 30.0
            m.tick(W, c, reloj[0], tempo, playing)
        return W, c

    def zona(pulso, nota, veces=3):
        base.par.Nota = nota
        base.par.Nota2 = nota
        for _ in range(veces):
            m.on_pulse(pulso)

    # 1. el pulso: avanza con el tempo, STOP lo congela, START lo pone a 0
    base.par.Tema = 'naturaleza'
    m.reset_world()
    W = m.world()
    W['tema'] = 0
    correr(0.1)
    b0 = W['pulso']['beat']
    correr(1.0, 120.0)
    b1 = W['pulso']['beat']
    correr(1.0, 60.0)
    b2 = W['pulso']['beat']
    t.check('el pulso avanza con el tempo (2 beats por segundo a 120, 1 a 60)',
            abs((b1 - b0) - 2.0) < 0.1 and abs((b2 - b1) - 1.0) < 0.1, '%.2f y %.2f' % (b1 - b0, b2 - b1))
    t.midi(0xFC)                                # STOP del BeatStep
    W['clock']['stop_t'] = reloj[0]
    correr(1.0)
    b3 = W['pulso']['beat']
    parado = W['pulso']['parado'] and abs(b3 - b2) < 1e-9 and 'PARADO' in m.legend()
    correr(0.5, playing=False)
    W['clock']['stop_t'] = -99.0
    W['clock']['start_t'] = -99.0
    correr(0.5, playing=False)
    t.check('STOP o la linea de tiempo parada congelan el pulso', parado and W['pulso']['beat'] == b3)
    m.clock_start(W, reloj[0])
    W['clock']['start_t'] = reloj[0]
    correr(0.5)
    t.check('START: el pulso empieza en 0 y sigue', 0.9 < W['pulso']['beat'] < 1.1 and not W['pulso']['parado'],
            '%.2f' % W['pulso']['beat'])
    # 2. naturaleza: el dosel se balancea con el beat; las esporas derivan
    zona('Sembrarzona', 64, 4)
    ci, k = m.note_cell(int(base.par.Nota)), 0
    while (k < 10 or m.world()['occ'][ci] < m.cfg()['th_branch']) and k < 200:
        m.on_pulse('Sembrar')                   # hasta ramificar (Umbralram): 10 de fabrica
        k += 1
    W, c = correr(3.0)                          # que crezcan (stop-motion)
    # motor v77: el vaiven lo pone el vertex shader de la piel con uViento (frame_u:
    # viento_amp = Swaymax y el pulso a saltos); las filas del dosel no cambian con el pulso
    # v6: un dibujo antes, para que el presupuesto de hojas (Impostores) sea el de este mundo:
    # el que dejo el mundo de FASE1 (grande, lleno) pasaba el primero a tarjetas (_lod)
    m.build_instances(W, c, reloj[0])
    W['pulso']['beat'] = 0.5
    i0 = m.build_instances(W, c, reloj[0])
    r0 = m.viento_reloj()
    W['pulso']['beat'] = 1.5
    i1 = m.build_instances(W, c, reloj[0])
    r1 = m.viento_reloj()
    veg = [g for g in i0 if g.startswith('mod_veg_') and i0[g]]
    filas_quietas = all([f[3:6] for f in i0[g]] == [f[3:6] for f in i1.get(g, [])] for g in veg)
    lon = [math.atan2(m.normal_i(x)[2], m.normal_i(x)[0]) for x in range(m.N)]
    vaiven = [abs(m.vaiven(r0[0], r0[1], r0[2], lo)) for lo in lon]
    se_mueve = any(abs(m.vaiven(r0[0], r0[1], r0[2], lo) - m.vaiven(r1[0], r1[1], r1[2], lo)) > 0.5 for lo in lon)
    inc = [m.balanceo(W, c, x, 0.5)[0] for x in range(m.N)]
    distinta = ''                       # v5: la primera fila del dosel que cambia con el pulso
    for g in veg:
        a_, b_ = i0[g], i1.get(g, [])
        if [f[3:6] for f in a_] != [f[3:6] for f in b_]:
            k_ = next((k for k in range(min(len(a_), len(b_))) if a_[k][3:6] != b_[k][3:6]), None)
            distinta = ' | %s: %d -> %d filas%s; Detalle %s Ligero %s Impostores %s' % (
                g, len(a_), len(b_), '' if k_ is None else ', la %d: giro %s -> %s, sitio %s -> %s' % (
                    k_, [round(x, 2) for x in a_[k_][3:6]], [round(x, 2) for x in b_[k_][3:6]],
                    [round(x, 3) for x in a_[k_][0:3]], [round(x, 3) for x in b_[k_][0:3]]),
                c.get('detalle'), c.get('ligero'), c.get('impostores'))
            break
    base.par.Swaymax = 0.0
    quieto = m.viento_reloj()[0] == 0.0
    base.par.Swaymax = 6.0
    t.check('naturaleza: el dosel se balancea en fase con el beat en la GPU (uViento: Swaymax %.0f, pulso %.2f -> '
            '%.2f; las filas no cambian con el pulso; Swaymax 0: quieto)' % (r0[0], r0[2], r1[2]),
            veg and filas_quietas and se_mueve and quieto and r0[0] == 6.0 and 0 < max(vaiven) <= 6.5
            and abs(max(inc) - max(vaiven)) < 0.6,
            'hasta %.1f grados; dosel %d grupos%s; filas quietas %s%s; se mueve %s; Swaymax 0 quieto %s; '
            'inclinacion de las filas hasta %.1f; viento %.2f; frente %s'
            % (max(vaiven), len(veg), '' if veg else ' (sin dosel: no crecio)', filas_quietas,
               '' if filas_quietas else ' (cambian: %s)' % ', '.join(
                   g for g in veg if [f[3:6] for f in i0[g]] != [f[3:6] for f in i1.get(g, [])])[:120],
               se_mueve, quieto, max(inc), r0[1], m.progreso_frente(W, c)) + distinta)
    cr = dict(c, respaldo=1)               # Materialrespaldo: un Phong sin shader, el vaiven en las filas
    t.check('con Materialrespaldo el vaiven sigue en las filas; con el shader, en las filas solo el frente',
            all(m.balanceo_filas(W, cr, x, 0.5) == m.balanceo(W, cr, x, 0.5) for x in range(m.N))
            and (m.progreso_frente(W, c) is not None or all(m.balanceo_filas(W, c, x, 0.5) == (0.0, 0.0)
                                                           for x in range(m.N))))
    esporas = [f for f in i0.get('particulas', []) if abs(f[9] - m.COL_ESPORA[0]) < 1e-6]
    t.check('esporas sobre los bosques ramificados', len(esporas) >= 3, '%d' % len(esporas))
    # 3. el frente: Frenteprueba, de polo a polo, y la biblioteca
    pat1 = [60, 64, 67, 72]
    pat2 = [48, 53, 57, 62]

    def tocar(notas, beats):
        W, c = m.world(), m.cfg()
        for k in range(int(beats * 4)):
            m.note_on(W, c, m.GEO, notas[k % len(notas)], 100, reloj[0], 120.0)
            correr(0.125)

    m.world()['oido'] = []                      # lo sembrado tambien suena: empieza limpio
    tocar(pat1, 4)
    m.on_pulse('Frenteprueba')
    W, c = m.world(), m.cfg()
    f = W['frente']
    t.check('Frenteprueba: empieza el frente y la leyenda lo dice', f is not None and 'frente' in m.legend())
    tocar(pat2, 2)                              # medio frente: 8 pasos
    W, c = m.world(), m.cfg()
    q = m.progreso_frente(W, c)
    nubes = [x for x in m.build_instances(W, c, reloj[0]).get('particulas', [])
             if abs(x[10] - m.COL_NUBE[1] * W['frente']['a']['tinte'][1]) < 1e-6] if W['frente'] else []
    lat = math.degrees(math.asin(max(-1.0, min(1.0, nubes[0][1] / math.sqrt(sum(v * v for v in nubes[0][:3]))))))\
        if nubes else 99.0
    t.check('a mitad del frente, una banda de nubes cerca del ecuador (%d nubes)' % len(nubes),
            0.45 <= (q or 0) <= 0.6 and len(nubes) >= 20 and abs(lat) < 25.0, 'latitud %.0f' % lat)
    dobla = [m.balanceo(W, c, x, m.beat_stop(W, c)) for x in range(m.N)
             if abs(m.latitud(x) - m.lat_frente(q)) < 5.0]
    t.check('el frente dobla los arboles hacia el norte', dobla and all(r == 270.0 and i > 10 for i, r in dobla))
    t.check('a mitad del frente se decide el pattern: nuevo (B)',
            W['frente']['pattern'] == 'B' and W['frente']['conocido'] is False
            and [p['nombre'] for p in W['patrones']] == ['A', 'B'])
    m._CACHE['tinte'] = None
    luz = base.op('luz_principal')
    tin = m.tinte_actual(W, c)
    cr = luz.par.cr.eval() if luz is not None and hasattr(luz.par, 'cr') else None
    t.check('el frente tine la luz (luz_principal sigue al motor)',
            cr is not None and abs(cr - m.LUZ_BASE[0] * tin[0]) < 1e-6 and tin != [1.0, 1.0, 1.0],
            'cr %.3f' % (cr or 0))
    tocar(pat2, 2)
    W, c = m.world(), m.cfg()
    t.check('al llegar al polo norte, la estacion del pattern B se queda',
            W['frente'] is None and W['pattern'] == 'B' and W['estacion']['tinte'] == W['patrones'][1]['tinte'])
    m.on_pulse('Frenteprueba')
    tocar(pat1, 4)
    W, c = m.world(), m.cfg()
    t.check('vuelve el pattern A: lo reconoce y trae su tinte (la estacion que vuelve)',
            W['pattern'] == 'A' and W['ev'].get('frente_fin', {}).get('conocido') is True
            and W['estacion']['tinte'] == W['patrones'][0]['tinte'],
            'pattern %s; %s' % (W['pattern'], ' '.join('%s%s' % (p['nombre'], sorted(p['firma'].items())) for p in W['patrones'])))
    t.check('leyenda TIEMPO con bpm, beat y pattern',
            'TIEMPO' in m.legend() and 'bpm' in m.legend() and 'pattern A (conocido)' in m.legend())
    # 4. el aviso de la fase 6 (All Notes Off sin STOP) lanza el frente
    n_pat = len(W['patrones'])
    for ch in range(8):
        m.on_cc(W, c, ch + 1, 123, 0, reloj[0] + 0.001 * ch)
    correr(0.5)
    W = m.world()
    t.check('All Notes Off sin STOP: cambio de pattern y frente', W['frente'] is not None or len(W['patrones']) > n_pat)
    correr(4.0)
    # 5. ciudad: trafico por las carreteras, al tempo; ventanas que parpadean
    base.par.Tema = 'ciudad'
    m.reset_world()
    W = m.world()
    W['tema'] = 1
    zona('Sembrarzona', 64, 2)
    zona('Sembrarzona', 70, 2)
    zona('Sembrarzona2', 40, 3)
    W, c = correr(3.0)
    W['pulso']['beat'] = 0.0
    ins = m.build_instances(W, c, reloj[0])
    vias = W.get('tejido_vias') or []
    faros = [f for f in ins.get('particulas', []) if tuple(f[9:12]) in (m.COL_FARO, m.COL_PILOTO)]
    W['pulso']['beat'] = 0.5
    ins2 = m.build_instances(W, c, reloj[0])
    faros2 = [f for f in ins2.get('particulas', []) if tuple(f[9:12]) in (m.COL_FARO, m.COL_PILOTO)]
    t.check('ciudad: Trafico puntos por tramo de carretera (%d tramos)' % len(vias),
            vias and len(faros) == 2 * len(vias) and W['tiempo']['trafico'] == len(faros))
    t.check('el trafico se mueve con el pulso (a 120 BPM, un tramo cada segundo)',
            faros and [f[:3] for f in faros] != [f[:3] for f in faros2])
    edif = [f for g, filas in ins.items() if g.startswith('mod_edi_') and 'zocalo' not in g
            for f in filas]                 # fase 11 v10: los edificios de la biblioteca
    niveles = set(m.nivel_ventanas(f[12]) for f in edif)
    t.check('ventanas: cada edificio lleva su nivel en el alfa (y el shader las ve desde la fase 17)',
            edif and 4 in niveles and m.ventanas_luz() == 1.0,
            'niveles %s' % ' '.join(str(x) for x in sorted(niveles)))
    parpadea = False
    for b in range(1, 8):
        W['pulso']['beat'] = float(b)
        otro = m.build_instances(W, c, reloj[0])
        e2 = [f for g, filas in otro.items() if g.startswith('mod_edi_') and 'zocalo' not in g
              for f in filas]
        if [round(f[12], 4) for f in e2] != [round(f[12], 4) for f in edif]:
            parpadea = True
            break
    t.check('las ventanas parpadean con el beat', parpadea)
    # 6. ola de ventanas: el frente cambia las ventanas a su paso
    W['estacion'] = dict(tinte=[1.0, 1.0, 1.0], ventanas=1)
    m.on_pulse('Frenteprueba')
    W, c = m.world(), m.cfg()
    W['pulso']['beat'] = W['frente']['beat0'] + 2.0      # mitad del frente
    m.frente_tick(W, c)
    q = m.progreso_frente(W, c)
    bq = m.beat_stop(W, c)
    sur = [x for x in range(m.N) if m.latitud(x) < m.lat_frente(q) - 1.0]
    norte = [x for x in range(m.N) if m.latitud(x) > m.lat_frente(q) + 1.0]
    nv = W['frente']['a']['ventanas']
    apagada, encendida = (0, 3), (1, 4)         # nivel con la estacion apagada / encendida (con parpadeo)
    ola = all(m.ventanas_celda(W, c, x, bq) in (encendida if nv else apagada) for x in sur) \
        and all(m.ventanas_celda(W, c, x, bq) in encendida for x in norte)
    t.check('ciudad: ola de ventanas que se %s al paso del frente' % ('encienden' if nv else 'apagan'),
            sur and norte and ola and nv == 0)


def _prueba_industria(t, m):
    """v3: la industria en el tiempo."""
    tema0 = str(base.par.Tema.eval())
    try:
        _prueba_industria_(t, m)
    finally:
        base.par.Tema = tema0
        base.par.Turno = True


def _prueba_industria_(t, m):
    base.par.Tema = 'industria'
    c = m.cfg()
    i = m.note_cell(64)
    anillo = m.RINGS[m.RING_OF[i]]
    q = anillo.index(i)
    W = m.world()
    m.reset_world()
    W = m.world()
    celdas = [(i, m.ARQ, 8)] + [(anillo[(q + k) % len(anillo)], m.GEO, 3) for k in (2, 3)]
    for x, own, occ in celdas:
        W['occ'][x], W['own'][x], W['sp'][x], W['vel'][x] = occ, own, own, 100
        W['h'][x] = W['vh'][x] = m.height_for(c, occ)
        W['t_nac'][x] = -50.0
    m.cerrar_obras(W, c)
    trenes = lambda ins: [tuple(round(v, 4) for v in f[:3]) for f in ins.get('vagones', [])     # motor v75
                          if tuple(f[9:12]) == (0.18, 0.18, 0.2)]
    # motor v74: el humo lo mueve la GPU con el reloj humo_t (frame_u); sus filas no cambian
    humo = lambda ins: [tuple(round(v, 4) for v in f) for f in ins.get('humo', [])]
    W['pulso']['beat'] = 1.0
    a = m.build_instances(W, c, absTime.seconds + 10.0)
    ra = m.humo_reloj()[0]
    b = m.build_instances(W, c, absTime.seconds + 12.0)      # STOP: el pulso no avanza (huelga)
    rb = m.humo_reloj()[0]
    W['pulso']['beat'] = 2.5
    d = m.build_instances(W, c, absTime.seconds + 12.0)
    rd = m.humo_reloj()[0]
    t.check('industria: %d trenes (locomotoras) y el humo se mueven con el pulso (el reloj del humo %.2f -> '
            '%.2f); con el pulso quieto (STOP, huelga) todo se queda quieto' % (len(trenes(a)), ra, rd),
            trenes(a) and humo(a) and trenes(a) == trenes(b) and ra == rb
            and trenes(a) != trenes(d) and ra != rd and humo(a) == humo(d))
    # el cambio de turno: con el frente a medio pasar, los focos cambian en ola (o no, sin Turno)
    W['estacion'] = dict(tinte=[1.0, 1.0, 1.0], ventanas=1)
    m.on_pulse('Frenteprueba')
    W, c = m.world(), m.cfg()
    W['pulso']['beat'] = W['frente']['beat0'] + 2.0
    m.frente_tick(W, c)
    bq = m.beat_stop(W, c)
    qf = m.progreso_frente(W, c)
    sur = [x for x in range(m.N) if m.latitud(x) < m.lat_frente(qf) - 1.0]
    nv = W['frente']['a']['ventanas']
    con = set(m.ventanas_celda(W, c, x, bq) in ((1, 4) if nv else (0, 3)) for x in sur)
    base.par.Turno = False
    c2 = m.cfg()
    sin = set(m.ventanas_celda(W, c2, x, bq) in (1, 4) for x in sur)
    t.check('cambio de turno: el frente enciende o apaga los focos de sodio a su paso; sin Turno, no',
            con == {True} and sin == {True})


def _prueba_mezcla(t, m):
    """La mezcla de especies (fase 11 v22, motor v121): lo que hace esta fase en un globo con
    las tres especies (un mundo propio: el de la sesion no se toca)."""
    if not hasattr(m, 'autoprueba_mezcla_fase'):
        return
    for texto, bien, detalle in m.autoprueba_mezcla_fase(m.cfg(), 17):
        t.check(texto, bien, detalle)


run_test(base, prueba)
print('  Ahora: con el BeatStep en PLAY, el dosel se balancea y el trafico corre al')
print('  tempo; STOP lo congela. Cambia de pattern: un frente cruza el planeta y la')
print('  luz toma la estacion del pattern (la misma si ya habia sonado).')
print('=' * 66)
