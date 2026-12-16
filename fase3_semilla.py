"""
=============================================================================
ESTRATOS - FASE 3: LA SEMILLA (OCUPACION Y CRECIMIENTO VERTICAL)
=============================================================================
Se apoya en fase12_base.py (fases 1 y 2). No la rehace: le anade piezas.

QUE HACE
--------
Cada nota del SEQ1 suma 1 a la CARGA de su celda. Cuando la carga llega
al COSTE se dispara un trigger de construccion y la OCUPACION sube 1. El
coste crece con la altura: 1 nota abajo, Costemax (5) en el limite. Cada
nota sube la formacion un escalon / coste: cuanto mas alta, mas despacio
(la frenada). Cada nota hace latir la formacion aunque no construya. El
escalon no es un parametro (v13): lo calcula el motor para que la
formacion suba a escalones iguales de la semilla (Semillafrac) al limite,
que se alcanza en la ocupacion Umbralram (5, pagina Fase4).

    ocupacion 1     semilla (20 % del limite)                    1 nota
    ocupacion 2     brote (40 %)                                 2 notas
    ocupacion 3     crecimiento (60 %)                           4 notas
    ocupacion 4     madurez (80 %)                               7 notas
    ocupacion 5+    LIMITE DE ALTURA = 3,75 x grosor de concha  11 notas
                    (el desbordamiento llega en la fase 4)
El gate decide cuanto sube cada nota: corto, hasta 1/4; ligado, como
mucho Gatemax veces (1,25). Nunca adelanta la altura al escalon que se
esta construyendo. Gatemax 1: el gate no cuenta (v13; antes Gatemode).

El MATERIAL lo fija la velocidad de la primera nota y no vuelve a cambiar:
velocidad alta = pulido, casi metalico; baja = poroso y mate.

RETICULA DE POLO A POLO (v5): cada semitono entre Notapolosur (24, do1)
y Notapolonorte (108, do8) es una celda; los dos polos van entre do1 y
do8. La mas grave es el polo sur, la mas aguda el polo norte, y las de
en medio se reparten en anillos, uno por octava: la clase de nota es el
meridiano. Con do1-do8: un anillo de 11 (do#1-si1), seis de 12 (do2-si7)
y do8 en el polo norte. Fuerarango decide que pasa con las notas de
fuera: plegar por octavas, ignorar o limitar al polo. Los tres estan en
la pagina Fase3. Cambiar el rango rehace la reticula y vacia el mundo.

BALANCEO DEL EJE (v2): ademas del giro al tempo, el eje del planeta se
balancea lentamente hacia la camara y en contra (rx), para ver los dos
polos. Ajeno al reloj del secuenciador; se congela con Pausa.
    Balanceo      amplitud en grados (60); 0 lo apaga (entra y sale en
                  3 s, sin saltos; v13: antes Rotextra)
    Balanceoper   segundos por vaiven completo (90)

PAGINA MAS CORTA (v13): 16 parametros en vez de 22. Fuera Growstep (lo
calcula el motor), Gatemode (Gatemax 1), Rotextra (Balanceo 0) y los tres
ajustes de la luz de las conchas: Luzconchas pasa de interruptor a
intensidad (0 apagada, 1 = pulso 0,35 y reposo 0,10; alcance fijo, 4).
Relanzar cualquier fase los quita de un proyecto anterior conservando lo
que hacian: Gatemode apagado da Gatemax 1, Rotextra apagado Balanceo 0, y
Luzconchas sale de Luzconchaspulso (0,35 = 1).

QUE INSTALA
-----------
  motor             el estado del mundo y toda la logica (estratos_motor.py)
  formas_pulidas    formaciones con material pulido  (+ i_formas_pulidas)
  formas_porosas    formaciones con material poroso  (+ i_formas_porosas)
  formas_callbacks  el Script CHOP que pide al motor las instancias
  pulsos            los botones de la pagina Fase3
Y reescribe midi_callbacks, latido y reticula_callbacks para que pasen por
el motor.

LATIDO Y GATE (v11): mientras la nota esta pulsada (del note on al note
off) la formacion se hincha un 12 % y se tine del color de su
secuenciador; al soltarla, se apaga en ~0,25 s. Una nota corta
da un destello; una ligada, una formacion encendida todo lo que suena.

LUZ DE LA NOTA (v16, motor v125): sin balizas ni loseta. La baliza cian y
la loseta de luz de las fases 1 y 2 se retiran (luz_celda, i_luz_celda y
mat_luz_celda; desde la v9 hasta la v15 la loseta encendia el centro de la
celda; en la v15, Luzcelda y Luzceldaopaca, tambien quitados). La nota se
ve en la formacion que se tine, en la especie (focos del tinte de la piel,
Luzespecie, desde la fase 11) y en las conchas. Interruptor: Luzseq.

COMO USARLO
-----------
Los cuatro archivos tienen que estar en la misma carpeta:
    estratos_motor.py  estratos_comun.py  fase3_semilla.py  (y los demas)

    exec(open('src/fase3_semilla.py').read())

Si cambias de carpeta, cambia tambien CARPETA aqui abajo.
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

VERSION = 'fase3 v16  (sin loseta de luz en la celda: la nota se ve en la especie, motor v125)'
banner(VERSION)

base = require_base(3)
motor = install_core(base, CARPETA, 3)

# -----------------------------------------------------------------------------
# PARAMETROS (pagina Fase3)
# -----------------------------------------------------------------------------

page = get_page(base, 'Fase3')
add_par(base, page, 'float', 'Shellthick', 'Grosor de concha', 0.5, 0.05, 2.0)
add_par(base, page, 'float', 'Alturafactor', 'Limite de altura (x grosor)', 4.25, 1.0, 8.0)
add_par(base, page, 'float', 'Semillafrac', 'Altura de la semilla (x limite)', 0.20, 0.05, 1.0)
add_par(base, page, 'int', 'Costemax', 'Notas por trigger en el limite', 5, 1, 12, clamp=True)
renew_default(base, 'Alturafactor', 3.0, 3.75)
renew_default(base, 'Alturafactor', 3.75, 4.25)   # motor v138: especies algo mas altas
renew_default(base, 'Semillafrac', 0.25, 0.20)
add_par(base, page, 'float', 'Gatemax', GATEMAX_LABEL, 1.25, 1.0, 2.0)
add_par(base, page, 'int', 'Umbralvel', 'Velocidad: pulido a partir de', 64, 1, 127, clamp=True)
add_par(base, page, 'int', 'Velprueba', 'Velocidad de prueba', 100, 1, 127, clamp=True)
add_par(base, page, 'pulse', 'Sembrar', 'Sembrar en Nota (prueba)')
add_par(base, page, 'pulse', 'Resetmundo', 'Vaciar el mundo')
ok('parametros de la fase 3: Shellthick, Alturafactor, Semillafrac, Costemax, Gatemax, '
   'Umbralvel, Velprueba, Sembrar, Resetmundo, Balanceo, Balanceoper')

# -----------------------------------------------------------------------------
# MATERIALES Y GEOMETRIA
# -----------------------------------------------------------------------------

materiales_formas(base)
ok('materiales: mat_pulido (reflejo ancho) y mat_poroso (mate, sin reflejo)')

make_instanced(base, 'formas_porosas', 520, 300, 'mat_poroso')
make_instanced(base, 'formas_pulidas', 520, 380, 'mat_pulido')
set_render(base)

leeme(base, 3, """FASE 3 - LA SEMILLA
  Cada nota del SEQ1 suma carga a su celda; al llegar al coste se
  dispara un trigger y la ocupacion sube 1. El coste sube con la altura,
  de 1 a Costemax (5) en el limite, y cada nota sube menos (frenada):
    1 semilla, 2 brote, 3 crecimiento, 4 madurez, 5+ limite (3,75 x Shellthick).
    Notas: 1, 2, 4, 7 y 11. Costemax 1 = una nota por trigger.
  Gate ligado: como mucho Gatemax (1,25) veces; nunca pasa del escalon.
  El gate largo crece mas que el corto; Gatemax 1, el gate no cuenta.
  El material lo fija la velocidad de la primera nota (Umbralvel):
  pulido o poroso.
  Prueba sin BeatStep: elige Nota (pagina MIDI) y pulsa Sembrar.
  Resetmundo vacia el planeta.
  Balanceo inclina el eje (grados, cada Balanceoper s) para ver los
  polos; 0 lo apaga.""")

print_report()


# -----------------------------------------------------------------------------
# AUTOPRUEBA: notas simuladas por el mismo camino que el MIDI real
# -----------------------------------------------------------------------------

def prueba(t):
    m = t.m
    m.reset_world()
    c = m.cfg()
    i = m.note_cell(64)
    lim = m.limit(c)
    t.midi(0x9C, 0x40, 0x64)                         # mi4, canal 13, vel 100
    W = m.world()
    t.check('1 nota  -> semilla', W['occ'][i] == 1 and abs(W['h'][i] - c['seed_frac'] * lim) < 1e-6,
            'ocupacion %d' % W['occ'][i])
    hs = [W['h'][i]]
    for k in range(3):
        t.midi(0x9C, 0x40, 0x64)
        hs.append(W['h'][i])
    # lo esperado sale del coste del proyecto (Costemax): la nota 1 siembra y
    # cada nota despues suma 1 a la carga, que dispara el trigger al llegar a cost(ocupacion)
    occ_e, carga_e, ks = 1, 0, []
    for k in range(3):
        ks.append(m.cost(c, occ_e))
        carga_e += 1
        if carga_e >= m.cost(c, occ_e):
            occ_e, carga_e = occ_e + 1, 0
    t.check('4 notas -> crecimiento (ocupacion %d)' % occ_e,
            W['occ'][i] == occ_e and hs[-1] > hs[0],
            'ocupacion %d, altura %.2f' % (W['occ'][i], W['h'][i]))
    dif = [hs[k + 1] - hs[k] for k in range(3)]
    t.check('frenada: cada nota sube Growstep / coste (menos cuanto mas cuesta el trigger)',
            all(abs(dif[k] * ks[k] - c['grow_frac'] * lim) < 1e-6 for k in range(3)),
            ' , '.join('%.3f (coste %d)' % (dif[k], ks[k]) for k in range(3)))
    t.check('carga: las notas sin trigger se acumulan (carga %d)' % carga_e,
            W['carga'][i] == carga_e, '%d' % W['carga'][i])
    W2 = m.new_world()
    for k in range(3):
        m.note_on(W2, c, m.GEO, 64, 100, float(k))
    h3 = W2['h'][i]
    m.note_off(W2, c, m.GEO, 64, 2.0 + 10.0, 120.0)   # gate larguisimo
    t.check('gate ligado: como mucho Gatemax y sin pasar del escalon',
            W2['h'][i] <= m.height_for(c, W2['occ'][i] + 1) + 1e-9
            and W2['h'][i] - h3 <= (c['gate_max'] - 1.0) * c['grow_frac'] * lim / 2 + 1e-9,
            '%.3f -> %.3f' % (h3, W2['h'][i]))
    # cuantas notas hacen falta sale de la configuracion del proyecto (Costemax,
    # umbrales...): con los valores de fabrica son 10 hasta la madurez y 11 hasta el limite
    n = 4
    while W['occ'][i] < c['th_branch'] - 1 and n < 200:
        t.midi(0x9C, 0x40, 0x64)
        n += 1
    t.check('%d notas -> madurez, aun bajo el limite' % n,
            W['occ'][i] == c['th_branch'] - 1 and W['h'][i] < lim,
            'ocupacion %d, altura %.2f de %.2f' % (W['occ'][i], W['h'][i], lim))
    while W['occ'][i] < c['th_branch'] and n < 200:
        t.midi(0x9C, 0x40, 0x64)
        n += 1
    o11 = W['occ'][i]
    desborda = c['nivel'] >= 4            # relanzada sobre un proyecto ya avanzado
    t.check('%d notas -> limite de altura' % n + ('' if desborda else ', sin desbordar'),
            abs(W['h'][i] - lim) < 1e-6 and o11 == c['th_branch']
            and (desborda or m.occupied(W) == 1),
            'altura %.2f de %.2f, celdas %d' % (W['h'][i], lim, m.occupied(W)))
    t.check('en el limite cada trigger cuesta Costemax notas',
            m.cost(c, o11) == int(c['cost_max']), '%d' % m.cost(c, o11))
    t.midi(0x90, 0x40, 0x64)                         # canal 1: se ignora
    t.check('nota en el canal 1 ignorada', W['occ'][i] == o11 and W['carga'][i] == 0)
    t.midi(0x9C, 0x30, 0x14)                         # do3, vel 20: porosa
    j = m.note_cell(48)
    t.check('velocidad 20 -> material poroso', W['vel'][j] == 20 and W['vel'][i] == 100)
    W['vh'] = list(W['h'])
    c10 = dict(c)
    c10['nivel'] = min(c10['nivel'], 10)   # las cajas (desde la fase 11 son modelos del tema)
    m._CACHE['inst'] = m.build_instances(W, c10, 0.0)
    chop = base.op('i_formas_pulidas')
    chop.cook(force=True)
    n_pul = chop.numSamples
    chop2 = base.op('i_formas_porosas')
    chop2.cook(force=True)
    t.check('i_formas_pulidas tiene piezas', n_pul >= 3 and chop['ry'] is not None,
            '%d piezas' % n_pul)
    t.check('i_formas_porosas tiene piezas', chop2.numSamples >= 1,
            '%d piezas' % chop2.numSamples)
    leg = m.legend()
    t.check('leyenda MUNDO', 'MUNDO' in leg and ('ocupadas %d/%d' % (m.occupied(W), m.N)) in leg)
    # comun v52: giran y se balancean con 'planeta' (hijas suyas en la jerarquia 3D)
    sin_bal = [n for n in ('nucleo', 'reticula', 'formas_pulidas', 'formas_porosas')
               if not gira_con_planeta(base.op(n))]
    pl = base.op('planeta')
    t.check('balanceo del eje en el planeta: las geometrias son hijas de planeta, que gira y se balancea',
            not sin_bal and pl is not None and "frame_u')['rx']" in (pl.par.rx.expr or '')
            and "frame_u')['ry']" in (pl.par.ry.expr or ''),
            'sin balanceo: %s' % ', '.join(sin_bal) if sin_bal else '')
    # v16 (motor v125): la nota del SEQ1 enciende su celda en la especie (focos del tinte),
    # con su color mientras suena y apagada al rato; sin loseta de luz
    Wl = m.new_world()
    cl_ = dict(c)
    m.note_on(Wl, cl_, m.GEO, 64, 100, 1.0)
    col = m.seq_color(cl_, 1)
    pulso = m.focos_tinte(Wl, cl_, 1.0)
    reposo = m.focos_tinte(Wl, cl_, 5.0)
    t.check('nota del SEQ1: su celda se enciende con su color (foco del tinte) y se apaga despues',
            len(pulso) == 1 and pulso[0][1] == m.note_cell(64) and pulso[0][2] == col
            and pulso[0][0] > 0.99 and not reposo, '%d / %d focos' % (len(pulso), len(reposo)))
    # el latido y la luz duran lo que dura la nota (gate)
    Wg = m.new_world()
    celda = m.note_cell(64)
    m.note_on(Wg, cl_, m.GEO, 64, 100, 10.0)
    f_ = m.focos_tinte(Wg, cl_, 10.6)
    sostenida = m._latido(Wg, celda, 10.6) == 1.0 and len(f_) == 1 and f_[0][0] > 0.99
    m.note_off(Wg, cl_, m.GEO, 64, 10.7, 120.0)
    apagandose = 0.0 < m._latido(Wg, celda, 10.8) < 1.0
    apagada = m._latido(Wg, celda, 12.0) == 0.0
    tenue = not m.focos_tinte(Wg, cl_, 12.0)
    t.check('latido y luz del SEQ: plenos mientras la nota esta pulsada, se apagan al soltarla',
            sostenida and apagandose and apagada and tenue)
    inst_ = m.build_instances(Wl, cl_, 1.0)
    t.check('v16: sin loseta de luz en la celda (ni luz_celda, i_luz_celda, mat_luz_celda, '
            'Luzcelda ni Luzceldaopaca); Luzseq y Luzespecie siguen',
            'luz_celda' not in inst_ and not any(base.op(n) for n in ('luz_celda', 'i_luz_celda', 'mat_luz_celda'))
            and not has_par(base, 'Luzcelda') and not has_par(base, 'Luzceldaopaca')
            and has_par(base, 'Luzseq') and has_par(base, 'Luzespecie')
            and 'luz_celda' not in str(base.op('render').par.geometry.eval()))
    t.check('sin baliza del SEQ1', base.op('baliza') is None and base.op('baliza_chop') is None)
    st = {'ph': 0.0, 'env': 1.0}
    m.wobble_step(st, 0.25, True, False, 60.0, 4.0)      # periodo minimo 5 s
    w = m.wobble_step(st, 1.0 / 60, True, False, 60.0, 5.0)
    t.check('balanceo dentro de la amplitud', 0 < w <= 60.0, '%.1f grados' % w)
    # v13: la pagina mas corta
    fuera = [nm for nm in ('Growstep', 'Gatemode', 'Rotextra', 'Luzconchaspulso',
                           'Luzconchasreposo', 'Luzconchasalcance') if has_par(base, nm)]
    t.check('parametros de la fase 3 sin Growstep, Gatemode, Rotextra ni los ajustes de la luz de las conchas',
            not fuera, 'siguen: %s' % ', '.join(fuera) if fuera else '')
    t.check('Luzconchas es una intensidad (1 = pulso 0,35)',
            abs(m.cfg()['luz_conchas_pulso'] - 0.35 * float(base.par.Luzconchas)) < 1e-9)
    t.check('escalones iguales de la semilla al limite (sin salto en Umbralram)',
            abs(c['seed_frac'] + (c['th_branch'] - 1) * c['grow_frac'] - 1.0) < 1e-9,
            'Growstep calculado %.3f' % c['grow_frac'])
    cg = dict(c, gate_max=1.0)
    cg['gate_mode'] = int(cg['gate_max'] > 1.0 + 1e-6)
    Wq = m.new_world()
    m.note_on(Wq, cg, m.GEO, 64, 100, 0.0)
    m.note_on(Wq, cg, m.GEO, 64, 100, 1.0)
    h_q = Wq['h'][i]
    m.note_off(Wq, cg, m.GEO, 64, 1.01, 120.0)       # gate cortisimo
    t.check('Gatemax 1: el gate no cuenta', abs(Wq['h'][i] - h_q) < 1e-9)
    v = m.world_dir((0.0, 1.0, 0.0), 0.0, 0.0, 90.0)
    t.check('balanceo de 90: el polo mira a la camara', abs(v[2] - 1.0) < 1e-6)
    lo, hi = m.GRID['lo'], m.GRID['hi']
    t.check('Notapolosur y Notapolonorte caen en los polos',
            m.note_cell(lo) == m.POLE_S and m.note_cell(hi) == m.POLE_N
            and m.normal_i(m.POLE_S)[1] < -0.999 and m.normal_i(m.POLE_N)[1] > 0.999,
            '%s %d y %s %d, %d celdas' % (m.note_name(lo), lo, m.note_name(hi), hi, m.N))
    t.check('vecindad simetrica', all(i in m.NEIGH[j] for i in range(m.N) for j in m.NEIGH[i]))
    t.check('fuera de rango: plegar / ignorar / limitar',
            m.fold_note(lo - 1, 0) == lo + 11 and m.fold_note(lo - 1, 1) is None
            and m.fold_note(hi + 5, 2) == hi)


run_test(base, prueba)
print('  Ahora: PLAY en el BeatStep con el SEQ1 sonando.')
print('  Cada nota deja una formacion; las repetidas crecen hasta el limite,')
print('  cada vez mas despacio (11 notas hasta el limite con Costemax 5).')
print('  Sin BeatStep: Nota + Sembrar (pagina MIDI).')
print('  Para empezar de cero: Resetmundo.')
print('=' * 66)
