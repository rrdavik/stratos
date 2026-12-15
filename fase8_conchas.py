"""
=============================================================================
ESTRATOS - FASE 8: CONCHAS (ENTERRAR EL MUNDO)
=============================================================================
Requiere la fase 7.

QUE HACE
--------
Al terminar cada ciclo de ecosistema (fase 6: lo cierra el mundo):

  1. La capa activa se ENTIERRA: cada celda DEPOSITA una loseta con el
     color de su generacion sobre lo que le queda debajo (su COLUMNA), no
     a una cota comun. Una hondonada que dejo un corte se tapiza y sigue
     siendo hondonada; Colmatacion (0-1) dice cuanto la rellena:
         grosor de la loseta = grosor de la concha + Colmatacion x laguna
         laguna = radio nominal - suelo de la celda
     Las celdas que estaban ocupadas quedan mas claras: los continentes
     se leen en el color. Las formaciones de esa capa se descartan.
     PALETA (motor v26): cada concha de un color. Tono por el angulo
     aureo desde Paletatono, saltando el cian de la cicatriz y el ambar
     del SEQ2 (desde el motor v46, tambien los verdes de los pisos y el
     azul de los rios: 120-275); claro y oscuro alternos; croma de
     mineral (Paletacroma).
     CONCHAS DISCRETAS (v12, motor v53): el suelo no compite con lo
     construido. Luminosidad media Paletaluz (0,35), alternando 0,06
     entre conchas seguidas; la ocupada, solo 0,04 mas clara; Paletacroma
     0,04. Dos conchas seguidas difieren al menos 60 grados de tono y 0,06
     de luminosidad: en un corte, las bandas se leen por el tono.
     TAPA NEUTRA: la cara de arriba de la loseta superior de cada columna
     se mezcla Tapaneutra (0,6) hacia un gris de luminosidad 0,8 x
     Paletaluz (0,28), mate; los flancos conservan el color de su concha, que se ve
     en las paredes de los cortes. Una instancia fina por columna (N mas,
     no el doble). El tinte del secuenciador sigue encima; la cicatriz
     tine tambien la tapa. Valores de antes: Paletaluz 0,57,
     Paletaalterna 0,14, Contrasteocupada 0,12, Paletacroma 0,09,
     Tapaneutra 0.
     PAGINA MAS CORTA (v13): 11 parametros en vez de 14. Paletaalterna
     (0,06) y Contrasteocupada (0,04) quedan fijos, y el gris de la tapa
     sale de Paletaluz (antes Tapaluz): Paletaluz aclara u oscurece todo
     el suelo a la vez. Relanzar cualquier fase los quita de un proyecto
     anterior y avisa si los habias cambiado.
     Calculado de la generacion: cambiar la paleta recolorea lo enterrado.
     Paleta = mineral vuelve a la anterior (ambar y grises).
  2. El planeta engorda el GROSOR de la concha. Con Grosortiempo es
     proporcional a lo que duro su mundo:
         grosor = Shellthick x compases / Ciclomin
     entre 0,25x y Ciclomax / Ciclomin, y nunca mas de Grosormax (1,5):
     con los valores por defecto, de 0,5 (16 compases) a 1,5 (48 o mas).
     El grosor de cada estrato registra cuanto tardo su mundo en
     agotarse. Sin Grosortiempo, siempre Shellthick.
     COMPACTACION (v10, motor v37): la concha nueva aplasta las de
     debajo. Todas pierden la misma fraccion, 1 - e^(-grosor / Cortezamax),
     asi que la corteza tiende a Cortezamax (4) y el planeta deja de
     engordar: las conchas recientes se leen gruesas y las viejas se
     aprietan en vetas finas. El radio sube siempre al menos un 10 % de
     la concha nueva y nunca baja. Cortezamax 0: sin compactar.
  3. El 25 % de la ocupacion de cada celda pasa a la capa nueva (la
     fraccion que no llega a 1 se acumula para el ciclo siguiente). Lo
     heredado vuelve a brotar desde la nueva superficie.

El radio NOMINAL del cuerpo es el tiempo transcurrido, comprimido por la
compactacion: radio del nucleo + suma de los grosores de todas las conchas
(la colmatacion no cuenta). El suelo de cada celda es el nucleo + su
columna; la laguna, lo que falta.

EL HORNEADO (decision tomada)
-----------------------------
El marco habla de hornear cada concha a una textura sobre una esfera.
Aqui la concha es una capa de losetas instanciadas: igual de barata
(una sola geometria), sin shaders, y en la fase 9 permite abrir cortes
quitando losetas y ver las paredes de cada capa con su color.

LUZ EN LAS CONCHAS (Luzconchas, pagina Fase3): una nota tine tenuemente las
4 losetas superiores de su celda, del color de su secuenciador: pulso con
la nota (0,35) y reposo que respira mientras es su ultima celda (0,10).
Luzconchas es la intensidad: 0 la apaga, 1 da esos valores, 2 el doble
(motor v58; antes Luzconchaspulso, Luzconchasreposo y Luzconchasalcance).
Es luz aditiva: no tapa el
color de la generacion, se ve en la sombra y la cicatriz manda.

De cada columna se dibujan sus Maxconchas (24) losetas superiores; bajo
ellas, un ZOCALO (una sola instancia por celda) baja hasta el nucleo. La
esfera del nucleo ya no crece: taparia las hondonadas.

LA CAMARA
---------
La camara de globo (estratos_comun.py, motor v24) encuadra el planeta
entero y retrocede lo justo a cada enterramiento. La fase 10 anade la de
superficie como modo.

V14 (MOTOR V121): LA PALETA CON LA MEZCLA DE ESPECIES
----------------------------------------------------
Con Tema = auto (fase 11 v22) la paleta de las conchas reserva las bandas de
tono de las tres especies (tambien el violeta de la red de la industria): el
globo puede tener industria en cualquier momento. La autoprueba de los colores
de referencia fija Tema naturaleza.

COMO USARLO
-----------
    exec(open('src/fase8_conchas.py').read())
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

VERSION = 'fase8 v15  (autoprueba: sin loseta de luz, el golpe sobre una celda tenida se ve en la especie, motor v125)'
banner(VERSION)

base = require_base(8)
motor = install_core(base, CARPETA, 8)

page = get_page(base, 'Fase8')
add_par(base, page, 'float', 'Herencia', 'Herencia entre conchas', 0.25, 0.0, 1.0)
add_par(base, page, 'int', 'Maxconchas', 'Conchas visibles', 24, 1, 96, clamp=True)
add_par(base, page, 'toggle', 'Grosortiempo', 'Grosor proporcional al ciclo', True)
add_par(base, page, 'float', 'Grosormax', 'Grosor maximo de concha (0: sin limite)', 1.5, 0.0, 8.0)
add_corteza(base)
add_par(base, page, 'float', 'Colmatacion', 'Relleno de las hondonadas al enterrar', 0.0, 0.0, 1.0,
        clamp=True)
add_par(base, page, 'menu', 'Paleta', 'Paleta de las conchas', 'generaciones',
        menu=['generaciones', 'mineral'], menu_labels=['Un color por concha', 'Mineral (anterior)'])
add_par(base, page, 'float', 'Paletatono', 'Tono de la primera concha (grados)', 20.0, 0.0, 360.0)
add_par(base, page, 'float', 'Paletacroma', 'Saturacion de las conchas', 0.04, 0.0, 0.15, clamp=True)
add_par(base, page, 'float', 'Paletaluz', PALETALUZ_LABEL, 0.35, 0.05, 0.95, clamp=True)
add_par(base, page, 'float', 'Tapaneutra', 'Tapa de las losetas hacia el gris (0: como los flancos)', 0.6, 0.0, 1.0,
        clamp=True)
# v12: el defecto de Paletacroma baja de 0,09 a 0,04; un proyecto que seguia en 0,09 pasa al nuevo
try:
    if abs(base.par.Paletacroma.eval() - 0.09) < 1e-9:
        base.par.Paletacroma = 0.04
        info('Paletacroma 0,09 -> 0,04 (el nuevo defecto; vuelve a 0,09 para el aspecto anterior)')
except Exception:
    pass
try:                # y en la tabla de escenas de la fase 18, si sigue con los de antes (0,09 y 0,06)
    tab = base.op('escenas')
    for r in range(1, tab.numRows if tab is not None else 0):
        nuevo = {('naturaleza', '0.09'): '0.04', ('ciudad', '0.06'): '0.03'}.get((tab[r, 0].val, tab[r, 2].val))
        if tab[r, 1].val == 'Paletacroma' and nuevo:
            tab[r, 2] = nuevo
            info('escenas: Paletacroma de %s -> %s' % (tab[r, 0].val, nuevo))
except Exception:
    pass
try:
    base.par.Maxconchas.label = 'Losetas visibles por columna'
except Exception:
    pass
ok('parametros de la fase 8: Herencia (25 %), Maxconchas (24 por columna), Grosortiempo, Grosormax (1,5), '
   'Cortezamax (4), '
   'Colmatacion (0), Paleta (generaciones), Paletatono (20), Paletacroma (0,04), Paletaluz (0,35), '
   'Tapaneutra (0,6)')

make_phong(base, 'mat_estratos', 780, 620, spec=0.0, shin=1, diff=1.0)     # v12: mate
ok('mat_estratos mate (sin especular): las losetas no compiten con los reflejos de mat_pulido')
try:
    l_tapa, l_form = motor.module.jerarquia_suelo(motor.module.cfg())
    if l_tapa <= l_form - motor.module.JERARQUIA_MARGEN:
        ok('jerarquia: la tapa mas clara (L %.2f) queda %.2f por debajo de las formaciones (L %.2f)'
           % (l_tapa, l_form - l_tapa, l_form))
    else:
        info('jerarquia: la tapa mas clara (L %.2f) no queda 0,15 por debajo de las formaciones (L %.2f): '
             'baja Paletaluz o sube Tapaneutra' % (l_tapa, l_form))
except Exception as e:
    info('jerarquia: no pude comprobarla (%s)' % e)
make_instanced(base, 'estratos', 520, 620, 'mat_estratos')
conchas_al_dia(base, motor.module)     # desde la fase 15, las conchas con el shader de la piel
set_render(base)

esfera = base.op('nucleo').op('esfera')
R_EXPR = "parent(2).op('motor').module.nucleo_radius()"   # comun v51: sin absTime (fijo)
done = all(setexpr(esfera, ax, R_EXPR) for ax in ('radx', 'rady', 'radz'))
if done:
    ok('nucleo: esfera fija en el radio base; lo que no se dibuja de cada columna, en su zocalo')
else:
    fail('no pude enlazar el radio del nucleo')


leeme(base, 8, """FASE 8 - CONCHAS
  En cada fin de ciclo cada celda deposita una loseta sobre su columna,
  con el color de su generacion (Paleta: uno distinto por concha): las hondonadas se tapizan (Colmatacion
  las rellena). Conchas discretas: Paletaluz (0,35), Paletacroma (0,04);
  la tapa de arriba, Tapaneutra (0,6) hacia un gris de 0,8 x Paletaluz;
  los flancos, con su color. Grosor: Shellthick x compases / Ciclomin (Grosortiempo),
  entre 0,25x y Ciclomax/Ciclomin, como mucho Grosormax (1,5).
  Cortezamax (4): la concha nueva compacta las viejas; la corteza tiende
  a ese grosor y el planeta deja de engordar (0: sin compactar).
  Radio nominal = nucleo + suma de grosores; suelo = nucleo + columna.
  Herencia (25 %) pasa a la capa nueva. Maxconchas losetas por columna;
  debajo, un zocalo hasta el nucleo, que ya no crece.
  Prueba sin esperar: Forzarciclo (pagina Ciclo).""")

print_report()


def prueba(t):
    import math
    m = t.m
    c = dict(m.cfg())
    c['corteza_max'] = 0.0              # sin compactar: el radio es el tiempo
    c['tapa_neutra'] = 0.0              # sin tapa: una instancia por loseta (la tapa se prueba aparte)
    W = m.new_world()
    i = m.note_cell(64)
    for g in range(4):
        k = 0                           # 16 notas, o las que hagan falta para pasar el limite
        while (k < 16 or W['occ'][i] < c['th_branch'] + 1                 # y heredar al menos 2
               or W['occ'][i] * c['herencia'] + W['resto'][i] < 2.0 - 1e-9) and k < 400:
            m.note_on(W, c, 1, 64, 100, g * 10 + 0.01 * k)
            k += 1
        m.end_cycle(W, c, g * 10 + 9)
    t.check('4 ciclos -> 4 conchas', m.n_shells(W) == 4)
    t.check('el radio crece 4 grosores',
            abs(m.top_radius(W, c) - (c['core_radius'] + 4 * c['shell_thick'])) < 1e-6,
            '%.2f' % m.top_radius(W, c))
    t.check('herencia: la celda insistente sigue ocupada', W['occ'][i] >= 2, str(W['occ'][i]))
    t.check('losetas: una por celda y concha', len(m.build_tiles(W, c, 0.0)) == 4 * m.N)
    # grosor proporcional a la duracion del ciclo
    cmin, cmax = m.cycle_bounds(c)
    th = c['shell_thick']
    cg = dict(c)
    cg['grosor_tiempo'] = 1
    W2 = m.new_world()
    for bars in (1, cmin, 2 * cmin, 10 * cmax):
        m.end_cycle(W2, cg, 0.0, bars)
    gs = [m.shell_th(sh, cg) for sh in W2['shells']]
    gmax = cg['grosor_max'] if cg['grosor_max'] > 0 else 1e9
    want = [min(gmax, x) for x in (th * max(0.25, 1.0 / cmin), th,
                                   th * min(2.0, cmax / float(cmin)), th * cmax / float(cmin))]
    t.check('grosor = Shellthick x compases / Ciclomin, con sus limites',
            all(abs(a - b) < 1e-6 for a, b in zip(gs, want)),
            ' '.join('%.3f' % g for g in gs))
    t.check('radio = nucleo + suma de grosores',
            abs(m.top_radius(W2, cg) - (c['core_radius'] + sum(gs))) < 1e-6,
            '%.3f' % m.top_radius(W2, cg))
    tiles = m.build_tiles(W2, cg, 0.0)
    alturas = [tiles[k][7] / 0.98 for k in range(len(gs))]   # columna de la celda 0
    t.check('cada concha dibuja su grosor', all(abs(a - b) < 1e-6 for a, b in zip(alturas, gs)))
    t.check('ningun grosor pasa de Grosormax', max(gs) <= gmax + 1e-9, '%.3f' % max(gs))
    cg['grosor_tiempo'] = 0
    m.end_cycle(W2, cg, 0.0, 10 * cmax)
    t.check('sin Grosortiempo: Shellthick', abs(m.shell_th(W2['shells'][-1], cg) - th) < 1e-6)
    # columnas: el mundo se deposita sobre el relieve
    c8 = dict(c)
    c8['nivel'] = max(9, c8['nivel'])
    c8['grosor_tiempo'] = 0
    for colm, nombre in ((0.0, '0'), (0.5, '0,5'), (1.0, '1')):
        c8['colmatacion'] = colm
        Wc = m.new_world()
        for g in range(5):
            m.end_cycle(Wc, c8, float(g))
        m.cut(Wc, c8, i, 3, 0, 10.0)
        lg0 = m.laguna(Wc, c8, i)
        s0 = m.suelo(Wc, c8, i)
        otra = (i + m.N // 2) % m.N
        so0 = m.suelo(Wc, c8, otra)
        m.end_cycle(Wc, c8, 11.0)
        lg1 = m.laguna(Wc, c8, i)
        nom_ok = abs(m.radio_nominal(Wc, c8) - (c8['core_radius'] + 6 * th)) < 1e-6
        if colm == 0.0:
            t.check('Colmatacion 0: la loseta nueva empieza en el suelo del corte y la laguna se conserva',
                    abs(m.column_radii(Wc, c8, i)[-1][1] - s0) < 1e-6 and abs(lg1 - lg0) < 1e-6
                    and abs(m.suelo(Wc, c8, otra) - (so0 + th)) < 1e-6 and nom_ok,
                    'laguna %.2f -> %.2f' % (lg0, lg1))
        elif colm == 1.0:
            t.check('Colmatacion 1: todas las celdas quedan en el radio nominal',
                    all(abs(m.suelo(Wc, c8, x) - m.radio_nominal(Wc, c8)) < 1e-6 for x in range(m.N))
                    and nom_ok)
        else:
            t.check('Colmatacion %s: la laguna se reduce a la mitad' % nombre,
                    abs(lg1 - 0.5 * lg0) < 1e-6 and nom_ok, 'laguna %.2f -> %.2f' % (lg0, lg1))
    # zocalo y Maxconchas por columna
    c8['colmatacion'] = 0.0
    c8['max_shells'] = 4
    Wz = m.new_world()
    for g in range(7):
        m.end_cycle(Wz, c8, float(g))
    tz = m.build_tiles(Wz, c8, 0.0)
    zc = m.zocalo_color(c8)
    zoc = [r for r in tz if abs(r[9] - zc[0]) < 1e-6 and abs(r[10] - zc[1]) < 1e-6]
    t.check('Maxconchas por columna: 4 losetas y un zocalo por celda',
            len(tz) == m.N * 5 and len(zoc) == m.N and len(tz) <= m.N * (c8['max_shells'] + 1),
            '%d instancias, %d zocalos' % (len(tz), len(zoc)))
    t.check('el nucleo no crece', abs(m.nucleo_radius() - c['core_radius']) < 1e-6)
    # compactacion (v10, motor v37): la corteza tiende a Cortezamax
    cz = dict(c)
    cz.update(nivel=max(9, c['nivel']), grosor_tiempo=0, colmatacion=0.0, corteza_max=4.0)
    Wk = m.new_world()
    radios = [cz['core_radius']]
    for g in range(40):
        m.end_cycle(Wk, cz, float(g))
        radios.append(m.top_radius(Wk, cz))
    gk = [m.shell_th(sh, cz) for sh in Wk['shells']]
    sube = all(b - a >= m.COMPACTA_CRECE * th - 1e-9 for a, b in zip(radios, radios[1:]))
    t.check('Cortezamax 4: el radio nunca baja y sube al menos un 10 % de cada concha', sube)
    t.check('Cortezamax 4: 40 conchas de %.2f dejan una corteza de menos de 6 (sin compactar, %.0f)'
            % (th, 40 * th), radios[-1] - cz['core_radius'] < 6.0, '%.2f' % (radios[-1] - cz['core_radius']))
    t.check('la concha nueva conserva su grosor; las viejas, mas finas cuanto mas hondas',
            abs(gk[-1] - th) < 1e-9 and all(a <= b + 1e-12 for a, b in zip(gk, gk[1:])) and gk[0] < 0.2 * th,
            '%.3f ... %.3f' % (gk[0], gk[-1]))
    t.check('compactada, cada columna sigue en el radio nominal',
            all(abs(m.suelo(Wk, cz, x) - m.top_radius(Wk, cz)) < 1e-6 for x in range(m.N)))
    Wq = m.new_world()
    for g in range(5):
        m.end_cycle(Wq, cz, float(g))
    m.cut(Wq, cz, i, 3, 0, 10.0)
    lq0 = m.laguna(Wq, cz, i)
    m.end_cycle(Wq, cz, 11.0)
    t.check('la laguna de un corte se compacta como sus conchas',
            0 < Wq['compacta'] < 1 and abs(m.laguna(Wq, cz, i) - lq0 * Wq['compacta']) < 1e-6,
            '%.3f -> %.3f (x%.3f)' % (lq0, m.laguna(Wq, cz, i), Wq['compacta']))
    # paleta de generaciones
    cp = dict(c)
    cp.update(paleta=0, paleta_tono=20.0, paleta_croma=0.04, paleta_luz=0.35, paleta_alterna=0.06,
              contraste_ocupada=0.04, tapa_neutra=0.0, tapa_luz=0.28, tema_auto=0,   # v14: Tema fijo

              nivel=min(c['nivel'], 14))          # desde la fase 15 la concha lleva la materia de su tema

    def oklch(n, ocup):
        return m.palette_l(cp, n, ocup), m.palette_hue(n, cp['paleta_tono'])
    contraste = all(min(abs(oklch(n, 0)[1] - oklch(n + 1, 0)[1]),
                        360 - abs(oklch(n, 0)[1] - oklch(n + 1, 0)[1])) >= 60
                    and abs(oklch(n, 0)[0] - oklch(n + 1, 0)[0]) >= cp['paleta_alterna'] - 1e-9
                    for n in range(200))
    t.check('paleta: dos conchas seguidas difieren 60 grados de tono y Paletaalterna de luminosidad', contraste)
    t.check('paleta: ningun tono en las bandas reservadas (ambar 55-100; verdes, cian y azul de los rios 120-275)',
            not any(m._en_banda(m.palette_hue(n, cp['paleta_tono'])) for n in range(200)))
    gama = all(m.oklch_to_srgb(oklch(n, o)[0], cp['paleta_croma'], oklch(n, o)[1])[1]
               for n in range(200) for o in (0, 1))
    t.check('paleta: todos los colores dentro de sRGB sin recortar', gama)
    hx = lambda col: '#%02X%02X%02X' % tuple(int(round(v * 255)) for v in col)
    ref = [('#452B2A', '#503534'), ('#4C3C50', '#57465B'), ('#37341B', '#413E25'), ('#543A43', '#5F444D'),
           ('#342F45', '#3F3950'), ('#563B34', '#61453F'), ('#3F2B3C', '#4A3546'), ('#41452D', '#4B5037')]
    # motor v76: con la industria la paleta salta tambien el violeta de su red; los colores
    # que se guardan de un tema no pueden salir en otro (pintar antes en industria)
    ci = dict(cp, tema=m.TEMAS.index('industria'))
    ind = [hx(m.generation_color(ci, n, False)) for n in range(8)]
    cp['tema'] = m.TEMAS.index('naturaleza')
    t.check('paleta: los colores de referencia (vacia y ocupada), aunque antes se haya pintado en industria',
            [(hx(m.generation_color(cp, n, False)), hx(m.generation_color(cp, n, True))) for n in range(8)] == ref
            and ind != [r[0] for r in ref])
    # v14 (motor v121): con Tema = auto (la mezcla de especies de la fase 11 v22) se reservan
    # las bandas de las tres especies: la de la industria tambien
    if hasattr(m, 'TEMA_MODOS'):
        ca = dict(cp, tema=0, tema_auto=1, nivel=max(11, cp['nivel']))
        t.check('v14: con Tema auto la paleta reserva las bandas de las tres especies (como en la industria)',
                m.bandas_de(ca) == m.BANDAS_INDUSTRIA
                and [hx(m.generation_color(ca, n, False)) for n in range(8)] == ind)
    t.check('paleta: la loseta ocupada, algo mas clara que la vacia',
            all(sum(m.generation_color(cp, n, False)) < sum(m.generation_color(cp, n, True))
                < sum(m.generation_color(cp, n, False)) + 0.25 for n in range(200)))
    c0 = dict(cp, contraste_ocupada=0.0)
    t.check('Contrasteocupada 0: la ocupada, igual que la vacia',
            all(m.generation_color(c0, n, True) == m.generation_color(c0, n, False) for n in range(20)))
    viejos = dict(cp, paleta_luz=0.57, paleta_alterna=0.14, contraste_ocupada=0.12, paleta_croma=0.09)
    t.check('valores antiguos: la paleta de antes, tal cual',
            [hx(m.generation_color(viejos, n, False)) for n in range(8)]
            == ['#904D4E', '#A47AAF', '#6D651F', '#B8758D', '#685891', '#BC7867', '#824F79', '#889352']
            and all(abs(m.palette_l(viejos, n, o) - (m.L_VACIA[n % 2] + (m.L_OCUPADA if o else 0))) < 1e-9
                    for n in range(4) for o in (0, 1)))
    l_tapa, l_form = m.jerarquia_suelo(dict(cp, tapa_neutra=0.6))
    l_viejo = m.jerarquia_suelo(dict(viejos, tapa_neutra=0.0))[0]
    t.check('jerarquia: con los valores nuevos la tapa queda 0,15 por debajo de las formaciones (antes no)',
            l_tapa <= l_form - m.JERARQUIA_MARGEN and l_viejo > l_form - m.JERARQUIA_MARGEN,
            'tapa %.2f, antes %.2f, formaciones %.2f' % (l_tapa, l_viejo, l_form))
    Wp = m.new_world()
    for g in range(3):
        m.note_on(Wp, cp, 1, 64, 100, float(g))
        m.end_cycle(Wp, cp, g + 0.5)
    cm = dict(cp)
    cm['paleta'] = 1
    viejo = [m._tint(m.MINERAL[sh['gen'] % 8], 0.75 + 0.35 * min(1.0, sh['occ'][x] / 4.0))
             for x in range(m.N) for sh in Wp['shells']]
    nuevo = [r[9:12] for r in m.build_tiles(Wp, cm, 0.0)]
    t.check('Paleta mineral: los colores de antes, tal cual',
            all(abs(a[k] - b[k]) < 1e-9 for a, b in zip(viejo, nuevo) for k in range(3)))
    for sh in Wp['shells']:
        sh['col'] = [0.5, 0.4, 0.3]                     # color guardado de un mundo anterior: no manda
    t1 = m.build_tiles(Wp, cp, 0.0)
    ct = dict(cp)
    ct['paleta_tono'] = 200.0
    t2 = m.build_tiles(Wp, ct, 0.0)
    t.check('mundo guardado: lo enterrado sale con la paleta; cambiar Paletatono lo recolorea',
            tuple(t1[0][9:12]) == m.generation_color(cp, Wp['shells'][0]['gen'],
                                                     Wp['shells'][0]['occ'][0] > 0)
            and all(a[9:12] != b[9:12] for a, b in zip(t1, t2)))
    # tapa neutra: una tapa fina y gris por columna, los flancos con su color
    ct = dict(cp, tapa_neutra=0.6)
    sin, con = m.build_tiles(Wp, cp, 0.0), m.build_tiles(Wp, ct, 0.0)
    tapas = [r for r in con if r not in sin]
    t.check('Tapaneutra: una tapa por columna (N instancias mas, no el doble)',
            len(con) == len(sin) + m.N and len(tapas) == m.N, '%d -> %d' % (len(sin), len(con)))
    gris = m.tapa_gris(ct)
    tp, su = tapas[0], sin[len(Wp['shells']) - 1]       # la tapa y la loseta de arriba de la celda 0
    alto = lambda r: math.sqrt(sum(x * x for x in r[:3])) + r[7]
    t.check('la tapa: 60 % hacia el gris Tapaluz, encima de la loseta de arriba y algo mas ancha',
            all(abs(tp[9 + k] - (0.4 * su[9 + k] + 0.6 * gris[k])) < 1e-9 for k in range(3))
            and tp[6] > su[6] and 0 < alto(tp) - alto(su) < 0.01 * su[7])
    t.check('los flancos conservan su color con la tapa neutra', [r for r in con if r in sin] == sin)
    t.check('Tapaneutra 0: sin tapa, como antes', m.build_tiles(Wp, dict(ct, tapa_neutra=0.0), 0.0) == sin)
    t.check('Paleta mineral: sin tapa', len(m.build_tiles(Wp, dict(ct, paleta=1), 0.0)) == len(sin))
    cc = dict(cp)
    cc['nivel'] = max(9, cc['nivel'])
    m.cut(Wp, cc, i, 1, 0, 50.0)
    fondo = m.column_radii(Wp, cc, i)[-1]
    medio = 50.0 + cc['scar_time'] / 2
    fila = [r for r in m.build_tiles(Wp, cc, medio)
            if abs(math.sqrt(r[0] ** 2 + r[1] ** 2 + r[2] ** 2) - fondo[1]) < 1e-6
            and (r[0] * m.normal_i(i)[0] + r[1] * m.normal_i(i)[1] + r[2] * m.normal_i(i)[2]) > 0.999 * fondo[1]]
    esperado = m._mix(m.COL_SCAR, m.tile_color(cc, Wp['shells'][fondo[0]], Wp['shells'][fondo[0]]['occ'][i]), 0.5)
    t.check('la cicatriz se funde con el color de la concha de la loseta',
            fila and all(abs(fila[0][9 + k] - esperado[k]) < 1e-6 for k in range(3)))
    ctn = dict(cc, tapa_neutra=0.6)
    cian = [r for r in m.build_tiles(Wp, ctn, 50.0) if r[9] < 0.15 and r[11] > 0.95]
    t.check('la cicatriz manda sobre la tapa neutra: loseta y tapa recien expuestas, en cian',
            len(cian) >= 2 and any(r[7] < 0.5 * (fondo[2] - fondo[1]) for r in cian), '%d' % len(cian))
    # la luz del secuenciador en las conchas de la celda
    import math
    cl = dict(c)
    cl.update(nivel=max(9, cl['nivel']), luz_conchas=1, luz_seq=1, grosor_tiempo=0,
              luz_conchas_alcance=4, max_shells=24)
    Wl = m.new_world()
    for g in range(10):
        m.end_cycle(Wl, cl, float(g))
    a, b = m.note_cell(64), m.note_cell(40)
    tiles0 = m.build_tiles(Wl, cl, 25.0)
    m.note_on(Wl, cl, 1, 64, 100, 20.0)
    m.note_on(Wl, cl, 2, 40, 100, 20.0)

    def de_celda(rows, x):
        n = m.normal_i(x)
        out = []
        for r in rows:
            d = math.sqrt(r[0] ** 2 + r[1] ** 2 + r[2] ** 2)
            if d > 0 and (r[0] * n[0] + r[1] * n[1] + r[2] * n[2]) / d > 1 - 1e-6:
                out.append(r)
        return out
    L = m.shell_lights(Wl, cl, 20.05)
    la, lb = de_celda(L, a), de_celda(L, b)
    t.check('nota del SEQ1 y del SEQ2: se tinen las 4 losetas superiores de cada celda',
            len(la) == 4 and len(lb) == 4 and len(L) == 8, '%d + %d de %d' % (len(la), len(lb), len(L)))
    luma = lambda r: r[9] + r[10] + r[11]
    t.check('la luz baja hacia el fondo de la columna',
            all(luma(x) > luma(y) for x, y in zip(la, la[1:])))
    reposo = m.shell_lights(Wl, cl, 25.0)
    ra = de_celda(reposo, a)
    t.check('entre notas, reposo tenue y menor que el pulso',
            len(ra) == 4 and 0 < luma(ra[0]) < luma(la[0]), '%.3f < %.3f' % (luma(ra[0]) if ra else 0, luma(la[0])))
    r1 = de_celda(m.shell_lights(Wl, cl, 25.0 + m.RESPIRA_T / 4), a)
    r2 = de_celda(m.shell_lights(Wl, cl, 25.0 + 3 * m.RESPIRA_T / 4), a)
    t.check('el reposo respira (una loseta ocupada no)', abs(luma(r1[0]) - luma(r2[0])) > 1e-3)
    tiles = m.build_tiles(Wl, cl, 25.0)
    t.check('el color de la generacion no cambia: la luz es una capa aparte',
            tiles == tiles0)
    # en el fondo de un corte: la loseta del fondo, hacia abajo; las paredes vecinas no
    m.cut(Wl, cl, a, 3, 1, 30.0)
    Wl['scars'] = {}
    m.note_on(Wl, cl, 1, 64, 100, 40.0)
    L = m.shell_lights(Wl, cl, 40.05)
    la = de_celda(L, a)
    fondo = m.column_radii(Wl, cl, a)[-1]
    alto_fondo = math.sqrt(sum(x * x for x in la[0][:3])) if la else -1
    t.check('nota en el fondo de un corte: se tine la loseta del fondo; las vecinas no',
            la and abs(alto_fondo - fondo[1]) < 1e-6 and len(L) == len(la) + 4,
            '%d filas, %d de la celda' % (len(L), len(la)))
    # cicatriz: el cian manda
    Wl['scars'][fondo[0] * 1000 + a] = 40.0
    la2 = de_celda(m.shell_lights(Wl, cl, 40.1), a)
    t.check('una loseta con cicatriz reciente no se tine', len(la2) == len(la) - 1)
    # bateria: la luz del pad se sigue viendo en la celda tenida (v15, motor v125: en la especie)
    cl7 = dict(cl)
    cl7['perfiles'] = [(0, 0, 0)] * 8
    m.erosion(Wl, cl7, 3, 100, 40.2)
    ev = Wl['ev']['erosion']
    luz_c = [f for f in m.focos_tinte(Wl, cl7, 40.25) if f[1] == ev['celda']]
    t.check('golpe de bateria sobre una celda tenida: se ve su luz',
            len(luz_c) >= 1)
    # interruptor
    cl['luz_conchas'] = 0
    t.check('Luzconchas apagado: ninguna capa de luz', not m.shell_lights(Wl, cl, 40.05))
    # por el camino real
    m.reset_world()
    t.midi(0x9C, 0x40, 0x64)
    n0 = m.n_shells(m.world())
    m.on_pulse('Forzarciclo')
    W = m.world()
    t.check('Forzarciclo entierra la capa', m.n_shells(W) == n0 + 1)
    t.check('Forzarciclo temprano: grosor minimo 0,25x',
            not m.cfg()['grosor_tiempo'] or abs(m.shell_th(W['shells'][-1], m.cfg()) - 0.25 * th) < 1e-6,
            '%.3f' % m.shell_th(W['shells'][-1], m.cfg()))
    m._CACHE['inst'] = m.build_instances(m.world(), m.cfg(), 0.0)
    est = base.op('i_estratos')
    est.cook(force=True)
    quiere = m.N * (2 if m.tapa_on(m.cfg()) else 1)     # con Tapaneutra, una tapa por columna
    t.check('i_estratos dibuja la concha (y sus tapas)', est.numSamples == quiere,
            '%d de %d' % (est.numSamples, quiere))
    t.check('leyenda CONCHAS', 'CONCHAS' in m.legend())
    # v13: la pagina mas corta
    fuera = [nm for nm in ('Paletaalterna', 'Contrasteocupada', 'Tapaluz') if has_par(base, nm)]
    t.check('parametros de la fase 8 sin Paletaalterna, Contrasteocupada ni Tapaluz', not fuera,
            'siguen: %s' % ', '.join(fuera) if fuera else '')
    cf = m.cfg()
    t.check('el gris de la tapa es 0,8 x Paletaluz (0,28 por defecto)',
            abs(cf['tapa_luz'] - 0.8 * float(base.par.Paletaluz)) < 1e-9
            and abs(0.8 * m.DEFAULT_CFG['paleta_luz'] - m.DEFAULT_CFG['tapa_luz']) < 1e-9)


run_test(base, prueba)
print('  Ahora: deja sonar varios ciclos (o pulsa Forzarciclo en la pagina')
print('  Fase6). El planeta engorda una capa por ciclo, mas gruesa cuanto')
print('  mas tardo su mundo en agotarse.')
print('  Las conchas viejas se compactan: el planeta tiende a nucleo + Cortezamax.')
print('  Si engorda demasiado: baja Cortezamax; si las eras son cortas, sube Ciclomin.')
print('=' * 66)
