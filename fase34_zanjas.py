"""
=============================================================================
ESTRATOS - FASE 34: ZANJAS Y AGUA
=============================================================================
Requiere la fase 33. En modo juego, la fila de la fase 29 cava una zanja en
todas sus celdas; el monstruo cae en ellas y el agua lo ahoga.

QUE HACE
--------
  ZANJA        una fila parada Tfila (fase 29) cava, en modo juego, una zanja
               tan LARGA COMO PERSONAS tiene la fila (v4, motor v186): una celda
               por persona, seguidas, en la DIRECCION en que se forma la fila (de
               una punta a la otra; una sola casilla, a lo ancho de la sala) y
               centrada en ella. Profundidad: 1 concha en los extremos y 2 en el
               medio (con 1 o 2 personas, todo extremo), con el nucleo como tope
               (si no llegan, el agua). La escision de la fase 29 sigue
               abriendose en el origen, con su fulgurita y su relampago, tan
               honda como su celda en la zanja. Cada celda se trata como la
               escision: quita losetas, vacia la celda, borra sus inclusiones,
               sin cicatriz cian, y la concha siguiente la tapiza. Si llega
               gente mientras la fila sigue parada, la zanja se alarga y sus
               celdas bajan a lo suyo (las cavadas no suben). La linea queda fija
               al empezar a cavar (el planeta gira: una fila quieta cava sus
               celdas, no una franja). Cuando alguien de la
               fila se mueve, la zanja queda FIJADA: sus celdas, bloqueadas
               (W['bloqueadas']) hasta el ciclo siguiente (ninguna fila vuelve a
               cavarlas ni a profundizarlas); una fila que pasa por ellas solo
               cava en sus celdas libres, y para cavar otra vez tiene que volver
               a estar parada Tfila. Una fila que se mueve antes de Tfila no
               cava. Zanjajuego apagado: la fila hace solo su escision.
  CAIDA        si la celda del monstruo pasa a ser zanja, o entra en una, cae:
               acum 0, Tamanoinicial, forma pequena. Sigue buscando desde el
               fondo: entrar en una zanja o salir de ella le cuesta Costezanja
               veces mas. Cae otra vez (de zanja a zanja) solo con acum > 0.
  AGUA         una zanja de Profundidadagua (2; v4, antes 4) conchas o mas aflora
               agua (el medio de una zanja de 3 personas o mas); una
               vecina de un rio o de un lago (fase 13) tambien se llena. En cada
               paso de juego: + Ritmoagua escalones y, hacia cada zanja vecina
               con menos agua, + Desbordeagua, sin pasar de la capacidad
               (profundidad x Ocupacionmax). El agua es muro para el monstruo; si
               su celda llega a Ahoga de la zanja llena, se ahoga y Esperamonstruo
               s despues aparece otro. En modo juego el agua de juego entra en
               las escisiones; fuera de el, rios y lagos siguen sin llenarlas.
  ENTIERRO     al enterrar, las zanjas, el agua y las bloqueadas se quedan en el
               mundo enterrado (la concha nueva las tapiza).
  LEYENDA      ZANJA    3 celdas   prof 4   agua 60%   monstruo dentro

OPERADORES (en /project1/FASE1)
-------------------------------
  agua_juego, i_agua_juego   Geometry COMP instanciado (el agua de cada zanja,
               hasta su nivel), con mat_piel_agua (la familia agua de la fase 13).

PROBAR
------
  Con varias conchas (Forzarciclo), Modojuego, Simmonstruo y una fila de 3
  (Simfila 3, Simformarfila) a su paso: cae y vuelve a media celda. Una zanja
  de 3 personas o mas (2 conchas en el medio) aflora agua, se llena y el monstruo
  muere; a los Esperamonstruo s aparece otro. Simzanja: la zanja de una fila de
  Simfila personas desde Simcasilla (1-2-...-2-1 conchas), sin esperar a Tfila.

COMO USARLO
-----------
    exec(open('src/fase34_zanjas.py').read())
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

VERSION = 'fase34 v4  (motor v186: la zanja, tan larga como personas y en la direccion de la fila, 1 concha en los extremos y 2 en el medio; v3, motor v162: la excavacion y su agua; v2: una fila cava como mucho 3 conchas; v1: el devorador: zanjas de las filas, caida del monstruo y agua)'
banner(VERSION)

base = require_base(34)
motor = install_core(base, CARPETA, 34)
m = motor.module

# -----------------------------------------------------------------------------
# PARAMETROS (pagina Fase34)
# -----------------------------------------------------------------------------

page = get_page(base, 'Fase34')
add_par(base, page, 'toggle', 'Zanjajuego', 'Zanja de juego', True)
add_par(base, page, 'int', 'Profundidadagua', 'Profundidad del agua (conchas)', 2, 1, 12, clamp=True)
renew_default(base, 'Profundidadagua', 4, 2)     # v4: la zanja tiene 2 conchas en el medio
add_par(base, page, 'int', 'Ritmoagua', 'Ritmo del agua (escalones por paso)', 4, 1, 16, clamp=True)
add_par(base, page, 'int', 'Desbordeagua', 'Desborde del agua (escalones por paso)', 2, 1, 16, clamp=True)
add_par(base, page, 'float', 'Ahoga', 'Nivel que ahoga (fraccion de la zanja)', 0.5, 0.1, 1.0, clamp=True)
add_par(base, page, 'pulse', 'Simzanja', 'Simular zanja')
ok('parametros de la fase 34: Zanjajuego, Profundidadagua 2, Ritmoagua 4, Desbordeagua 2, Ahoga 0,5, Simzanja')

# -----------------------------------------------------------------------------
# OPERADORES
# -----------------------------------------------------------------------------

if base.op('mat_piel_agua') is None:
    fail('mat_piel_agua: no esta (es de la fase 13)')
geo = make_instanced(base, 'agua_juego', 440, 2700, 'mat_piel_agua')
if not setp_any(geo, ['instancea'], 'a'):
    fail('agua_juego no lee la rugosidad: Instance 2 -> Color A = a')
if has_par(base, 'Materialrespaldo'):
    setexpr(geo, 'material', "'mat_respaldo' if parent().par.Materialrespaldo else 'mat_piel_agua'")
ok('agua_juego: el agua de las zanjas, hasta su nivel (familia agua)')

set_render(base)

leeme(base, 34, """FASE 34 - ZANJAS Y AGUA
  En modo juego, una fila parada Tfila cava una zanja de una celda por
  persona, en la direccion de la fila y centrada en ella: 1 concha en los
  extremos y 2 en el medio (hasta el nucleo), como la escision: vacia, sin cicatriz, la concha siguiente la tapiza. Si
  alguien se mueve, la zanja queda fijada y sus celdas bloqueadas hasta el
  ciclo siguiente. El monstruo cae al entrar (acum 0, media celda); entrar o
  salir cuesta Costezanja. Una zanja de Profundidadagua (2) conchas, o vecina de
  un rio o un lago, se llena (Ritmoagua por paso; Desbordeagua a las vecinas
  mas bajas); el agua es muro y por encima de Ahoga lo ahoga. Simzanja.
  Geometria agua_juego (mat_piel_agua).""")

print_report()


# -----------------------------------------------------------------------------
# AUTOPRUEBA
# -----------------------------------------------------------------------------

PARS34 = ('Fuente', 'Alturamin', 'Alturamax', 'Anchosala', 'Fondosala', 'Tamcasilla', 'Separacioncabezas',
          'Confirmapersona', 'Simcasilla', 'Simfila', 'Espejo', 'Anchoangular', 'Latnorte', 'Latsur', 'Probllegada',
          'Tparada', 'Minfila', 'Tfila', 'Modofila', 'Conchasporpersona', 'Simbalance', 'Colapsoon', 'Temaenciclo',
          'Tema', 'Modojuego', 'Umbralaparicion', 'Zanjajuego', 'Colmatacion')


def prueba(t):
    m = t.m
    guarda, filas = guardar_sala(base, PARS34)
    try:
        _prueba(t, m)
    finally:
        devolver_sala(base, m, guarda, filas)


def _celdas(m, W, c, casillas):
    out = []
    for k in casillas:
        x = m.celda_de_casilla(W, c, k)
        if x not in out:
            out.append(x)
    return out


def _es_linea(m, cel):
    """Las celdas, seguidas: cada una vecina de la anterior."""
    return all(cel[k + 1] in m.NEIGH[cel[k]] for k in range(len(cel) - 1))


def _alineada(m, c, cel, ka, kb):
    """La zanja va de la punta ka a la kb de la fila: el coseno entre el vector de su
    primera a su ultima celda y el de la casilla ka a la kb (en la esfera)."""
    cols, filas = m.rejilla_sala(c)
    p = lambda k: m._vec_lonlat(*m.lonlat_de_uv(c, (k % cols + 0.5) / cols, (k // cols + 0.5) / filas))
    u = [m.NORMALS[cel[-1]][q] - m.NORMALS[cel[0]][q] for q in range(3)]
    v = [p(kb)[q] - p(ka)[q] for q in range(3)]
    nu, nv = math.sqrt(sum(x * x for x in u)), math.sqrt(sum(x * x for x in v))
    return sum(u[q] * v[q] for q in range(3)) / max(1e-12, nu * nv)


def _prueba(t, m):
    base.par.Fuente = 'simulada'
    base.par.Temaenciclo = False
    base.par.Probllegada = 0.0
    base.par.Tparada = 30.0
    base.par.Colapsoon = False
    base.par.Umbralaparicion = 1.0          # el monstruo, solo cuando la prueba lo pone
    S = SalaJuego(base, m, absTime.seconds + 1800.0)
    W, c = S.nuevo(8)
    TF = c['t_fila']
    cols, filas = m.rejilla_sala(c)
    k0 = 4 * cols + 2
    linea = [k0, k0 + 1, k0 + 2]
    lz = m.linea_zanja_fila(W, c, linea, 3)
    celdas = [x for x, _ in lz]

    # 1. en modo juego, una zanja tan larga como personas, en la direccion de la fila: 1-2-1 conchas;
    #    fuera de el, solo la escision en el origen
    S.camara(W, c, linea, seg=TF + 0.3)
    J = W['juego']
    e = W['escisiones'][-1] if W['escisiones'] else None
    todas = sorted(J['zanjas']) == sorted(celdas) and [J['zanjas'][x] for x in celdas] == [1, 2, 1] \
        and [len(W['cols'][x]) for x in celdas] == [7, 6, 7]
    cos_h = _alineada(m, c, celdas, linea[0], linea[-1])
    vert = [k0, k0 + cols, k0 + 2 * cols, k0 + 3 * cols]
    lv = [x for x, _ in m.linea_zanja_fila(W, c, vert, 4)]
    cos_v = _alineada(m, c, lv, vert[0], vert[-1])
    pv = [p for _, p in m.linea_zanja_fila(W, c, vert, 4)]
    W, c = S.nuevo(8, juego=False)
    S.camara(W, c, linea, seg=TF + 0.3)
    e2 = W['escisiones'][-1] if W['escisiones'] else None
    resto = [x for x in celdas if e2 is None or x != e2['origen']]
    t.check('v4: en modo juego la fila de 3 cava una zanja de 3 celdas seguidas en su direccion, 1-2-1 conchas '
            '(la escision en el origen, tan honda como su celda); una fila de 4 de fondo, 4 celdas hacia el '
            'fondo, 1-2-2-1; fuera del juego, solo la escision en el origen',
            todas and len(celdas) == 3 and _es_linea(m, celdas) and cos_h > 0.8
            and len(lv) == 4 and _es_linea(m, lv) and cos_v > 0.8 and pv == [1, 2, 2, 1]
            and e is not None and e['origen'] in celdas
            and len(e['cortadas']) == dict(lz)[e['origen']] and e2 is not None and 'juego' not in W
            and len(W['cols'][e2['origen']]) == 5 and all(len(W['cols'][x]) == 8 for x in resto),
            'celdas %s %s (cos %.2f), fondo %s %s (cos %.2f)' % (celdas, [J['zanjas'].get(x) for x in celdas],
                                                                cos_h, lv, pv, cos_v))

    # 2. una fila que se mueve antes de Tfila no cava
    W, c = S.nuevo(8)
    J = W['juego']
    otra = [k0, k0 + 1, k0 + 1 + cols]
    S.camara(W, c, linea, seg=TF - 2.0)
    S.camara(W, c, otra, seg=TF - 1.0)
    nada = (len(J['zanjas']), len(W['escisiones']))
    S.camara(W, c, otra, seg=1.3)
    t.check('una fila que se mueve antes de Tfila no cava (el tiempo vuelve a empezar al moverse)',
            nada == (0, 0) and len(J['zanjas']) > 0 and len(W['escisiones']) == 1, '%s' % (nada,))

    # 3. fijada: no se vuelve a cavar hasta Forzarciclo; una fila nueva que la cruza, solo en las libres
    W, c = S.nuevo(8)
    J = W['juego']
    S.camara(W, c, linea, seg=TF + 0.3)
    S.camara(W, c, otra, n=2)                    # alguien se mueve: la zanja queda fijada
    bloq = sorted(W.get('bloqueadas') or {})
    S.camara(W, c, [], n=3)
    hondo = {x: J['zanjas'][x] for x in bloq}
    cruza = [k0 + 1, k0 + 2, k0 + 3, k0 + 4, k0 + 5]
    S.camara(W, c, cruza, seg=TF + 0.3)
    l5 = dict(m.linea_zanja_fila(W, c, cruza, 5))
    libres = [x for x in l5 if x not in bloq]
    ya = [x for x in l5 if x in bloq]
    t.check('al moverse alguien la zanja queda fijada: sus celdas, bloqueadas; una fila nueva de 5 que la '
            'cruza solo cava (lo suyo en su linea: 1 o 2 conchas) en sus celdas libres',
            bloq == sorted(celdas) and libres and ya and all(J['zanjas'][x] == hondo[x] for x in ya)
            and all(J['zanjas'][x] == l5[x] for x in libres), 'bloqueadas %s, libres %s' % (bloq, libres))
    m.on_pulse('Forzarciclo')
    W = m.world()
    t.check('Forzarciclo: el ciclo siguiente, sin bloqueadas ni zanjas de juego (las tapiza la concha nueva)',
            'bloqueadas' not in W and not W['juego']['zanjas'])

    # 4. la caida y el coste
    W, c = S.nuevo(8)
    J = W['juego']
    a = celdas[0]
    mo = m.aparecer(W, c, S.now, a)
    mo['acum'] = 4
    m.actualizar_tam(c, mo)
    m.cavar_zanja(W, c, a, 2, S.now)
    caida = (mo['estado'], mo['acum'], mo['tam'])
    v = m.NEIGH[a][0]
    w_ = next(x for x in m.NEIGH[v] if x != a and x not in m.NEIGH[a])
    m.cavar_zanja(W, c, v, 2, S.now)
    dist, _ = m.dijkstra_mon(W, c, w_)
    m.entrar_celda(W, c, mo, v, S.now)
    sin = mo['caidas']
    mo['acum'] = 2
    m.entrar_celda(W, c, mo, a, S.now)
    t.check('caida: su celda pasa a ser zanja -> cae, acum 0 y Tamanoinicial; de zanja a zanja solo cae otra '
            'vez con acum > 0; entrar en una zanja cuesta Costezanja',
            caida == ('cae', 0, c['tam_inicial']) and sin == 1 and mo['caidas'] == 2 and mo['acum'] == 0
            and abs(dist[v] - c['coste_zanja']) < 1e-9, '%s, coste %.1f' % (caida, dist.get(v, -1)))

    # 5. el agua
    W, c = S.nuevo(8)
    J = W['juego']
    a = celdas[0]
    v = m.NEIGH[a][0]
    m.cavar_zanja(W, c, a, 2, S.now)
    m.cavar_zanja(W, c, v, 1, S.now)
    S.pasos(W, c, 1)
    p1 = (J['agua'].get(a, 0), J['agua'].get(v, 0))
    S.pasos(W, c, 30)
    p30 = (J['agua'].get(a, 0), J['agua'].get(v, 0))
    om = int(c['ocupacion_max'])
    t.check('aflora con profundidad >= Profundidadagua (2; 4 por paso) y desborda a 2 hacia la zanja vecina mas '
            'baja; una de 1 no aflora; nunca pasa de la capacidad (profundidad x Ocupacionmax)',
            c['profundidad_agua'] == 2 and p1 == (4, 2) and p30 == (2 * om, 1 * om), '%s -> %s' % (p1, p30))
    base.par.Tema = 'naturaleza'
    W, c = S.nuevo(8)
    J = W['juego']
    try:
        m.prueba_rio(W, c, m.cell_note(celdas[0]), S.now)
    except Exception:
        pass
    dulce = m.celdas_agua_dulce(W, c)
    x = next((x for x in range(m.N) if x not in dulce and W['occ'][x] == 0 and any(j in dulce for j in m.NEIGH[x])),
             None)
    if x is not None:
        m.cavar_zanja(W, c, x, 1, S.now)
        S.pasos(W, c, 1)
    t.check('una zanja poco honda (1 concha) vecina de un rio de la fase 13 tambien se llena',
            x is not None and J['agua'].get(x, 0) == min(4, om), '%d celdas de rio, zanja %s' % (len(dulce), x))

    # 6. se ahoga y reaparece
    base.par.Umbralaparicion = 0.0
    W, c = S.nuevo(8)
    J = W['juego']
    a = celdas[0]
    m.cavar_zanja(W, c, a, 4, S.now)
    mo = m.aparecer(W, c, S.now, a)
    n0 = mo['n']
    S.pasos(W, c, 3)
    vivo = J['mon']['estado']
    S.pasos(W, c, 1)
    muerto = (J['mon']['estado'], J['agua'].get(a, 0))
    t0 = J['mon']['t_muerte']
    m.juego_avanzar(W, c, t0 + c['espera_monstruo'] - 0.2, 0.0)
    antes = J['mon']['estado']
    m.juego_avanzar(W, c, t0 + c['espera_monstruo'] + 0.1, 0.0)
    t.check('el monstruo muere con el agua por encima de Ahoga (16 de 32 a los 4 pasos) y reaparece tras '
            'Esperamonstruo', vivo != 'muere' and muerto == ('muere', 16) and antes == 'muere'
            and J['mon']['estado'] == 'aparece' and J['mon']['n'] == n0 + 1, '%s, %s' % (vivo, muerto))

    # 7. fuera del modo juego, los rios y lagos siguen sin entrar en las escisiones
    W, c = S.nuevo(8, juego=False)
    S.camara(W, c, linea, seg=TF + 0.3)
    lagos = m.cauces(W, c)['lagos']
    t.check('fuera del modo juego, ni agua de juego ni lagos en las escisiones',
            'juego' not in W and W['escisiones'] and all(not m.es_escision(W, x) for x in lagos))
    base.par.Tema = 'naturaleza'

    # 8. Simzanja, la geometria y la leyenda
    base.par.Umbralaparicion = 1.0
    W, c = S.nuevo(8)
    J = W['juego']
    base.par.Simcasilla = k0
    base.par.Simfila = 4
    m.on_pulse('Simzanja')
    W = m.world()
    J = W['juego']
    lsz = m.linea_zanja_fila(W, m.cfg(), m.casillas_fila_sim(m.cfg(), k0, 4), 4)
    sz = [x for x, _ in lsz]
    c = m.cfg()
    mo = m.aparecer(W, c, S.now, sz[0])
    S.pasos(W, c, 1)
    inst = m.build_instances(W, c, S.now)
    leg = m._legend_zanja(W, c)
    t.check('Simzanja: zanja de Simfila (4) celdas desde Simcasilla, 1-2-2-1 conchas, fijada en el acto',
            sorted(J['zanjas']) == sorted(sz) and [J['zanjas'][x] for x in sz] == [1, 2, 2, 1]
            and sorted(W['bloqueadas']) == sorted(sz), str(sz))
    t.check('el agua de las zanjas en agua_juego; la linea ZANJA',
            len(inst.get('agua_juego', [])) == len([x for x in sz if J['agua'].get(x, 0) > 0]) >= 2
            and base.op('agua_juego') is not None
            and leg.startswith('  ZANJA    %d celdas   prof 2   agua ' % len(sz)) and 'monstruo dentro' in leg,
            leg.strip())


    # 9. motor v162: la excavacion y su agua, igual para la erosion y para las filas
    W, c = S.nuevo(8, juego=False)
    c = dict(c, inundacion=0.5)
    sx = m.n_shells(W)
    x = celdas[0]
    m.cut(W, c, x, sx + 1, 1, S.now)                # un corte de la erosion hasta el nucleo
    for _ in range(80):
        m.inundar(W, c, 0.25)
    S_ = tuple(round(m.suelo(W, c, i), 4) for i in range(m.N))
    bo = m.bordes_excavacion(S_, m.excavaciones(W, c))
    llena = bool(bo) and all(abs(W['agua'].get(i, -1.0) - b) < 1e-6 for i, b in bo.items())
    r = next(i for i in bo if i != x)
    W['occ'][r] = 2                                 # se construye encima de una
    m.inundar(W, c, 0.25)
    seca = r not in W['agua'] and x in W['agua']
    W2, c2 = S.nuevo(8, juego=False)
    c2 = dict(c2, inundacion=0.5)
    m.cut(W2, c2, x, 1, 0, S.now)                   # un corte de una concha, lejos del agua
    for _ in range(40):
        m.inundar(W2, c2, 0.25)
    t.check('motor v162: un corte que llega al nucleo se inunda poco a poco hasta cubrirse (el borde del '
            'hueco); lo construido encima se seca; un corte poco hondo lejos del agua sigue seco',
            sx > 0 and llena and seca and x not in W2['agua'],
            '%d conchas, %d celdas de hueco, llena %s, seca %s, corte de 1: %s' % (
                sx, len(bo), llena, seca, W2['agua'].get(x)))


run_test(base, prueba)
print('  Ahora: Modojuego, Simmonstruo y una fila (Simfila 3, Simformarfila) a su paso: cae. Una zanja')
print('  hasta el nucleo se llena y el monstruo se ahoga; Simzanja la cava sin esperar.')
print('=' * 66)
