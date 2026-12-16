"""
=============================================================================
ESTRATOS - FASE 38: TRUMPZILLA, EL MONSTRUO EN SPRITE CON EMOCIONES
=============================================================================
Requiere la fase 37. Cambia lo visual del monstruo (provisional en la fase 33:
una esfera con dos ojos) por un sprite: Trumpzilla, un atlas de diez caras que
cambian con lo que le pasa en la partida. La logica del juego no cambia.

QUE HACE
--------
  SPRITE       una lamina de pie sobre su celda, con los pies en el suelo, que
               mira siempre a la camara, con su sombra en el suelo. Su arriba es
               el de la pantalla, inclinado hacia la vertical del planeta (de pie
               hacia fuera) Inclinasprite grados como mucho (30): en el borde
               del globo o en el sur no se tumba ni queda boca abajo; 180, siempre
               la vertical del planeta. Sigue el giro del planeta, avanza entre
               celdas como el monstruo y se voltea hacia donde camina. Su alto,
               Altosprite celdas por tam (0,8; crece con lo que devora). v2: lo
               iluminan las luces del planeta (principal, relleno, destello y el
               ambiente, como la piel), asi que se apaga con la noche; Brillosprite
               lo ajusta.
  EMOCIONES    la cara sale del estado del monstruo (la primera que vale):
                 se ahoga            panico     se hunde 2 s y desaparece
                 petrificado (37)    calma      gris piedra, quieto
                 aturdido (37)       mueca      se tambalea y parpadea
                 cae en una zanja    susto      tiembla (1,5 s)
                 su zanja con agua   panico     tiembla
                 en una zanja        llora
                 pisoton (37)        llora      tiembla
                 acorralado (37)     panico     tiembla
                 devora              rie        mastica (carcajada si es grande);
                                                sigue riendo 1,2 s tras tragar
                 aparece             serio      respira
                 busca y anda        enfado     bambolea (furia si es grande)
                 quieto              serio      respira (furia si es grande)
               Emocion fija una cara (para ensayar o para la funcion); auto, la
               del estado.
  PIXELADO     Pixelsprite > 0 agranda los pixeles (filas de pixeles del sprite):
               96 o 64, arcade de 8 bits; 0, el atlas tal cual (256 filas).
  RENDER       el render no dibujaba las geometrias del juego (marcas, brotes_mal,
               tocon, monstruo, agua_juego): ahora si, y trumpzilla.
  LEYENDA      MONSTRUO #3  busca  celda 40 -> 52  tam 0.62  acum 5/8  x2   cara enfado
  SONIDOS (v4) cada vez que Trumpzilla aparece o se encuentra con otro monstruo
               (la lucha con Godzilla, el baile con NefanyaMuto) suena un archivo
               al azar del array de mp3 de Carpetasontrump (nunca el mismo dos
               veces seguidas). Sontrump lo apaga; Volumensontrump, el volumen.

OPERADORES (en /project1/FASE1)
-------------------------------
  trumpzilla, i_trumpzilla   Geometry COMP instanciado (una lamina: el sprite
               y su sombra) con mat_sprite (GLSL MAT: sprite_vertex y sprite_pixel).
  son_trump, son_trump_out   (v4) Audio File In CHOP -> Audio Device Out CHOP:
               el motor le pone el archivo y lo arranca (Cue Pulse).
  trumpzilla_atlas   Movie File In TOP con sprites/trumpzilla_emociones.png
               (sampler sAtlas de mat_sprite). Las caras se rehacen con
               sprites/hacer_atlas_trumpzilla.py.

PROBAR
------
  Modojuego. Sembrar hasta 3 en una celda a dos de la del monstruo;
  Simmonstruo: aparece serio, va enfadado a la celda (bambolea), se la come
  riendo. Emocion: pasar por las diez caras. Con una fila de 3 a su paso
  (fase 34): cae con susto y llora en la zanja; con 4, panico con el agua y se
  hunde. Spritemonstruo apagado: la esfera de la fase 33.

  v3 (comun v101): sus parametros, en la pagina Monstruos (fuera la Fase38).
  Pixelsprite, Inclinasprite y Brillosprite valen para los tres sprites. Los
  tres atlas, con la misma claridad (sprites/igualar_brillo.py): Godzilla ya
  no sale claro ni NefanyaMuto oscuro bajo las mismas luces.

  v4 (comun v114, motor v176): los sonidos de Trumpzilla. Carpetasontrump: sus mp3
  (y wav) son el array; se relee en cada sonido, asi que basta con dejar o quitar
  archivos en la carpeta.
  v5 (comun v115, motor v177): los sonidos van en el proyecto, sonidos/trump, como
  sprites/: copia la carpeta sonidos del repositorio en la de los scripts (src/).
  Una ruta relativa se busca en src/ y luego en la carpeta del .toe. Un proyecto
  con la carpeta de la v4 (D:/Docs/.../TRUMP) pasa a sonidos/trump, una sola vez.

COMO USARLO
-----------
  Copia la carpeta sprites del repositorio en la carpeta de los scripts y:
    exec(open('src/fase38_trumpzilla.py').read())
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

VERSION = 'fase38 v5  (los sonidos de Trumpzilla en el proyecto: sonidos/trump; v4: los sonidos de Trumpzilla: un mp3 al azar al aparecer y al encontrarse con otro monstruo; v3: pagina Monstruos; los tres sprites con la misma claridad)'
banner(VERSION)

base = require_base(38)
motor = install_core(base, CARPETA, 38)
m = motor.module

# -----------------------------------------------------------------------------
# PARAMETROS (pagina Monstruos)
# -----------------------------------------------------------------------------

# comun v101: en la pagina Monstruos, con los de los otros monstruos (antes, Fase38). Un
# proyecto de antes los pasa alli con su valor; la pagina Fase38, vacia, se quita
PARS_PAGINA = ('Spritemonstruo', 'Emocion', 'Altosprite', 'Pixelsprite', 'Inclinasprite', 'Brillosprite')
page, _movidos = sacar_a_monstruos(base, PARS_PAGINA)
add_par(base, page, 'header', 'Hsprites', 'Trumpzilla y los sprites (fase 38)')
add_par(base, page, 'toggle', 'Spritemonstruo', 'Monstruo en sprite (Trumpzilla)', True)
add_par(base, page, 'menu', 'Emocion', 'Emocion de Trumpzilla', 'auto', menu=['auto'] + list(m.EMOCIONES_MON),
        menu_labels=['Auto (por su estado)'] + [e.capitalize() for e in m.EMOCIONES_MON])
add_par(base, page, 'float', 'Altosprite', 'Alto de Trumpzilla (celdas, por tam)', 0.8, 0.2, 4.0, clamp=True)
add_par(base, page, 'int', 'Pixelsprite', 'Pixelado de los sprites (filas; 0 tal cual)', 0, 0, 256, clamp=True)
add_par(base, page, 'float', 'Inclinasprite', 'Inclinacion de los sprites hacia la normal (grados)', 30.0, 0.0, 180.0,
        clamp=True)
add_par(base, page, 'float', 'Brillosprite', 'Brillo de los sprites (los tres monstruos)', 1.0, 0.1, 3.0,
        clamp=True)
add_par(base, page, 'header', 'Hsontrump', 'Los sonidos de Trumpzilla (fase 38 v4)')
add_par(base, page, 'toggle', 'Sontrump', 'Sonidos de Trumpzilla (al aparecer y al encontrarse con otro)', True)
add_par(base, page, 'str', 'Carpetasontrump', 'Carpeta de los mp3 de Trumpzilla', SON_TRUMP_CARPETA)
add_par(base, page, 'float', 'Volumensontrump', 'Volumen de los sonidos de Trumpzilla', 1.0, 0.0, 2.0, clamp=True)
# v5: un proyecto con la carpeta de la v4 (D:/...) pasa a la del proyecto, una sola vez
try:
    _hechas5 = set(base.fetch('migraciones', [], search=False) or [])
except Exception:
    _hechas5 = set()
if 'fase38:sonidos_proyecto' not in _hechas5:
    if str(base.par.Carpetasontrump.eval()).replace('\\', '/').rstrip('/') == SON_TRUMP_CARPETA_V4:
        base.par.Carpetasontrump = SON_TRUMP_CARPETA
        ok('Carpetasontrump: de la carpeta de la v4 a %s, en el proyecto' % SON_TRUMP_CARPETA)
    try:
        base.store('migraciones', sorted(_hechas5 | {'fase38:sonidos_proyecto'}))
    except Exception:
        pass
monstruos_al_dia(base, _movidos)
ok('pagina Monstruos (Fase38): Spritemonstruo, Emocion (auto), Altosprite 0,8, Pixelsprite 0, Inclinasprite 30, '
   'Brillosprite 1')

# v2: la mitad de alto. Un proyecto con el Altosprite de la v1 (1,6) pasa a 0,8, una sola vez
try:
    _hechas = set(base.fetch('migraciones', [], search=False) or [])
except Exception:
    _hechas = set()
if 'fase38:altosprite0.8' not in _hechas:
    if abs(float(base.par.Altosprite.eval()) - 1.6) < 1e-6:
        base.par.Altosprite = 0.8
        ok('Altosprite: de 1,6 (la v1) a 0,8, la mitad de alto')
    try:
        base.store('migraciones', sorted(_hechas | {'fase38:altosprite0.8'}))
    except Exception:
        pass

# -----------------------------------------------------------------------------
# OPERADORES
# -----------------------------------------------------------------------------

materiales_piel(base)                   # mat_respaldo, para Materialrespaldo
trumpzilla_al_dia(base, CARPETA)
if sonidos_trump_al_dia(base):          # v4: son_trump -> son_trump_out
    _lista = m.lista_sonidos(base.par.Carpetasontrump.eval())
    ok('son_trump -> son_trump_out: %d sonidos en %s' % (len(_lista), m.carpeta_sonidos(base.par.Carpetasontrump.eval())))
    if not _lista:
        info('Carpetasontrump: no hay mp3 en %s (Trumpzilla no sonara)' % m.carpeta_sonidos(base.par.Carpetasontrump.eval()))
else:
    fail('son_trump: no pude enlazar son_trump -> son_trump_out')
set_render(base)

leeme(base, 38, """FASE 38 - TRUMPZILLA, EL MONSTRUO EN SPRITE
  Con Spritemonstruo, el monstruo es un sprite (atlas de diez caras,
  sprites/trumpzilla_emociones.png) de pie en su celda, que mira a la camara,
  con sombra, y se voltea hacia donde camina. La cara sale de su estado:
  serio al aparecer, enfado al buscar (furia grande), rie al devorar
  (carcajada grande), susto al caer, llora en la zanja, panico con el agua o
  acorralado, mueca aturdido, calma gris petrificado; ahogado se hunde.
  Emocion fija una cara; Altosprite su alto (celdas por tam); Pixelsprite
  agranda los pixeles (0 tal cual); Inclinasprite, cuanto se inclina hacia
  la vertical del planeta (30 grados; 180, del todo). La logica no cambia.
  v4: al aparecer y al encontrarse con Godzilla o NefanyaMuto suena un mp3
  al azar de Carpetasontrump (son_trump -> son_trump_out); Sontrump lo
  apaga, Volumensontrump el volumen.""")

print_report()


# -----------------------------------------------------------------------------
# AUTOPRUEBA
# -----------------------------------------------------------------------------

PARS38 = ('Fuente', 'Probllegada', 'Temaenciclo', 'Modojuego', 'Umbralaparicion', 'Simbalance', 'Colapsoon',
          'Spritemonstruo', 'Emocion', 'Altosprite', 'Brillosprite', 'Sontrump', 'Carpetasontrump')


def prueba(t):
    import copy
    m = t.m
    guarda, filas = guardar_sala(base, PARS38)
    try:
        _prueba(t, m, copy)
    finally:
        devolver_sala(base, m, guarda, filas)


def _poner(m, W, i, occ):
    W['occ'][i], W['carga'][i], W['par'][i] = occ, 0, -1
    W['sp'][i] = W['own'][i] = m.GEO
    W['traza'][i] = 1
    W['h'][i] = m.height_for(m.cfg(), occ)


def _cara(m, fila):
    """(emocion, animacion) de una fila del sprite."""
    k = int(round(fila[12]))
    return m.EMOCIONES_MON[k % 16], m.ANIMS_MON[k // 16]


def _prueba(t, m, copy):
    base.par.Fuente = 'simulada'
    base.par.Temaenciclo = False
    base.par.Probllegada = 0.0
    base.par.Colapsoon = False
    base.par.Umbralaparicion = 1.0          # que no aparezca solo mientras se prepara el mundo
    base.par.Spritemonstruo = True
    base.par.Emocion = 'auto'
    base.par.Altosprite = 0.8
    base.par.Brillosprite = 1.0
    S = SalaJuego(base, m, absTime.seconds + 4100.0)
    E = m.EMOCIONES_MON

    # 1. el atlas, los operadores y el render
    cols, filas = m.ATLAS_MON
    med = _png_medidas(CARPETA + '/' + SPRITE_ATLAS)
    t.check('el atlas sprites/trumpzilla_emociones.png: %d x %d celdas de 192 x 256 para las %d caras'
            % (cols, filas, len(E)), med == (cols * 192, filas * 256) and len(E) <= cols * filas
            and base.op('trumpzilla_atlas') is not None, '%s' % (med,))
    mat = base.op('mat_sprite')
    nombres = str(base.op('render').par.geometry.val).split()
    luces = [str(getattr(mat.par, 'vec%dname' % (2 + j)).eval()) for j in range(len(LUCES_SPRITE))] if mat else []
    t.check('trumpzilla, i_trumpzilla y mat_sprite (sampler sAtlas, uniformes uSprite con sprite_t, uSpriteInc '
            'con Inclinasprite y Brillosprite, y las luces de la piel); el render dibuja trumpzilla y las '
            'geometrias del juego',
            all(base.op(n) is not None for n in ('trumpzilla', 'i_trumpzilla', 'sprite_vertex', 'sprite_pixel'))
            and mat is not None and str(mat.par.sampler0name.eval()) == 'sAtlas'
            and str(mat.par.vec0name.eval()) == 'uSprite' and str(mat.par.vec1name.eval()) == 'uSpriteInc'
            and 'Inclinasprite' in (mat.par.vec1valuex.expr or '') and 'Brillosprite' in (mat.par.vec1valuey.expr or '')
            and luces == list(LUCES_SPRITE) and 'luz_principal' in (mat.par.vec2valuex.expr or '')
            and all(n in nombres for n in ('trumpzilla', 'monstruo', 'tocon', 'brotes_mal', 'marcas', 'agua_juego'))
            and 'sprite_t' in dict(m.canales_frame([])), ' '.join(nombres[-12:]))

    # 2. la logica no cambia: la misma partida que tras la fase 37
    W, c = S.nuevo(4)
    vis_ = m.cara_visible(m.cfg())      # motor v137: en la cara visible (en la oculta, el monstruo busca la luz)
    a = vis_[len(vis_) // 2] if vis_ else m.N // 2
    dist, _ = m.dijkstra_mon(W, c, a)
    lejos = min(x for x in dist if abs(dist[x] - 2.0) < 1e-9)
    junto = m.NEIGH[a][0]

    def partida(cfg_):
        S2 = SalaJuego(base, m, absTime.seconds + 4600.0)
        W2, _ = S2.nuevo(4)
        for x, o in ((lejos, 4), (junto, 3)):
            _poner(m, W2, x, o)
        m.aparecer(W2, cfg_, S2.now, a)
        for _ in range(10):
            S2.pasos(W2, cfg_, 2)
            m.build_instances(W2, cfg_, S2.now)
        J = W2['juego']
        return copy.deepcopy((W2['occ'], W2['sp'], J['mon'], J['recuento']))
    c = m.cfg()
    r38 = partida(c)
    r37 = partida(dict(c, nivel=37))
    t.check('con el sprite, el juego da el mismo resultado que tras la fase 37 (la logica no cambia)',
            r38 == r37 and r38[2]['comidos'] > 0, 'comidos %d' % r38[2]['comidos'])

    # 3. aparece: serio; el sprite y su sombra, en lugar del cuerpo provisional
    W, c = S.nuevo(4)
    _poner(m, W, lejos, 3)
    mo = m.aparecer(W, c, S.now, a)
    inst = m.build_instances(W, c, S.now)
    fz = inst.get('trumpzilla', [])
    cw, cl = m._cell_sizes(m.base_radius(W, c, a), a)
    alto = mo['tam'] * c['alto_sprite'] * min(cw, cl)
    t.check('aparece serio (respira): dos filas en trumpzilla, la sombra (256) y el sprite, alto Altosprite x tam '
            'celdas y ancho 3/4; monstruo vacio',
            len(fz) == 2 and int(fz[0][12]) == m.SPRITE_SOMBRA and _cara(m, fz[1]) == ('serio', 'respira')
            and abs(fz[1][7] - alto) < 1e-6 * max(1.0, alto) and abs(fz[1][6] - 0.75 * fz[1][7]) < 1e-6
            and inst.get('monstruo') == [], '%d filas, %s' % (len(fz), _cara(m, fz[1]) if len(fz) > 1 else '-'))

    # 4. busca: enfado y camina; mira hacia la celda siguiente
    S.pasos(W, c, 1)
    p, n = m.pos_monstruo(W, c, mo)
    d = m.rumbo_mon(W, c, mo, p, n)
    nx = mo['camino'][0] if mo['camino'] else None
    hacia = m._hacia(n, p, m._mul(m.normal_i(nx), m._len(p))) if nx is not None else (0.0, 0.0, 0.0)
    fz = m.build_instances(W, c, S.now)['trumpzilla']
    t.check('busca y anda: enfado (camina); el eje z del sprite, hacia la celda siguiente del camino',
            mo['estado'] == 'busca' and nx is not None and _cara(m, fz[-1]) == ('enfado', 'camina')
            and m._dot(d, hacia) > 0.99, '%s, %s' % (mo['estado'], _cara(m, fz[-1])))
    mo['acum'] = int(c['ocupacion_max'])
    m.actualizar_tam(c, mo)
    t.check('grande: furia', m.emocion_mon(W, c, mo, S.now) == ('furia', 'camina'))
    mo['acum'] = 0
    m.actualizar_tam(c, mo)

    # 5. devora: rie (carcajada si es grande) y sigue riendo T_RISA s
    W, c = S.nuevo(4)
    _poner(m, W, junto, 6)
    mo = m.aparecer(W, c, S.now, junto)
    S.pasos(W, c, 1)
    dev = m.emocion_mon(W, c, mo, S.now)
    mo['acum'] = int(c['ocupacion_max'])
    m.actualizar_tam(c, mo)
    dev_g = m.emocion_mon(W, c, mo, S.now)
    mo['acum'] = 0
    m.actualizar_tam(c, mo)
    mo['estado'] = 'busca'
    mo['camino'] = []
    tras = m.emocion_mon(W, c, mo, S.now + 0.5)
    luego = m.emocion_mon(W, c, mo, S.now + m.T_RISA + 0.6)
    t.check('devora: rie (mastica), carcajada si es grande; tras tragar sigue riendo T_RISA s y vuelve a serio',
            dev == ('rie', 'devora') and dev_g == ('carcajada', 'devora') and tras == ('rie', 'devora')
            and luego == ('serio', 'respira'), '%s %s %s %s' % (dev, dev_g, tras, luego))

    # 6. cae, la zanja y el agua
    W, c = S.nuevo(4)
    _poner(m, W, lejos, 3)
    mo = m.aparecer(W, c, S.now, a)
    J = W['juego']
    m.caer(W, c, mo, S.now)
    cae = m.emocion_mon(W, c, mo, S.now)
    mo['estado'] = 'busca'
    J['zanjas'][a] = 2
    sigue = m.emocion_mon(W, c, mo, S.now + 0.5)
    zanja = m.emocion_mon(W, c, mo, S.now + m.T_SUSTO + 0.1)
    J['agua'][a] = 3
    agua = m.emocion_mon(W, c, mo, S.now + m.T_SUSTO + 0.2)
    t.check('cae: susto (tiembla) T_SUSTO s; en la zanja, llora; con agua en su zanja, panico',
            cae == ('susto', 'tiembla') and sigue == cae and zanja == ('llora', 'respira')
            and agua == ('panico', 'tiembla'), '%s %s %s' % (cae, zanja, agua))
    del J['zanjas'][a], J['agua'][a]

    # 7. las armas de la fase 37
    now = S.now + 10.0
    caras = []
    for campo, val in (('piedra', now + 5.0), ('aturdido', now + 5.0), ('pisoton', True), ('acorralado', True)):
        mo[campo] = val
        caras.append(m.emocion_mon(W, c, mo, now))
        mo[campo] = None if campo in ('piedra', 'aturdido') else False
    t.check('petrificado: calma gris (piedra); aturdido: mueca; pisoton: llora (tiembla); acorralado: panico',
            caras == [('calma', 'piedra'), ('mueca', 'aturdido'), ('llora', 'tiembla'), ('panico', 'tiembla')],
            '%s' % caras)

    # 8. se ahoga: se hunde T_HUNDE s, sin sombra, y desaparece
    t0 = S.now + 20.0
    m.morir(W, c, mo, t0)
    J['ev'].clear()
    W['juego'].setdefault('luz', {})['t_muerte'] = None
    hunde = m.filas_trumpzilla(W, c, mo, t0 + 0.5 * m.T_HUNDE)
    p0, n0 = m.pos_monstruo(W, c, mo)
    baja = m._dot(m._add(hunde[0][:3], p0, -1.0), n0) if hunde else 0.0
    fuera = m.filas_trumpzilla(W, c, mo, t0 + m.T_HUNDE + 0.1)
    t.check('ahogado: panico, se hunde (una fila, sin sombra, por debajo del suelo) y a los T_HUNDE s desaparece',
            len(hunde) == 1 and _cara(m, hunde[0]) == ('panico', 'hunde') and baja < 0.0 and fuera == [],
            '%d filas, baja %.4f' % (len(hunde), baja))

    # 9. Emocion fija, la leyenda y Spritemonstruo apagado
    W, c = S.nuevo(4)
    _poner(m, W, lejos, 3)
    mo = m.aparecer(W, c, S.now, a)
    leg = m._legend_monstruo(W, c)
    base.par.Emocion = 'furia'
    c = m.cfg()
    fija = _cara(m, m.build_instances(W, c, S.now)['trumpzilla'][-1])
    base.par.Emocion = 'auto'
    base.par.Spritemonstruo = False
    c = m.cfg()
    sin = m.build_instances(W, c, S.now)
    base.par.Spritemonstruo = True
    base.par.Modojuego = False
    apagado = m.build_instances(W, m.cfg(), S.now).get('trumpzilla')
    t.check('Emocion fija la cara (furia, con la animacion del estado); la leyenda dice la cara; Spritemonstruo '
            'apagado: el cuerpo provisional (3 filas) y sin sprite; Modojuego apagado: nada',
            fija == ('furia', 'respira') and leg.rstrip().endswith('cara serio') and len(sin['monstruo']) == 3
            and sin['trumpzilla'] == [] and apagado == [], '%s, %s' % (fija, leg.strip()))

    # 10. v4: los sonidos (una carpeta de prueba con tres mp3 vacios y un txt)
    _prueba_sonidos(t, m)


def _prueba_sonidos(t, m):
    import os
    import shutil
    import tempfile
    d = tempfile.mkdtemp(prefix='son_trump_')
    try:
        for f in ('b.mp3', 'a.MP3', 'c.mp3', 'notas.txt'):
            open(os.path.join(d, f), 'wb').close()
        lista = m.lista_sonidos(d)
        t.check('el array de sonidos: los mp3 de Carpetasontrump por nombre (sin el txt)',
                [x.rsplit('/', 1)[-1] for x in lista] == ['a.MP3', 'b.mp3', 'c.mp3'], '%s' % lista)
        base.par.Sontrump = True
        base.par.Carpetasontrump = d
        o = base.op('son_trump')
        vistos = dict(m._SON['vistos'])
        m._SON['vistos'].clear()
        now = absTime.seconds + 5000.0
        J = dict(ev={})
        W = dict(juego=J)
        sonidos = []
        for k, dt in (('aparece', 0.0), ('lucha', 1.0), ('baile', 2.0), ('aparece', 3.0)):
            J['ev'][k] = dict(t=now + dt)
            o.par.file = ''
            m.sonidos_trump_tick(W, now + dt + 0.05)
            sonidos.append(str(o.par.file.eval()))
        o.par.file = ''
        repite = m.sonidos_trump_tick(W, now + 3.2)            # el mismo evento: no vuelve a sonar
        J['ev']['lucha'] = dict(t=now + 4.0)
        viejo = m.sonidos_trump_tick(W, now + 4.0 + m.SON_TRUMP_RECIENTE + 1.0)   # al recargar: no suena
        base.par.Sontrump = False
        J['ev']['baile'] = dict(t=now + 9.0)
        apagado = m.sonidos_trump_tick(W, now + 9.05)
        base.par.Sontrump = True
        seguidos = all(a != b for a, b in zip(sonidos, sonidos[1:]))
        t.check('suena un mp3 al azar del array al aparecer, en la lucha con Godzilla y en el baile con '
                'NefanyaMuto (nunca el mismo dos veces seguidas); el mismo evento no repite, uno viejo no suena, '
                'Sontrump apagado nada',
                all(x in lista for x in sonidos) and seguidos and repite is None and viejo is None
                and apagado is None and str(o.par.file.eval()) == '',
                ' '.join(x.rsplit('/', 1)[-1] for x in sonidos))
        t.check('son_trump (Audio File In) -> son_trump_out (Audio Device Out), sin bucle, con el volumen de '
                'Volumensontrump',
                o is not None and base.op('son_trump_out') is not None
                and o in [c_ for c_ in base.op('son_trump_out').inputs]
                and 'Volumensontrump' in (base.op('son_trump_out').par.volume.expr or ''))
    finally:
        m._SON['vistos'].clear()
        m._SON['vistos'].update(vistos)
        m._SON['ultimo'] = None
        shutil.rmtree(d, ignore_errors=True)


run_test(base, prueba)
print('  Ahora: Modojuego; Sembrar hasta 3 en una celda; Simmonstruo: aparece serio, va enfadado y se la')
print('  come riendo. Emocion: las diez caras. Pixelsprite 96: arcade de 8 bits.')
print('=' * 66)
