"""
=============================================================================
ESTRATOS - FASE 16: ARQUEOLOGIA TEMATICA (CORTES)
=============================================================================
Requiere la fase 15. Los cortes de la fase 9 dejan de ensenar solo bandas
de color: ensenan lo que habia en cada concha, leido de su registro (fase
15).

QUE HACE
--------
  CORTES       los pads de erosion cuyo perfil tiene profundidad (con los
               perfiles por defecto, la caja, pad 2: desde la fase 7 v12 el
               bombo y el tom son impulso; el plan decia 6-8). Si cambias los
               perfiles, cambian con ellos.
  NATURALEZA   sima: en la veta de carbon, troncos fosiles aplastados en
               horizontal (donde hubo bosque) y columnas de basalto (donde
               hubo relieve).
  CIUDAD       excavacion (v6, motor v130): esqueletos de edificio (porticos
               de hormigon rotos con las armaduras al aire) y esqueletos
               humanos en blanco hueso, alternos; y tramos de calle con su
               colector (donde pasaban carreteras). Antes, cimientos y sotanos.
  INDUSTRIA    (v6) restos de maquinaria: engranajes de oxido con su eje y la
               biela partida. Antes, galerias, vagonetas, pozos y sotanos.
  MAL          (v6) donde hubo mal (la concha guarda sp), signos de dolar
               dorados y calaveras de demonio rojas con cuernos, alternos.
  EN FILA      (v6) en la pared, esqueletos, engranajes, dolares y demonios no
               se estiran: van en fila, de 1 a 3 por cara.
  DONDE        solo dentro del corte: en el fondo de cada celda cortada y en
               las paredes de sus vecinas mas altas, como mucho
               Detalleexpuesto piezas por celda, una por era antes de
               repetir. Cada concha ensena lo suyo, sea del tema que sea:
               bajo una ciudad puede salir un bosque fosil.
  CICATRIZ     el cian sigue reservado a lo recien expuesto, en los dos
               temas: piezas y losetas.
  ESCALADA     dos cortes en la misma vecindad (el objetivo del segundo
               dentro del primero o en su borde) dentro de Ventanaescalada
               pasos (pagina Fase14) se unen por el camino mas corto
               (Unircortes). Naturaleza: un canon, el camino cortado con la
               profundidad del menor. Ciudad: una galeria de metro a cielo
               abierto, una zanja de una loseta con la boveda dentro. La
               galeria se entierra con su mundo; el canon queda.
  LEYENDA      CORTE  celda 41   3 eras expuestas: carbon, ruinas, carbon

PROBAR SIN BEATSTEP
-------------------
  Cinco Forzarciclo alternando Tema (con Temaenciclo el cambio espera al
  fin de ciclo), con Sembrarzona y Sembrarzona2 antes de cada uno. Despues,
  Padprueba en un pad que corte (2, la caja) y Erosionar. Unirprueba da dos
  cortes vecinos seguidos alrededor de Nota: canon o galeria.

LA MEZCLA DE ESPECIES (motor v121, fase 11 v22)
-----------------------------------------------
  Sin cambio de logica: los cortes leen la especie de cada celda del registro
  de la concha (una concha mixta ensena fosiles, cimientos o galerias segun la celda).
  v7 (motor v143, fase 11 v27): un corte que llega al nucleo quita la concha de
  la celda tambien para el SUELO FIRME: si en este mundo no crecio alli
  naturaleza, vuelve a ser agua para la ciudad y la industria.

COMO USARLO
-----------
    exec(open('src/fase16_cortes.py').read())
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

VERSION = 'fase16 v7  (un corte hasta el nucleo quita el suelo firme de la mezcla; motor v143)'
banner(VERSION)

base = require_base(16)
motor = install_core(base, CARPETA, 16)
m = motor.module

# -----------------------------------------------------------------------------
# PARAMETROS (pagina Fase16)
# -----------------------------------------------------------------------------

page = get_page(base, 'Fase16')
add_par(base, page, 'int', 'Detalleexpuesto', 'Piezas expuestas por celda del corte', 6, 0, 24, clamp=True)
add_par(base, page, 'toggle', 'Unircortes', 'Dos cortes vecinos seguidos se unen (canon o galeria)', True)
add_par(base, page, 'pulse', 'Unirprueba', 'Dos cortes vecinos seguidos alrededor de Nota')
ok('parametros de la fase 16: Detalleexpuesto 6, Unircortes, Unirprueba')

# -----------------------------------------------------------------------------
# CATALOGO Y MODELOS: troncos fosiles, basalto, cimientos, sotano, calle y
# galeria de metro
# -----------------------------------------------------------------------------

n_cat = catalogo_al_dia(base, m)
if n_cat is not None:
    ok('catalogo: %d filas, con lo expuesto de cada especie (pared y fondo) y la galeria' % n_cat)
else:
    info('catalogo editado a mano: se conserva; lo expuesto sale de las filas por defecto')
modelos, n_nuevos, n_piezas, ajustadas = construir_modelos(base, m, solo_nuevos=True)
ok('modelos: %d nuevos (%d piezas) en %s' % (n_nuevos, n_piezas, modelos.path))
instanciar_modelos(base, m)
set_render(base)

leeme(base, 16, """FASE 16 - ARQUEOLOGIA TEMATICA: CORTES
  v3, industria: los cortes ensenan galerias de mina con entibado,
  vagonetas fosiles y pozos, con el color de su epoca (las antiguas, mas
  abajo); dos cortes que se unen forman una galeria.
  Los cortes (pads con profundidad) ensenan lo que hubo en cada concha:
  naturaleza, troncos fosiles en la veta de carbon y columnas de basalto;
  ciudad, cimientos, sotanos y tramos de calle. En el fondo y en las paredes
  del corte, hasta Detalleexpuesto piezas por celda, una por era.
  Lo recien expuesto, cian. Dos cortes vecinos en Ventanaescalada pasos se
  unen (Unircortes): canon en naturaleza, galeria de metro en la ciudad.
  Prueba: cinco Forzarciclo alternando Tema; Padprueba 2 y Erosionar;
  Unirprueba.""")

print_report()


# -----------------------------------------------------------------------------
# AUTOPRUEBA
# -----------------------------------------------------------------------------

def prueba(t):
    m = t.m
    guarda = {}
    for nm in ('Tema', 'Nota', 'Nota2', 'Velprueba', 'Padprueba', 'Temaenciclo', 'Herencia', 'Detalleexpuesto',
               'Unircortes', 'Ventanaescalada', 'Grosortiempo', 'Colmatacion', 'Cortezamax', 'Avance'):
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


def _prueba(t, m):
    import math
    base.par.Velprueba = 100
    base.par.Temaenciclo = True
    base.par.Herencia = 0.25
    base.par.Detalleexpuesto = 6
    base.par.Unircortes = True
    base.par.Ventanaescalada = 8
    base.par.Grosortiempo = False               # conchas de Shellthick: paredes que se ven
    base.par.Colmatacion = 0.0
    c = m.cfg()
    cortes = m.pads_corte(c)
    t.check('cortes: los pads con profundidad (%s)' % ' '.join(str(k + 1) for k in cortes), bool(cortes))
    if not cortes:
        return
    pad = max(cortes, key=lambda k: c['perfiles'][k][2])       # el mas hondo
    base.par.Padprueba = pad + 1

    def zona(pulso, nota, veces=3):
        base.par.Nota = nota
        base.par.Nota2 = nota
        for _ in range(veces):
            m.on_pulse(pulso)

    # 1. cinco eras alternando el tema, con bosque, relieve y ciudad
    base.par.Tema = 'naturaleza'
    m.reset_world()
    m.world()['tema'] = 0
    for g in range(5):
        zona('Sembrarzona', 64)
        zona('Sembrarzona2', 52)
        base.par.Tema = 'ciudad' if g % 2 == 0 else 'naturaleza'    # espera al fin de ciclo
        m.on_pulse('Forzarciclo')
    W, c = m.world(), m.cfg()
    temas = [sh.get('tema') for sh in W['shells']]
    t.check('cinco eras alternando el tema', temas == ['naturaleza', 'ciudad'] * 2 + ['naturaleza'],
            ' '.join(str(x) for x in temas))
    # 2. un corte por el camino del pad de prueba: lo expuesto
    i = m.note_cell(64)
    m.world()['last'] = {1: dict(note=64, cell=i, t=absTime.seconds, vel=100)}
    base.par.Tema = 'naturaleza'
    m.on_pulse('Erosionar')
    W, c = m.world(), m.cfg()
    ev = W['ev'].get('corte') or {}
    obj = ev.get('celda', -1)
    now = absTime.seconds
    inst = m.build_instances(W, c, now)
    expuestas = dict((g, filas) for g, filas in inst.items()
                     if g.startswith('mod_fos_') or g.startswith('mod_arq_'))
    n_filas = sum(len(v) for v in expuestas.values())
    en_corte = [x for x in range(m.N) if m.en_corte(W, c, x)]
    t.check('el corte abre %d losetas en la celda %d' % (ev.get('conchas', 0), obj), ev.get('conchas', 0) >= 2)
    zona_c = [x for x, _ in m.rings(obj, c['perfiles'][pad][1] + 1)]
    eras = m.eras_expuestas(W, c, zona_c)
    nombres = [nm for _, nm in eras]
    t.check('el corte ensena varias eras, de los dos temas (%s)' % ', '.join(nombres),
            len(eras) >= 3 and 'carbon' in nombres and 'ruinas' in nombres)
    t.check('piezas expuestas: troncos fosiles, basalto y (v6) esqueletos de edificio o humanos (%d)' % n_filas,
            n_filas > 0 and any(g.startswith('mod_fos_tronco') for g in expuestas)
            and any(g.startswith(('mod_arq_portico', 'mod_arq_osario')) for g in expuestas)
            and not any(v and g.startswith(('mod_arq_cimientos', 'mod_arq_sotano')) for g, v in expuestas.items()),
            ' '.join('%s %d' % (g[4:], len(v)) for g, v in sorted(expuestas.items()) if v))
    # v6 (motor v130): la industria ensena maquinaria y el mal, dolares y demonios (en una concha
    # hecha a mano: el mal llega en la fase 33)
    sh_mal = dict(tema='ciudad', esp=[1] * m.N, sp=[m.MAL] + [m.GEO] * (m.N - 1), occ=[2] * m.N)
    t.check('restos v6: el mal ensena dolares y demonios; la industria, engranajes (pared %s, fondo %s; %s)'
            % (m.modelos_de(c, 'ciudad', 'mal', 'expuesto'), m.modelos_de(c, 'ciudad', 'mal', 'fondo'),
               m.modelos_de(c, 'industria', 'mina', 'expuesto')),
            m.contenido(sh_mal, 0) == 'mal' and m.contenido(sh_mal, 1) != 'mal'
            and m.modelos_de(c, 'ciudad', 'mal', 'expuesto') == ['arq_dolar', 'arq_demonio']
            and m.modelos_de(c, 'naturaleza', 'mal', 'fondo') == ['arq_dolar_suelo', 'arq_demonio_suelo']
            and all(m.modelos_de(c, 'industria', q, 'expuesto') == ['ind_engranajes'] for q in ('mina', 'energia'))
            and all(mo in m.MODELOS for mo in ('arq_dolar', 'arq_demonio', 'ind_engranajes', 'arq_portico',
                                                 'arq_osario', 'arq_osario_suelo', 'arq_portico_caido')))
    # 3. solo dentro del corte: cada pieza, junto a una celda del corte
    R = m.top_radius(W, c)
    dentro = True
    for filas in expuestas.values():
        for f in filas:
            r = math.sqrt(f[0] ** 2 + f[1] ** 2 + f[2] ** 2)
            u = (f[0] / r, f[1] / r, f[2] / r)
            cerca = max(range(m.N), key=lambda x: sum(u[k] * m.normal_i(x)[k] for k in range(3)))
            # motor v99: la altura se mide sobre la normal de la celda del corte (la pieza de una
            # pared va en el plano de la loseta, que en su borde queda mas lejos del centro que
            # el radio de la celda; con el planeta el doble de grande, mas)
            cand = [x for x in [cerca] + list(m.NEIGH[cerca]) if x in en_corte]
            alto = min([sum(f[k] * m.normal_i(x)[k] for k in range(3)) for x in cand] or [r])
            if alto > R + 1e-6 or not cand:
                dentro = False
    t.check('las piezas solo estan dentro del corte, por debajo de la superficie', dentro)
    # 4. Detalleexpuesto
    por_celda = [len(m.piezas_expuestas(W, c, x)) for x in en_corte]
    base.par.Detalleexpuesto = 2
    c2 = m.cfg()
    por_celda2 = [len(m.piezas_expuestas(W, c2, x)) for x in en_corte]
    base.par.Detalleexpuesto = 0
    c0 = m.cfg()
    vacio = not any(g.startswith('mod_fos_') or g.startswith('mod_arq_')
                    for g, filas in m.build_instances(W, c0, now).items() if filas)
    base.par.Detalleexpuesto = 6
    t.check('Detalleexpuesto: como mucho N piezas por celda (6, 2, 0)',
            max(por_celda) <= 6 and max(por_celda2) <= 2 and vacio and sum(por_celda2) < sum(por_celda),
            '%d -> %d piezas' % (sum(por_celda), sum(por_celda2)))
    s_fondo = [p for x in en_corte for p in m.piezas_expuestas(W, c, x)]
    eras_celda = all(len(set(p[0] for p in m.piezas_expuestas(W, c2, x) if p[2] >= 0))
                     == len([p for p in m.piezas_expuestas(W, c2, x) if p[2] >= 0])
                     or len(set(p[0] for p in m.piezas_expuestas(W, c, x) if p[2] >= 0)) <= 1
                     for x in en_corte)
    t.check('una pieza por era antes de repetir', eras_celda and s_fondo)
    # 5. la cicatriz: lo recien expuesto, cian; despues, su color
    cian = lambda col: col[2] > 0.8 and col[0] < 0.4
    recien = [f for filas in expuestas.values() for f in filas if cian(f[9:12])]
    luego = m.build_instances(W, c, now + c['scar_time'] + 1.0)
    luego_cian = [f for g, filas in luego.items() if g.startswith(('mod_fos_', 'mod_arq_'))
                  for f in filas if cian(f[9:12])]
    t.check('cicatriz: lo recien expuesto sale cian y despues toma su color',
            recien and not luego_cian, '%d piezas cian' % len(recien))
    # 6. una concha sin registro (anterior a la fase 15) solo ensena su color
    sin = dict(W['shells'][-1])
    sin.pop('tema', None)
    t.check('una concha sin registro no ensena piezas', m.contenido(sin, obj) is None)
    t.check('leyenda CORTE con las eras expuestas', 'eras expuestas' in m.legend())
    # 7. union de cortes: el mundo de ahora es de ciudad -> galeria de metro
    W['cortes'] = []
    m.on_pulse('Unirprueba')
    W, c = m.world(), m.cfg()
    u = W['ev'].get('union') or {}
    gal = m.build_instances(W, c, absTime.seconds).get('mod_arq_galeria', [])
    t.check('dos cortes vecinos en la ciudad: galeria de metro (%d tramos)' % len(gal),
            m.tema_de(c) == 'ciudad' and u.get('tipo') == 'galeria' and gal
            and W['arqueo'].get('galerias', 0) == len(gal), '-'.join(str(x) for x in u.get('celdas', [])))
    t.check('leyenda CORTE con la union', 'galeria de metro' in m.legend())
    # 8. el fin de ciclo entierra la galeria; en naturaleza, canon
    base.par.Tema = 'naturaleza'
    m.on_pulse('Forzarciclo')
    W = m.world()
    t.check('el fin de ciclo entierra las uniones', not W['uniones'])
    W['cortes'] = []
    base.par.Nota = 70
    m.on_pulse('Unirprueba')
    W, c = m.world(), m.cfg()
    u = W['ev'].get('union') or {}
    t.check('dos cortes vecinos en naturaleza: canon por el camino mas corto',
            m.tema_de(c) == 'naturaleza' and u.get('tipo') == 'canon' and len(u.get('celdas', [])) >= 2
            and all(m.en_corte(W, c, x) for x in u['celdas'])
            and not m.build_instances(W, c, absTime.seconds).get('mod_arq_galeria'),
            '-'.join(str(x) for x in u.get('celdas', [])))
    # 9. sin Unircortes, o fuera de Ventanaescalada, no se unen
    base.par.Unircortes = False
    W['cortes'] = []
    n_u = len(W['uniones'])
    base.par.Nota = 76
    m.on_pulse('Unirprueba')
    t.check('Unircortes apagado: los cortes no se unen', len(m.world()['uniones']) == n_u)
    base.par.Unircortes = True
    W, c = m.world(), m.cfg()
    a = m.note_cell(64)
    b = [x for x, d in m.rings(a, 2) if d == 2][0]
    W['cortes'] = [[absTime.seconds - 100.0, a, 2, 1]]
    u = m.unir_cortes(W, c, b, 2, 1, absTime.seconds)
    t.check('pasada Ventanaescalada, no se unen', u is None)


def _prueba_industria(t, m):
    """v3: lo que ensenan los cortes en las conchas de la industria."""
    c = m.cfg()
    cortes = m.pads_corte(c)
    if not cortes:
        return
    pad = max(cortes, key=lambda k: c['perfiles'][k][2])
    base.par.Padprueba = pad + 1
    base.par.Temaenciclo = False
    base.par.Tema = 'industria'
    m.reset_world()
    m.world()['tema'] = m.TEMAS.index('industria')

    def zona(pulso, nota, veces=3):
        base.par.Nota = nota
        base.par.Nota2 = nota
        for _ in range(veces):
            m.on_pulse(pulso)
    for g in range(4):
        zona('Sembrarzona', 64)
        zona('Sembrarzona2', 52)
        m.on_pulse('Forzarciclo')
    i = m.note_cell(64)
    m.world()['last'] = {1: dict(note=64, cell=i, t=absTime.seconds, vel=100)}
    m.on_pulse('Erosionar')
    W, c = m.world(), m.cfg()
    inst = m.build_instances(W, c, absTime.seconds)
    ind = dict((g, f) for g, f in inst.items() if g.startswith('mod_ind_') and f)
    obj = (W['ev'].get('corte') or {}).get('celda', i)
    zona_c = [x for x, _ in m.rings(obj, c['perfiles'][pad][1] + 1)]
    nombres = [nm for _, nm in m.eras_expuestas(W, c, zona_c)]
    epocas = [sh.get('epoca') for sh in W['shells']]
    t.check('industria: el corte ensena galerias, vagonetas y pozos (%s); las eras: %s; las epocas de abajo '
            'arriba %s' % (', '.join(sorted(ind)), ', '.join(nombres), epocas),
            ind and 'galerias' in nombres and epocas == sorted(epocas) and m.cfg().get('tema') == 2)


def _prueba_mezcla(t, m):
    """La mezcla de especies (fase 11 v22, motor v121): lo que hace esta fase en un globo con
    las tres especies (un mundo propio: el de la sesion no se toca)."""
    if not hasattr(m, 'autoprueba_mezcla_fase'):
        return
    for texto, bien, detalle in m.autoprueba_mezcla_fase(m.cfg(), 16):
        t.check(texto, bien, detalle)


run_test(base, prueba)
print('  Ahora: con varias conchas de temas distintos, golpea la caja (pad 2):')
print('  el corte ensena troncos fosiles, basalto, cimientos y sotanos. Dos')
print('  golpes seguidos en sitios vecinos los unen: canon o galeria de metro.')
print('=' * 66)
