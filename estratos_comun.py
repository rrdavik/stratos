"""
=============================================================================
ESTRATOS - PIEZAS COMUNES DE LAS FASES 3 A 11
=============================================================================
No se ejecuta solo: lo carga cada script de fase. Contiene:

  - utilidades para crear nodos y parametros (las mismas de fase12_base.py).
    comun v104: los parametros de FASE1 van en 15 paginas por temas
    (PAGINAS_TEMAS: Planeta, MIDI, Crecimiento, Ciclo, Erosion, Naturaleza,
    Ciudad, Camara, Vista, Modular, Sala, Presencia, Juego, Monstruos y
    Versiones; comun v109: y Salavirtual, la fase 44; v106: con lo que FASE1
    toma de la sala, Publicosala, Oirsala y Puertoaudio), no en una por fase;
    paginas_al_dia() pasa a su tema lo de un
    proyecto de antes, con su valor
  - install_core(): instala o refresca el 'motor' y los DAT que lo usan
    (midi_callbacks, latido, reticula_callbacks, formas_callbacks, pulsos)
    y la luz de los secuenciadores (luz_conchas, Luzseq, Luzespecie). Todas las
    fases lo llaman: relanzar una fase deja siempre el motor al dia. Tambien
    retira las balizas de versiones anteriores (baliza, baliza2, balizas_drum,
    luz_drum) y, desde la v93, la loseta de luz de la celda (luz_celda).
  - make_instanced(): un Geometry COMP alimentado por un Script CHOP del motor
    (una caja, una esfera o, desde la fase 11, un modelo del catalogo)
  - instanciar_modelos(): las geometrias de los modelos (fase 11: pulida y
    porosa; fase 12: una por modelo con el shader de la piel)
  - terreno_al_dia(): la malla del relieve (fase 11 v5): la esfera 'terreno'
    que el shader desplaza con el mapa de alturas del motor (Script TOP
    'alturas') y colorea con los pisos (Ramp TOP 'rampa_hipso'). comun v77
    (motor v99): pradera_al_dia(), la geometria 'pradera' (una mata que la
    tarjeta grafica instancia y coloca sola), y escala_al_dia(). comun v75
    (motor v97): la malla es de 512 x 1024 y el shader le suma el relieve
    fino; con Oceano flota sobre las losetas y es el mar. calidad_al_dia():
    el menu Resolucion del render y (comun v109) el menu Antialias (4x por defecto).
    comun v117 (fase 38 v7, motor v180): delay y reverb en los sonidos de
    Trumpzilla: son_trump -> son_trump_fx (Script CHOP, son_fx_cook del motor)
    -> son_trump_out
    comun v116 (motor v178): la sala en la pantalla (Mapeosala), del tamano de lo que
    ve la camara (Salaalcance); la camara de juego recentra cuando el monstruo
    llega al borde (Recentraborde): sala_pantalla_al_dia(); run_test fija la vista
    de la sala mientras dura una autoprueba (vista_fija del motor)
    comun v115 (fase 38 v5): los sonidos en el proyecto, sonidos/trump
    comun v114 (fase 38 v4): los sonidos de Trumpzilla, son_trump (Audio File In
    CHOP) -> son_trump_out (Audio Device Out CHOP): sonidos_trump_al_dia()
    comun v113 (rama feature/optimized, tarjeta grafica potente): la malla pasa
    a 1024 x 2048; perfil_maximo.py pone los menus y el detalle al maximo
  - set_render(), set_legend(), autoprueba
=============================================================================
"""

import td
import copy
import math
import re

VERSION_COMUN = 'comun v119'
COMP_PATH = '/project1/FASE1'

RENDER_ORDER = ['nucleo', 'estratos', 'terreno', 'pradera', 'tejido', 'rios', 'reticula', 'formas_porosas', 'formas_pulidas',
                'coronas', 'inclusiones', 'fulguritas', 'vagones', 'diagnostico',
                # comun v83: las geometrias del juego (fases 32 a 34) no estaban: el render no las dibujaba;
                # trumpzilla (fase 38), el monstruo en sprite
                'marcas', 'rejilla_kinect',        # comun v119 (fase 22 v8): la rejilla de la Kinect
                'brotes_mal', 'tocon', 'monstruo', 'agua_juego', 'trumpzilla',
                'godzilla',                        # comun v91 (fase 40): Godzilla, el monstruo de la creacion
                'nefanyamuto',                     # comun v99 (fase 41): NefanyaMuto, el segundo monstruo del mal
                'godzilla_azul',                   # comun v102 (fase 42): el Godzilla azul, el segundo del bien
                'particulas', 'humo',
                'luz_conchas',                     # comun v93: sin luz_celda (la loseta de luz)
                'luz_local',                       # lo transparente (motas, humo) y las capas aditivas, al final
                # comun v88: los emblemas y demonios del mal (fase 39), despues de todo: son neon
                # opaco con luz propia (las capas aditivas, dibujadas encima, podian lavarlos)
                'emblemas_mal']
PIEL_PREFIJO = 'mod_'                # geometrias de los modelos (fase 11), tras las formas
LIGHT_ORDER = ['luz_principal', 'luz_relleno', 'luz_destello']


# -----------------------------------------------------------------------------
# INFORME
# -----------------------------------------------------------------------------

report = []
def ok(m):   report.append('  OK    ' + m)
def fail(m): report.append('  FALLO ' + m)
def info(m): report.append('  ..    ' + m)


def banner(version):
    print('=' * 66)
    print('EJECUTANDO: ' + version)
    print('=' * 66)


def print_report():
    try:                                # comun v56: los bocetos, al final de cada fase
        b = op(COMP_PATH)
        if b is not None:
            bocetos_al_dia(b)
    except Exception as e:
        info('bocetos: no pude ponerlos al dia (%s)' % e)
    try:                                # comun v104: las paginas por temas
        b = op(COMP_PATH)
        if b is not None:
            paginas_al_dia(b)
    except Exception as e:
        info('paginas por temas: %s' % e)
    try:                                # comun v118: lo que FASE1 tiene distinto de sala_config.json
        b = op(COMP_PATH)
        mm = b.op('motor').module if b is not None and b.op('motor') is not None else None
        clave = ('sala_cfg_informe', absTime.frame)    # recargar_todo: una vez, no en cada fase
        if mm is not None and hasattr(mm, 'sala_config_lineas') and mm._CACHE.get('sala_cfg_informe') != clave:
            mm._CACHE['sala_cfg_informe'] = clave
            for linea in mm.sala_config_lineas():
                info(linea)
            if mm.sala_config_diferencias():
                info('la sala guardada esta en %s: si el cambio no es a proposito, Restaurarsala (pagina Sala, '
                     'Camara cenital)' % mm.sala_config_ruta())
    except Exception as e:
        info('sala guardada: no pude compararla (%s)' % e)
    print('CAMBIOS')
    print('-' * 66)
    for line in report:
        print(line)
    print()
    if op(COMP_PATH) is None:           # comun v108: en Sala.toe no hay FASE1 ni su render
        return
    try:
        diagnostico_render(op(COMP_PATH))
    except Exception as e:
        print('  (no pude hacer el diagnostico del render: %s)' % e)
    try:
        diagnostico_bocetos(op(COMP_PATH))
    except Exception as e:
        print('  (no pude hacer el diagnostico de los bocetos: %s)' % e)


def _errs(o):
    out = []
    for fn in ('errors', 'scriptErrors'):
        try:
            e = getattr(o, fn)()
            if e:
                out.append(str(e).strip())
        except Exception:
            pass
    return ' | '.join(out)


def diagnostico_render(base):
    """Que dibuja el render y que nodos de la cadena tienen errores."""
    print('DIAGNOSTICO DEL RENDER')
    print('-' * 66)
    r = base.op('render')
    try:
        geo = str(r.par.geometry.val)
        print('  render geometria : %r' % geo)
        print('  render camara    : %r   luces: %r' % (r.par.camera.val, r.par.lights.val))
    except Exception as e:
        geo = ''
        print('  FALLO  no pude leer el render: %s' % e)
    for nm in geo.split():
        g = base.op(nm)
        if g is None:
            print('  FALLO  %-15s no existe' % nm)
            continue
        e = _errs(g)
        if e:
            print('  FALLO  %-15s %s' % (nm, e))
    malos = []
    for nm in ['motor', 'latido', 'ritmo', 'reticula_chop', 'formas_callbacks',
               'i_formas_pulidas', 'i_formas_porosas', 'i_coronas', 'i_estratos',
               'i_rios', 'mat_piel_agua', 'camara', 'render', 'rotulo', 'con_rotulo',
               'salida']:
        o = base.op(nm)
        if o is None:
            continue
        try:
            o.cook(force=True)
        except Exception:
            pass
        e = _errs(o)
        if e:
            malos.append((nm, e))
    for nm, e in malos:
        print('  FALLO  %-15s %s' % (nm, e))
    if not malos:
        print('  OK     ningun nodo de la cadena hasta salida tiene errores')
    try:
        if not base.op('ritmo').module.playing():
            print('  AVISO  linea de tiempo PARADA: las formaciones no brotan hasta darle a play')
    except Exception:
        pass
    print('-' * 66)


RIOS_PARS = ('Colorrior', 'Anchorio', 'Emisivorio', 'Lagos')      # v44: sin Anchomaxrio


def diagnostico_rios(base, m, version=None):
    """Fase 13 v3: en que punto de la cadena desaparecen los rios. Recorre los
    puntos en orden y para en el primero que falla. Devuelve [(estado, punto,
    texto)], estado OK o FALLA (el
    punto donde desaparecen; no es un fallo del script, es el estado del mundo)."""
    out = []

    def nota(estado, punto, texto):
        out.append((estado, punto, texto))
        return estado != 'FALLA'
    try:
        W, c = m.world(), m.cfg()
    except Exception as e:
        nota('FALLA', 0, 'el motor no responde: %s' % e)
        return out
    # 1. la fase 13
    if not nota('OK' if c['nivel'] >= 13 else 'FALLA', 1,
                'Nivel %d%s' % (c['nivel'], '' if c['nivel'] >= 13 else
                                ': menor de 13, el motor no genera rios; aplica fase13_tejido.py')):
        return out
    # 2. el fix de rios azules (fase 13 v2 o posterior)
    faltan = [nm for nm in RIOS_PARS if not has_par(base, nm)]
    if not nota('FALLA' if faltan else 'OK', 2, 'fase 13 %s; parametros de los rios %s'
                % (version or '?', 'que faltan: ' + ', '.join(faltan) if faltan else 'presentes')):
        return out
    # 3. el motor genera tramos
    if m.tema_de(c) != 'naturaleza':
        nota('FALLA', 3, 'Tema ciudad: los rios son de la naturaleza (en la ciudad hay carreteras)')
        return out
    tj = m.tejido(W, c)
    ter = m.terreno(W, c)
    n_tramos = sum(len(r) - 1 for r in tj['rios'])
    if n_tramos == 0:
        lim = m.limit(c)
        rel = [x for x in range(m.N) if W['occ'][x] > 0 and W['own'][x] == m.ARQ]
        umbral = c['pendiente_min'] * lim
        alto = max(ter['centro'] or [0.0])
        if not rel:
            motivo = 'no hay relieve (ninguna celda del SEQ2): los rios nacen en las cumbres'
        elif ter.get('E') is None:
            motivo = 'el mapa de alturas esta vacio (sin numpy en TouchDesigner?)'
        elif alto <= umbral:
            motivo = ('el relieve mas alto mide %.3f y una fuente pide 0,01 x el limite = %.3f: '
                      'levanta el relieve (Sembrar2 o Pruebario)' % (alto, umbral))
        else:
            motivo = ('hay cumbres (relieve max %.3f) pero ninguna vecina mas baja: el relieve no tiene '
                      'pendiente hacia ningun lado' % alto)
        nota('FALLA', 3, 'el motor no genera tramos: %s. Enterrar una concha no borra los rios: se '
                         'recalculan con el mundo nuevo (con relieve vuelven)' % motivo)
        return out
    W['vh'] = list(W['vh'])
    inst = m.build_instances(W, c, absTime.seconds)
    rr = W.get('rios_res') or {}
    nota('OK', 3, 'el motor genera %d tramos (%d fuentes, %d lagos, caudal max %d)'
         % (n_tramos, rr.get('fuentes', 0), rr.get('lagos', 0), rr.get('caudal', 0)))
    # 4. llegan a una geometria del render
    chop, geo = base.op('i_rios'), base.op('rios')
    filas = inst.get('rios', [])
    try:
        if chop is not None:
            m._CACHE['inst'] = inst
            chop.cook(force=True)
        n_chop = chop.numSamples if chop is not None else 0
    except Exception:
        n_chop = 0
    try:
        en_render = 'rios' in str(base.op('render').par.geometry.val).split()
    except Exception:
        en_render = False
    if chop is None or geo is None or n_chop < len(filas) or not en_render:
        nota('FALLA', 4, 'i_rios %s, geometria rios %s, en el render %s; relanza fase13_tejido.py'
             % ('%d muestras de %d' % (n_chop, len(filas)) if chop is not None else 'no existe',
                'existe' if geo is not None else 'no existe', 'si' if en_render else 'no'))
        return out
    nota('OK', 4, 'i_rios con %d instancias; rios en el render' % n_chop)
    # 5. se ven en pantalla
    px = rr.get('px', 0.0)
    mat = nombre_op(geo.par.material.eval()) if has_par(geo, 'material') else '?'
    errs = _errs(base.op('mat_piel_agua')) if base.op('mat_piel_agua') is not None else 'no existe'
    col = m.color_rio(c)
    azules = all(tuple(f[9:12]) in (tuple(col), tuple(m.COL_ORILLA)) for f in filas)
    tapados = 0
    cauces = m.cauces(W, c)['por_celda']
    for g, fs in inst.items():          # copas de arbol que caen sobre la cinta
        if g.startswith('mod_veg_piso'):
            for f in fs:
                r_ = math.sqrt(f[0] ** 2 + f[1] ** 2 + f[2] ** 2)
                d = (f[0] / r_, f[1] / r_, f[2] / r_)
                for lista in cauces.values():
                    if any(math.sqrt(max(0.0, 2.0 * (1.0 - sum(d[k] * q[k] for k in range(3))))) * r_
                           < 0.5 * f[6] for q, _ in lista):
                        tapados += 1
                        break
    problemas = []
    if px < c['ancho_min_px'] - 1e-6:
        problemas.append('mide %.1f px, menos que Anchominpx' % px)
    if mat != 'mat_piel_agua' and mat != 'mat_respaldo':
        problemas.append('su material es %s, no mat_piel_agua' % mat)
    if errs:
        problemas.append('mat_piel_agua: %s' % errs)
    if not azules:
        problemas.append('alguna cinta no lleva el azul de Colorrio')
    if tapados:
        problemas.append('%d pisos de arbol encima de la cinta' % tapados)
    nota('FALLA' if problemas else 'OK', 5,
         ('; '.join(problemas)) if problemas else
         'cintas de %.1f px (Anchominpx %.1f), azul reservado, mat_piel_agua sin errores, sin copas encima, '
         'a %.3f del suelo' % (px, c['ancho_min_px'], m.RIO_LIFT))
    return out


def informe_rios(base, m, version=None):
    """Imprime el diagnostico de los rios (diagnostico_rios)."""
    print('DIAGNOSTICO DE LOS RIOS')
    print('-' * 66)
    for estado, punto, texto in diagnostico_rios(base, m, version):
        print('  %-6s %d. %s' % (estado, punto, texto))
    print('-' * 66)


# -----------------------------------------------------------------------------
# NODOS Y PARAMETROS
# -----------------------------------------------------------------------------

def mk(parent_comp, optype, name, x, y):
    try:
        o = parent_comp.create(getattr(td, optype), name)
    except Exception:
        o = parent_comp.create(optype, name)
    o.nodeX, o.nodeY = int(x), int(y)
    return o


def fresh(parent_comp, optype, name, x, y):
    """Crea el nodo; si ya existia lo borra antes (relanzar es seguro)."""
    old = parent_comp.op(name)
    if old is not None:
        try:
            old.destroy()
        except Exception:
            pass
    return mk(parent_comp, optype, name, x, y)


def get_or_make(parent_comp, optype, name, x, y):
    """Lo reutiliza si existe (conserva su storage); si no, lo crea."""
    o = parent_comp.op(name)
    if o is not None:
        return o
    return mk(parent_comp, optype, name, x, y)


def setp(o, name, value):
    try:
        p = getattr(o.par, name, None)
        if p is not None:
            p.val = value
            return True
    except Exception:
        pass
    return False


def setp_any(o, names, value):
    for n in names:
        if setp(o, n, value):
            return n
    return None


def setexpr(o, name, expression):
    try:
        p = getattr(o.par, name, None)
        if p is not None:
            p.expr = expression
            return True
    except Exception:
        pass
    return False


def en_expresion(p, texto=''):
    """comun v85: el parametro p usa de verdad una expresion (que contiene 'texto').
    En TouchDesigner, dar un valor por script (par.val = x) lo pone en modo CONSTANT
    y conserva el texto de la expresion: mirar solo .expr no basta."""
    try:
        e = p.expr or ''
    except Exception:
        return False
    if not e or texto not in e:
        return False
    modo = getattr(p, 'mode', None)
    return modo is None or 'EXPRESSION' in str(modo).upper()


def setmenu(o, names, wanted, index=None):
    """Fija un menu por nombre de opcion; si no lo encuentra, por indice."""
    for n in names:
        try:
            p = getattr(o.par, n, None)
        except Exception:
            p = None
        if p is None:
            continue
        try:
            opts = [str(x).lower() for x in p.menuNames]
            for w in wanted:
                if w.lower() in opts:
                    p.val = p.menuNames[opts.index(w.lower())]
                    return True
        except Exception:
            pass
        if index is not None:
            try:
                p.menuIndex = index
                return True
            except Exception:
                pass
    return False


def nombre_op(v):
    """Nombre del operador al que apunta un parametro de tipo OP: eval()
    devuelve el operador (su ruta completa), no el texto que se escribio."""
    if v is None:
        return ''
    return getattr(v, 'name', None) or str(v).rstrip('/').rsplit('/', 1)[-1]


def has_par(o, name):
    try:
        return getattr(o.par, name, None) is not None
    except Exception:
        return False


def connect(dst, src, i=0):
    try:
        dst.inputConnectors[i].connect(src)
        return True
    except Exception:
        return False


def get_page(base, name):
    for pg in base.customPages:
        if pg.name == name:
            return pg
    return base.appendCustomPage(name)


def add_par(base, page, kind, name, label, default=None, lo=None, hi=None,
            menu=None, menu_labels=None, clamp=False):
    """Anade un parametro si no existe. Si ya existe no lo toca: conserva
    lo que hayas ajustado a mano. comun v104: en FASE1, en la pagina de su tema
    (PAGINAS_TEMAS), aunque la fase pida otra."""
    tema = TEMA_DE.get(name)
    if tema is not None and getattr(page, 'name', tema) != tema and (name == 'Nivel' or has_par(base, 'Nivel')):
        page = get_page(base, tema)
    if has_par(base, name) or (kind == 'rgb' and has_par(base, name + 'r')):
        _default_al_dia(base, kind, name, default)
        return False
    if kind == 'float':
        p = page.appendFloat(name, label=label)
    elif kind == 'int':
        p = page.appendInt(name, label=label)
    elif kind == 'toggle':
        p = page.appendToggle(name, label=label)
    elif kind == 'pulse':
        page.appendPulse(name, label=label)
        return True
    elif kind == 'str':
        p = page.appendStr(name, label=label)
        if default is not None:
            p[0].default = p[0].val = default
        return True
    elif kind == 'rgb':                  # name + r g b (Colorrio -> Colorrior, Colorriog, Colorriob)
        p = page.appendRGB(name, label=label)
        for k, v in enumerate(default or (1.0, 1.0, 1.0)):
            p[k].default = p[k].val = v
        return True
    elif kind == 'header':               # comun v101: un titulo de seccion (sin valor)
        try:
            page.appendHeader(name, label=label)
        except Exception:
            pass
        return True
    elif kind == 'menu':
        p = page.appendMenu(name, label=label)
        p[0].menuNames = menu
        p[0].menuLabels = menu_labels or menu
        p[0].default = p[0].val = default
        return True
    else:
        raise ValueError(kind)
    if lo is not None:
        p[0].normMin = lo
        if clamp:
            p[0].min = lo
            p[0].clampMin = True
    if hi is not None:
        p[0].normMax = hi
        if clamp:
            p[0].max = hi
            p[0].clampMax = True
    if default is not None:
        p[0].default = p[0].val = default
    return True


# --- comun v101: la pagina Monstruos ------------------------------------------
# Todos los parametros de los monstruos (fases 33, 38, 40 y 41, y Montierra de la 39)
# van juntos en la pagina Monstruos, por secciones (un titulo por monstruo). Un proyecto
# de antes los tiene en Fase33, Fase38... : sacar_a_monstruos() los quita de alli
# (guardando valor, expresion y modo), la fase los vuelve a crear con add_par en
# Monstruos y monstruos_al_dia() les devuelve lo que tenian y quita las paginas vacias.

PAGINA_MONSTRUOS = 'Monstruos'


def sacar_a_monstruos(base, nombres):
    """La pagina Monstruos y lo que tenian los parametros de nombres que estaban en otra
    pagina (que se quitan de ella): {nombre: (pagina, valor, expresion, modo)}."""
    page = get_page(base, PAGINA_MONSTRUOS)
    guardados = {}
    for nm in nombres:
        if not has_par(base, nm):
            continue
        try:
            p = getattr(base.par, nm)
            pg = p.page.name if p.page is not None else ''
            if pg == PAGINA_MONSTRUOS:
                continue
            estilo = str(getattr(p, 'style', '') or getattr(p, 'kind', '')).lower()
            val = None if estilo in ('pulse', 'header') else p.val
            guardados[nm] = (pg, val, p.expr, p.mode)
            p.destroy()
        except Exception as e:
            info('%s: no pude sacarlo de su pagina (%s)' % (nm, e))
    return page, guardados


def monstruos_al_dia(base, guardados):
    """Devuelve a los parametros movidos a Monstruos su valor, expresion y modo, y quita
    las paginas que se quedaron vacias."""
    for nm, (pg, val, expr, modo) in guardados.items():
        try:
            p = getattr(base.par, nm)
            if val is not None:
                p.val = val
            if expr:
                p.expr = expr
            p.mode = modo
        except Exception as e:
            info('no pude devolver a %s lo que tenia (%s)' % (nm, e))
    for pg in sorted(set(g[0] for g in guardados.values()) - {'', PAGINA_MONSTRUOS}):
        try:
            if not any(q.page is not None and q.page.name == pg for q in base.customPars):
                for x in list(base.customPages):
                    if x.name == pg:
                        x.destroy()
                ok('pagina %s: vacia, fuera (sus parametros, en Monstruos)' % pg)
        except Exception as e:
            info('no pude quitar la pagina %s (vacia): %s' % (pg, e))
    if guardados:
        ok('pagina Monstruos: %s, movidos con su valor' % ', '.join(sorted(guardados)))


# --- comun v104: las paginas por temas -------------------------------------------
# FASE1 llego a tener una pagina por fase (Fase1 ... Fase43, casi cuarenta pestanas).
# Ahora los parametros van por temas: PAGINAS_TEMAS dice, en orden, que paginas hay y
# que lleva cada una, por secciones (un titulo, H..., por seccion). add_par crea cada
# parametro en la pagina de su tema aunque la fase pida la suya (get_page(base,
# 'FaseN')), y paginas_al_dia() (run_test, al empezar y al acabar la autoprueba de cada
# fase) pasa a su tema lo que un proyecto de antes tenga en las paginas FaseN, con su
# valor, expresion y modo, ordena las paginas y quita las que se quedan vacias. Los
# nombres de los parametros no cambian: el motor los lee igual.
# Monstruos (comun v101) ya era por temas: sus fases la llevan (sacar_a_monstruos).
# Las versiones de las fases sin parametros (Version26, Version28, Version30) y Nivel
# van juntas en la pagina Versiones.

PAGINA_VERSIONES = 'Versiones'

PAGINAS_TEMAS = [
    ('Planeta', [
        ('Hgiro', 'Giro al tempo', ['Barsperturn', 'Tilt', 'Pausa', 'Balanceo', 'Balanceoper',
                                    'Masterbeat']),
        ('Hnucleo', 'Nucleo y reticula', ['Radionucleo', 'Showgrid', 'Leyenda']),
    ]),
    ('MIDI', [
        ('Hseq1', 'SEQ1', ['Canal', 'Filtrar', 'Nota', 'Sembrar', 'Sembrarzona']),
        ('Hseq2', 'SEQ2', ['Canal2', 'Filtrar2', 'Nota2', 'Sembrar2', 'Sembrarzona2']),
        ('Hnotas', 'Notas de la reticula', ['Notapolosur', 'Notapolonorte', 'Fuerarango']),
        ('Hvelocidad', 'Velocidad y gate', ['Umbralvel', 'Velprueba', 'Velref', 'Gateprueba']),
        ('Hbateria', 'Bateria', ['Canaldrum', 'Notabase', 'Padprueba', 'Erosionar']),
    ]),
    ('Crecimiento', [
        ('Hformaciones', 'Formaciones', ['Alturafactor', 'Semillafrac', 'Costemax', 'Gatemax',
                                         'Umbralram', 'Pasoumbral', 'Tramoscumbre', 'Satelite']),
        ('Hmaterial', 'Velocidad y gate: material y vigor', ['Materialmodo', 'Rugmin', 'Rugmax',
                                                             'Vigormax', 'Plantasligado']),
        ('Hespecies', 'Especies y mezcla', ['Tema', 'Temaenciclo', 'Topeconstruido', 'Madurezmezcla',
                                            'Simconstruido', 'Suelofirme', 'Valvula', 'Paciencia',
                                            'Ordenfamilias', 'Precarga', 'Cargaporfotograma',
                                            'Herenciareparto']),
        ('Hclusters', 'Clusters y compuestos', ['Pesovecina', 'Umbralvecindad', 'Mincluster', 'Caos',
                                                'Maxpiezas', 'Mutacion', 'Mutacionfuente']),
        ('Hobras', 'Obras', ['Avance', 'Pasosetapa', 'Obra']),
        ('Hmundo', 'Mundo', ['Resetmundo']),
    ]),
    ('Ciclo', [
        ('Hciclo', 'Fin de ciclo', ['Umbralmadurez', 'Umbralnovedad', 'Compasesquietos', 'Ciclomin',
                                    'Ciclomax', 'Umbralterritorio', 'Cambioentierra', 'Giromin',
                                    'Forzarciclo']),
        ('Hconchas', 'Conchas', ['Shellthick', 'Maxconchas', 'Grosortiempo', 'Grosormax',
                                 'Cortezamax', 'Colmatacion', 'Tierra']),
        ('Hpaleta', 'Paleta de las conchas', ['Paleta', 'Paletatono', 'Paletacroma', 'Paletaluz',
                                              'Tapaneutra']),
        ('Hera', 'Herencia entre ciclos', ['Herencia', 'Rebrote']),
    ]),
    ('Erosion', [
        ('Herosion', 'Erosion de la bateria', ['Objetivo', 'Umbraldensidad', 'Pumpamt', 'Pumphorz',
                                               'Pumptope']),
        ('Hcicatriz', 'Cicatriz', ['Cicatriz', 'Destello']),
        ('Hcatastrofe', 'Escalada y catastrofes', ['Ventanaescalada', 'Golpesescalada', 'Pasosfuego',
                                                   'Maxfuego', 'Pasospolvo', 'Apagon', 'Grisu',
                                                   'Escalar']),
        ('Hcortes', 'Cortes', ['Detalleexpuesto', 'Unircortes', 'Unirprueba']),
    ]),
    ('Naturaleza', [
        ('Hrelieve', 'Relieve', ['Umbralmonte', 'Limitebosque', 'Limitenieve', 'Alturamonte',
                                 'Oceano', 'Volcanes', 'Inundacion']),
        ('Hbosque', 'Bosque', ['Biomas', 'Variantes', 'Traslucidez', 'Timidez', 'Emergentes', 'Orla',
                               'Mezcla', 'Swaymax']),
        ('Hcultivos', 'Bancales, mesetas y frutales', ['Terrazaspornota', 'Maxterrazas', 'Pasoterraza',
                                                       'Riego', 'Colorcultivo', 'Alturameseta',
                                                       'Maxniveles', 'Marco', 'Setos']),
        ('Hrios', 'Rios y lagos', ['Rios', 'Maxrio', 'Colorrio', 'Anchorio', 'Anchominpx', 'Emisivorio',
                                   'Lagos', 'Pruebario']),
        ('Hpradera', 'Pradera y detalle', ['Pradera', 'Mata', 'Detalle', 'Ligero', 'Impostores',
                                           'Lodnat', 'Tintebordenat']),
    ]),
    ('Ciudad', [
        ('Hciudad', 'Ciudad', ['Lenguaje', 'Variantesciudad', 'Fijartipo', 'Oblicuidad', 'Alturaplanta',
                               'Anchovano', 'Retranqueo', 'Torsionmax', 'Parasitospornota',
                               'Maxparasitos', 'Modulomarco', 'Maxmarco', 'Capsulas',
                               'Desfasefachada', 'Gruas', 'Maxgruas', 'Tinteventanas', 'Pasostinte',
                               'Lodciudad']),
        ('Hcarreteras', 'Carreteras y trafico', ['Carreteras', 'Minvia', 'Grosorvia', 'Pesotraza',
                                                 'Trafico']),
        ('Hindustria', 'Industria', ['Epoca', 'Variantesind', 'Recursos', 'Bancospornota', 'Maxbancos',
                                     'Maxbastidor', 'Emisiones', 'Maxhumo', 'Lodind', 'Turno']),
        ('Hredes', 'Ferrocarril y red electrica', ['Vias', 'Anchovia', 'Red', 'Minred', 'Pulsored',
                                                   'Colorred']),
        ('Hfrente', 'El frente del cambio de pattern', ['Pasosfrente', 'Frenteprueba']),
    ]),
    ('Camara', [
        ('Hcamara', 'Camara', ['Modocamara', 'Encuadre', 'Camsuave', 'Camaltura', 'Camvel', 'Camfov', 'Siguemal',
                                'Siguemalmax', 'Recentra', 'Recentraborde', 'Recentraang', 'Recentraespera',
                                'Recentracentro', 'Recentravel']),
        ('Hrasante', 'Rasante', ['Rasojo', 'Rasaltura', 'Rasfov', 'Rasmirada', 'Rasvel', 'Rasanillo']),
    ]),
    ('Vista', [
        ('Hescenas', 'Escenas', ['Escena', 'Guardarescena', 'Cargarescena']),
        ('Hactuacion', 'Actuacion y diagnostico', ['Modoactuacion', 'Diagnostico']),
        ('Hrender', 'Render y rendimiento', ['Resolucion', 'Antialias', 'Materialrespaldo', 'Refrescopiel', 'Turnos',
                                             'Cachearq']),
        ('Hluzseq', 'Luz de los secuenciadores', ['Luzseq', 'Luzespecie', 'Luzconchas']),
        ('Hluzdrum', 'Luz de la bateria', ['Luzdrum', 'Vidabalizadrum']),
        ('Hluzescena', 'Luz de la escena', ['Luzcalida']),
        ('Hbocetos', 'Bocetos (alambre)', ['Bocetoseq1', 'Bocetoseq2', 'Bocetoconchas', 'Colorboceto',
                                           'Bocetoreticula', 'Bocetohojas']),
    ]),
    ('Modular', [
        ('Hmodentrada', 'Entrada', ['Fuentemodular', 'Puertoosc', 'Chopmodular', 'Rangomodular',
                                    'Suavizado']),
        ('Hmodmanual', 'Valores a mano (Fuentemodular = manual)', ['Lfo', 'Ruido', 'Espacio',
                                                                   'Saturacion']),
        ('Hmodefectos', 'Efectos', ['Vientomax', 'Respiracion', 'Smog', 'Niebla', 'Glitch']),
    ]),
    ('Sala', [
        ('Hmic', 'Microfono', ['Fuentemic', 'Chopmic', 'Canalmic', 'Umbralonset', 'Reduccionmic',
                               'Umbralcorte', 'Profundidadmic']),
        ('Hcamsala', 'Camara cenital', ['Fuente', 'Sensor', 'Alturamin', 'Alturamax', 'Capturarfondo',
                                        'Archivofondo',
                                        # comun v118 (fase22 v6): la sala a salvo y el aviso de la camara
                                        'Kinectsegura', 'Guardarsala', 'Restaurarsala', 'Avisocamara',
                                        'Alturacamara', 'Radarcamara']),     # comun v118: y el radar
        ('Hsuelo', 'El suelo y el planeta', ['Anchosala', 'Fondosala', 'Tamcasilla', 'Desenfoque',
                                             'Ocupacionllena', 'Subida', 'Bajada', 'Mapeosala', 'Salaalcance',
                                             'Loncentral', 'Anchoangular', 'Latnorte', 'Latsur', 'Espejo']),
        ('Hpersonas', 'Personas', ['Separacioncabezas', 'Confirmapersona']),
        ('Hsalaprueba', 'Probar la sala', ['Simcasilla', 'Simponer', 'Simquitar', 'Simvaciar', 'Simfila',
                                           'Simformarfila']),
        ('Hestrobo', 'Balance, estroboscopio y DMX', ['Ventanabalance', 'Umbralestrobo', 'Salidaestrobo',
                                                      'Maxhz', 'Noche', 'Colapsoon', 'Maxerosion',
                                                      'Interfazdmx', 'Universodmx', 'Simbalance']),
    ]),
    ('Presencia', [
        ('Hpresencia', 'Presencia', ['Activo', 'Cuanto', 'Pesocrear', 'Pesoerosion',
                                     'Reiniciarcuentas']),
        ('Hhuella', 'Huella', ['Probllegada', 'Tparada', 'Minhuellas', 'Inclusionesmax']),
        ('Hfila', 'Fila', ['Minfila', 'Tfila', 'Modofila', 'Conchasporpersona', 'Simsumar']),
        ('Hhistorico', 'Historico', ['Exportartestigo', 'Carpetahistorico']),
    ]),
    ('Juego', [
        ('Hpartida', 'Partida', ['Modojuego', 'Rondagenozilla', 'Duracionronda', 'Rondas', 'Pasojuego',
                                 'Nuevapartida', 'Partidalibre', 'Dominio', 'Titulojuego',
                                 'Marcador', 'Reiniciopartida']),     # comun v112: el reinicio (fase 43 v15)
        ('Hmarcas', 'Marcas y luz', ['Marcajugador', 'Marcapublico', 'Luzjuego']),
        ('Hzanja', 'Zanja', ['Zanjajuego', 'Profundidadagua', 'Ritmoagua', 'Desbordeagua', 'Ahoga',
                             'Simzanja']),
        ('Hrescate', 'Rescate', ['Aliados', 'Taliados', 'Simrescate']),
        ('Harmas', 'Armas', ['Armacerco', 'Hambre', 'Armapison', 'Npison', 'Encoge', 'Armaestatuas',
                             'Tquietud', 'Umbralsilencio', 'Tpiedra', 'Armagrito', 'Profgrito',
                             'Recargagrito', 'Armarelampago', 'Taturdido']),
        ('Hmal', 'El mal', ['Herenciamal', 'Especiemal', 'Vecinasencierro', 'Pasosobramal',
                            'Tamanoemblema', 'Brilloemblema', 'Altomal', 'Demoniomal', 'Simmal']),
    ]),
    (PAGINA_MONSTRUOS, []),             # la llevan sus fases (comun v101)
    # comun v109 (fase 44): el enlace con la sala virtual (contrato_sala)
    ('Salavirtual', [
        ('Henlace', 'Enlace con la sala virtual', ['Enlacesala', 'Hostsala', 'Puertofase1', 'Puertosala',
                                                    'Spoutsala', 'Universosala']),
        # comun v106 (fase 44 v2): la sala hace de camara y de microfono
        ('Hsalapublico', 'Lo que FASE1 toma de la sala', ['Publicosala', 'Oirsala', 'Puertoaudio']),
        # comun v107 (fase 45): las demos de la sala las juega FASE1 (demo_sala)
        ('Hsalademo', 'Las demos de la sala (las juega FASE1)', ['Demosala', 'Capitulosala', 'Siguientesala',
                                                                 'Buclesala', 'Guionsala', 'Siguecamarasala']),
    ]),
    (PAGINA_VERSIONES, [
        ('Hversiones', 'Versiones instaladas', ['Nivel', 'Version26', 'Version28', 'Version30']),
    ]),
]

TEMA_DE = {}                # nombre del parametro (de un RGB, sin r g b) -> pagina
for _pg, _secs in PAGINAS_TEMAS:
    for _h, _etq, _nombres in _secs:
        TEMA_DE[_h] = _pg
        for _n in _nombres:
            TEMA_DE[_n] = _pg


def pagina_de(nombre, defecto=None):
    """La pagina de un parametro: la de su tema (PAGINAS_TEMAS) o, si no tiene, defecto."""
    return TEMA_DE.get(nombre, defecto)


def _pars_de(base, nombre):
    """Los parametros con ese nombre: uno, o los tres de un RGB (nombre + r g b)."""
    if has_par(base, nombre):
        return [getattr(base.par, nombre)]
    if has_par(base, nombre + 'r'):
        return [getattr(base.par, nombre + c) for c in 'rgb' if has_par(base, nombre + c)]
    return []


def _estilo(p):
    """Float, Int, Toggle, Pulse, Str, Menu, StrMenu, RGB o Header (en minusculas)."""
    return str(getattr(p, 'style', '') or getattr(p, 'kind', '') or 'float').lower()


_FOTO = ('label', 'help', 'normMin', 'normMax', 'min', 'max', 'clampMin', 'clampMax', 'default',
         'readOnly', 'val', 'expr', 'mode')


def _foto(p):
    """Todo lo de un parametro que hay que devolverle al crearlo en otra pagina."""
    f = {}
    for k in _FOTO + ('menuNames', 'menuLabels'):
        try:
            v = getattr(p, k)
            f[k] = list(v) if k in ('menuNames', 'menuLabels') else v
        except Exception:
            pass
    return f


def _revelar(p, f):
    """Le devuelve a p (recien creado) lo de la foto f: opciones del menu, rango, valor
    por defecto, valor, expresion y modo; solo lectura, lo ultimo."""
    for k in ('menuNames', 'menuLabels', 'help', 'normMin', 'normMax', 'min', 'max', 'clampMin',
              'clampMax', 'default'):
        if k in f:
            try:
                setattr(p, k, f[k])
            except Exception:
                pass
    for k in ('val', 'expr', 'mode'):
        if k in f and (k != 'expr' or f[k]):
            try:
                setattr(p, k, f[k])
            except Exception:
                pass
    if f.get('readOnly'):
        try:
            p.readOnly = True
        except Exception:
            pass


def mover_par(base, nombre, page):
    """Pasa el parametro nombre (o los tres de un RGB) a la pagina page, con su valor,
    expresion y modo. TouchDesigner no mueve parametros de pagina: se quita y se crea
    igual en la otra. Devuelve si lo ha movido."""
    ps = _pars_de(base, nombre)
    if not ps:
        return False
    rgb = len(ps) == 3 and not has_par(base, nombre)
    estilo = 'rgb' if rgb else _estilo(ps[0])
    fotos = [_foto(p) for p in ps]
    etiqueta = fotos[0].get('label') or nombre
    for p in ps:
        try:
            p.destroy()             # de un RGB, el primero puede llevarse los tres
        except Exception:
            pass
    if _pars_de(base, nombre):
        info('%s: no pude quitarlo de su pagina para pasarlo a %s' % (nombre, page.name))
        return False
    crear = {'float': page.appendFloat, 'int': page.appendInt, 'toggle': page.appendToggle,
             'pulse': page.appendPulse, 'str': page.appendStr, 'menu': page.appendMenu,
             'rgb': page.appendRGB, 'header': getattr(page, 'appendHeader', None),
             'strmenu': getattr(page, 'appendStrMenu', None)}.get(estilo)
    if crear is None:
        crear = page.appendFloat
        info('%s: estilo %s desconocido, lo creo como Float' % (nombre, estilo))
    if nombre in PULSOS_VALOR and 'val' in fotos[0]:
        try:                    # para el DAT pulsos: recrearlo con su valor no es un cambio
            movidos = dict(base.fetch('pars_movidos', {}, search=False) or {})
            movidos[nombre] = fotos[0]['val']
            base.store('pars_movidos', movidos)
        except Exception:
            pass
    nuevos = list(crear(nombre, label=etiqueta))
    for p, f in zip(nuevos, fotos):
        _revelar(p, f)
    return True


def paginas_al_dia(base):
    """comun v104: las paginas por temas (PAGINAS_TEMAS). Pasa a su tema lo que este en
    otra pagina (un proyecto de antes: Fase1 ... Fase43, Estratos, Bocetos), pone los
    titulos de seccion, ordena cada pagina y las paginas, y quita las que se quedan
    vacias. Solo en FASE1 (la que tiene Nivel). Devuelve los parametros movidos."""
    if not has_par(base, 'Nivel'):
        return []
    movidos = []
    for pg_nombre, secciones in PAGINAS_TEMAS:
        if not secciones:
            continue
        hay = [n for _h, _e, ns in secciones for n in ns if _pars_de(base, n)]
        if not hay:
            continue
        page = get_page(base, pg_nombre)
        orden = []
        for h, etiqueta, nombres in secciones:
            de_aqui = [n for n in nombres if _pars_de(base, n)]
            if not de_aqui:
                if has_par(base, h):
                    remove_par(base, h)
                continue
            if has_par(base, h) and getattr(base.par, h).page.name != pg_nombre:
                remove_par(base, h)
            add_par(base, page, 'header', h, etiqueta)
            orden.append(h)
            for n in de_aqui:
                p0 = _pars_de(base, n)[0]
                if p0.page is None or p0.page.name != pg_nombre:
                    if mover_par(base, n, page):
                        movidos.append(n)
                orden.append(n)
        _ordenar_pagina(page, orden, base)
    # las paginas que se quedaron vacias (las FaseN de antes), fuera
    vacias = []
    for pg in list(base.customPages):
        try:
            if not any(q.page is not None and q.page.name == pg.name for q in base.customPars):
                vacias.append(pg.name)
                pg.destroy()
        except Exception as e:
            info('no pude quitar la pagina %s (vacia): %s' % (pg.name, e))
    _ordenar_paginas(base)
    if movidos:
        ok('paginas por temas: %d parametros pasados a su tema (%s ...)'
           % (len(movidos), ', '.join(movidos[:6])))
    if vacias:
        ok('paginas vacias, fuera: %s' % ', '.join(vacias))
    return movidos


def _ordenar_pagina(page, orden, base):
    """Los parametros de la pagina en el orden de PAGINAS_TEMAS (Page.sort de
    TouchDesigner; un RGB va por su nombre de grupo o, si no, por sus componentes)."""
    if not hasattr(page, 'sort'):
        return
    for nombres in (orden, [n + 'r' if not has_par(base, n) and has_par(base, n + 'r') else n
                            for n in orden]):
        try:
            page.sort(*nombres)
            return
        except Exception:
            continue
    info('pagina %s: no pude ordenarla' % page.name)


def _ordenar_paginas(base):
    """Las paginas en el orden de PAGINAS_TEMAS; las que no estan en la lista, al final."""
    temas = [pg for pg, _s in PAGINAS_TEMAS]
    hay = [pg.name for pg in base.customPages]
    orden = [pg for pg in temas if pg in hay] + [pg for pg in hay if pg not in temas]
    if orden == hay:
        return
    try:
        base.sortCustomPages(*orden)
    except Exception as e:
        info('no pude ordenar las paginas: %s' % e)


def _default_al_dia(base, kind, name, default):
    """comun v50: un parametro que ya existe toma el valor por defecto de esta
    version (sin tocar su valor): las autopruebas lo usan como valor de fabrica."""
    if default is None or kind == 'pulse':
        return
    try:
        if kind == 'rgb':
            for k, c in enumerate('rgb'):
                getattr(base.par, name + c).default = default[k]
        else:
            getattr(base.par, name).default = default
    except Exception:
        pass


def menu_al_dia(base, name, menu, labels=None):
    """comun v48: un menu que ya existia toma las opciones nuevas (Tema + industria,
    Escena + industria) sin perder lo elegido."""
    if not has_par(base, name):
        return False
    try:
        p = getattr(base.par, name)
        if list(p.menuNames) != list(menu):
            val = str(p.eval())
            p.menuNames = list(menu)
            p.menuLabels = list(labels or menu)
            if val in menu:
                p.val = val
            return True
    except Exception:
        pass
    return False


def renew_default(base, name, old, new):
    """Cambia el valor por defecto de un parametro que ya existia. Solo
    toca el valor si seguia en el defecto viejo: lo ajustado a mano se
    respeta. comun v50: una sola vez por proyecto (se apunta en el storage
    de FASE1, 'migraciones'); antes se repetia en cada relanzamiento, y quien
    pusiera a proposito el valor viejo (Umbralram 4, Compasesquietos 4...) lo
    perdia cada vez que relanzaba una fase."""
    p = getattr(base.par, name, None) if has_par(base, name) else None
    if p is None:
        return False
    try:
        p.default = new
    except Exception:
        pass
    clave = '%s:%r:%r' % (name, old, new)
    try:
        hechas = set(base.fetch('migraciones', [], search=False) or [])
    except Exception:
        hechas = set()
    if clave in hechas:
        return False
    try:
        base.store('migraciones', sorted(hechas | {clave}))
    except Exception:
        pass
    try:
        if isinstance(old, str) or isinstance(new, str):    # comun v118: un menu o un texto
            if str(p.eval()) == str(old):
                p.val = new
                info('%s: %s -> %s (nuevo valor por defecto)' % (name, old, new))
                return True
        elif abs(float(p.eval()) - float(old)) < 1e-6:
            p.val = new
            info('%s: %g -> %g (nuevo valor por defecto)' % (name, old, new))
            return True
    except Exception:
        pass
    return False


# -----------------------------------------------------------------------------
# REQUISITOS Y NIVEL
# -----------------------------------------------------------------------------

def require_base(fase):
    base = op(COMP_PATH)
    if base is None:
        raise RuntimeError('No encuentro %s. Aplica antes fase12_base.py.' % COMP_PATH)
    for n in ['ritmo', 'nucleo', 'reticula', 'render', 'rotulo']:
        if base.op(n) is None:
            raise RuntimeError('Falta %s en FASE1: aplica fase12_base.py.' % n)
    for n in ['midi_in', 'midi_callbacks']:
        if base.op(n) is None:
            raise RuntimeError('Falta %s en FASE1: aplica fase12_base.py.' % n)
    lvl = current_level(base)
    # la fase 21 va encima de la 19 o de la 20 (POPs, sin fusionar: D1)
    minimo = 19 if fase == 21 else fase - 1
    if fase > 3 and lvl < minimo:
        raise RuntimeError('FASE1 esta en la fase %d. Aplica antes la fase %d.'
                           % (lvl, minimo))
    if fase == 21:
        ok('base: proyecto en la fase %d%s' % (lvl, ' (con los POPs de la fase 20)' if lvl == 20 else ''))
    return base


def current_level(base):
    try:
        return int(base.par.Nivel)
    except Exception:
        return 2


def set_level(base, fase):
    page = get_page(base, PAGINA_VERSIONES)      # comun v104 (antes, la pagina Estratos)
    add_par(base, page, 'int', 'Nivel', 'Ultima fase aplicada', 3, 3, 10)
    new = max(current_level(base), fase)
    base.par.Nivel = new
    try:
        base.par.Nivel.readOnly = True
    except Exception:
        pass
    return new


# -----------------------------------------------------------------------------
# TEXTOS DE LOS DAT QUE USAN EL MOTOR
# -----------------------------------------------------------------------------

MIDI_CB = r'''# Router MIDI de Estratos (instalado por estratos_comun.py).
#
# Todo se lee de los BYTES del mensaje, como en la fase 2:
#   9n kk vv  note on (vv = 0 es note off)     8n kk vv  note off
#   Bn cc vv  controlador                       F0 ... F7 SysEx (MMC)
#   FA        START                             FC        STOP
# n = canal - 1. El motor decide que hacer con cada canal: SEQ1 (Canal),
# SEQ2 (Canal2 y Filtrar2, desde la fase 5) y bateria (Canaldrum, desde la fase 7).


def _raw(values):
    for a in reversed(values):
        if isinstance(a, (bytes, bytearray)):
            return bytes(a)
    return None


def _num(x, default=None):
    try:
        return int(float(x))
    except Exception:
        return default


def route_bytes(b):
    if not b:
        return None
    st = b[0]
    if st >= 0xF0 and st not in (0xF0, 0xFA, 0xFC):
        return None                                # comun v108: reloj y demas, sin tocar el motor (24 por negra)
    m = op('motor').module
    if st == 0xF0:
        return m.midi_sysex(b)
    if st == 0xFA:
        return m.midi_start()
    if st == 0xFC:
        return m.midi_stop()
    if st >= 0xF0:
        return None                                # reloj y demas
    kind, ch = st & 0xF0, (st & 0x0F) + 1
    if len(b) < 3:
        return None
    if kind == 0x90:
        if b[2] > 0:
            return m.midi_note_on(ch, b[1], b[2])
        return m.midi_note_off(ch, b[1])
    if kind == 0x80:
        return m.midi_note_off(ch, b[1])
    if kind == 0xB0:
        return m.midi_cc(ch, b[1], b[2])
    return None


def onReceiveMIDI(*args, **kwargs):
    values = list(args) + list(kwargs.values())
    b = _raw(values)
    if b is not None:
        route_bytes(b)
        return
    # Sin bytes: por los campos con nombre (menos fiable)
    msg = str(kwargs.get('message', args[2] if len(args) > 2 else '')).lower()
    ch = _num(kwargs.get('channel', args[3] if len(args) > 3 else None))
    idx = _num(kwargs.get('index', args[4] if len(args) > 4 else None))
    val = _num(kwargs.get('value', args[5] if len(args) > 5 else None))
    m = op('motor').module
    if 'note' in msg and ch is not None and idx is not None:
        if 'off' in msg or not val:
            m.midi_note_off(ch, idx)
        else:
            m.midi_note_on(ch, idx, val)
    return
'''

LATIDO = r'''# Un latido por fotograma: avanza el motor y redibuja.
def onFrameStart(frame):
    m = parent().op('motor')
    if m is not None:
        try:
            m.module.frame_tick()
        except Exception as e:
            if not me.fetch('err', False):
                print('FALLO en el motor: %s' % e)
                me.store('err', True)
    return
'''

PULSOS = r'''# Botones y conmutadores de las paginas Fase3 ... Fase18 -> motor
def onPulse(par):
    op('motor').module.on_pulse(par.name)
    return


def onValueChange(par, prev):
    # comun v104: un parametro recien pasado a la pagina de su tema (paginas_al_dia) se
    # crea de nuevo con el valor que tenia: no es un cambio (Escena no recarga su preset)
    try:
        movidos = parent().fetch('pars_movidos', None, search=False)
        if movidos and par.name in movidos:
            v = movidos.pop(par.name)
            parent().store('pars_movidos', movidos)
            if str(v) == str(par.eval()):
                return
    except Exception:
        pass
    if par.name in __VALOR__:
        op('motor').module.on_value(par.name, par.eval())
    return
'''
# los parametros cuyo cambio avisa al motor (on_value)
PULSOS_VALOR = ('Modoactuacion', 'Modocamara', 'Escena', 'Variantes', 'Variantesciudad', 'Oblicuidad', 'Retranqueo',
                'Torsionmax', 'Variantesind', 'Interfazdmx', 'Antialias')
PULSOS = PULSOS.replace('__VALOR__', repr(PULSOS_VALOR))

FORMAS_CB = r'''# Script CHOP de instancias: cada uno pide al motor su lista por nombre
# (i_formas_pulidas, i_formas_porosas, i_coronas, i_estratos, i_luz_conchas;
# desde la fase 11, i_particulas y un i_mod_... por modelo del catalogo;
# desde la fase 13, i_tejido: rios y carreteras).
# Desde la fase 12 las filas de los modelos traen un canal mas, 'a': la
# rugosidad que lee el shader de la piel.

CHANS = ['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz', 'r', 'g', 'b', 'a']
DUMMY = [0.0, -9999.0, 0.0, 0, 0, 0, 0.001, 0.001, 0.001, 0, 0, 0, 1.0]


def onSetupParameters(scriptOp):
    return


def onCook(scriptOp):
    scriptOp.clear()
    try:
        rows = op('motor').module.instance_rows(scriptOp.name)
    except Exception:
        rows = []
    if not rows:
        rows = [DUMMY]
    n = len(rows)
    scriptOp.numSamples = n
    chans = [scriptOp.appendChan(nm) for nm in CHANS[:len(rows[0])]]
    scriptOp.numSamples = n
    for j, ch in enumerate(chans):
        vals = [float(r[j]) for r in rows]
        try:
            ch.vals = vals
        except Exception:
            for i in range(n):
                ch[i] = vals[i]
    return
'''

RETICULA_CB = r'''# Posicion de las celdas (85 con do1-do8) sobre la superficie ACTUAL del planeta.
# De polo a polo: los polos son las notas extremas del rango y en medio
# un anillo por octava; la clase de nota elige el meridiano.
# (Reescrito por estratos_comun.py: la geometria la da el motor, para que
# la reticula suba con las conchas. El giro de cada marca, rx ry rz, tambien:
# "rotar hacia un vector" no sabe girar en los polos, donde la normal es
# paralela al vector arriba.)

CHANS = ['tx', 'ty', 'tz', 'nx', 'ny', 'nz', 'rx', 'ry', 'rz', 'r', 'g', 'b']


def onSetupParameters(scriptOp):
    return


def onCook(scriptOp):
    scriptOp.clear()
    m = op('motor').module
    try:
        show = int(parent().par.Showgrid)
    except Exception:
        show = 1
    rows = []
    if show:
        W, c = m.world(), m.cfg()
        for i in range(m.N):
            R = m.suelo(W, c, i) + 0.06      # cada marca sobre el suelo de su celda
            nx, ny, nz = m.normal_i(i)
            rx, ry = m.orient((nx, ny, nz))  # la marca, plana sobre su celda
            t = i / float(max(1, m.N - 1))
            rows.append([nx * R, ny * R, nz * R, nx, ny, nz, rx, ry, 0.0,
                         0.30 + 0.45 * t, 0.55, 0.75 - 0.35 * t])
    if not rows:
        rows = [[0, -9999, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0]]
    n = len(rows)
    scriptOp.numSamples = n
    chans = [scriptOp.appendChan(nm) for nm in CHANS]
    scriptOp.numSamples = n
    for i in range(n):
        for j, ch in enumerate(chans):
            ch[i] = float(rows[i][j])
    return
'''

# -----------------------------------------------------------------------------
# SHADER DE LA PIEL (fase 12): un GLSL MAT por familia de material
# -----------------------------------------------------------------------------
# Lee la rugosidad del alfa del color de cada instancia (0 pulido, 1 rugoso).
# Pulido: reflejo fino y fuerte y un reflejo de borde frio. Rugoso: mate y con
# poros (pomez, hormigon). uFamilia: 0 mineral (obsidiana <-> pomez), 1 dosel
# (toda la vegetacion: hojas en manchas de dos verdes, lados pardos, luz que
# envuelve y contraluz; hoja cerosa <-> musgo seco), 2 ciudad (vidrio negro <-> hormigon, con
# ventanas ambar que enciende uVentanas.x desde la fase 17). Las luces llegan
# como uniformes (posicion y color x dimmer de luz_principal, luz_relleno y
# luz_destello). Si el shader falla, Materialrespaldo vuelve a un Phong.
# Fase 11 v5 (comun v33): 3 tierra, la malla del relieve (la esfera 'terreno'
# desplazada en el vertex shader por el mapa de alturas del motor, sAlturas),
# con los pisos de color de la rampa (sRampa, el Ramp TOP 'rampa_hipso'),
# roca facetada, nieve brillante y un sombreado rasante fijo respecto a la
# camara (relieve sombreado suizo); 4 agua, los rios y lagos: azul reservado,
# especular alto y un emisivo bajo (uAgua.x) para la cara de sombra. En la
# naturaleza el tinte del secuenciador y de los pads no toca el albedo: es
# un emisivo de borde (fresnel, uBorde.x) alrededor de los focos uTinte0-2.

PIEL_VERTEX = r"""// Estratos - piel (fase 12; terreno, fase 11 v5): vertex shader
uniform vec4 uTerreno;      // x: 1 la malla del terreno, y: altura de los pisos, z: lo que se hunde sin relieve
uniform sampler2D sAlturas; // r: relieve sobre el suelo local, g: radio del suelo (lat/lon, fila 0 = polo sur)
uniform vec4 uFamilia;      // x: 0 mineral, 1 dosel, 2 ciudad, 3 tierra, 4 agua, 5 plastico, 6 vidrio
uniform vec4 uViento;       // motor v77: x Swaymax, y el viento del LFO (grados), z el pulso a saltos, w beats por vaiven
uniform vec4 uOceano;       // motor v97: x 1 con mar, y tiempo (s), z alto de una isla / el de los pisos, w 1 naturaleza
uniform vec4 uPradera;      // motor v99: x cuantas matas reparte la pradera (uFamilia 7), y su tamano
uniform vec4 uPisos;        // x Limitebosque (la pradera no pasa de el)
uniform sampler2D sRampa;   // los pisos de color (la pradera toma el de su altura)
uniform vec4 uTierra;       // motor v100: x > 0, las conchas son capas de tierra (uFamilia 8)

out Vertex {
    vec4 color;
    vec3 wPos;
    vec3 wNorm;
    vec3 oPos;
    vec3 pPos;
    float hrel;
    vec3 hoja;
    vec3 bPos;
    vec3 bNorm;
    flat int inst;
    flat int camIndex;
} oVert;

vec2 uvDe(vec3 d)
{
    return vec2(atan(d.z, d.x) * 0.15915494 + 0.5, asin(clamp(d.y, -1.0, 1.0)) * 0.31830989 + 0.5);
}

vec3 rotar(vec3 v, vec3 k, float a)
{
    return v * cos(a) + cross(k, v) * sin(a) + k * dot(k, v) * (1.0 - cos(a));
}


// comun v75 (motor v97): el relieve fino lo pone la tarjeta grafica. El mapa de alturas del
// motor (512 x 256) da la forma; aqui se le suma ruido: la costa de las islas se recorta
// (solo en la franja de la playa: el mar abierto y las mesetas no se mueven) y las laderas
// ganan crestas finas, proporcionales a su altura. Lo usan el vertex (la malla) y el pixel
// (la linea de costa, pixel a pixel) con la misma cuenta.
float fh13(vec3 p)
{
    p = fract(p * 0.1031);
    p += dot(p, p.zyx + 31.32);
    return fract((p.x + p.y) * p.z);
}

float fruido(vec3 x)
{
    vec3 i = floor(x);
    vec3 f = fract(x);
    f = f * f * (3.0 - 2.0 * f);
    float a = mix(fh13(i), fh13(i + vec3(1.0, 0.0, 0.0)), f.x);
    float b = mix(fh13(i + vec3(0.0, 1.0, 0.0)), fh13(i + vec3(1.0, 1.0, 0.0)), f.x);
    float c = mix(fh13(i + vec3(0.0, 0.0, 1.0)), fh13(i + vec3(1.0, 0.0, 1.0)), f.x);
    float d = mix(fh13(i + vec3(0.0, 1.0, 1.0)), fh13(i + vec3(1.0, 1.0, 1.0)), f.x);
    return mix(mix(a, b, f.y), mix(c, d, f.y), f.z);
}

float relieveFino(vec3 d, float e, float rel)
{
    // rel: 1 el relieve del SEQ2 (crestas finas), 0 los montes boscosos (comun v76: lisos; con
    // las crestas parecian una pelota de golf)
    if (uOceano.w < 0.5 || e <= 0.0 || rel > 1.5)     // comun v90: rel 2-3, un muelle de la mezcla
        return max(e, 0.0);
    float n1 = fruido(d * 90.0) * 0.6 + fruido(d * 210.0) * 0.4;
    float n2 = fruido(d * 150.0) * 0.55 + fruido(d * 340.0) * 0.45;
    float costa = uOceano.x * smoothstep(0.0, 0.012, e) * (1.0 - smoothstep(0.04, 0.10, e));
    return max(e + 0.034 * (n1 - 0.5) * costa + 0.022 * rel * e * (n2 - 0.5) * smoothstep(0.08, 0.30, e), 0.0);
}

float azar(uint v)
{
    // 0-1 de un entero (PCG): el azar de cada mata de la pradera
    v = v * 747796405u + 2891336453u;
    uint w = ((v >> ((v >> 28u) + 4u)) ^ v) * 277803737u;
    return float(((w >> 22u) ^ w) >> 8) / 16777216.0;
}

vec3 sobre(vec3 d)
{
    // uTerreno.z > 0: sin relieve la malla se hunde bajo las losetas; < 0 (Oceano): flota
    // sobre ellas, y es el mar
    vec4 a = textureLod(sAlturas, uvDe(d), 0.0);
    float e = relieveFino(d, max(a.r, 0.0), a.b);
    float r = a.g + e - uTerreno.z * (1.0 - smoothstep(0.0, 0.08, e));
    // motor v101: el agua de una hondonada (a < 0: lo que sube sobre el nivel del mar) cubre
    // lo que haya por debajo
    if (uOceano.x > 0.5 && a.a < -0.001)
        r = max(r, uOceano.z - a.a - uTerreno.z);
    return d * r;
}

void main()
{
    vec3 p = P;
    vec3 nrm = N;
    float h = -1.0;
    bool pradera = uFamilia.x > 6.5 && uFamilia.x < 7.5;
    vec4 colPradera = vec4(1.0);
    vec3 hojaPradera = vec3(0.0);
    if (pradera) {
        // motor v99: la pradera. Esta instancia es una mata; su sitio sale de su numero (espiral
        // de Fibonacci sobre la esfera, con azar) y del mapa de alturas. Nada de esto pasa por
        // el motor: lo hace la tarjeta grafica para cada mata, en cada fotograma.
        float total = max(uPradera.x, 1.0);
        // con enteros: en coma flotante, con cientos de miles de matas, el angulo aureo pierde
        // precision y las matas salen en rayas por los meridianos
        uint ni = uint(TDInstanceID());
        float id = float(ni);
        float h1 = azar(ni);
        float h2 = azar(ni + 7919u * 65537u);
        float h3 = azar(ni * 3u + 104729u);
        float y = 1.0 - 2.0 * (id + 0.5) / total;
        float rr = sqrt(max(0.0, 1.0 - y * y));
        float ph = 6.2831853 * float((ni * 2654435769u) >> 8) / 16777216.0;     // 2^32 / phi
        vec3 d = vec3(rr * cos(ph), y, rr * sin(ph));
        vec3 e1 = normalize(cross(vec3(0.0, 1.0, 0.0), d) + vec3(1e-4, 0.0, 0.0));
        vec3 e2 = cross(d, e1);
        d = normalize(d + (e1 * (h1 - 0.5) + e2 * (h2 - 0.5)) * (3.0 / sqrt(total)));
        e1 = normalize(cross(vec3(0.0, 1.0, 0.0), d) + vec3(1e-4, 0.0, 0.0));
        e2 = cross(d, e1);
        vec4 a = textureLod(sAlturas, uvDe(d), 0.0);
        float e0 = max(a.r, 0.0);
        // comun v80: primero lo barato. relieveFino sube como mucho 0,017 + 1,1 % (fruido va de 0 a
        // 1): el mar, la lava y lo que no llega a tierra firme se descartan sin calcular ruido
        bool vive = uOceano.w > 0.5 && id < uPradera.x && a.a < 0.05 && a.b < 1.5 && e0 * 1.02 + 0.018 > 0.035;
        if (vive) {
            // y lo que queda detras del planeta con la camara lejos (globo): el horizonte de una
            // esfera mas pequena que el nucleo, con el margen del relieve mas alto y de la mata
            vec3 oW = TDDeform(vec3(0.0)).xyz;
            vec3 pW = TDDeform(d * (a.g + e0)).xyz;
            vec3 oc = uTDMats[TDCameraIndex()].camInverse[3].xyz - oW;
            float dc = length(oc);
            float rp = length(pW - oW);
            if (dc > 1.2 * rp) {
                float rmin = 0.9 * rp;
                float alto_max = rp - rmin + uTerreno.y + 2.0 * uPradera.y + 0.1;
                float th = acos(clamp(dot(pW - oW, oc) / max(1e-6, rp * dc), -1.0, 1.0));
                vive = th < acos(clamp(rmin / dc, 0.0, 1.0)) + acos(clamp(rmin / (rmin + alto_max), 0.0, 1.0))
                       + 0.03;
            }
        }
        float mancha = 0.0;
        if (vive) {
            mancha = fruido(d * 21.0) * 0.6 + fruido(d * 57.0) * 0.4;        // espesa aqui, rala alli
            vive = h3 < 1.9 * mancha - 0.35;
        }
        float e = 0.0;
        float hr = 0.0;
        if (vive) {
            e = relieveFino(d, e0, a.b);
            hr = e / max(1e-4, uTerreno.y);
            vive = e > 0.035 && hr < uPisos.x - 0.03
                   && !(a.a < -0.001 && a.g + e < uOceano.z - a.a);      // ni bajo el agua de una hondonada
        }
        if (!vive) {
            gl_Position = vec4(0.0, 0.0, 2.0, 1.0);     // fuera del volumen de recorte: no se dibuja
            return;
        }
        // matas bajas en lo ralo, mas altas (matorral) en lo espeso; mas pequenas hacia el limite del bosque
        float tam = uPradera.y * (0.55 + 0.9 * h1) * mix(1.0, 0.55, smoothstep(0.3, uPisos.x, hr));
        float alto = mix(0.7, 1.7, smoothstep(0.55, 0.85, mancha) * h2);
        float g = 6.2831853 * h2;
        vec2 xz = vec2(P.x * cos(g) - P.z * sin(g), P.x * sin(g) + P.z * cos(g));
        float lon = atan(d.z, d.x);
        float sw = radians(uViento.x * sin(6.2831853 * uViento.z / max(uViento.w, 1e-3) + 0.5 * lon + 6.0 * h3)
                           + uViento.y);
        vec3 pie = d * (a.g + e - uTerreno.z * (1.0 - smoothstep(0.0, 0.08, e)));
        p = pie + (e1 * xz.x + e2 * xz.y) * tam + d * (P.y * tam * alto) + e1 * (sw * P.y * P.y * tam * alto);
        vec2 nxz = vec2(N.x * cos(g) - N.z * sin(g), N.x * sin(g) + N.z * cos(g));
        nrm = normalize(d * (0.5 + N.y) + e1 * nxz.x + e2 * nxz.y);
        // el color: el piso de su altura, mas claro que el suelo; alguna, seca
        vec3 cp = textureLod(sRampa, vec2(clamp(hr, 0.0, 1.0), 0.5), 0.0).rgb;
        cp *= mix(vec3(1.25, 1.35, 0.95), vec3(1.75, 1.55, 0.80), h1);
        cp = mix(cp, cp * vec3(1.5, 1.15, 0.55), step(0.86, h3));
        colPradera = vec4(cp, 0.85);
        hojaPradera = vec3(2.0 + 0.9 * h2, uv[0].y, 1.0);
    }
    if (uTerreno.x > 0.5) {
        // la esfera unidad, desplazada: el suelo de la celda mas el relieve
        vec3 d = normalize(P);
        vec3 e = normalize(cross(vec3(0.0, 1.0, 0.0), d) + vec3(1e-4, 0.0, 0.0));
        vec3 t = cross(d, e);
        p = sobre(d);
        vec3 pe = sobre(normalize(d + e * 0.003));
        vec3 pn = sobre(normalize(d + t * 0.003));
        nrm = normalize(cross(pe - p, pn - p));
        if (dot(nrm, d) < 0.0)
            nrm = -nrm;
        vec3 ah = textureLod(sAlturas, uvDe(d), 0.0).rgb;
        h = relieveFino(d, max(ah.r, 0.0), ah.b) / max(1e-4, uTerreno.y);
    }
    vec4 wPos = TDDeform(p);
    vec3 wN = TDDeformNorm(nrm);
    if (uFamilia.x > 7.5 && uTierra.x > 0.001) {
        // motor v100: una loseta es una caja plana y su tapa sobresale de la esfera hacia los
        // bordes (por eso se leia como loseta). Aqui se lee el suelo de su celda (el mapa, en
        // la direccion del centro de la caja) y el pixel descarta lo que quede por encima: la
        // columna acaba en la esfera y arriba solo se ve la tierra del terreno
        vec3 oC = (uTDMats[TDCameraIndex()].worldInverse * vec4(TDDeform(vec3(0.0)).xyz, 1.0)).xyz;
        h = textureLod(sAlturas, uvDe(normalize(oC)), 0.0).g;
    }
    // motor v77: el vaiven del dosel (Swaymax, en fase con el beat, con una onda por
    // longitud) y el viento del LFO, en la GPU: cada ejemplar de la biblioteca (uv.x 1-3)
    // se inclina entero sobre su base, como hacia antes el motor en sus filas
    if (uFamilia.x > 0.5 && uFamilia.x < 1.5 && uv[0].x > 0.5 && uv[0].x < 9.5
            && (uViento.x > 0.0 || uViento.y != 0.0)) {
        vec3 bW = TDDeform(vec3(0.0)).xyz;
        vec3 upL = normalize((uTDMats[TDCameraIndex()].worldInverse * vec4(bW, 1.0)).xyz);
        float lon = atan(upL.z, upL.x);
        float sw = uViento.x * sin(6.2831853 * uViento.z / max(uViento.w, 1e-3) + 0.5 * lon) + uViento.y;
        sw = sign(sw) * floor(abs(sw) * 2.0 + 0.5) * 0.5;          // a medio grado, como el motor
        mat3 w3 = mat3(uTDMats[TDCameraIndex()].world);
        vec3 up = normalize(w3 * upL);
        vec3 tL = normalize(cross(vec3(0.0, 1.0, 0.0), upL) + vec3(1e-4, 0.0, 0.0));
        vec3 ax = normalize(cross(up, normalize(w3 * tL)));
        float a = radians(sw);
        wPos.xyz = bW + rotar(wPos.xyz - bW, ax, a);
        wN = rotar(wN, ax, a);
    }
    gl_Position = TDWorldToProj(wPos);
#ifndef TD_PICKING_ACTIVE
    oVert.camIndex = TDCameraIndex();
    oVert.inst = TDInstanceID();
    oVert.wPos = wPos.xyz;
    oVert.wNorm = normalize(wN);
    oVert.oPos = pradera ? P : p;
    oVert.pPos = (uTDMats[TDCameraIndex()].worldInverse * wPos).xyz;
    oVert.hrel = h;
    // fase 11 v8: el uv de los ejemplares (tipo: 1 corteza, 2 hoja, 3 tarjeta de
    // racimo; profundidad en la copa; nivel de rama, para el viento)
    oVert.hoja = uv[0];
    // fase 11 v10: los edificios (uv.x >= 10) llevan su posicion a escala del mundo
    // (la escala de la instancia sale de TDDeform): la fachada cuenta plantas y vanos
    // de verdad, sin estirarse al crecer
    oVert.bPos = p;
    oVert.bNorm = nrm;
    if (uv[0].x > 9.5) {
        vec3 ex = TDDeform(p + vec3(1.0, 0.0, 0.0)).xyz - wPos.xyz;
        vec3 ey = TDDeform(p + vec3(0.0, 1.0, 0.0)).xyz - wPos.xyz;
        vec3 ez = TDDeform(p + vec3(0.0, 0.0, 1.0)).xyz - wPos.xyz;
        oVert.bPos = p * vec3(length(ex), length(ey), length(ez));
    }
    oVert.color = TDInstanceColor(Cd);
    if (pradera) {
        oVert.color = colPradera;
        oVert.hoja = hojaPradera;
    }
#else
    TDWritePickingValues();
#endif
}
"""

PIEL_PIXEL = r"""// Estratos - piel (fase 12; tierra, agua y borde, fase 11 v5): pixel shader
uniform vec4 uFamilia;      // x: 0 mineral, 1 dosel, 2 ciudad, 3 tierra, 4 agua, 5 plastico, 6 vidrio, 9 mal
uniform vec4 uLuz0;         // posicion de luz_principal
uniform vec4 uLuz0Col;      // su color x dimmer
uniform vec4 uLuz1;         // luz_relleno
uniform vec4 uLuz1Col;
uniform vec4 uLuz2;         // luz_destello
uniform vec4 uLuz2Col;
uniform vec4 uAmbiente;     // rgb
uniform vec4 uVentanas;     // x: ventanas de la ciudad, 0 apagadas (hasta la fase 17) o 1
uniform vec4 uNiebla;       // fase 19: x cantidad 0-1, y distancia donde empieza, z donde es total
uniform vec4 uNieblaCol;    // su color
uniform vec4 uGlitch;       // fase 19: x saturacion del modular 0-1, y tiempo (s)
uniform vec4 uTerreno;      // fase 11 v5: y altura de los pisos, w 1 si sRampa esta enlazada
uniform vec4 uPisos;        // x Limitebosque, y Limitenieve, z sombreado rasante (0 fuera de la naturaleza)
uniform vec4 uBorde;        // x intensidad del borde tintado (Tintebordenat; comun v92, fuera de la naturaleza Luzespecie)
uniform vec4 uTinte0;       // focos del tinte: xyz direccion (planeta), w coseno del borde exterior
uniform vec4 uTinteCol0;    // rgb color x intensidad, w coseno del borde interior
uniform vec4 uTinte1;
uniform vec4 uTinteCol1;
uniform vec4 uTinte2;
uniform vec4 uTinteCol2;
uniform vec4 uAgua;         // x emisivo del agua (Emisivorio)
uniform sampler2D sRampa;   // los pisos de color (Ramp TOP rampa_hipso)
uniform vec4 uHojas;        // fase 11 v8: x Traslucidez
uniform vec4 uCultivo;      // rgb Colorcultivo, w Pasoterraza (unidades del mundo)
uniform vec4 uBancal;       // x Muroterraza, y Setos, z texeles por parcela, w alto de un nivel de meseta
uniform vec4 uRiego;        // rgb el agua de los bancales (el azul de rio con menos croma)
uniform sampler2D sCultivo; // r relieve sin aterrazar, g tope de los bancales, b desde donde se inunda, a meseta (+10 acequia)
uniform vec4 uCiudad;       // fase 11 v10: x alto de planta, y ancho de vano (en el mundo), z 1 con Tema ciudad
uniform vec4 uSeq1;         // el color del SEQ1 (el tinte de las ventanas)
uniform vec4 uSeq2;         // el del SEQ2
uniform vec4 uBoceto;       // comun v62: x Bocetoseq1, y Bocetoseq2, z Bocetoconchas (solo mat_piel_tierra), w Bocetoreticula
uniform vec4 uBocetoCol;    // rgb Colorboceto
uniform sampler2D sAlturas; // comun v63: b de quien es el relieve (1 SEQ2, 0 los montes del SEQ1)
uniform vec4 uNoche;        // fase 28: x la noche de enterramiento (0-1)
uniform vec4 uOceano;       // motor v97: x 1 con mar, y tiempo (s), z alto de una isla / el de los pisos, w 1 naturaleza
uniform vec4 uVolcan0;      // motor v97: los tres volcanes mas activos: xyz direccion (planeta), w erupcion 0-1
uniform vec4 uVolcan1;
uniform vec4 uVolcan2;
uniform vec4 uTierra;       // motor v100: x cuanto se ven las conchas como capas de tierra (mat_piel_estrato); v120: y el tema de las islas

in Vertex {
    vec4 color;
    vec3 wPos;
    vec3 wNorm;
    vec3 oPos;
    vec3 pPos;
    float hrel;
    vec3 hoja;
    vec3 bPos;
    vec3 bNorm;
    flat int inst;
    flat int camIndex;
} iVert;

layout(location = 0) out vec4 oFragColor[TD_NUM_COLOR_BUFFERS];

float hash13(vec3 p)
{
    p = fract(p * 0.1031);
    p += dot(p, p.zyx + 31.32);
    return fract((p.x + p.y) * p.z);
}

float ruido(vec3 x)
{
    vec3 i = floor(x);
    vec3 f = fract(x);
    f = f * f * (3.0 - 2.0 * f);
    float a = mix(hash13(i), hash13(i + vec3(1.0, 0.0, 0.0)), f.x);
    float b = mix(hash13(i + vec3(0.0, 1.0, 0.0)), hash13(i + vec3(1.0, 1.0, 0.0)), f.x);
    float c = mix(hash13(i + vec3(0.0, 0.0, 1.0)), hash13(i + vec3(1.0, 0.0, 1.0)), f.x);
    float d = mix(hash13(i + vec3(0.0, 1.0, 1.0)), hash13(i + vec3(1.0, 1.0, 1.0)), f.x);
    return mix(mix(a, b, f.y), mix(c, d, f.y), f.z);
}

// comun v75 (motor v97): el relieve fino lo pone la tarjeta grafica. El mapa de alturas del
// motor (512 x 256) da la forma; aqui se le suma ruido: la costa de las islas se recorta
// (solo en la franja de la playa: el mar abierto y las mesetas no se mueven) y las laderas
// ganan crestas finas, proporcionales a su altura. Lo usan el vertex (la malla) y el pixel
// (la linea de costa, pixel a pixel) con la misma cuenta.
float fh13(vec3 p)
{
    p = fract(p * 0.1031);
    p += dot(p, p.zyx + 31.32);
    return fract((p.x + p.y) * p.z);
}

float fruido(vec3 x)
{
    vec3 i = floor(x);
    vec3 f = fract(x);
    f = f * f * (3.0 - 2.0 * f);
    float a = mix(fh13(i), fh13(i + vec3(1.0, 0.0, 0.0)), f.x);
    float b = mix(fh13(i + vec3(0.0, 1.0, 0.0)), fh13(i + vec3(1.0, 1.0, 0.0)), f.x);
    float c = mix(fh13(i + vec3(0.0, 0.0, 1.0)), fh13(i + vec3(1.0, 0.0, 1.0)), f.x);
    float d = mix(fh13(i + vec3(0.0, 1.0, 1.0)), fh13(i + vec3(1.0, 1.0, 1.0)), f.x);
    return mix(mix(a, b, f.y), mix(c, d, f.y), f.z);
}

float relieveFino(vec3 d, float e, float rel)
{
    // rel: 1 el relieve del SEQ2 (crestas finas), 0 los montes boscosos (comun v76: lisos; con
    // las crestas parecian una pelota de golf)
    if (uOceano.w < 0.5 || e <= 0.0 || rel > 1.5)     // comun v90: rel 2-3, un muelle de la mezcla
        return max(e, 0.0);
    float n1 = fruido(d * 90.0) * 0.6 + fruido(d * 210.0) * 0.4;
    float n2 = fruido(d * 150.0) * 0.55 + fruido(d * 340.0) * 0.45;
    float costa = uOceano.x * smoothstep(0.0, 0.012, e) * (1.0 - smoothstep(0.04, 0.10, e));
    return max(e + 0.034 * (n1 - 0.5) * costa + 0.022 * rel * e * (n2 - 0.5) * smoothstep(0.08, 0.30, e), 0.0);
}

// motor v97: la corteza de cada arbol (uv.y de sus tubos x 4): parda, gris, blanca
// (abedul), verde (canas y cactus) y rojiza; y las flores y frutos (uv.x = 4 + color / 10)
const vec3 CORTEZA[5] = vec3[5](vec3(0.17, 0.12, 0.08), vec3(0.30, 0.28, 0.26), vec3(0.66, 0.65, 0.60),
                                vec3(0.22, 0.36, 0.14), vec3(0.24, 0.13, 0.09));
const vec3 FLOR[6] = vec3[6](vec3(0.96, 0.95, 0.90), vec3(0.95, 0.62, 0.72), vec3(0.96, 0.82, 0.18),
                             vec3(0.86, 0.16, 0.12), vec3(0.62, 0.36, 0.78), vec3(0.95, 0.52, 0.12));

vec3 luz(vec3 pos, vec3 col, vec3 p, vec3 n, vec3 v, vec3 base, float expo, float ks, float wrap,
         inout vec3 spec)
{
    // wrap > 0: la luz "envuelve" (hojas): las caras de lado no quedan negras
    vec3 l = normalize(pos - p);
    float nl = dot(n, l);
    float nw = max((nl + wrap) / (1.0 + wrap), 0.0);
    vec3 h = normalize(l + v);
    spec += col * ks * pow(max(dot(n, h), 0.0), expo) * step(0.0001, nl);
    return base * col * nw;
}

vec3 rampa(float h)
{
    // la misma rampa que el Ramp TOP (rampa_hipso del motor), por si sRampa no esta
    float lb = uPisos.x;
    float ln = uPisos.y;
    vec3 c = mix(vec3(0.11, 0.29, 0.11), vec3(0.15, 0.34, 0.13), smoothstep(0.0, 0.35, h));
    c = mix(c, mix(vec3(0.07, 0.23, 0.18), vec3(0.10, 0.25, 0.20), smoothstep(0.36, lb - 0.05, h)),
            step(0.355, h));
    c = mix(c, vec3(0.38, 0.37, 0.21), smoothstep(lb - 0.05, lb, h));
    c = mix(c, mix(vec3(0.50, 0.46, 0.40), vec3(0.31, 0.29, 0.27), smoothstep(lb + 0.05, ln - 0.01, h)),
            smoothstep(lb, lb + 0.05, h));
    return mix(c, mix(vec3(0.92, 0.94, 0.97), vec3(1.0), smoothstep(ln, 1.0, h)), step(ln - 0.001, h));
}

vec2 uvMapa(vec3 d)
{
    return vec2(atan(d.z, d.x) * 0.15915494 + 0.5, asin(clamp(d.y, -1.0, 1.0)) * 0.31830989 + 0.5);
}

float cercaDe(vec4 vol, vec3 d)
{
    return vol.w * smoothstep(0.945, 0.975, dot(d, vol.xyz));
}

vec3 foco(vec4 t, vec4 c, vec3 d)
{
    return c.rgb * smoothstep(t.w, c.w, dot(d, t.xyz));
}

// fase 11 v10: la paleta de la ciudad (PALETA_CIUDAD del motor): lenguaje x materia.
// 0-3 las plantas informales, 4 cubierta, 5 cuerpo planificado, 6 piedra o zocalo,
// 7 estructura. Sin el azul de los rios ni el cian de las cicatrices. Fase 11 v11: las
// filas 3-5 son la industria por epoca (vapor, acero, quimica), sin el violeta de la red.
// Comun v87 (fase 39): la fila 6, el mal (casi negro, gris, hormigon, barracon, cubierta,
// hueso rosado, malla y estructura).
const vec3 PALETA[56] = vec3[56](
    vec3(0.62, 0.63, 0.62), vec3(0.52, 0.32, 0.22), vec3(0.72, 0.58, 0.36), vec3(0.62, 0.24, 0.19),
    vec3(0.30, 0.30, 0.31), vec3(0.66, 0.64, 0.60), vec3(0.46, 0.45, 0.43), vec3(0.34, 0.34, 0.35),
    vec3(0.62, 0.32, 0.22), vec3(0.55, 0.55, 0.53), vec3(0.80, 0.56, 0.52), vec3(0.56, 0.60, 0.38),
    vec3(0.36, 0.29, 0.25), vec3(0.17, 0.18, 0.18), vec3(0.60, 0.31, 0.22), vec3(0.40, 0.40, 0.41),
    vec3(0.92, 0.90, 0.85), vec3(0.71, 0.53, 0.38), vec3(0.90, 0.76, 0.40), vec3(0.90, 0.68, 0.62),
    vec3(0.64, 0.52, 0.42), vec3(0.90, 0.89, 0.86), vec3(0.81, 0.74, 0.62), vec3(0.55, 0.42, 0.30),
    vec3(0.55, 0.24, 0.17), vec3(0.16, 0.15, 0.14), vec3(0.50, 0.28, 0.16), vec3(0.70, 0.68, 0.64),
    vec3(0.20, 0.18, 0.17), vec3(0.58, 0.27, 0.19), vec3(0.62, 0.22, 0.16), vec3(0.42, 0.30, 0.20),
    vec3(0.60, 0.59, 0.56), vec3(0.42, 0.44, 0.40), vec3(0.52, 0.30, 0.18), vec3(0.78, 0.77, 0.74),
    vec3(0.28, 0.28, 0.29), vec3(0.55, 0.56, 0.54), vec3(0.78, 0.24, 0.20), vec3(0.85, 0.70, 0.20),
    vec3(0.88, 0.88, 0.86), vec3(0.78, 0.79, 0.80), vec3(0.55, 0.33, 0.20), vec3(0.90, 0.90, 0.88),
    vec3(0.60, 0.61, 0.62), vec3(0.92, 0.92, 0.90), vec3(0.85, 0.26, 0.20), vec3(0.90, 0.50, 0.15),
    vec3(0.075, 0.068, 0.082), vec3(0.15, 0.14, 0.16), vec3(0.42, 0.42, 0.43), vec3(0.29, 0.29, 0.31),
    vec3(0.055, 0.052, 0.062), vec3(0.93, 0.84, 0.88), vec3(0.52, 0.52, 0.54), vec3(0.19, 0.19, 0.21));

vec3 paleta(int leng, int slot)
{
    return PALETA[clamp(leng, 0, 6) * 8 + clamp(slot, 0, 7)];
}

// fase 27: la paleta humana (la del motor, paleta_humana, en (j + 0,5) / 8)
const vec3 HUMANA[8] = vec3[8](
    vec3(0.642, 0.635, 0.993),
    vec3(0.746, 0.587, 0.994),
    vec3(0.874, 0.509, 0.982),
    vec3(0.959, 0.475, 0.863),
    vec3(0.991, 0.484, 0.721),
    vec3(0.991, 0.510, 0.598),
    vec3(0.992, 0.546, 0.279),
    vec3(0.699, 0.716, 0.098));

void main()
{
    TDCheckDiscard();
    float fam = uFamilia.x;
    // el alfa trae la rugosidad (0-1) y, desde la fase 17, las ventanas del
    // edificio: alfa = rugosidad + 2 x nivel (0-4)
    // fase 28: una loseta recien horneada trae alfa + 100 (sus motas emiten en la noche)
    float alfa = iVert.color.a;
    float reciente = step(99.5, alfa);
    alfa -= 100.0 * reciente;
    float nivelv = floor(alfa * 0.5 + 0.0001);
    float rug = clamp(alfa - 2.0 * nivelv, 0.02, 1.0);
    float luces = min(1.0, nivelv * 0.25);
    vec3 base = iVert.color.rgb;
    vec3 n = normalize(iVert.wNorm);
    vec3 cam = uTDMats[iVert.camIndex].camInverse[3].xyz;
    vec3 v = normalize(cam - iVert.wPos);
    if (dot(n, v) < 0.0)
        n = -n;
    vec3 q = iVert.oPos * 7.0 + vec3(float(iVert.inst) * 1.731);
    float poro = ruido(q) * 0.65 + ruido(q * 3.1) * 0.35;
    float expo = mix(120.0, 6.0, rug);
    float ks = mix(1.2, 0.03, rug);
    float wrap = 0.0;
    float amb = 1.0;
    bool vegetal = (fam > 0.5 && fam < 1.5) || (fam > 6.5 && fam < 7.5);      // motor v99: 7, la pradera
    bool estrato = fam > 7.5;                   // motor v100: 8, las conchas (capas de tierra)
    bool tierra = fam > 2.5 && fam < 3.5;
    bool agua = fam > 3.5 && fam < 4.5;
    bool plastico = fam > 4.5 && fam < 5.5;     // fase 25: las inclusiones de las personas
    bool vidrio = fam > 5.5 && fam < 6.5;       // fase 29: la fulgurita de una escision
    bool malo = fam > 8.5 && fam < 9.5;         // fase 33 (provisional): 0 velo, 1 cuerpo, 2 ojos, 3 tocon
    if (malo)
        estrato = false;
    float parte = 0.0;                          // 0 pared de arena fundida, 1 vidrio, 2 nucleo
    // fase 11 v10: un edificio de la biblioteca de la ciudad (uv.x >= 10)
    bool edificio = fam > 1.5 && fam < 2.5 && iVert.hoja.x > 9.5;
    vec3 emis = vec3(0.0);
    float humano = 0.0;         // fase 27: cuanto de este pixel es una inclusion horneada
    float sombra = uPisos.z;
    bool mar = false;
    if (tierra && (uBoceto.x > 0.5 || uBoceto.y > 0.5 || uBoceto.z > 0.5)) {
        // comun v62: el boceto del terreno, en alambre aqui mismo (con un Wireframe MAT
        // la esfera saldria lisa, sin las montanas): una reticula de meridianos y
        // paralelos (uno de cada 4 de la malla, o menos) sobre la superficie ya desplazada.
        // Bocetoconchas: todo el terreno; Bocetoseq2: el relieve (las montanas son el
        // SEQ2); Bocetoseq1 (comun v63): los montes boscosos (el relieve que levanta la
        // vegetacion, sAlturas.b < 0,5); cualquiera de los dos: los hibridos (bancales y mesetas)
        vec2 buv = uvMapa(normalize(iVert.oPos));
        // de lejos o junto a los polos las lineas se juntan: se salta de 2 en 2
        // (4, 8...) hasta que queden a Bocetoreticula pixeles o mas (uBoceto.w; comun
        // v64: lineas de un pixel, antes de dos, y a 14 pixeles, antes a 6)
        vec2 gc = buv * vec2(128.0, 64.0);
        vec2 fw = max(fwidth(gc), vec2(1e-5));
        vec2 paso = exp2(max(vec2(0.0), ceil(log2(fw * max(uBoceto.w, 2.0)))));
        vec2 dl = abs(fract(gc / paso - 0.5) - 0.5) / (fw / paso);
        vec4 cub = texture(sCultivo, buv);
        bool hibrido = (cub.g > 1e-4 && cub.r < cub.g) || cub.a > 0.5;
        bool seq2 = texture(sAlturas, buv).b > 0.5;
        bool relieve = iVert.hrel > 0.002;
        bool alambre = uBoceto.z > 0.5 || (relieve && (seq2 ? uBoceto.y > 0.5 : uBoceto.x > 0.5))
                       || ((uBoceto.x > 0.5 || uBoceto.y > 0.5) && hibrido);
        if (alambre) {
            // comun v64: solo la cara que mira a la camara (sin la reticula del otro
            // lado del planeta cruzada con esta) y lineas de un pixel
            if (dot(iVert.wNorm, v) < 0.0 || min(dl.x, dl.y) > 0.5)
                discard;
            oFragColor[0] = TDOutputSwizzle(vec4(uBocetoCol.rgb, 1.0));
            for (int i = 1; i < TD_NUM_COLOR_BUFFERS; i++)
                oFragColor[i] = vec4(0.0);
            return;
        }
    }
    if (tierra) {
        // los pisos por la altura sobre el suelo local: verde mate y granulado
        // abajo, roca facetada en medio, nieve brillante arriba
        vec3 dT = normalize(iVert.oPos);
        vec2 tuv = uvMapa(dT);
        vec4 mapa = texture(sAlturas, tuv);
        // comun v90 (motor v121): con la mezcla de especies, sAlturas.b dice de que especie es
        // cada pixel: 2 la ciudad, 3 la industria (sus muelles); por debajo, la naturaleza
        float temaPix = mapa.b > 1.5 ? (mapa.b > 2.5 ? 2.0 : 1.0) : 0.0;
        bool natPix = uOceano.w > 0.5 && temaPix < 0.5;
        // motor v97: la altura, pixel a pixel (el mapa mas el relieve fino): la costa no
        // depende de los vertices de la malla
        float eAbs = uOceano.w > 0.5 ? relieveFino(dT, max(mapa.r, 0.0), mapa.b) : iVert.hrel * uTerreno.y;
        float h = clamp(eAbs / max(1e-4, uTerreno.y), 0.0, 1.0);
        // comun v76: el borde de cada piso, irregular (antes, anillos perfectos en los montes)
        float hp = natPix ? clamp(h + smoothstep(0.03, 0.12, h) * (0.07 * (ruido(iVert.pPos * 2.9) - 0.5)
                                                 + 0.035 * (ruido(iVert.pPos * 8.3) - 0.5)), 0.0, 1.0) : h;
        base = uTerreno.w > 0.5 ? texture(sRampa, vec2(hp, 0.5)).rgb : rampa(hp);
        float roca = smoothstep(uPisos.x, uPisos.x + 0.05, h) * (1.0 - step(uPisos.y, h));
        float nieve = step(uPisos.y, h);
        vec3 nf = normalize(cross(dFdx(iVert.wPos), dFdy(iVert.wPos)));
        if (dot(nf, v) < 0.0)
            nf = -nf;
        n = normalize(mix(n, nf, 0.35 * roca));
        vec3 qg = iVert.pPos * 9.0;
        base *= mix(0.80 + 0.40 * ruido(qg * 3.0), 1.0, max(roca, nieve));
        rug = mix(0.9, mix(0.7, 0.3, nieve), max(roca, nieve));
        expo = mix(48.0, 6.0, rug);
        ks = mix(0.30, 0.02, rug);
        amb = 1.15;
        sombra = max(sombra, 0.65);
        if (natPix) {
            // motor v97: el detalle del suelo vegetal. Claros de pasto seco y manchas de
            // umbria (dos escalas), flores sueltas de cerca, y la roca que asoma donde la
            // ladera se empina, a cualquier altura
            float veg = 1.0 - max(roca, nieve);
            float claro = smoothstep(0.52, 0.78, ruido(iVert.pPos * 2.3) * 0.6 + ruido(iVert.pPos * 6.1) * 0.4);
            float umbria = smoothstep(0.55, 0.85, ruido(iVert.pPos * 4.7 + vec3(7.3)));
            base = mix(base, base * vec3(1.42, 1.20, 0.62), 0.55 * claro * veg);
            base = mix(base, base * vec3(0.62, 0.80, 0.78), 0.60 * umbria * (1.0 - claro) * veg);
            vec3 gf = iVert.pPos * 260.0;
            float flor = step(0.992, hash13(floor(gf))) * (1.0 - smoothstep(0.25, 0.45, length(fract(gf) - 0.5)));
            flor *= veg * claro * (1.0 - clamp(fwidth(gf.x) * 1.5, 0.0, 1.0));
            base = mix(base, FLOR[int(hash13(floor(gf) + 3.7) * 5.99)], flor);
            float pend = 1.0 - abs(dot(nf, normalize(iVert.wPos)));
            float cantil = smoothstep(0.55, 0.78, pend) * smoothstep(0.02, 0.08, h) * (1.0 - nieve)
                           * mix(0.25, 1.0, mapa.b);        // los montes boscosos siguen verdes
            base = mix(base, vec3(0.40, 0.36, 0.31) * (0.80 + 0.40 * ruido(iVert.pPos * 34.0)), cantil * veg);
            n = normalize(mix(n, nf, 0.35 * cantil));
            // la lava de los volcanes (sAlturas.a): basalto negro; el crater y las coladas
            // brillan, y al rojo vivo cuando su volcan entra en erupcion
            float lava = max(mapa.a, 0.0);       // a < 0 es agua (motor v101)
            if (lava > 0.02) {
                vec3 dP = normalize(iVert.pPos);
                float er = clamp(cercaDe(uVolcan0, dP) + cercaDe(uVolcan1, dP) + cercaDe(uVolcan2, dP), 0.0, 1.0);
                float veta = ruido(iVert.pPos * 46.0 + vec3(0.0, -0.35 * uOceano.y, 0.0)) * 0.6
                             + ruido(iVert.pPos * 110.0) * 0.4;
                float crater = smoothstep(0.62, 0.95, lava);
                float calor = max(crater * (0.50 + 0.50 * veta), smoothstep(0.12, 0.5, lava) * veta
                                  * (0.30 + 0.70 * er)) * (0.75 + 0.5 * er);
                base = mix(base, vec3(0.07, 0.06, 0.06) * (0.7 + 0.6 * veta), smoothstep(0.04, 0.3, lava));
                emis += vec3(1.0, 0.30, 0.04) * 1.7 * calor + vec3(1.0, 0.85, 0.35) * pow(calor, 3.0);
                rug = mix(rug, 0.55, smoothstep(0.04, 0.3, lava));
            }
        }
        if (uOceano.x > 0.5) {
            // motor v97: el oceano. La malla flota sobre las losetas donde no hay isla: es el
            // mar. Hondo y oscuro lejos de la costa, turquesa junto a ella (muestras del mapa
            // alrededor), con rompiente de espuma y olas que mueven la normal. La playa, arena.
            // motor v100: el nivel del mar es el del suelo mas bajo (uOceano.z): la celda con
            // sedimento por encima es tierra aunque no tenga nada: suelo desnudo, no agua
            float sobreMar = max(mapa.g - uOceano.z, 0.0);
            // motor v101: el agua que se desborda (a < 0): lo que queda por debajo de su nivel es agua
            float crecida = max(-mapa.a, 0.0);
            float fondo = crecida - sobreMar - eAbs;
            mar = sobreMar + eAbs < 0.006 || (crecida > 0.001 && fondo > -0.004);
            vec3 e1 = normalize(cross(vec3(0.0, 1.0, 0.0), dT) + vec3(1e-4, 0.0, 0.0));
            vec3 e2 = cross(dT, e1);
            float tiempo = uOceano.y;
            if (mar) {
                float costa = 0.0;
                for (int k = 0; k < 8; k++) {
                    float g = 0.7853982 * float(k);
                    vec3 o = e1 * cos(g) + e2 * sin(g);
                    vec2 m1 = texture(sAlturas, uvMapa(normalize(dT + o * 0.022))).rg;
                    vec2 m2 = texture(sAlturas, uvMapa(normalize(dT + o * 0.055))).rg;
                    costa += 0.075 * smoothstep(0.0, 0.03, m1.r + max(m1.g - uOceano.z, 0.0));
                    costa += 0.050 * smoothstep(0.0, 0.03, m2.r + max(m2.g - uOceano.z, 0.0));
                }
                costa = clamp(max(costa, (sobreMar + eAbs) / 0.006), 0.0, 1.0);
                if (crecida > 0.001)        // en la hondonada, el color lo da el fondo: clara donde cubre poco
                    costa = 1.0 - smoothstep(0.0, 0.45, fondo);
                vec3 pw = iVert.pPos * 11.0;
                float o1 = ruido(pw + vec3(0.31, 0.17, 0.0) * tiempo);
                float o2 = ruido(pw * 2.9 - vec3(0.0, 0.43, 0.29) * tiempo);
                float o3 = ruido(pw * 7.3 + vec3(0.6, 0.0, 0.5) * tiempo);
                base = mix(vec3(0.03, 0.15, 0.36), vec3(0.04, 0.29, 0.47), smoothstep(0.0, 0.30, costa));
                base = mix(base, vec3(0.13, 0.60, 0.61), smoothstep(0.30, 0.95, costa));
                base *= 0.86 + 0.28 * (o1 * 0.6 + o2 * 0.4);
                float rompe = smoothstep(0.80, 0.97, costa + 0.10 * (o2 - 0.5) + 0.05 * sin(costa * 34.0 - 2.0 * tiempo));
                float cresta = smoothstep(0.80, 0.92, o1 * 0.5 + o2 * 0.3 + o3 * 0.2) * 0.35;
                base = mix(base, vec3(0.93, 0.96, 0.97), clamp(rompe + cresta, 0.0, 1.0));
                n = normalize(normalize(iVert.wPos) + 0.16 * (vec3(o1, o2, o3) - 0.5) + 0.10 * (n - normalize(iVert.wPos)));
                rug = mix(0.10, 0.6, rompe);
                expo = mix(110.0, 12.0, rompe);
                ks = mix(1.3, 0.1, rompe);
                sombra = 0.0;
                amb = 1.0;
                emis = base * 0.38;     // comun v76: el mar se lee tambien con poca luz
            } else {
                float arena = (1.0 - smoothstep(0.016, 0.034, eAbs)) * (1.0 - smoothstep(0.02, 0.2, max(mapa.a, 0.0)));
                vec3 playa = vec3(0.80, 0.72, 0.52) * (0.86 + 0.24 * ruido(iVert.pPos * 70.0));
                playa = mix(playa * vec3(0.62, 0.64, 0.66), playa, smoothstep(0.006, 0.013, sobreMar + eAbs));    // mojada
                // sobre el sedimento, lejos del agua, no hay playa: tierra desnuda, parda y
                // agrietada, con piedras
                float gr = ruido(iVert.pPos * 5.0) * 0.5 + ruido(iVert.pPos * 19.0) * 0.3 + ruido(iVert.pPos * 71.0) * 0.2;
                vec3 suelo = mix(vec3(0.31, 0.21, 0.13), vec3(0.60, 0.46, 0.31), gr);
                float grieta = 1.0 - smoothstep(0.0, 0.035, abs(ruido(iVert.pPos * 9.0 + vec3(4.1)) - 0.5));
                suelo *= 1.0 - 0.45 * grieta;
                suelo = mix(suelo, vec3(0.52, 0.50, 0.46), step(0.93, ruido(iVert.pPos * 37.0)) * 0.7);
                playa = mix(playa, suelo, smoothstep(0.012, 0.05, sobreMar));
                base = mix(base, playa, arena);
                rug = mix(rug, 0.8, arena);
                if (!natPix) {
                    // comun v89 (motor v120): las islas de la ciudad y la industria son muelles.
                    // Arriba, el suelo de su tema: la ciudad, losas claras en reticula con sus
                    // juntas; la industria, hormigon con hollin, oxido y charcos de aceite. El
                    // borde, a pico: un malecon de sillares con la linea de la marea
                    vec3 pp = iVert.pPos;
                    float pend = 1.0 - abs(dot(nf, normalize(iVert.wPos)));
                    float muro = max(smoothstep(0.30, 0.55, pend), 1.0 - smoothstep(0.006, 0.02, eAbs + sobreMar));
                    vec3 g = pp * 150.0;
                    vec3 fj = abs(fract(g) - 0.5);
                    float aa = clamp(fwidth(g.x) + fwidth(g.y) + fwidth(g.z), 0.0, 1.0);
                    float junta = smoothstep(0.43, 0.48, max(fj.x, max(fj.y, fj.z))) * (1.0 - aa);
                    float tesela = hash13(floor(g));
                    vec3 losa;
                    if ((temaPix > 0.5 ? temaPix : uTierra.y) < 1.5) {
                        losa = mix(vec3(0.50, 0.49, 0.46), vec3(0.66, 0.64, 0.60), tesela);
                        losa = mix(losa, vec3(0.30, 0.29, 0.28), 0.65 * junta);
                        float parque = smoothstep(0.70, 0.80, ruido(pp * 9.0 + vec3(2.7)));
                        losa = mix(losa, vec3(0.20, 0.36, 0.17) * (0.8 + 0.4 * ruido(pp * 60.0)), parque);
                    } else {
                        float gr2 = ruido(pp * 17.0) * 0.6 + ruido(pp * 53.0) * 0.4;
                        losa = mix(vec3(0.30, 0.29, 0.28), vec3(0.44, 0.43, 0.40), gr2);
                        losa = mix(losa, vec3(0.24, 0.23, 0.22), 0.45 * junta);
                        float hollin = smoothstep(0.55, 0.85, ruido(pp * 6.0 + vec3(1.3)));
                        losa = mix(losa, vec3(0.07, 0.07, 0.07), 0.75 * hollin);
                        float oxido = smoothstep(0.66, 0.86, ruido(pp * 13.0 + vec3(5.1)));
                        losa = mix(losa, vec3(0.42, 0.22, 0.10), 0.6 * oxido * (1.0 - hollin));
                        float charco = smoothstep(0.78, 0.84, ruido(pp * 21.0 + vec3(8.9)));
                        losa = mix(losa, vec3(0.03, 0.03, 0.04), charco);
                        emis += charco * 0.06 * (0.5 + 0.5 * cos(vec3(0.0, 2.1, 4.2) + 40.0 * ruido(pp * 90.0)));
                        ks = mix(ks, 1.4, charco);
                        expo = mix(expo, 90.0, charco);
                    }
                    float hilada = smoothstep(0.40, 0.48, abs(fract(length(pp) * 900.0) - 0.5));
                    vec3 sillar = vec3(0.52, 0.50, 0.46) * (0.85 + 0.3 * ruido(pp * 120.0)) * (1.0 - 0.35 * hilada);
                    sillar = mix(sillar * vec3(0.55, 0.62, 0.58), sillar, smoothstep(0.004, 0.012, eAbs + sobreMar));   // la marea
                    base = mix(losa, sillar, muro);
                    rug = mix(0.75, 0.9, muro);
                    sombra = max(sombra, 0.5);
                }
            }
        }
        // fase 11 v8: los hibridos son mesetas construidas
        vec4 cu = texture(sCultivo, tuv);
        float muro = 1.0 - smoothstep(0.55, 0.80, abs(dot(nf, normalize(iVert.wPos))));
        float lejos = clamp(fwidth(cu.r) / max(1e-4, uCultivo.w) * 1.5, 0.0, 1.0);
        if (mar) {
            // el mar no se cultiva
        } else if (cu.g > 1e-4 && cu.r < cu.g && uCultivo.w > 1e-5) {
            // ARROZAL: bancales por la curva de nivel (la huella verde arroz, la
            // contrahuella de piedra seca), surcos de cerca, lamina de agua si se riega
            float fr = fract(cu.r / uCultivo.w);
            float m = clamp(uBancal.x, 0.05, 0.9);
            float contra = smoothstep(1.0 - m, 1.0 - m + 0.04, fr) * (1.0 - smoothstep(0.96, 1.0, fr));
            float surco = mix(0.9 + 0.1 * step(0.5, fract(cu.r / uCultivo.w * 7.0)), 0.95, lejos);
            vec3 huella = uCultivo.rgb * surco;
            if (cu.b < cu.g - 1e-5 && cu.r >= cu.b) {
                float planton = step(0.78, ruido(iVert.pPos * 60.0));
                huella = mix(uRiego.rgb, uCultivo.rgb * 0.8, planton * (1.0 - lejos));
                rug = mix(0.08, rug, contra);
                expo = mix(110.0, expo, contra);
                ks = mix(1.2, ks, contra);
                sombra = mix(0.0, sombra, contra);
            }
            base = mix(huella, vec3(0.52, 0.47, 0.40) * mix(0.85, 1.1, ruido(iVert.pPos * 30.0)), contra);
        } else if (cu.a > 0.5) {
            // MESETA-JARDIN: muro vertical de piedra seca, pradera arriba, setos
            // que dividen las parcelas y, con un rio cerca, una acequia azul
            float acequia = step(9.5, cu.a);
            vec2 pc = tuv * vec2(textureSize(sCultivo, 0)) / max(1.0, uBancal.z);
            vec2 g = fract(pc);
            float linea = 1.0 - step(0.07, min(min(g.x, 1.0 - g.x), min(g.y, 1.0 - g.y)));
            vec3 pradera = vec3(0.36, 0.56, 0.24) * mix(0.9, 1.08, ruido(iVert.pPos * 12.0));
            pradera = mix(pradera, vec3(0.10, 0.25, 0.10), linea * step(0.5, uBancal.y));
            float canal = acequia * (1.0 - step(0.08, abs(g.x - 0.5))) * (mod(floor(pc.x), 3.0) < 0.5 ? 1.0 : 0.0);
            pradera = mix(pradera, uRiego.rgb, canal);
            base = mix(pradera, vec3(0.52, 0.47, 0.40), muro);
            rug = mix(0.85, 0.08, canal);
        }
    } else if (agua) {
        rug = clamp(iVert.color.a, 0.02, 1.0);
        expo = 90.0;
        ks = 1.4;
        sombra = 0.0;
    } else if (vegetal && iVert.hoja.x > 0.5) {
        // fase 11 v8: los ejemplares de la biblioteca. Corteza mate y parda; la
        // hoja facetada (el pliegue coge la luz), +-12 % de valor y +-2 % de tono
        // por hoja, mas oscura dentro de la copa y mas clara arriba
        vec3 nf = normalize(cross(dFdx(iVert.wPos), dFdy(iVert.wPos)));
        if (dot(nf, v) < 0.0)
            nf = -nf;
        if (iVert.hoja.x < 1.5) {
            // motor v97: cada arbol, con su corteza (el abedul, blanca con lenticelas)
            float fibra = ruido(vec3(q.x * 3.0, q.y * 0.35, q.z * 3.0));
            int ct = int(clamp(iVert.hoja.y, 0.0, 1.0) * 4.0 + 0.5);
            base = mix(CORTEZA[ct], base, ct == 3 ? 0.45 : 0.15) * mix(0.75, 1.1, fibra);
            if (ct == 2)
                base *= 1.0 - 0.6 * step(0.74, ruido(vec3(iVert.oPos.x * 30.0, iVert.oPos.y * 90.0, iVert.oPos.z * 30.0)));
            rug = 1.0;
            expo = 8.0;
            ks = 0.02;
            wrap = 0.2;
        } else if (iVert.hoja.x > 3.95) {
            // motor v97: flores y frutos, con su color (no el verde de la instancia)
            base = FLOR[int(clamp(fract(iVert.hoja.x) * 10.0, 0.0, 5.0))]
                   * (0.88 + 0.24 * hash13(vec3(float(iVert.inst) * 0.61, floor(iVert.oPos * 40.0).xy)));
            n = normalize(mix(n, nf, 0.5));
            expo = 20.0;
            ks = 0.08;
            wrap = 0.6;
        } else {
            float var = fract(iVert.hoja.x);
            float prof = clamp(iVert.hoja.y, 0.0, 1.0);
            base *= (0.88 + 0.27 * var) * (1.0 - 0.38 * prof) * (0.90 + 0.22 * clamp(iVert.oPos.y, 0.0, 1.0));
            base = mix(base, base.gbr * vec3(1.0, 0.96, 1.0), 0.04 * (var - 0.45));
            // motor v97: mas paleta dentro de cada copa. El brote nuevo, claro y amarillo,
            // arriba y fuera; alguna hoja seca; el envés azulado en lo hondo
            base = mix(base, base * vec3(1.30, 1.18, 0.66), 0.55 * smoothstep(0.62, 0.9, var) * (1.0 - prof));
            base = mix(base, base * vec3(1.55, 0.95, 0.42), step(0.875, var) * step(var, 0.9) * 0.8);
            base = mix(base, base * vec3(0.78, 0.92, 1.06), 0.6 * prof * smoothstep(0.3, 0.0, var));
            n = normalize(mix(n, nf, 0.6));
            expo = mix(36.0, 8.0, rug);
            ks = mix(0.30, 0.02, rug);
            wrap = 0.5;
        }
        amb = 1.5;
    } else if (vegetal) {
        // vegetal: hojas en manchas anchas de dos verdes (nada de lineas finas);
        // las caras de lado (troncos, ramas, bordes de copa), mas pardas y oscuras;
        // cada planta con su matiz. Pulido: hoja cerosa; rugoso: musgo seco.
        float arriba = abs(dot(n, normalize(iVert.wPos)));
        float hoja = ruido(q * 0.6) * 0.6 + ruido(q * 1.7) * 0.4;
        float matiz = hash13(vec3(float(iVert.inst) * 0.37, 1.3, 2.7));
        vec3 hojas = base * mix(0.72, 1.28, hoja) * mix(vec3(0.92, 1.0, 1.06), vec3(1.10, 1.02, 0.84), matiz);
        float fibra = ruido(vec3(q.x * 3.0, q.y * 0.35, q.z * 3.0));
        vec3 corteza = base * vec3(0.80, 0.62, 0.44) * mix(0.62, 0.95, fibra);
        base = mix(corteza, hojas, smoothstep(0.30, 0.80, arriba));
        base *= 1.0 - 0.30 * rug * smoothstep(0.45, 0.80, poro);
        expo = mix(36.0, 8.0, rug);
        ks = mix(0.30, 0.02, rug);
        wrap = 0.5;
        amb = 1.6;
    } else if (edificio) {
        // fase 11 v10: la fachada la dibuja el shader con los datos de cada volumen.
        // alfa = rugosidad + 2 x ventanas + 10 x lenguaje
        float a = iVert.color.a;
        float lg = floor(a / 10.0 + 0.0001);
        a -= 10.0 * lg;
        nivelv = floor(a * 0.5 + 0.0001);
        rug = clamp(a - 2.0 * nivelv, 0.02, 1.0);
        luces = min(1.0, nivelv * 0.25);
        int leng = int(clamp(lg, 0.0, 6.0));
        bool industria = leng >= 3 && leng <= 5;    // fase 11 v11: la industria (3 + epoca)
        bool mal = leng == 6;           // comun v87 (fase 39): la especie del mal
        // r: el tinte de la nota (secuenciador + intensidad); g: lo visible (x 1000) y lo
        // terminado (fraccion); b: el modo de obra (1 esqueleto, 2 bloque gris) + sombra
        float sq = floor(iVert.color.r + 0.0001);
        float tin = sq > 0.5 ? clamp(fract(iVert.color.r) / 0.99, 0.0, 1.0) : 0.0;
        vec3 tinCol = sq > 1.5 ? uSeq2.rgb : uSeq1.rgb;
        float vis = floor(iVert.color.g + 0.0001) / 1000.0;
        float fin = fract(iVert.color.g);
        fin = fin > 0.998 ? 1.0 : fin;
        float modo = floor(iVert.color.b + 0.0001);
        float sombraE = clamp(fract(iVert.color.b) / 0.9, 0.0, 1.0);
        float yrel = iVert.oPos.y;
        if (vis > 0.0005 && yrel > vis + 0.002)
            discard;                    // la torre autoconstruida crece por corte
        // uv: 10 + 8 x fachada + materia + 0,95 x hueco | alto de planta | 4 x semilla + vano
        float code = iVert.hoja.x - 10.0;
        float fs = floor(code + 0.0001);
        float hueco = clamp(fract(code) / 0.95, 0.0, 1.0);
        float fach = floor(fs / 8.0 + 0.0001);
        int slot = int(fs - fach * 8.0 + 0.5);
        float hm = iVert.hoja.y;
        float sem = floor(iVert.hoja.z / 4.0 + 0.0001);
        float vm = max(0.05, iVert.hoja.z - 4.0 * sem);
        base = paleta(leng, slot) * (0.92 + 0.16 * hash13(vec3(float(iVert.inst) * 0.37, sem, 3.1)));
        bool cubierta = abs(iVert.bNorm.y) > 0.5;
        bool enObra = yrel > fin + 0.0005;
        float hp = max(1e-4, uCiudad.x * max(0.2, abs(hm)));
        float vano = max(1e-4, uCiudad.y * vm);
        vec3 bp = iVert.bPos;
        vec2 tg = normalize(vec2(-iVert.bNorm.z, iVert.bNorm.x) + vec2(1e-5, 0.0));
        float u = dot(bp.xz, tg);
        float fx = u / vano;
        float fy = bp.y / hp;
        vec2 g = vec2(fract(fx), fract(fy));
        vec2 cel = vec2(floor(fx), floor(fy));
        float h1 = hash13(vec3(cel, sem + float(iVert.inst) * 0.113));
        float h2 = hash13(vec3(cel.yx + 7.1, sem + 1.7));
        if (fach > 7.5 && fach < 8.5) {
            // industria: la colada incandescente (la saturacion del modular la aviva)
            emis += vec3(1.0, 0.45, 0.08) * (0.9 + 0.8 * uGlitch.x) * (0.75 + 0.25 * ruido(bp * 40.0));
            base *= 0.3;
        } else if (enObra && modo > 0.5 && modo < 1.5) {
            // esqueleto: forjados y pilares sin fachada; el resto, hueco
            float forjado = step(0.84, g.y);
            float pilar = step(fract(fx * 0.5), 0.1);
            if (cubierta || forjado + pilar < 0.5)
                discard;
            base = vec3(0.60, 0.59, 0.56);
            rug = 0.9;
        } else if (enObra && modo > 1.5) {
            // la planta nueva de la informal: bloque gris sin revocar, huecos sin carpinteria
            float junta = step(0.9, fract(fy * 5.0)) + step(0.95, fract(fx * 3.0 + 0.5 * step(0.5, fract(fy * 2.5))));
            base = vec3(0.56, 0.56, 0.54) * (1.0 - 0.18 * min(1.0, junta));
            rug = 0.95;
            if (!cubierta) {
                float ven = step(0.25, g.x) * step(g.x, 0.25 + 0.5 * hueco) * step(0.3, g.y) * step(g.y, 0.75)
                    * step(0.45, h1);
                base = mix(base, vec3(0.05), ven);
            }
        } else if (fach > 14.5 && fach < 16.5) {
            // comun v89 (motor v120): el campo de futbol, cesped segado a franjas; el
            // potrero, tierra batida con calvas. Las lineas y las porterias son remates
            if (cubierta) {
                float franja = step(0.5, fract(bp.x / max(1e-4, 1.6 * vano)));
                if (fach < 15.5)
                    base = mix(vec3(0.17, 0.43, 0.15), vec3(0.23, 0.53, 0.19), franja) * (0.92 + 0.16 * ruido(bp * 90.0));
                else
                    base = mix(vec3(0.52, 0.38, 0.24), vec3(0.62, 0.48, 0.32), ruido(bp * 35.0) * 0.6
                               + ruido(bp * 140.0) * 0.4);
            } else {
                base = vec3(0.33, 0.32, 0.30);
            }
            rug = 0.95;
        } else if (fach > 16.5 && fach < 17.5) {
            // comun v89 (motor v120): la grada: filas de asientos de dos colores (los del
            // club: la semilla) y los vomitorios oscuros; arriba, hormigon
            if (cubierta) {
                base = vec3(0.50, 0.50, 0.48);
            } else {
                float fila = fract(bp.y / max(1e-4, 0.34 * hp));
                vec3 c1 = h2 < 0.33 ? vec3(0.75, 0.12, 0.12) : (h2 < 0.66 ? vec3(0.12, 0.30, 0.70) : vec3(0.90, 0.75, 0.15));
                vec3 asiento = mix(c1, vec3(0.92, 0.92, 0.90), step(0.5, fract(fx * 0.5 + 0.25 * floor(fy))));
                base = mix(vec3(0.45, 0.45, 0.43), asiento, step(0.35, fila));
                float vomi = step(0.44, g.x) * step(g.x, 0.56) * step(0.5, fract(fy * 0.5));
                base = mix(base, vec3(0.04), vomi);
                emis += asiento * 0.06 * uVentanas.x * step(0.35, fila);
            }
            rug = 0.8;
        } else if (cubierta) {
            base *= 0.72;               // la cubierta (la losa de la azotea)
        } else if (mal && fach > 10.5) {
            // comun v87 (fase 39): el mal. Cuerpos casi negros; el neon rosa solo con la
            // obra terminada y encendida (las ventanas: 4 encendido, 0 apagado); la nota lo aviva
            vec3 rosa = vec3(1.0, 0.16, 0.55);
            float neon = luces * (0.88 + 0.12 * sin(uGlitch.y * 3.0 + float(iVert.inst) * 1.3));
            float pb = 1.0 - step(hp, bp.y);                    // la planta baja
            if (fach < 11.5) {
                // neon: escaparate rosa en la planta baja y una linea de neon en cada forjado
                float esc = pb * step(0.08, g.x) * step(g.x, 0.92) * step(0.12, g.y) * step(g.y, 0.80)
                    * step(0.05, hueco);
                float linea = (1.0 - pb) * step(0.88, g.y) * step(g.y, 0.95);
                float ven = (1.0 - pb) * step(0.30, g.x) * step(g.x, 0.30 + 0.4 * hueco) * step(0.3, g.y)
                    * step(g.y, 0.7) * step(0.5, h1);
                base = mix(base, vec3(0.03, 0.02, 0.03), max(esc, ven));
                base = mix(base, rosa * 0.45, linea);
                emis += rosa * neon * (1.1 * esc + 1.6 * linea + 0.7 * ven);
            } else if (fach < 12.5) {
                // torre de neon: reticula de ventanas, unas rosas y otras blancas
                float ven = step(0.22, g.x) * step(g.x, 0.78) * step(0.2, g.y) * step(g.y, 0.8);
                float lit = step(1.0 - hueco, h1);
                vec3 lc = h2 < 0.5 ? rosa : vec3(1.0, 0.86, 0.93);
                base = mix(base, vec3(0.035), ven);
                base = mix(base, base * 0.6, step(0.92, g.y));
                emis += ven * lit * lc * neon * 0.95;
            } else if (fach < 13.5) {
                // muro: paneles de hormigon con juntas, sin un hueco
                float junta = step(0.94, fract(fx * 0.5)) + 0.5 * step(0.95, g.y);
                base *= 1.0 - 0.25 * min(1.0, junta);
                rug = 0.95;
            } else {
                // barracon: chapa ondulada y una fila de ventanucos oscuros
                base *= 0.86 + 0.14 * sin(fx * 18.0);
                float ven = step(0.42, g.y) * step(g.y, 0.64) * step(0.32, g.x) * step(g.x, 0.6) * step(0.3, h1);
                base = mix(base, vec3(0.04), ven);
                rug = 0.9;
            }
            if (tin > 0.001)
                emis *= 1.0 + 1.5 * tin;
        } else if (fach > 8.5 && fach < 9.5) {
            // industria: chimenea con bandas (rojo y blanco, o anillos de ladrillo)
            float banda = step(0.5, fract(bp.y / max(1e-4, 2.5 * uCiudad.x)));
            base = mix(base, leng == 3 ? base * 0.75 : vec3(0.92, 0.91, 0.89), banda * step(0.6, yrel));
        } else if (fach > 9.5 && fach < 10.5) {
            // industria: celosia (castilletes, bastidores): rombos huecos entre perfiles;
            // fase 39: tambien la malla de las vallas del mal
            vec2 cg = vec2(fract((u + bp.y) / max(1e-4, 0.6 * vano)), fract((u - bp.y) / max(1e-4, 0.6 * vano)));
            float perfil = 1.0 - step(0.16, min(min(cg.x, 1.0 - cg.x), min(cg.y, 1.0 - cg.y)));
            if (perfil < 0.5)
                discard;
        } else if (fach > 0.5) {
            // la fachada: bandas de forjado (cuentan las plantas) y huecos
            float banda = step(0.88, g.y);
            float ven = 0.0;
            float lit = 0.0;
            vec3 luzCol = industria ? vec3(1.0, 0.55, 0.15)     // industria: vapor de sodio naranja
                                    : vec3(1.0, 0.88, 0.70);    // planificada: blanco calido en reticula
            bool zocalo = (fach > 3.5 && fach < 4.5) || (hm < 0.0 && bp.y < 1.6 * uCiudad.x);
            vec2 lc = vec2(dot(iVert.oPos.xz, tg), iVert.oPos.y);
            if (fach > 1.5 && fach < 2.5) {
                // informal: huecos irregulares, de tamanos distintos, luz ambar
                float w0 = 0.12 + 0.2 * h2;
                float w1 = w0 + (0.25 + 0.35 * hueco) * (0.6 + 0.6 * h1);
                ven = step(w0, g.x) * step(g.x, min(0.92, w1)) * step(0.22 + 0.12 * h2, g.y) * step(g.y, 0.78)
                    * step(0.3, h1);
                luzCol = vec3(1.0, 0.62, 0.25);
                banda *= 0.5;
            } else if (zocalo) {
                ven = step(0.06, g.x) * step(g.x, 0.94) * step(0.12, g.y) * step(g.y, 0.82);
                lit = 0.6;              // el zocalo comercial, iluminado
                luzCol = vec3(1.0, 0.80, 0.55);
            } else if (fach > 4.5 && fach < 5.5) {
                // capsula: una ventana redonda por cara (Nakagin)
                ven = 1.0 - step(0.26, length(vec2(lc.x, (lc.y - 0.5))));
                banda = 0.0;
            } else if (fach > 5.5 && fach < 6.5) {
                // loggias (Unite): el hueco hondo con un panel de color al lado
                ven = step(0.1, g.x) * step(g.x, 0.9) * step(0.08, g.y) * step(g.y, 0.86);
                float panel = step(0.1, g.x) * step(g.x, 0.3) * ven;
                vec3 poli = h1 < 0.33 ? vec3(0.75, 0.18, 0.12) : (h1 < 0.66 ? vec3(0.90, 0.72, 0.20)
                                                                             : vec3(0.30, 0.55, 0.25));
                base = mix(base, poli, panel);
                ven *= 1.0 - panel;
            } else if (fach > 6.5) {
                // la nave de dientes de sierra: ventana corrida alta
                ven = step(0.58, g.y) * step(g.y, 0.84) * step(0.04, g.x) * step(g.x, 0.96);
            } else if (fach > 2.5 && fach < 3.5) {
                // la corona del rascacielos: luz propia
                ven = step(0.18, g.x) * step(g.x, 0.82) * step(0.12, g.y) * step(g.y, 0.88);
                emis += vec3(1.0, 0.86, 0.60) * (0.30 + 0.40 * max(uVentanas.x, 0.5)) * (0.35 + 0.65 * ven);
            } else {
                // reticula planificada, por lenguaje: frio ventanas pequenas y hondas;
                // templado muro cortina de vidrio; calido celosia o parasol blanco
                float h = hueco * (leng == 0 ? 0.62 : (leng == 1 ? 1.3 : 1.0));
                float m0 = 0.5 - 0.5 * min(0.94, 0.3 + 0.6 * h);
                ven = step(m0, g.x) * step(g.x, 1.0 - m0) * step(0.18, g.y) * step(g.y, 0.80);
                if (leng == 0) {
                    float marco = step(m0 - 0.07, g.x) * step(g.x, 1.07 - m0) * step(0.11, g.y) * step(g.y, 0.87);
                    base = mix(base, base * 0.5, marco * (1.0 - ven));
                } else if (leng == 1) {
                    rug *= 0.35;
                } else {
                    float lama = step(0.55, fract(fx * 7.0));
                    base = mix(base, vec3(0.93, 0.92, 0.89), lama * ven);
                    ven *= 1.0 - lama;
                }
            }
            vec3 vidrio = (leng == 1 && fach < 1.5) ? vec3(0.06, 0.07, 0.08) : vec3(0.04, 0.04, 0.05);
            base = mix(base, base * 0.75, banda * (1.0 - step(1.5, fach)));
            base = mix(base, vidrio, ven);
            // las luces: las de la estacion (que ventanas, la semilla; el parpadeo, fase 17)
            // y el tinte de la nota: todas las del edificio a la vez, del color de su SEQ
            float enc = max(step(h1, luces - 0.001) * uVentanas.x, lit);
            vec3 lcol = luzCol;
            if (tin > 0.001) {
                enc = max(enc, tin);
                lcol = mix(luzCol, tinCol, 0.85);
            }
            emis += ven * enc * lcol * (0.9 + 0.3 * tin);
        }
        base *= 1.0 - 0.5 * sombraE;    // bajo el marco, en sombra
        emis *= 1.0 - 0.3 * sombraE;
        expo = mix(90.0, 6.0, rug);
        ks = mix(0.9, 0.03, rug);
    } else if (plastico) {
        // fase 25: plastico (las inclusiones del plastiglomerado): color saturado y
        // liso, sin poros; la luz lo envuelve (dispersion subsuperficial leve)
        rug = clamp(rug, 0.10, 0.20);
        expo = mix(120.0, 6.0, rug);
        ks = mix(1.2, 0.03, rug);
        wrap = 0.35;
        amb = 1.3;
        sombra = 0.0;
    } else if (malo) {
        // fase 33: el mal, casi negro y de croma baja, con un brillo propio debil que
        // late despacio (provisional: se sustituye con la imagineria)
        parte = nivelv;
        float lat = 0.5 + 0.5 * sin(uGlitch.y * 2.1 + float(iVert.inst) * 1.7);
        base *= 0.85 + 0.30 * ruido(iVert.pPos * 60.0);
        emis = base * (parte > 2.5 ? 0.0 : (0.6 + 0.6 * lat)) + vec3(0.018, 0.010, 0.022) * lat;
        if (parte > 1.5 && parte < 2.5)
            emis = base * 1.4;                  // los ojos
        rug = parte > 2.5 ? 0.9 : clamp(rug, 0.3, 0.8);
        expo = mix(120.0, 6.0, rug);
        ks = mix(0.6, 0.03, rug);
        sombra = 0.0;
    } else if (vidrio) {
        // fase 29: la fulgurita. El alfa trae rugosidad + 2 x parte
        parte = nivelv;
        if (parte < 0.5) {
            // la pared exterior: arena fundida, granulada y mate
            base *= 0.70 + 0.55 * ruido(iVert.pPos * 110.0);
            rug = 0.9;
        } else if (parte < 1.5) {
            rug = clamp(rug, 0.05, 0.10);       // el interior vitreo
        } else {
            rug = 0.10;                         // el nucleo
        }
        expo = mix(120.0, 6.0, rug);
        ks = mix(1.2, 0.03, rug);
        sombra = 0.0;
    } else {
        if (estrato && uTierra.x > 0.001 && iVert.hrel > 0.0 && length(iVert.pPos) > iVert.hrel + 0.004)
            discard;                    // la tapa plana, recortada a la esfera del suelo de su celda
        if (estrato && uTierra.x > 0.001) {
            // motor v100: las conchas, capas de tierra. El color de su generacion se queda en
            // un matiz sobre pardos de tierra (la cicatriz, de color vivo, no se toca); laminas
            // finas de sedimento por el radio, onduladas, grano y cantos
            float sat = (max(base.r, max(base.g, base.b)) - min(base.r, min(base.g, base.b)))
                        / max(1e-4, max(base.r, max(base.g, base.b)));
            float tt = clamp(uTierra.x, 0.0, 1.0) * (1.0 - smoothstep(0.62, 0.85, sat));
            float lum = dot(base, vec3(0.30, 0.59, 0.11));
            vec3 tierraC = mix(vec3(0.30, 0.21, 0.14), vec3(0.72, 0.59, 0.42), smoothstep(0.02, 0.40, lum));
            base = mix(base, mix(tierraC, base, 0.25), tt);
            float rr = length(iVert.pPos) * 26.0 + 1.6 * ruido(iVert.pPos * 0.8);
            float lamina = ruido(vec3(rr, 3.1, 7.7)) * 0.6 + ruido(vec3(rr * 3.7, 1.3, 2.9)) * 0.4;
            base *= mix(1.0, 0.70 + 0.55 * lamina, tt);
            float canto = step(0.94, ruido(iVert.pPos * 23.0));
            base = mix(base, base * 1.3 + vec3(0.03), canto * tt * 0.6);
            rug = mix(rug, 0.95, tt);
            expo = mix(120.0, 6.0, rug);
            ks = mix(1.2, 0.03, rug);
        }
        // poros: lo rugoso se mancha (pomez, hormigon); lo pulido queda limpio
        base *= 1.0 - 0.45 * rug * smoothstep(0.35, 0.75, poro);
        if ((fam < 0.5 || estrato) && nivelv > 0.5) {
            // fase 27: estrato humano. Las inclusiones que sobrevivieron al mundo, horneadas
            // en su loseta: motas de la paleta humana en la cara y los flancos. El alfa trae
            // rugosidad + 2 x cobertura (en veinteavos); las motas van fijas al planeta
            vec3 g = iVert.pPos * 36.0;
            vec3 gid = floor(g);
            float h1 = hash13(gid + vec3(0.37, 1.91, 2.53));
            float h2 = hash13(gid.zxy + vec3(3.7, 1.3, 9.1));
            vec3 des = 0.18 * (vec3(h2, fract(h2 * 7.3), fract(h2 * 13.1)) - 0.5);
            float mota = step(h1, nivelv / 20.0) * (1.0 - smoothstep(0.30, 0.42, length(fract(g) - 0.5 + des)));
            if (mota > 0.0) {
                base = mix(base, HUMANA[int(floor(fract(h2 * 5.7) * 8.0))], mota);
                rug = mix(rug, 0.15, mota);
                expo = mix(120.0, 6.0, rug);
                ks = mix(1.2, 0.03, rug);
                humano = mota;
            }
        }
    }
    vec3 spec = vec3(0.0);
    vec3 dif = base * uAmbiente.rgb * amb;
    dif += luz(uLuz0.xyz, uLuz0Col.rgb, iVert.wPos, n, v, base, expo, ks, wrap, spec);
    dif += luz(uLuz1.xyz, uLuz1Col.rgb, iVert.wPos, n, v, base, expo, ks, wrap, spec);
    dif += luz(uLuz2.xyz, uLuz2Col.rgb, iVert.wPos, n, v, base, expo, ks, wrap, spec);
    if (sombra > 0.001 && (fam < 1.5 || fam > 2.5)) {
        // relieve sombreado suizo: una luz rasante fija respecto a la camara (de
        // arriba a la izquierda), para que crestas y valles se lean aunque gire el globo
        mat4 ci = uTDMats[iVert.camIndex].camInverse;
        vec3 lr = normalize(-ci[0].xyz * 0.75 + ci[1].xyz * 0.85 + ci[2].xyz * 0.35);
        dif *= mix(1.0, 0.45 + 0.85 * max(dot(n, lr), 0.0), sombra);
    }
    float fres = pow(1.0 - max(dot(n, v), 0.0), 5.0);
    vec3 col = dif + spec;
    if (agua) {
        // agua: el azul se lee tambien en la cara de sombra (emisivo) y brilla en el
        // borde y con la luz (comun v35: mas vivo)
        col += base * uAgua.x + fres * vec3(0.25, 0.35, 0.45) + spec * 0.5;
    } else if (vegetal && iVert.hoja.x > 1.5 && iVert.hoja.x < 3.95) {
        // fase 11 v8: a contraluz el borde de la copa se vuelve traslucido y calido
        // (amarillo verdoso, Traslucidez); dentro de la copa, no
        vec3 l0 = normalize(uLuz0.xyz - iVert.wPos);
        float tras = pow(max(dot(-l0, v), 0.0), 3.0) * (1.0 - clamp(iVert.hoja.y, 0.0, 1.0));
        col += uHojas.x * tras * vec3(0.78, 0.92, 0.30) * uLuz0Col.rgb * 0.9 + fres * vec3(0.05, 0.08, 0.05);
    } else if (vegetal) {
        // a contraluz la copa deja pasar la luz: brillo verde, sin reflejo de vidrio
        vec3 l0 = normalize(uLuz0.xyz - iVert.wPos);
        float tras = pow(max(dot(-l0, v), 0.0), 3.0) * (1.0 - 0.5 * rug);
        col += tras * base * uLuz0Col.rgb * 0.35 + fres * vec3(0.05, 0.08, 0.05);
    } else if (edificio) {
        // fase 11 v10: las ventanas y las coronas, emisivas; reflejo de borde del vidrio
        col += emis + fres * (1.0 - rug) * vec3(0.20, 0.21, 0.22);
    } else if (fam > 1.5 && fam < 2.5) {
        // ciudad: vidrio negro con reflejo de borde; ventanas ambar (fase 17): de
        // cada edificio se encienden tantas como diga su nivel (1 de 4 ... todas)
        col += fres * (1.0 - rug) * vec3(0.25, 0.28, 0.32);
        vec2 wv = vec2(iVert.oPos.y * 10.0, (iVert.oPos.x + iVert.oPos.z) * 7.0);
        vec2 w = fract(wv);
        float ventana = step(0.3, w.x) * step(w.x, 0.8) * step(0.25, w.y) * step(w.y, 0.75);
        float cual = hash13(vec3(floor(wv), float(iVert.inst) * 0.731));
        float lado = 1.0 - abs(dot(n, normalize(iVert.wPos)));
        col += ventana * step(0.5, lado) * uVentanas.x * step(cual, luces - 0.001) * vec3(1.0, 0.62, 0.25);
    } else if (plastico) {
        // fase 25: a contraluz el plastico se aclara (como la traslucidez de las hojas)
        // y el borde brilla con su propio color
        vec3 l0 = normalize(uLuz0.xyz - iVert.wPos);
        float tras = pow(max(dot(-l0, v), 0.0), 2.0);
        col += 0.30 * tras * base * uLuz0Col.rgb + fres * 0.25 * (base + vec3(0.2));
    } else if (malo) {
        col += emis + fres * 0.10 * (base + vec3(0.04, 0.02, 0.05));
    } else if (vidrio) {
        // fase 29: el nucleo emite el color de su escision (paleta humana, nunca cian);
        // el vidrio deja pasar esa luz y brilla en el borde; la pared, mate
        if (parte > 1.5)
            col = base * 1.6 + fres * vec3(0.30);
        else if (parte > 0.5)
            col = col * 0.35 + base * 0.45 + fres * (base + vec3(0.35)) + spec * 0.8;
    } else if (!tierra) {
        // mineral: la obsidiana pulida tiene un reflejo de borde frio
        col += fres * (1.0 - rug) * vec3(0.20, 0.22, 0.26);
    } else {
        // motor v97: la lava emite; el mar se lee tambien en la cara de sombra y brilla en el borde
        col += emis + (mar ? fres * vec3(0.20, 0.30, 0.38) + spec * 0.5 : vec3(0.0));
    }
    if (uBorde.x > 0.001 && !agua && (fam < 2.5 || tierra || estrato)) {
        // fase 11 v5: el tinte del secuenciador y de los pads, al borde (fresnel);
        // comun v92: tambien la ciudad y la industria (fam 2), en todos los temas
        vec3 d = normalize(iVert.pPos);
        vec3 tin = foco(uTinte0, uTinteCol0, d) + foco(uTinte1, uTinteCol1, d) + foco(uTinte2, uTinteCol2, d);
        // motor v100: el suelo de la celda que suena se enciende entero, no solo su borde
        float borde = (tierra ? 0.55 : 0.15) + (tierra ? 0.45 : 0.85) * pow(1.0 - max(dot(n, v), 0.0), 2.0);
        col += uBorde.x * borde * tin;
    }
    if (uNoche.x > 0.001) {
        // fase 28: la noche de enterramiento apaga todo; solo emiten las inclusiones
        // supervivientes recien horneadas (las motas de la concha nueva)
        col *= 1.0 - uNoche.x;
        col += uNoche.x * reciente * humano * base * 1.3;
        if (vidrio && parte > 0.5)      // fase 29: las paredes de las escisiones brillan en la noche
            col += uNoche.x * base * (parte > 1.5 ? 1.6 : 0.7);
    }
    // fase 19: saturacion del modular -> fracturas y glitch en los materiales
    float gl = uGlitch.x;
    if (gl > 0.001) {
        float veta = abs(ruido(q * 0.9 + vec3(3.1)) - 0.5);
        float grieta = 1.0 - smoothstep(0.0, 0.012 + 0.03 * gl, veta);
        col *= 1.0 - 0.85 * grieta * gl;
        float bloque = hash13(vec3(floor(gl_FragCoord.xy / vec2(48.0, 6.0)), floor(uGlitch.y * 12.0)));
        if (bloque < 0.18 * gl)
            col = col.gbr * 1.4 + vec3(0.04, 0.0, 0.06);
    }
    // fase 19: espacialidad del modular -> niebla de distancia
    if (uNiebla.x > 0.001) {
        float dist = length(cam - iVert.wPos);
        float f = uNiebla.x * smoothstep(uNiebla.y, max(uNiebla.y + 0.01, uNiebla.z), dist);
        col = mix(col, uNieblaCol.rgb * (1.0 - uNoche.x), f);
    }
    oFragColor[0] = TDOutputSwizzle(vec4(col, 1.0));
    for (int i = 1; i < TD_NUM_COLOR_BUFFERS; i++)
        oFragColor[i] = vec4(0.0);
}
"""


# -----------------------------------------------------------------------------
# INSTALAR EL MOTOR
# -----------------------------------------------------------------------------

def read_text(carpeta, name):
    path = carpeta.rstrip('/\\') + '/' + name
    try:
        with open(path, encoding='utf-8') as f:
            return f.read()
    except Exception:
        raise RuntimeError('No puedo leer %s. Los scripts de Estratos van en src/, '
                           'en la carpeta del .toe (Estratos.toe y Sala.toe).' % path)


ENCUADRE_DEF = 0.85


def add_encuadre(base):
    """El unico parametro del encuadre de la camara de globo (fase 10)."""
    return add_par(base, get_page(base, 'Fase10'), 'float', 'Encuadre',
                   'Alto del planeta en la pantalla (1 = de borde a borde)', ENCUADRE_DEF, 0.3, 1.0, clamp=True)


def camara_al_dia(base):
    """En un proyecto en la fase 10 o mas: el encuadre es un solo parametro,
    Encuadre (motor v36). Quita los dos de antes, Encuadremargen y
    Holguraaltura, que confundian."""
    if not has_par(base, 'Camsuave'):
        return False
    quitados = []
    for nm in ('Encuadremargen', 'Holguraaltura'):
        if has_par(base, nm):
            try:
                getattr(base.par, nm).destroy()
                quitados.append(nm)
            except Exception:
                pass
    nuevo = add_encuadre(base)
    # comun v110 (motor v163): la camara persigue al monstruo del mal desde que aparece
    pg = get_page(base, 'Fase10')
    if add_par(base, pg, 'toggle', 'Siguemal', 'La camara persigue al monstruo del mal', True):
        ok('camara: Siguemal (persigue al monstruo del mal desde que aparece; el planeta sigue girando igual)')
    add_par(base, pg, 'float', 'Siguemalmax', 'Grados que se aparta para perseguirlo', 90.0, 0.0, 180.0, clamp=True)
    # comun v111 (motor v167): en el juego, la camara no persigue: recentra al monstruo cuando se
    # pierde en la cara oscura y se queda quieta; la sala va con ella
    if add_par(base, pg, 'toggle', 'Recentra', 'Juego: la camara recentra al monstruo en la cara oscura', True):
        ok('camara: Recentra (en el juego, si el monstruo se pierde en la cara oscura, la camara lo centra y se '
           'queda quieta; la sala va con ella)')
    add_par(base, pg, 'float', 'Recentraang', 'Cara oscura: grados de longitud desde el centro', 70.0, 10.0, 180.0,
            clamp=True)
    add_par(base, pg, 'float', 'Recentraespera', 'Segundos en la cara oscura antes de recentrar', 1.5, 0.0, 10.0,
            clamp=True)
    add_par(base, pg, 'float', 'Recentracentro', 'Centrado: a menos de estos grados', 5.0, 0.5, 45.0, clamp=True)
    add_par(base, pg, 'float', 'Recentravel', 'Grados por segundo como mucho al recentrar', 45.0, 5.0, 180.0,
            clamp=True)
    # comun v116 (motor v178): con la sala en la pantalla, recentra cuando el monstruo llega al borde
    # del suelo (la cara visible), sin esperar; Recentraang solo vale con Mapeosala = latlon
    if add_par(base, pg, 'float', 'Recentraborde', 'Juego: recentra al llegar a este borde del suelo (fraccion)',
               0.12, 0.0, 0.5, clamp=True):
        ok('camara: Recentraborde 0,12 (con la sala en la pantalla, la camara recentra cuando el monstruo llega '
           'al borde del suelo y, centrado, se queda quieta)')
    renew_default(base, 'Recentraespera', 1.5, 0.0)
    _relabel(base, 'Recentra', 'Juego: la camara recentra al monstruo al llegar al borde')
    _relabel(base, 'Recentraang', 'Cara oscura (Mapeosala latlon): grados de longitud')
    _relabel(base, 'Recentraespera', 'Segundos en el borde antes de recentrar')
    if nuevo or quitados:
        ok('camara: Encuadre (alto del planeta en la pantalla, %s)%s'
           % (str(ENCUADRE_DEF).replace('.', ','),
              '; quitados %s' % ' y '.join(quitados) if quitados else ''))
    return True


# --- calibracion de la vista (comun v29, motor v37) ---------------------------
# Los mundos duraban 8 compases (16 s a 120 BPM) y el radio crecia sin tope:
# a los 20 minutos el planeta media 7 veces el nucleo y las formaciones eran
# motas. Ciclomin 16 y Compasesquietos 3 alargan las eras; Cortezamax compacta
# las conchas viejas y Grosormax 1,5 acota la concha de un mundo largo.

CORTEZA_DEF = 4.0
CALIBRACION = [('Ciclomin', 8, 16), ('Compasesquietos', 2, 3), ('Grosormax', 2.0, 1.5)]


def add_corteza(base):
    """Fase 8: la corteza se compacta (motor v37)."""
    return add_par(base, get_page(base, 'Fase8'), 'float', 'Cortezamax',
                   'Corteza maxima: compacta las conchas viejas (0: el radio es el tiempo)',
                   CORTEZA_DEF, 0.0, 12.0)


# --- la pagina Fase3, mas corta (comun v38, motor v58) ------------------------
# Seis parametros menos: Growstep lo calcula el motor (escalones iguales de
# la semilla al limite), Gatemode es Gatemax 1, Rotextra es Balanceo 0 y la
# luz de las conchas es un solo parametro, Luzconchas: su intensidad (0
# apaga, 1 = pulso 0,35 y reposo 0,10); el alcance queda fijo en 4 losetas.

GATEMAX_LABEL = 'Gate ligado: crecimiento max. (x; 1 = el gate no cuenta)'
BALANCEO_LABEL = 'Balanceo del eje en grados (0 = apagado)'


def _relabel(base, name, label):
    try:
        p = getattr(base.par, name, None)
        if p is not None and p.label != label:
            p.label = label
    except Exception:
        pass


# --- la pagina Fase4, mas corta (comun v39, motor v59) ------------------------
# De 8 parametros a 4: Umbralfusion, Umbralcorona y Umbralcumbre salen de
# Umbralram y Pasoumbral (cada estado, Pasoumbral ocupaciones despues del
# anterior: 5, 7, 9, 11); Tamsatelite y Limsatelite son un solo Satelite
# (tamano y altura maxima, x la formacion madre); Vecina queda en
# velocidad + ocupacion (con velocidad sola, el BeatStep a velocidad fija
# desbordaba siempre hacia el mismo lado).

PASO_UMBRAL_DEF = 2
FASE4_PARS = ('Umbralram', 'Pasoumbral', 'Tramoscumbre', 'Satelite')


def add_fase4_pars(base, page):
    add_par(base, page, 'int', 'Umbralram', 'Ramificacion desde (ocupacion)', 5, 2, 12, clamp=True)
    add_par(base, page, 'int', 'Pasoumbral',
            'Ocupaciones entre ramificacion, fusion, corona y cumbre', PASO_UMBRAL_DEF, 1, 8,
            clamp=True)
    add_par(base, page, 'int', 'Tramoscumbre', 'Tramos de cumbre (25 % cada uno)', 4, 0, 12,
            clamp=True)
    add_par(base, page, 'float', 'Satelite', 'Satelite: tamano y altura max. (x la madre)',
            0.6, 0.2, 1.0)


def fase4_al_dia(base):
    """Pasa un proyecto anterior a la fase 4 v8 a los 4 parametros nuevos,
    conservando lo que hacian: Pasoumbral, el paso medio de Umbralram a
    Umbralcumbre; Satelite, la media de Tamsatelite y Limsatelite."""
    viejos = [nm for nm in ('Umbralfusion', 'Umbralcorona', 'Umbralcumbre', 'Tamsatelite',
                            'Limsatelite', 'Vecina') if has_par(base, nm)]
    if not viejos:
        return False
    def val(nm, d):
        try:
            return float(getattr(base.par, nm).eval()) if has_par(base, nm) else d
        except Exception:
            return d
    ram = int(val('Umbralram', 5))
    umbrales = [int(val(nm, 0)) for nm in ('Umbralfusion', 'Umbralcorona', 'Umbralcumbre')]
    if has_par(base, 'Umbralcumbre'):
        paso = max(1, min(8, int(round((umbrales[2] - ram) / 3.0))))
    elif has_par(base, 'Umbralfusion'):
        paso = max(1, min(8, umbrales[0] - ram))
    else:
        paso = PASO_UMBRAL_DEF
    sat = [val(nm, None) for nm in ('Tamsatelite', 'Limsatelite')]
    sat = [v for v in sat if v is not None]
    sat_v = round(sum(sat) / len(sat), 3) if sat else 0.6
    nuevos = not has_par(base, 'Pasoumbral')
    add_fase4_pars(base, get_page(base, 'Fase4'))
    if nuevos:
        base.par.Pasoumbral = paso
        base.par.Satelite = sat_v
    antes = ', '.join('%s %s' % (nm, str(round(val(nm, 0), 2)).replace('.', ','))
                      for nm in ('Umbralfusion', 'Umbralcorona', 'Umbralcumbre',
                                 'Tamsatelite', 'Limsatelite') if has_par(base, nm))
    for nm in viejos:
        remove_par(base, nm)
    ok('parametros de la fase 4: %s -> Pasoumbral %d (%s), Satelite %s; quitados %s'
       % (antes or 'sin umbrales', int(base.par.Pasoumbral.eval()),
          ', '.join(str(ram + k * int(base.par.Pasoumbral.eval())) for k in range(4)),
          str(round(float(base.par.Satelite.eval()), 2)).replace('.', ','), ', '.join(viejos)))
    distintos = [u - ram - (k + 1) * paso for k, u in enumerate(umbrales) if u]
    if any(distintos):
        info('los umbrales no iban a paso fijo (%d, %s): ahora %s'
             % (ram, ', '.join(str(u) for u in umbrales if u),
                ', '.join(str(ram + k * paso) for k in range(4))))
    if len(set(sat)) > 1:
        info('Tamsatelite y Limsatelite eran distintos (%s): Satelite es su media'
             % ' y '.join(str(round(v, 2)).replace('.', ',') for v in sat))
    return True


# --- la pagina Fase6, mas corta (comun v40, motor v60) ------------------------
# De 12 parametros a 9: las negras por compas son las de la linea de tiempo
# (Signature, las mismas con las que gira el planeta); Giromin 1 apaga el
# giro vivo (antes Girovivo); la memoria del territorio queda en 8 compases.

GIROMIN_LABEL = 'Factor de giro minimo (1 = el giro no se frena)'


def fase6_al_dia(base):
    """Quita Negrasporcompas, Girovivo y Compasesterritorio de un proyecto
    anterior a la fase 6 v6. Girovivo apagado da Giromin 1."""
    quitados = []
    if has_par(base, 'Girovivo'):
        try:
            if not bool(base.par.Girovivo.eval()) and has_par(base, 'Giromin'):
                base.par.Giromin = 1.0
        except Exception:
            pass
        if remove_par(base, 'Girovivo'):
            quitados.append('Girovivo (ahora Giromin 1)')
    if has_par(base, 'Negrasporcompas'):
        try:
            viejo = int(base.par.Negrasporcompas.eval())
            linea = int(base.op('ritmo').module.beats_per_bar())
            if viejo != linea:
                info('Negrasporcompas era %d y la linea de tiempo tiene %d negras por compas: '
                     'el ciclo cuenta ahora %d (cambia Signature en la linea de tiempo si no es '
                     'lo que quieres)' % (viejo, linea, linea))
        except Exception:
            pass
        if remove_par(base, 'Negrasporcompas'):
            quitados.append('Negrasporcompas (las de la linea de tiempo)')
    if has_par(base, 'Compasesterritorio'):
        try:
            if int(base.par.Compasesterritorio.eval()) != 8:
                info('Compasesterritorio era %d: el territorio recuerda ahora 8 compases'
                     % int(base.par.Compasesterritorio.eval()))
        except Exception:
            pass
        if remove_par(base, 'Compasesterritorio'):
            quitados.append('Compasesterritorio (8 compases)')
    _relabel(base, 'Giromin', GIROMIN_LABEL)
    if quitados:
        ok('parametros de la fase 6: quitados %s' % ', '.join(quitados))


# --- la pagina Fase7, mas corta (comun v41, motor v61) ------------------------
# De 18 parametros a 12. Cada interruptor es su intensidad a 0: Luzdrum 0
# (antes Balizasdrum), Velref 0 (antes Erosionvel) y Pumpamt 0 (antes
# Pumpon). Multradio (2), Pumphold (0,04 s) y Pumpvelmin (0,6) quedan fijos.

FASE7_LABELS = dict(
    Luzdrum='Intensidad de la luz de la bateria (0 = apagada)',
    Velref='Velocidad a la que vale la tabla (0 = la velocidad no cuenta)',
    Pumpamt='Fuerza del pumping de bombo y toms (0 = sin pumping)')
FASE7_FIJOS = (('Multradio', 2.0, 'los radios se duplican por encima de Umbraldensidad'),
               ('Pumphold', 0.04, 'el pico sostenido, 0,04 s'),
               ('Pumpvelmin', 0.6, 'el pico de un golpe flojo, 0,6 del maximo'))


def fase7_al_dia(base):
    """Pasa un proyecto anterior a la fase 7 v16: los interruptores apagados
    ponen su intensidad a 0; los tres ajustes fijos avisan si los habias
    cambiado."""
    quitados = []
    for toggle, par, cero in (('Balizasdrum', 'Luzdrum', 0.0), ('Erosionvel', 'Velref', 0),
                              ('Pumpon', 'Pumpamt', 0.0)):
        if not has_par(base, toggle):
            continue
        try:
            if not bool(getattr(base.par, toggle).eval()) and has_par(base, par):
                if par == 'Velref':
                    base.par.Velref.min = base.par.Velref.normMin = 0
                setattr(base.par, par, cero)
        except Exception:
            pass
        if remove_par(base, toggle):
            quitados.append('%s (ahora %s 0)' % (toggle, par))
    for nm, defecto, que in FASE7_FIJOS:
        if not has_par(base, nm):
            continue
        try:
            v = float(getattr(base.par, nm).eval())
            if abs(v - defecto) > 1e-6:
                info('%s era %s: ahora fijo (%s)' % (nm, str(round(v, 3)).replace('.', ','), que))
        except Exception:
            pass
        if remove_par(base, nm):
            quitados.append(nm)
    if has_par(base, 'Velref'):           # 0 = la velocidad no cuenta
        try:
            base.par.Velref.min = base.par.Velref.normMin = 0
        except Exception:
            pass
    for nm, lb in FASE7_LABELS.items():
        _relabel(base, nm, lb)
    if quitados:
        ok('parametros de la fase 7: quitados %s' % ', '.join(quitados))


# --- la pagina Fase8, mas corta (comun v42, motor v62) ------------------------
# De 14 parametros a 11: Paletaalterna (0,06) y Contrasteocupada (0,04)
# quedan fijos, y el gris de la tapa es 0,8 x Paletaluz (antes Tapaluz,
# 0,28 = 0,8 x 0,35): Paletaluz aclara u oscurece todo el suelo a la vez.

FASE8_FIJOS = (('Paletaalterna', 0.06, 'diferencia de luminosidad entre conchas seguidas'),
               ('Contrasteocupada', 0.04, 'cuanto mas clara la loseta ocupada'),
               ('Tapaluz', 0.28, 'gris de la tapa: ahora 0,8 x Paletaluz'))
PALETALUZ_LABEL = 'Luminosidad de las conchas (la tapa, 0,8 x)'


def fase8_al_dia(base):
    """Quita Paletaalterna, Contrasteocupada y Tapaluz de un proyecto
    anterior a la fase 8 v13; avisa si los habias cambiado."""
    quitados = []
    for nm, defecto, que in FASE8_FIJOS:
        if not has_par(base, nm):
            continue
        try:
            v = float(getattr(base.par, nm).eval())
            if abs(v - defecto) > 1e-6:
                info('%s era %s: ahora fijo (%s)' % (nm, str(round(v, 3)).replace('.', ','), que))
        except Exception:
            pass
        if remove_par(base, nm):
            quitados.append(nm)
    _relabel(base, 'Paletaluz', PALETALUZ_LABEL)
    if quitados:
        ok('parametros de la fase 8: quitados %s' % ', '.join(quitados))


# --- la pagina Fase11, mas corta (comun v43, motor v63) -----------------------
# De 42 parametros a 35: siete ajustes finos de la geometria quedan fijos en
# su valor por defecto. Se quedan los de las escenas (fase 18), los de
# rendimiento (Ligero, Refrescopiel, Turnos, Cachearq, Impostores, Lodnat;
# comun v79, motor v101: Refrescopiel sustituye a Refresconat) y los que dan
# caracter al bosque, los pisos y los hibridos.

FASE11_FIJOS = (('Rebote', 0.2, 'rebote del nacimiento'),
                ('Maxcaosnat', 5, 'ocupacion maxima con juego del caos en la naturaleza'),
                ('Varangulo', 12.0, 'variacion del angulo de rama, en grados'),
                ('Cuantizar30', 0, 'angulos de rama libres (el modo de comparar a 30 grados)'),
                ('Inclinacion', 8.0, 'inclinacion de los arboles hacia la luz, en grados'),
                ('Densidadhoja', 6, 'hojas minimas por racimo'),
                ('Muroterraza', 0.25, 'parte del bancal que es muro'))


def fase11_al_dia(base):
    """Quita de un proyecto anterior a la fase 11 v9 los siete ajustes que
    quedan fijos; avisa si los habias cambiado."""
    quitados = []
    for nm, defecto, que in FASE11_FIJOS:
        if not has_par(base, nm):
            continue
        try:
            v = float(getattr(base.par, nm).eval())
            if abs(v - defecto) > 1e-6:
                info('%s era %s: ahora fijo en %s (%s)'
                     % (nm, str(round(v, 3)).replace('.', ','), str(defecto).replace('.', ','), que))
        except Exception:
            pass
        if remove_par(base, nm):
            quitados.append(nm)
    if quitados:
        ok('parametros de la fase 11: quitados %s (valores fijos)' % ', '.join(quitados))


# --- la pagina Fase13, mas corta (comun v44, motor v64) -----------------------
# De 14 parametros a 12: el ancho maximo de un rio (caudal) es 3,4 x Anchorio
# (antes Anchomaxrio, 0,34 = 3,4 x 0,10) y el relieve minimo de una fuente
# queda en 0,01 x el limite (antes Pendientemin). Grosorvia es solo de las
# carreteras: los rios tienen su ancho desde la fase 13 v2.

GROSORVIA_LABEL = 'Ancho de las carreteras'
ANCHORIO_LABEL = 'Ancho minimo de un rio (el maximo, 3,4 x)'


def fase13_al_dia(base):
    """Quita Anchomaxrio y Pendientemin de un proyecto anterior a la fase
    13 v6; avisa si los habias cambiado."""
    quitados = []
    try:
        if has_par(base, 'Anchomaxrio') and has_par(base, 'Anchorio'):
            mx, mn = float(base.par.Anchomaxrio.eval()), float(base.par.Anchorio.eval())
            if abs(mx - 3.4 * mn) > 1e-3:
                info('Anchomaxrio era %s: el rio mas caudaloso mide ahora 3,4 x Anchorio = %s'
                     % (str(round(mx, 3)).replace('.', ','), str(round(3.4 * mn, 3)).replace('.', ',')))
    except Exception:
        pass
    if remove_par(base, 'Anchomaxrio'):
        quitados.append('Anchomaxrio (3,4 x Anchorio)')
    try:
        if has_par(base, 'Pendientemin') and abs(float(base.par.Pendientemin.eval()) - 0.01) > 1e-6:
            info('Pendientemin era %s: ahora fijo en 0,01'
                 % str(round(float(base.par.Pendientemin.eval()), 3)).replace('.', ','))
    except Exception:
        pass
    if remove_par(base, 'Pendientemin'):
        quitados.append('Pendientemin (0,01)')
    _relabel(base, 'Grosorvia', GROSORVIA_LABEL)
    _relabel(base, 'Anchorio', ANCHORIO_LABEL)
    if quitados:
        ok('parametros de la fase 13: quitados %s' % ', '.join(quitados))


# --- la pagina Fase21, mas corta (comun v45, motor v65) -----------------------
# De 12 parametros a 10: el tiempo muerto entre onsets (0,12 s; antes
# Refractariomic) y la ventana del ruido de sala (60 s; antes Ventanaruido)
# quedan fijos. Cada cuanto abre un corte el ruido lo decide Umbralcorte.

FASE21_FIJOS = (('Refractariomic', 0.12, 'tiempo muerto entre onsets, en s'),
                ('Ventanaruido', 60.0, 'ventana del ruido de sala, en s'))


# comun v46 (fase 21 v4, motor v66): sin la simulacion. Fuera Simonset,
# Simruido y Simdrone, los operadores mic_sim y mic_fuente, y las opciones
# simulacion y ambos de Fuentemic (pasan a microfono). Para probar sin
# microfono, la sala virtual (sala_virtual.py, Fuentemic = chop).

FUENTEMIC_NOMBRES = ['microfono', 'chop']
FUENTEMIC_ETIQUETAS = ['Microfono (mic_in)', 'Otro CHOP (Chopmic; la sala virtual)']


def fase21_sin_simulacion(base):
    """Pasa un proyecto anterior a la fase 21 v4: sin mic_sim, mic_fuente
    ni sus parametros; mic_flujo lee mic_in, y Fuentemic simulacion o ambos
    pasa a microfono."""
    quitados = [nm for nm in ('Simonset', 'Simruido', 'Simdrone') if remove_par(base, nm)]
    fp = getattr(base.par, 'Fuentemic', None)
    if fp is not None and list(fp.menuNames) != FUENTEMIC_NOMBRES:
        try:
            antes = str(fp.eval())
            fp.menuNames = list(FUENTEMIC_NOMBRES)
            fp.menuLabels = list(FUENTEMIC_ETIQUETAS)
            fp.default = 'microfono'
            fp.val = antes if antes in FUENTEMIC_NOMBRES else 'microfono'
            if antes not in FUENTEMIC_NOMBRES:
                info('Fuentemic era %s: ahora microfono (sin simulacion; para probar sin '
                     'microfono, la sala virtual con Usarmic)' % antes)
            quitados.append('Fuentemic simulacion y ambos')
        except Exception as e:
            info('Fuentemic: no pude quitar simulacion y ambos (%s)' % e)
    fuera = []
    for nm in ('mic_sim', 'mic_sim_callbacks', 'mic_fuente'):
        o = base.op(nm)
        if o is None:
            continue
        try:
            o.destroy()
            fuera.append(nm)
        except Exception as e:
            info('no pude borrar %s: %s' % (nm, e))
    if fuera and base.op('mic_flujo') is not None and base.op('mic_in') is not None:
        connect(base.op('mic_flujo'), base.op('mic_in'), 0)
    if quitados or fuera:
        ok('fase 21 sin simulacion: quitados %s; mic_flujo lee mic_in'
           % ', '.join(quitados + fuera))


def fase21_al_dia(base):
    """Quita Refractariomic y Ventanaruido de un proyecto anterior a la
    fase 21 v3; avisa si los habias cambiado. Y la simulacion (v4)."""
    fase21_sin_simulacion(base)
    quitados = []
    for nm, defecto, que in FASE21_FIJOS:
        if not has_par(base, nm):
            continue
        try:
            v = float(getattr(base.par, nm).eval())
            if abs(v - defecto) > 1e-6:
                info('%s era %s: ahora fijo en %s (%s)'
                     % (nm, str(round(v, 3)).replace('.', ','), str(defecto).replace('.', ','), que))
        except Exception:
            pass
        if remove_par(base, nm):
            quitados.append(nm)
    if quitados:
        ok('parametros de la fase 21: quitados %s (valores fijos)' % ', '.join(quitados))


def fase3_al_dia(base):
    """Quita Growstep y Gatemode de un proyecto anterior a la fase 3 v13. Si
    Gatemode estaba apagado, Gatemax pasa a 1 (el gate no cuenta)."""
    quitados = []
    if has_par(base, 'Gatemode'):
        try:
            if not bool(base.par.Gatemode.eval()) and has_par(base, 'Gatemax'):
                base.par.Gatemax = 1.0
        except Exception:
            pass
        if remove_par(base, 'Gatemode'):
            quitados.append('Gatemode (ahora Gatemax 1)')
    if remove_par(base, 'Growstep'):
        quitados.append('Growstep (lo calcula el motor)')
    _relabel(base, 'Gatemax', GATEMAX_LABEL)
    if quitados:
        ok('parametros de la fase 3: quitados %s' % ', '.join(quitados))


def calibracion_al_dia(base):
    """Los valores nuevos de la calibracion, solo donde seguian en el defecto
    viejo (lo ajustado a mano se respeta), y Cortezamax en la pagina Fase8."""
    for nombre, viejo, nuevo in CALIBRACION:
        renew_default(base, nombre, viejo, nuevo)
    if has_par(base, 'Grosormax') and add_corteza(base):
        ok('conchas: Cortezamax %s (las conchas viejas se compactan; el planeta deja de engordar)'
           % str(CORTEZA_DEF).replace('.', ','))


# --- el tiempo en el paisaje (comun v30, motor v39) ---------------------------
LUZ_TIEMPO = "parent().op('motor').module.luz_tiempo(%d, absTime.frame)"


def tiempo_al_dia(base):
    """Desde la fase 17, el color de luz_principal lo da el motor: la luz
    cenital fria de la fase 10 tenida por la estacion del pattern que suena."""
    if current_level(base) < 17:
        return False
    luz = base.op('luz_principal')
    if luz is None:
        return False
    hechos = 0
    for k, ch in enumerate('rgb'):
        for pat in ('c%s', 'lightcolor%s', 'color%s'):
            if has_par(luz, pat % ch) and setexpr(luz, pat % ch, LUZ_TIEMPO % k):
                hechos += 1
                break
    return hechos == 3


# --- las senales del modular (comun v32, motor v41) ----------------------------
NIEBLA_CAM = "parent().op('motor').module.niebla_camara('%s', absTime.frame)"


def modular_al_dia(base):
    """Desde la fase 19, la niebla de la camara sigue a la espacialidad del
    modular (para los materiales Phong y constantes; la piel la calcula en su
    shader)."""
    if current_level(base) < 19:
        return False
    cam = base.op('camara')
    if cam is None:
        return False
    bien = bool(setmenu(cam, ['fog'], ['linear'], 1))      # sin espacio, la niebla empieza lejisimos
    bien = setexpr(cam, 'fognear', NIEBLA_CAM % 'cerca') and bien
    bien = setexpr(cam, 'fogfar', NIEBLA_CAM % 'lejos') and bien
    for ch, v in zip('rgb', (0.12, 0.13, 0.16)):
        setp_any(cam, ['fogcolor' + ch], v)
    return bien


def reticula_giro(base):
    """Cada marca de la reticula gira con los canales rx ry rz del
    reticula_chop, como las demas geometrias. fase12_base.py usaba "rotar
    hacia un vector" (Rotate To X/Y/Z = nx ny nz): en los polos la normal es
    paralela al vector arriba y TouchDesigner avisa ('co-linear with the Up
    Vector') y deja esas marcas sin girar."""
    geo = base.op('reticula')
    if geo is None:
        return False
    bien = True
    for par_name, chan in [('instancerx', 'rx'), ('instancery', 'ry'), ('instancerz', 'rz')]:
        bien = setp(geo, par_name, chan) and bien
    setp(geo, 'instancerord', 'xyz')
    for par_name in ('instancerottox', 'instancerottoy', 'instancerottoz'):
        setp(geo, par_name, '')
    if bien:
        ok('reticula: cada marca gira con rx ry rz (sin "rotar hacia un vector")')
    else:
        fail('reticula: no pude enlazar el giro; Instance -> Rotate X/Y/Z = rx ry rz '
             'y vacia Rotate To X/Y/Z')
    return bien


def install_core(base, carpeta, fase):
    nivel = set_level(base, fase)
    ok('nivel de FASE1: %d' % nivel)

    motor = get_or_make(base, 'textDAT', 'motor', -660, -340)
    src = read_text(carpeta, 'estratos_motor.py')
    if motor.text != src:
        motor.text = src
    try:
        v = motor.module.MOTOR_VERSION
        ok('motor cargado (%s); el estado del mundo se conserva' % v)
    except Exception as e:
        raise RuntimeError('El motor no compila: %s' % e)

    midi_cb = base.op('midi_callbacks')
    midi_cb.text = MIDI_CB
    ok('midi_callbacks: router MIDI (notas, note off, CC, START/STOP, MMC)')

    latido = base.op('latido')
    if latido is None:
        latido = mk(base, 'executeDAT', 'latido', -220, 320)
    latido.text = LATIDO
    latido.store('err', False)
    setp(latido, 'active', True)
    setp_any(latido, ['framestart', 'onframestart'], True)
    ok('latido: el motor avanza en cada fotograma')

    base.op('reticula_callbacks').text = RETICULA_CB
    ok('reticula: sigue la superficie que da el motor')
    reticula_giro(base)
    camara_al_dia(base)
    calibracion_al_dia(base)
    tiempo_al_dia(base)
    modular_al_dia(base)
    noche_al_dia(base)               # comun v70 (fase 28): la luz de relleno, con la noche

    formas = get_or_make(base, 'textDAT', 'formas_callbacks', -660, -200)
    formas.text = FORMAS_CB

    pulsos = get_or_make(base, 'parameterexecuteDAT', 'pulsos', -660, -60)
    pulsos.text = PULSOS
    setp(pulsos, 'active', True)
    setp_any(pulsos, ['op', 'ops'], base.path)
    setp_any(pulsos, ['pars'], '*')
    setp_any(pulsos, ['custom'], True)
    setp_any(pulsos, ['builtin'], False)
    setp_any(pulsos, ['valuechange'], True)
    setp_any(pulsos, ['onpulse'], True)
    ok('pulsos: botones de las paginas de fase -> motor')

    frame_u_al_dia(base)             # comun v49: antes de poner el giro a las geometrias
    add_grid_pars(base)
    fase3_al_dia(base)
    fase4_al_dia(base)
    fase6_al_dia(base)
    fase7_al_dia(base)
    fase8_al_dia(base)
    fase11_al_dia(base)
    ejemplares_al_dia(base)          # comun v73: las mallas, sin colgar de todos los parametros
    fase13_al_dia(base)
    fase21_al_dia(base)
    set_camera(base)
    set_legend(base)                 # antes de retirar baliza_callbacks
    retirar_balizas(base)
    install_luz_seq(base)
    reparar_color_instancias(base)
    apply_wobble(base)
    patch_ritmo(base)
    piel_al_dia(base, motor.module)
    nucleo_al_dia(base)
    destello_al_dia(base)
    motas = particulas_al_dia(base)     # comun v54: las particulas, motas suaves
    if humo_al_dia(base) or motas:      # comun v53: el humo en la GPU
        set_render(base)
    if base.op('trumpzilla') is not None:      # comun v83 (fase 38): el sprite, al dia con el motor
        trumpzilla_al_dia(base, carpeta)
    if base.op('emblemas_mal') is not None:    # comun v87 (fase 39): los emblemas del mal
        emblemas_al_dia(base, carpeta)
    if base.op('godzilla') is not None:        # comun v91 (fase 40): Godzilla
        godzilla_al_dia(base, carpeta)
    if base.op('nefanyamuto') is not None:     # comun v99 (fase 41): NefanyaMuto
        nefanyamuto_al_dia(base, carpeta)
    if base.op('godzilla_azul') is not None:   # comun v102 (fase 42): el Godzilla azul
        godzilla_azul_al_dia(base, carpeta)
    try:
        motor.module.cfg_foto_pausa(False)     # comun v51: la configuracion por fotograma, de nuevo
    except Exception:
        pass
    return motor


DESTELLO_FRAME = "parent().op('frame_u')['%s']"
DESTELLO_POS = ('fl_tx', 'fl_ty', 'fl_tz')
DESTELLO_COL = ('fl_r', 'fl_g', 'fl_b')


def destello_al_dia(base):
    """comun v52: la luz de destello lee sus 7 valores de frame_u (motor v73), que
    los calcula una vez por fotograma; antes eran 7 expresiones Python. Su posicion
    ya lleva el giro: no es hija de 'planeta'."""
    luz = base.op('luz_destello')
    if luz is None:
        return False
    bien = all(setexpr(luz, ax, DESTELLO_FRAME % ch) for ax, ch in zip(('tx', 'ty', 'tz'), DESTELLO_POS))
    bien = setexpr(luz, 'dimmer', DESTELLO_FRAME % 'fl_dim') and bien
    color_luz_expr(luz, [DESTELLO_FRAME % ch for ch in DESTELLO_COL])
    return bien


# --- el humo en la GPU (comun v53, motor v74) ---------------------------------
HUMO_VERTEX = r"""// Estratos - humo (motor v74): vertex shader. Cada instancia es una bocanada:
// tx ty tz la fuente, sx el tamano de partida, sy lo que sube (H), sz la deriva,
// r g b el color y a el desfase (0-1; +2 si es vapor que respira con el LFO). La
// GPU la sube, la hincha y la deriva con el reloj, y la gira hacia la camara.
uniform vec4 uHumo;         // x: el pulso en beats a saltos de stop-motion, y: el LFO del modular

out Vertex {
    vec4 color;
    vec2 lam;
    float vida;
    float semilla;
    flat int camIndex;
} oVert;

void main()
{
    vec4 c0 = TDDeform(vec3(0.0));
    float s = length(TDDeform(vec3(1.0, 0.0, 0.0)).xyz - c0.xyz);
    float H = length(TDDeform(vec3(0.0, 1.0, 0.0)).xyz - c0.xyz);
    float m = length(TDDeform(vec3(0.0, 0.0, 1.0)).xyz - c0.xyz);
    vec4 col = TDInstanceColor(Cd);
    float pen = step(1.5, col.a);
    float off = fract(col.a);
    float f = fract(uHumo.x * 0.5 + off);
    float respira = 1.0 + 0.5 * uHumo.y * pen;
    float s0 = s * (0.9 + 2.0 * f) * respira;
    vec3 n = normalize(c0.xyz);
    vec3 e = normalize(cross(vec3(0.0, 1.0, 0.0), n) + vec3(1e-4, 0.0, 0.0));
    vec3 t = cross(n, e);
    vec3 centro = c0.xyz + n * H * (0.05 + 0.5 * f) + e * (0.12 * f * m) + t * (0.05 * f * m);
    mat4 ci = uTDMats[TDCameraIndex()].camInverse;
    vec3 der = normalize(ci[0].xyz);
    vec3 arr = normalize(ci[1].xyz);
    vec3 w = centro + (P.x * der + P.y * arr) * (1.6 * s0);
    gl_Position = TDWorldToProj(vec4(w, 1.0));
#ifndef TD_PICKING_ACTIVE
    oVert.camIndex = TDCameraIndex();
    oVert.color = col;
    oVert.lam = P.xy * 2.0;
    oVert.vida = f;
    oVert.semilla = off * 17.0 + float(TDInstanceID()) * 0.37;
#else
    TDWritePickingValues();
#endif
}
"""

HUMO_PIXEL = r"""// Estratos - humo (motor v74): pixel shader. Un disco suave de borde deshilachado
// (ruido) que aparece, se abre y se desvanece al subir; mezcla con alfa premultiplicado
// y no escribe profundidad (las bocanadas se funden entre si).
uniform vec4 uHumo;

in Vertex {
    vec4 color;
    vec2 lam;
    float vida;
    float semilla;
    flat int camIndex;
} iVert;

layout(location = 0) out vec4 oFragColor[TD_NUM_COLOR_BUFFERS];

float hash12(vec2 p)
{
    vec3 q = fract(vec3(p.xyx) * 0.1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}

float ruido2(vec2 x)
{
    vec2 i = floor(x);
    vec2 f = fract(x);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash12(i), hash12(i + vec2(1.0, 0.0)), f.x),
               mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), f.x), f.y);
}

void main()
{
    TDCheckDiscard();
    vec2 q = iVert.lam;
    float r = length(q);
    vec2 sem = vec2(iVert.semilla, iVert.semilla * 1.7);
    float borde = 0.62 + 0.38 * (0.65 * ruido2(q * 2.3 + sem) + 0.35 * ruido2(q * 5.1 - sem));
    float a = 1.0 - smoothstep(0.35 * borde, borde, r);
    a *= smoothstep(0.0, 0.10, iVert.vida) * (1.0 - smoothstep(0.45, 1.0, iVert.vida));
    a *= 0.85;
    if (a < 0.01)
        discard;
    vec3 col = iVert.color.rgb * (0.80 + 0.30 * (1.0 - r) + 0.10 * ruido2(q * 3.0 + sem));
    oFragColor[0] = TDOutputSwizzle(vec4(col * a, a));
}
"""

HUMO_U = "parent().op('frame_u')['%s']"


def humo_al_dia(base, crear=False):
    """comun v53: el humo de la industria en la GPU. La geometria 'humo' (una lamina
    instanciada por bocanada, desde i_humo) con el GLSL MAT mat_humo: el vertex
    shader sube, hincha y deriva cada bocanada con el reloj humo_t de frame_u (a
    saltos de stop-motion) y la gira hacia la camara; el pixel shader la dibuja
    suave y transparente. Con Materialrespaldo, mat_particulas. Solo desde la
    fase 11 (con 'particulas'); crear=True la rehace."""
    if base.op('particulas') is None:
        return False
    vdat = get_or_make(base, 'textDAT', 'humo_vertex', 1180, 700)
    vdat.text = HUMO_VERTEX
    pdat = get_or_make(base, 'textDAT', 'humo_pixel', 1180, 620)
    pdat.text = HUMO_PIXEL
    mat = get_or_make(base, 'glslMAT', 'mat_humo', 1400, 660)
    bien = bool(setp_any(mat, ['vdat', 'vertexdat'], 'humo_vertex'))
    bien = bool(setp_any(mat, ['pdat', 'pixeldat'], 'humo_pixel')) and bien
    try:
        sec = mat.seq.vec
        if sec.numBlocks < 1:
            sec.numBlocks = 1
    except Exception:
        pass
    bien = _uniforme(mat, 0, 'uHumo', (HUMO_U % 'humo_t', HUMO_U % 'humo_lfo', '0', '0')) and bien
    _transparente(mat)
    geo = base.op('humo')
    if geo is None or crear:
        make_instanced(base, 'humo', 520, 940, 'mat_humo', sop='rect', quiet=True)
        geo = base.op('humo')
    if not setp_any(geo, ['instancea'], 'a'):
        info('humo: pon a mano Instance 2 -> Color A = a (el desfase de cada bocanada)')
    setexpr(geo, 'material', con_boceto(base, 'humo', _con_respaldo(base, 'mat_humo', 'mat_particulas')))
    if bien:
        ok('humo: en la GPU (mat_humo, GLSL): bocanadas suaves que suben y se funden, a saltos')
    else:
        fail('mat_humo: no pude enlazar los DAT (humo_vertex, humo_pixel) o el uniforme uHumo')
    return bien


def _con_respaldo(base, mat, respaldo='mat_respaldo'):
    """comun v81: la expresion del material con la rama de Materialrespaldo, solo si el
    parametro ya existe (lo crea la fase 12). Antes, el material tal cual: la fase 11
    ponia la rama y la expresion daba error hasta aplicar la fase 12 (la fase 12
    vuelve a llamar a particulas_al_dia y humo_al_dia tras crearlo)."""
    if not has_par(base, 'Materialrespaldo'):
        return "'%s'" % mat
    return "'%s' if parent().par.Materialrespaldo else '%s'" % (respaldo, mat)


def _transparente(mat):
    """comun v54: un GLSL MAT transparente (alfa premultiplicado) que no escribe
    profundidad. Si no encuentra los parametros, dice que poner a mano."""
    mezcla = bool(setp_any(mat, ['blending'], True))
    mezcla = setmenu(mat, ['srcblend'], ['one']) and mezcla
    mezcla = setmenu(mat, ['destblend'], ['omsa', 'oneminussrcalpha', 'one_minus_src_alpha']) and mezcla
    prof = bool(setp_any(mat, ['depthwriting', 'depthwrite', 'writedepth'], False))
    if not mezcla:
        info('%s: pon a mano en Common: Blending on, Source Color One, Destination Color '
             'One Minus Source Alpha' % mat.name)
    if not prof:
        info('%s: pon a mano en Common: Depth Writing off (que no se tapen entre si)' % mat.name)
    return mezcla and prof


# --- las demas particulas, motas suaves (comun v54, motor v75) -----------------
MOTAS_VERTEX = r"""// Estratos - motas (motor v75): vertex shader. Cada instancia de 'particulas'
// (esporas, brasas, ceniza, polvo, semillas, smog, obreros, balizas, antorcha,
// faros, pulsos de la red, nubes) es una lamina que mira a la camara sin perder su
// eje: la caja de antes tenia la base en la instancia y medidas sx sy sz (sy a lo
// largo de su eje, la normal); la mota tiene el mismo centro, el ancho de sx y sz
// y el alto de sy (de frente a su eje; mirandola por su eje, redonda).
out Vertex {
    vec4 color;
    vec2 lam;
    flat int camIndex;
} oVert;

void main()
{
    vec4 c0 = TDDeform(vec3(0.0));
    vec3 ex = TDDeform(vec3(1.0, 0.0, 0.0)).xyz - c0.xyz;
    vec3 ey = TDDeform(vec3(0.0, 1.0, 0.0)).xyz - c0.xyz;
    vec3 ez = TDDeform(vec3(0.0, 0.0, 1.0)).xyz - c0.xyz;
    float w = max(length(ex), length(ez));
    float h = length(ey);
    vec3 centro = c0.xyz + 0.5 * ey;
    mat4 ci = uTDMats[TDCameraIndex()].camInverse;
    vec3 v = normalize(ci[3].xyz - centro);
    vec3 eje = ey / max(h, 1e-6);
    vec3 arr = eje - dot(eje, v) * v;
    float lado = length(arr);
    arr = lado > 1e-3 ? arr / lado : normalize(ci[1].xyz);
    vec3 der = normalize(cross(arr, v));
    float hv = mix(w, h, clamp(lado, 0.0, 1.0));
    vec3 pos = centro + (P.x * der * w + P.y * arr * hv) * 1.8;
    gl_Position = TDWorldToProj(vec4(pos, 1.0));
#ifndef TD_PICKING_ACTIVE
    oVert.camIndex = TDCameraIndex();
    oVert.color = TDInstanceColor(Cd);
    oVert.lam = P.xy * 2.0;
#else
    TDWritePickingValues();
#endif
}
"""

MOTAS_PIXEL = r"""// Estratos - motas (motor v75): pixel shader. Un punto suave con el centro algo
// mas vivo; alfa premultiplicado, sin escribir profundidad.
in Vertex {
    vec4 color;
    vec2 lam;
    flat int camIndex;
} iVert;

layout(location = 0) out vec4 oFragColor[TD_NUM_COLOR_BUFFERS];

void main()
{
    TDCheckDiscard();
    float r = length(iVert.lam);
    float a = (1.0 - smoothstep(0.25, 1.0, r)) * 0.95;
    if (a < 0.01)
        discard;
    vec3 col = iVert.color.rgb * (0.85 + 0.35 * (1.0 - smoothstep(0.0, 0.5, r)));
    oFragColor[0] = TDOutputSwizzle(vec4(col * a, a));
}
"""


def particulas_al_dia(base, crear=False):
    """comun v54: las particulas, motas suaves (mat_motas, GLSL) en una lamina que
    mira a la camara; los trenes, en su geometria de cajas 'vagones'. Con
    Materialrespaldo, mat_particulas. Solo desde la fase 11 (con 'particulas', o
    crear=True, que las rehace); un proyecto con las particulas en caja se pone al dia."""
    geo = base.op('particulas')
    if geo is None and not crear:
        return False
    make_constant(base, 'mat_particulas', 780, 860, (1.0, 1.0, 1.0))
    vdat = get_or_make(base, 'textDAT', 'motas_vertex', 1180, 540)
    vdat.text = MOTAS_VERTEX
    pdat = get_or_make(base, 'textDAT', 'motas_pixel', 1180, 460)
    pdat.text = MOTAS_PIXEL
    mat = get_or_make(base, 'glslMAT', 'mat_motas', 1400, 500)
    bien = bool(setp_any(mat, ['vdat', 'vertexdat'], 'motas_vertex'))
    bien = bool(setp_any(mat, ['pdat', 'pixeldat'], 'motas_pixel')) and bien
    _transparente(mat)
    if crear or geo is None or geo.op('lamina') is None:
        make_instanced(base, 'particulas', 520, 860, 'mat_motas', sop='rect', quiet=True)
        geo = base.op('particulas')
    setexpr(geo, 'material', con_boceto(base, 'particulas', _con_respaldo(base, 'mat_motas', 'mat_particulas')))
    if crear or base.op('vagones') is None:
        make_instanced(base, 'vagones', 520, 1020, 'mat_particulas', quiet=True)
    if bien:
        ok('particulas: motas suaves (mat_motas, GLSL) que miran a la camara; los trenes, en vagones')
    else:
        fail('mat_motas: no pude enlazar los DAT (motas_vertex, motas_pixel)')
    return bien


# --- Trumpzilla: el monstruo en sprite (comun v83, fase 38, motor v112) -------------
SPRITE_ATLAS = 'sprites/trumpzilla_emociones.png'
GODZILLA_ATLAS = 'sprites/godzilla_emociones.png'           # comun v91 (fase 40)
NEFA_ATLAS = 'sprites/nefanyamuto_emociones.png'            # comun v99 (fase 41)
AZUL_ATLAS = 'sprites/godzilla_azul_emociones.png'          # comun v102 (fase 42)
SPRITE_U = "parent().op('frame_u')['sprite_t']"
LUCES_SPRITE = ('uLuz0', 'uLuz0Col', 'uLuz1', 'uLuz1Col', 'uLuz2', 'uLuz2Col', 'uAmbiente')   # comun v86

SPRITE_VERTEX = r"""// Estratos - Trumpzilla (fase 38, comun v83): vertex shader. Cada instancia de
// 'trumpzilla' es el sprite del monstruo o su sombra (motor: filas_trumpzilla).
// En el alfa: cara + 16 x animacion (el sprite) o 256 (la sombra).
//   sprite  una lamina de pie en su celda (los pies en la instancia) que mira a la
//           camara. Su arriba es el de la pantalla, inclinado hacia la normal del
//           planeta (de pie hacia fuera) Inclinasprite grados como mucho: en el
//           borde del globo o en el hemisferio sur no se tumba ni queda boca abajo
//           (con la camara rasante, la normal ya es el arriba). Si se aparta de la
//           normal, se acerca a la camara para no hundirse en el planeta. sx el
//           ancho, sy el alto; el eje z local es hacia donde camina: si va a la
//           derecha de la pantalla se voltea (los dibujos miran a la izquierda).
//           rgb, el tinte. comun v86: lo iluminan las luces de la piel; su normal
//           mira a la camara, inclinada hacia la vertical del planeta.
//   sombra  una elipse en el suelo de sx por sz; r, su opacidad.
uniform vec4 uSprite;       // x el reloj (s), y el pixelado (filas; 0 tal cual), z w columnas y filas del atlas
uniform vec4 uSpriteInc;    // x la inclinacion maxima hacia la normal (grados; 180, siempre la normal),
                            // y el brillo (Brillosprite)

out Vertex {
    vec4 color;
    vec2 uv;
    vec3 wPos;
    vec3 wNorm;
    flat int cara;
    flat int anim;
    flat int sombra;
    flat int camIndex;
} oVert;

void main()
{
    vec4 c0 = TDDeform(vec3(0.0));
    vec3 ex = TDDeform(vec3(1.0, 0.0, 0.0)).xyz - c0.xyz;
    vec3 ey = TDDeform(vec3(0.0, 1.0, 0.0)).xyz - c0.xyz;
    vec3 ez = TDDeform(vec3(0.0, 0.0, 1.0)).xyz - c0.xyz;
    vec4 col = TDInstanceColor(Cd);
    float code = floor(col.a + 0.5);
    int sombra = code >= 255.5 ? 1 : 0;
    float resto = mod(code, 256.0);
    int anim = int(floor(resto / 16.0 + 1e-3));
    int cara = int(resto - 16.0 * float(anim) + 0.5);
    mat4 ci = uTDMats[TDCameraIndex()].camInverse;
    vec3 pos;
    vec2 uv;
    vec3 nrm = normalize(ey);
    if (sombra == 1) {
        pos = c0.xyz + ez * (2.0 * P.x) + ex * (2.0 * P.y);
        uv = P.xy * 2.0;
    } else {
        float w = length(ex);
        float h = length(ey);
        vec3 v = normalize(ci[3].xyz - c0.xyz);
        vec3 eje = ey / max(h, 1e-6);
        vec3 arr = eje - dot(eje, v) * v;
        float lado = length(arr);
        vec3 up = ci[1].xyz - dot(ci[1].xyz, v) * v;
        up = length(up) > 1e-4 ? normalize(up) : arr / max(lado, 1e-6);
        vec3 a1 = lado > 1e-4 ? arr / lado : up;
        vec3 lat = cross(v, up);
        float ang = atan(dot(a1, lat), dot(a1, up));        // de la vertical de la pantalla a la normal
        float inc = radians(clamp(uSpriteInc.x, 0.0, 180.0));
        ang = clamp(ang, -inc, inc) * smoothstep(0.15, 0.45, lado);
        arr = up * cos(ang) + lat * sin(ang);
        float aparte = 0.5 * (1.0 - dot(arr, a1)) * step(0.15, lado);
        vec3 der = normalize(cross(arr, v));
        float voltea = dot(ez, der) > 0.0 ? -1.0 : 1.0;
        float t = uSprite.x + 1.7 * float(TDInstanceID());
        vec2 k = vec2(1.0);
        vec2 d = vec2(0.0);
        float rot = 0.0;
        if (anim == 0) {                                    // respira
            k = vec2(1.0 - 0.012 * sin(t * 2.4), 1.0 + 0.025 * sin(t * 2.4));
        } else if (anim == 1) {                             // camina: bambolea y bota
            d.y = 0.035 * abs(sin(t * 6.0));
            rot = 0.07 * sin(t * 6.0);
        } else if (anim == 2) {                             // devora: mastica
            float m = sin(t * 9.0);
            k = vec2(1.0 - 0.04 * m, 1.0 + 0.06 * m);
        } else if (anim == 3 || anim == 4) {                // tiembla; hunde (el motor lo baja)
            d = vec2(0.025 * sin(t * 47.0), 0.010 * sin(t * 31.0));
        } else if (anim == 6) {                             // aturdido: se tambalea
            rot = 0.15 * sin(t * 3.0);
        } else if (anim == 7) {                             // lucha (comun v91): se echa encima y da
            float g = 0.6 + 0.4 * sin(t * 20.0);            // manotazos (hacia donde mira)
            d = vec2(-voltea * 0.08 * g, 0.015 * abs(sin(t * 10.0)));
            rot = voltea * 0.12 * g;
        } else if (anim == 8) {                             // adios (comun v91): se mece; el motor lo hunde
            rot = 0.06 * sin(t * 2.0);
        } else if (anim == 9) {                             // baile (comun v99): se balancea y bota a tiempo
            float b = sin(t * 4.0);
            rot = 0.11 * b;
            d = vec2(0.05 * b, 0.06 * abs(sin(t * 8.0)));
            k = vec2(1.0 + 0.03 * sin(t * 8.0), 1.0 - 0.03 * sin(t * 8.0));
        } else if (anim == 10) {                            // anillo (comun v99): el golpe de NefanyaMuto,
            float g = sin(t * 14.0);                        // se hincha y tiembla (el anillo, en el pixel)
            k = vec2(1.0 + 0.035 * g, 1.0 + 0.035 * g);
            d = vec2(0.012 * sin(t * 41.0), 0.0);
        }                                                   // piedra (5): quieto
        vec2 q = vec2(P.x * k.x * w, (P.y + 0.5) * k.y * h);
        q = vec2(q.x * cos(rot) - q.y * sin(rot), q.x * sin(rot) + q.y * cos(rot));
        q += d * vec2(w, h);
        vec3 pie = c0.xyz + v * (0.35 * w + 0.9 * h * aparte);    // delante de su sombra y del suelo
        pos = pie + der * q.x + arr * q.y;
        uv = vec2(P.x * voltea + 0.5, P.y + 0.5);
        nrm = normalize(0.6 * v + 0.4 * eje);
    }
    gl_Position = TDWorldToProj(vec4(pos, 1.0));
#ifndef TD_PICKING_ACTIVE
    oVert.camIndex = TDCameraIndex();
    oVert.color = col;
    oVert.uv = uv;
    oVert.wPos = pos;
    oVert.wNorm = nrm;
    oVert.cara = cara;
    oVert.anim = anim;
    oVert.sombra = sombra;
#else
    TDWritePickingValues();
#endif
}
"""

SPRITE_PIXEL = r"""// Estratos - Trumpzilla (fase 38, comun v83): pixel shader. El sprite lee su cara
// del atlas pixel a pixel (texelFetch: sin suavizar), descarta lo transparente y,
// con pixelado, agranda los pixeles; petrificado, gris piedra; aturdido, parpadea.
// comun v86: lo iluminan las mismas luces que la piel (luz_principal, luz_relleno y
// luz_destello, con el ambiente), asi que se ve como el planeta y se apaga con la
// noche; la luz envuelve (wrap) para que de lado no quede negro. x Brillosprite.
// La sombra, una mancha suave.
uniform vec4 uSprite;
uniform vec4 uSpriteInc;
uniform vec4 uLuz0;
uniform vec4 uLuz0Col;
uniform vec4 uLuz1;
uniform vec4 uLuz1Col;
uniform vec4 uLuz2;
uniform vec4 uLuz2Col;
uniform vec4 uAmbiente;
uniform sampler2D sAtlas;

in Vertex {
    vec4 color;
    vec2 uv;
    vec3 wPos;
    vec3 wNorm;
    flat int cara;
    flat int anim;
    flat int sombra;
    flat int camIndex;
} iVert;

layout(location = 0) out vec4 oFragColor[TD_NUM_COLOR_BUFFERS];

vec3 luzSprite(vec3 pos, vec3 col, vec3 p, vec3 n)
{
    vec3 l = normalize(pos - p);
    return col * max((dot(n, l) + 0.5) / 1.5, 0.0);
}

void main()
{
    TDCheckDiscard();
    if (iVert.sombra == 1) {
        float a = iVert.color.r * (1.0 - smoothstep(0.45, 1.0, length(iVert.uv)));
        if (a < 0.01)
            discard;
        oFragColor[0] = TDOutputSwizzle(vec4(0.0, 0.0, 0.0, a));
        return;
    }
    vec2 uv = iVert.uv;
    if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0)
        discard;
    vec2 tam = vec2(textureSize(sAtlas, 0));
    vec2 rej = max(uSprite.zw, vec2(1.0));
    vec2 celda = tam / rej;
    if (uSprite.y > 0.5) {
        vec2 n = vec2(uSprite.y * celda.x / celda.y, uSprite.y);
        uv = (floor(uv * n) + 0.5) / n;
    }
    float cols = rej.x;
    float c = float(iVert.cara);
    float col = mod(c, cols);
    float fila = floor(c / cols + 1e-3);
    vec2 px = (vec2(col, rej.y - 1.0 - fila) + uv) * celda;    // la fila 0 del atlas, arriba
    vec4 t = texelFetch(sAtlas, ivec2(clamp(px, vec2(0.0), tam - 1.0)), 0);
    float anillo = 0.0;
    if (iVert.anim == 10) {             // comun v99: el anillo de NefanyaMuto alrededor de la cabeza (un
        vec2 q = (iVert.uv - vec2(0.5, 0.74)) * vec2(celda.x / celda.y, 1.0);    // pulso electromagnetico)
        float r = length(q);
        float R = 0.155 + 0.010 * sin(uSprite.x * 9.0);
        anillo = 1.0 - smoothstep(0.006, 0.016, abs(r - R));
        float f = fract(uSprite.x * 1.4);                      // la onda que se abre
        anillo = max(anillo, (1.0 - f) * (1.0 - smoothstep(0.004, 0.012, abs(r - (0.155 + 0.11 * f)))));
    }
    vec3 RAYO = vec3(0.62, 0.90, 1.0);
    if (t.a < 0.5) {
        if (anillo < 0.35)
            discard;
        oFragColor[0] = TDOutputSwizzle(vec4(RAYO * (1.0 + 0.6 * anillo), 1.0));
        return;
    }
    vec3 rgb = t.rgb / t.a;
    if (iVert.anim == 5) {
        float l = dot(rgb, vec3(0.30, 0.59, 0.11));
        rgb = vec3(l) * vec3(0.80, 0.78, 0.74);
    } else if (iVert.anim == 6) {
        rgb = mix(rgb, vec3(1.0), 0.35 * step(0.5, fract(uSprite.x * 3.0)));
    }
    vec3 n = normalize(iVert.wNorm);
    vec3 luz = uAmbiente.rgb + luzSprite(uLuz0.xyz, uLuz0Col.rgb, iVert.wPos, n)
             + luzSprite(uLuz1.xyz, uLuz1Col.rgb, iVert.wPos, n) + luzSprite(uLuz2.xyz, uLuz2Col.rgb, iVert.wPos, n);
    if (dot(uAmbiente.rgb, vec3(1.0)) < 1e-5)
        luz = vec3(1.0);                            // sin las luces enlazadas: como antes, sin luz
    float brillo = uSpriteInc.y > 0.0 ? uSpriteInc.y : 1.0;
    vec3 sale = rgb * luz * brillo * iVert.color.rgb;
    if (iVert.anim == 10)               // el anillo, con luz propia, tambien por delante de la cara
        sale = mix(sale + 0.25 * RAYO, RAYO * 1.4, 0.8 * anillo);
    oFragColor[0] = TDOutputSwizzle(vec4(sale, 1.0));
}
"""


def _png_medidas(ruta):
    """(ancho, alto) de un PNG leyendo su cabecera, o None si no se puede abrir."""
    try:
        with open(ruta, 'rb') as f:
            cab = f.read(24)
    except Exception:
        return None
    if len(cab) < 24 or cab[:8] != b'\x89PNG\r\n\x1a\n':
        return None
    return (int.from_bytes(cab[16:20], 'big'), int.from_bytes(cab[20:24], 'big'))


def trumpzilla_al_dia(base, carpeta, crear=False):
    """comun v83 (fase 38): el monstruo en sprite (ver _sprite_al_dia)."""
    return _sprite_al_dia(base, carpeta, crear, 'trumpzilla', 'mat_sprite', 'trumpzilla_atlas', SPRITE_ATLAS,
                          (-440, 2780), (1180, 300), (1400, 260), 'el monstruo en sprite')


def sala_pantalla_al_dia(base):
    """comun v116 (motor v178): la sala en la pantalla. Mapeosala (pantalla: el suelo cubre el
    disco del planeta que se ve, y no gira con el mundo; latlon: como hasta el motor v177, con
    Loncentral, Anchoangular, Latnorte y Latsur) y Salaalcance (con la camara, el suelo cubierto
    es lo que ve el aparato colgado a Alturacamara). En la pagina de la sala."""
    page = get_page(base, 'Fase22')
    nuevo = add_par(base, page, 'menu', 'Mapeosala', 'Mapeo del suelo al planeta', 'pantalla',
                    menu=['pantalla', 'latlon'], menu_labels=['En la pantalla (no gira con el mundo)',
                                                              'Latitud y longitud (hasta el motor v177)'])
    add_par(base, page, 'toggle', 'Salaalcance', 'Con la camara, el suelo es todo lo que ve', True)
    add_par(base, page, 'float', 'Alturacamara', 'Altura de la camara sobre el suelo (m)', 3.0, 0.5, 8.0,
            clamp=True)
    for nm in ('Anchoangular', 'Latnorte', 'Latsur'):
        try:
            p = getattr(base.par, nm, None)
            if p is not None and '(latlon)' not in p.label:
                p.label = p.label + ' (latlon)'
        except Exception:
            pass
    if nuevo:
        ok('sala: Mapeosala = pantalla (el suelo cubre el planeta que se ve y no gira con el mundo), Salaalcance '
           '(con la camara, el suelo es todo lo que ve a Alturacamara)')
    return nuevo


SON_TRUMP_CARPETA = 'sonidos/trump'      # comun v115: en el proyecto (antes, D:/Docs/.../stratos sounds/TRUMP)
SON_TRUMP_CARPETA_V4 = 'D:/Docs/Mega/BattlinJack/stratos sounds/TRUMP'


SON_FX_CB = r'''# Script CHOP 'son_trump_fx' (fase 38 v7): el delay y la reverb de los sonidos de
# Trumpzilla (son_trump -> son_trump_fx -> son_trump_out). Los calcula el motor
# (son_fx_cook) con Delaytrump, Tiempodelay, Feedbackdelay, Reverbtrump y Salareverb.


def onSetupParameters(scriptOp):
    return


def onCook(scriptOp):
    op('motor').module.son_fx_cook(scriptOp)
'''


def sonidos_trump_al_dia(base):
    """comun v114 (fase 38 v4): los sonidos de Trumpzilla. son_trump (Audio File In CHOP,
    sin bucle, desde el principio con cuepulse) -> son_trump_out (Audio Device Out CHOP,
    volumen Volumensontrump). El motor (v176) le pone un archivo al azar de
    Carpetasontrump cada vez que Trumpzilla aparece o se encuentra con otro monstruo.
    comun v117 (motor v180): entre los dos, son_trump_fx (Script CHOP en Time Slice,
    callbacks son_trump_fx_callbacks): el delay y la reverb.
    Devuelve True si quedo todo enlazado."""
    src = get_or_make(base, 'audiofileinCHOP', 'son_trump', -440, 3020)
    cb = get_or_make(base, 'textDAT', 'son_trump_fx_callbacks', -300, 3160)
    cb.text = SON_FX_CB
    fx = get_or_make(base, 'scriptCHOP', 'son_trump_fx', -300, 3020)
    out = get_or_make(base, 'audiodeviceoutCHOP', 'son_trump_out', -160, 3020)
    try:
        out.nodeX, out.nodeY = -160, 3020   # comun v117: un sitio a la derecha, para son_trump_fx
    except Exception:
        pass
    bien = True
    if not setp_any(src, ['play'], True):
        info('son_trump: no encuentro el parametro play (enciende Play a mano)')
    if not setmenu(src, ['playmode'], ['sequential']):
        info('son_trump: pon a mano Play Mode = Sequential')
    if not setp_any(src, ['repeat', 'loop'], False):
        info('son_trump: apaga a mano Repeat (que no suene en bucle)')
    if getattr(src.par, 'cuepulse', None) is None:
        info('son_trump: no encuentro Cue Pulse: el mismo archivo dos veces seguidas no vuelve a empezar')
    bien = bool(setp_any(fx, ['callbacks', 'callbackdat', 'dat'], 'son_trump_fx_callbacks')) and bien
    bien = connect(fx, src) and bien
    bien = connect(out, fx) and bien
    if has_par(base, 'Volumensontrump'):
        if not setexpr(out, 'volume', 'parent().par.Volumensontrump'):
            info('son_trump_out: no encuentro Volume (el volumen, a mano)')
    setp_any(out, ['active'], True)
    return bien


def nefanyamuto_al_dia(base, carpeta, crear=False):
    """comun v99 (fase 41): NefanyaMuto, el segundo monstruo del mal. La geometria
    'nefanyamuto' con mat_nefanyamuto: los shaders de Trumpzilla con el atlas
    sprites/nefanyamuto_emociones.png (nefanyamuto_atlas), del mismo formato (4 x 3: las
    diez caras y despiste y pasmado)."""
    return _sprite_al_dia(base, carpeta, crear, 'nefanyamuto', 'mat_nefanyamuto', 'nefanyamuto_atlas', NEFA_ATLAS,
                          (-440, 2900), (1180, 460), (1400, 420), 'NefanyaMuto en sprite')


def godzilla_azul_al_dia(base, carpeta, crear=False):
    """comun v102 (fase 42): el Godzilla azul, el segundo monstruo del bien. La geometria
    'godzilla_azul' con mat_godzilla_azul: los shaders de Trumpzilla con el atlas
    sprites/godzilla_azul_emociones.png (godzilla_azul_atlas): el Godzilla verde con otra
    paleta, del mismo formato."""
    return _sprite_al_dia(base, carpeta, crear, 'godzilla_azul', 'mat_godzilla_azul', 'godzilla_azul_atlas',
                          AZUL_ATLAS, (-440, 2960), (1180, 540), (1400, 500), 'el Godzilla azul en sprite')


def godzilla_al_dia(base, carpeta, crear=False):
    """comun v91 (fase 40): Godzilla, el monstruo de la creacion. La geometria 'godzilla'
    con mat_godzilla: los shaders de Trumpzilla (sprite_vertex y sprite_pixel) con el
    atlas sprites/godzilla_emociones.png (godzilla_atlas), del mismo formato."""
    return _sprite_al_dia(base, carpeta, crear, 'godzilla', 'mat_godzilla', 'godzilla_atlas', GODZILLA_ATLAS,
                          (-440, 2840), (1180, 380), (1400, 340), 'Godzilla en sprite')


def _sprite_al_dia(base, carpeta, crear, ngeo, nmat, natlas, archivo, pos_geo, pos_atlas, pos_mat, que):
    """comun v83 (fase 38): el monstruo en sprite. La geometria 'trumpzilla' (una
    lamina instanciada desde i_trumpzilla: el sprite y su sombra) con el GLSL MAT
    mat_sprite (sprite_vertex y sprite_pixel), que lee las caras del atlas
    sprites/trumpzilla_emociones.png (Movie File In TOP trumpzilla_atlas, sampler
    sAtlas) y se anima con sprite_t de frame_u. Escribe profundidad (el sprite es
    opaco, recortado por alfa) y mezcla con alfa premultiplicado (la sombra).
    Con Materialrespaldo, mat_respaldo. Devuelve True si quedo todo enlazado.
    comun v91: lo mismo para Godzilla (nombre 'godzilla', mat_godzilla, godzilla_atlas)."""
    m = base.op('motor').module
    cols, filas = m.ATLAS_MON
    ruta = carpeta + '/' + archivo
    atlas = get_or_make(base, 'moviefileinTOP', natlas, pos_atlas[0], pos_atlas[1])
    bien = bool(setp_any(atlas, ['file'], ruta))
    setmenu(atlas, ['inputfiltertype'], ['nearest'])
    med = _png_medidas(ruta)
    if med is None:
        fail('%s: no encuentro %s (copia la carpeta sprites del repositorio en %s)'
             % (natlas, archivo, carpeta))
        bien = False
    vdat = get_or_make(base, 'textDAT', 'sprite_vertex', 1180, 220)
    vdat.text = SPRITE_VERTEX
    pdat = get_or_make(base, 'textDAT', 'sprite_pixel', 1180, 140)
    pdat.text = SPRITE_PIXEL
    mat = get_or_make(base, 'glslMAT', nmat, pos_mat[0], pos_mat[1])
    bien = bool(setp_any(mat, ['vdat', 'vertexdat'], 'sprite_vertex')) and bien
    bien = bool(setp_any(mat, ['pdat', 'pixeldat'], 'sprite_pixel')) and bien
    for seq in ('sampler', 'vec'):
        try:                             # TouchDesigner 2022+: Samplers y Vectors son secuencias
            sec = getattr(mat.seq, seq)
            if sec.numBlocks < 1:
                sec.numBlocks = 1
        except Exception:
            pass
    muestra = bool(setp(mat, 'sampler0name', 'sAtlas'))
    muestra = bool(setp_any(mat, ['sampler0top'], natlas)) and muestra
    if not muestra:
        info('%s: pon a mano en Samplers: sAtlas -> %s' % (nmat, natlas))
    pix = 'parent().par.Pixelsprite' if has_par(base, 'Pixelsprite') else '0'
    inc = 'parent().par.Inclinasprite' if has_par(base, 'Inclinasprite') else '30'
    bri = 'parent().par.Brillosprite' if has_par(base, 'Brillosprite') else '1'
    try:
        if mat.seq.vec.numBlocks < 2 + len(LUCES_SPRITE):
            mat.seq.vec.numBlocks = 2 + len(LUCES_SPRITE)
    except Exception:
        pass
    bien = _uniforme(mat, 0, 'uSprite', (SPRITE_U, pix, str(cols), str(filas))) and muestra and bien
    bien = _uniforme(mat, 1, 'uSpriteInc', (inc, bri, '0', '0')) and bien
    # comun v86: las luces de la piel, con las mismas expresiones que mat_piel_mineral (las que
    # leen frame_u); sin el, las de PIEL_UNIFORMES
    piel = base.op('mat_piel_mineral')
    nombres = [nm for nm, _ in PIEL_UNIFORMES]
    for j, nombre in enumerate(LUCES_SPRITE):
        q = nombres.index(nombre)
        vals = []
        for comp, defecto in zip('xyzw', PIEL_UNIFORMES[q][1]):
            p = getattr(piel.par, 'vec%dvalue%s' % (q, comp), None) if piel is not None else None
            if p is not None and str(getattr(piel.par, 'vec%dname' % q).eval()) == nombre:
                vals.append(p.expr if en_expresion(p) else str(p.eval()))
            else:
                vals.append(defecto)
        bien = _uniforme(mat, 2 + j, nombre, vals) and bien
    mezcla = bool(setp_any(mat, ['blending'], True))
    mezcla = setmenu(mat, ['srcblend'], ['one']) and mezcla
    mezcla = setmenu(mat, ['destblend'], ['omsa', 'oneminussrcalpha', 'one_minus_src_alpha']) and mezcla
    setp_any(mat, ['depthwriting', 'depthwrite', 'writedepth'], True)
    setmenu(mat, ['cullface'], ['neither'])
    if not mezcla:
        info('%s: pon a mano en Common: Blending on, Source Color One, Destination Color '
             'One Minus Source Alpha (la sombra)' % nmat)
    geo = base.op(ngeo)
    if geo is None or crear:
        make_instanced(base, ngeo, pos_geo[0], pos_geo[1], nmat, sop='rect', quiet=True)
        geo = base.op(ngeo)
    if not setp_any(geo, ['instancea'], 'a'):
        info('%s: pon a mano Instance 2 -> Color A = a (la cara y la animacion)' % ngeo)
        bien = False
    setexpr(geo, 'material', _con_respaldo(base, nmat))
    if bien:
        ok('%s: %s (%s, GLSL) con su sombra; atlas %s (%d x %d, %d x %d caras)'
           % (ngeo, que, nmat, archivo, med[0], med[1], cols, filas))
    else:
        fail('%s: algo no quedo enlazado (atlas, DAT de los shaders, sampler sAtlas o uSprite)' % ngeo)
    return bien


# -----------------------------------------------------------------------------
# LOS EMBLEMAS DEL MAL (fase 39, comun v87)
# -----------------------------------------------------------------------------
# La geometria 'emblemas_mal' (una lamina instanciada desde i_emblemas_mal) con el GLSL
# MAT mat_emblema (emblema_vertex y emblema_pixel), que lee los emblemas del atlas
# sprites/mal_emblemas.png (Movie File In TOP mal_atlas, sampler sAtlas). Cada emblema
# flota sobre su celda y mira a la camara (como el sprite de Trumpzilla, con su misma
# inclinacion hacia la vertical del planeta), y tiene luz propia: es neon, la noche no
# lo apaga. Los demonios de los clusters son emblemas grandes que se apartan de la
# camara (asoman detras).

MAL_ATLAS = 'sprites/mal_emblemas.png'

EMBLEMA_VERTEX = r"""// Estratos - los emblemas del mal (fase 39, comun v87): vertex shader. Cada instancia
// de 'emblemas_mal' es un emblema o un demonio (motor: build_mal). En el alfa:
// emblema + 32 x modo (0 fijo, 1 parpadeo, 2 detras, 3 late). Una lamina 2:1 de pie en
// la instancia (sx ancho, sy alto) que mira a la camara; su arriba es el de la pantalla,
// inclinado hacia la vertical del planeta (la y local) uEmblemaInc.x grados como mucho.
// Se acerca a la camara un cuarto de su alto (para no hundirse en el tejado); detras,
// se aparta sz (el demonio asoma por detras del cluster). r, la luz (0 apagado, 1 encendido).
uniform vec4 uEmblema;      // x el reloj (s), y el pixelado (filas; 0 tal cual), z w columnas y filas del atlas
uniform vec4 uEmblemaInc;   // x la inclinacion maxima hacia la normal (grados), y el brillo

out Vertex {
    vec4 color;
    vec2 st;
    flat int icono;
    flat int modo;
    flat float semilla;
    flat int camIndex;
} oVert;

void main()
{
    vec4 c0 = TDDeform(vec3(0.0));
    vec3 ex = TDDeform(vec3(1.0, 0.0, 0.0)).xyz - c0.xyz;
    vec3 ey = TDDeform(vec3(0.0, 1.0, 0.0)).xyz - c0.xyz;
    vec3 ez = TDDeform(vec3(0.0, 0.0, 1.0)).xyz - c0.xyz;
    vec4 col = TDInstanceColor(Cd);
    float code = floor(col.a + 0.5);
    int modo = int(floor(code / 32.0 + 1e-3));
    int icono = int(code - 32.0 * float(modo) + 0.5);
    mat4 ci = uTDMats[TDCameraIndex()].camInverse;
    float w = length(ex);
    float h = length(ey);
    float atras = length(ez);
    vec3 v = normalize(ci[3].xyz - c0.xyz);
    vec3 eje = ey / max(h, 1e-6);
    vec3 arr = eje - dot(eje, v) * v;
    float lado = length(arr);
    vec3 up = ci[1].xyz - dot(ci[1].xyz, v) * v;
    up = length(up) > 1e-4 ? normalize(up) : arr / max(lado, 1e-6);
    vec3 a1 = lado > 1e-4 ? arr / lado : up;
    vec3 lat = cross(v, up);
    float ang = atan(dot(a1, lat), dot(a1, up));
    float inc = radians(clamp(uEmblemaInc.x, 0.0, 180.0));
    ang = clamp(ang, -inc, inc) * smoothstep(0.15, 0.45, lado);
    arr = up * cos(ang) + lat * sin(ang);
    vec3 der = normalize(cross(arr, v));
    float t = uEmblema.x + 1.7 * float(TDInstanceID());
    float k = 1.0;
    if (modo == 3 || icono == 15)                       // late (y el coloso respira)
        k = 1.0 + 0.035 * sin(t * 2.2);
    vec2 q = vec2(P.x * w * k, (P.y + 0.5) * h * k);
    float empuje = modo == 2 ? -atras : 0.25 * h;
    vec3 pos = c0.xyz + v * empuje + der * q.x + arr * q.y;
    gl_Position = TDWorldToProj(vec4(pos, 1.0));
#ifndef TD_PICKING_ACTIVE
    oVert.camIndex = TDCameraIndex();
    oVert.color = col;
    oVert.st = vec2(P.x + 0.5, P.y + 0.5);
    oVert.icono = icono;
    oVert.modo = modo;
    oVert.semilla = float(TDInstanceID()) * 7.31;
#else
    TDWritePickingValues();
#endif
}
"""

EMBLEMA_PIXEL = r"""// Estratos - los emblemas del mal (fase 39, comun v87): pixel shader. Lee el emblema
// del atlas pixel a pixel (texelFetch: sin suavizar) y descarta lo transparente. Luz
// propia (el neon): ni las luces ni la noche lo cambian; r de la instancia, encendido
// (1) o a oscuras (0,14). Parpadeo: la puesta en marcha y el rescate; late: la
// calavera, el magnate y el diamante. x uEmblemaInc.y (Brilloemblema).
uniform vec4 uEmblema;
uniform vec4 uEmblemaInc;
uniform sampler2D sAtlas;

in Vertex {
    vec4 color;
    vec2 st;
    flat int icono;
    flat int modo;
    flat float semilla;
    flat int camIndex;
} iVert;

layout(location = 0) out vec4 oFragColor[TD_NUM_COLOR_BUFFERS];

void main()
{
    TDCheckDiscard();
    vec2 uv = iVert.st;
    if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0)
        discard;
    vec2 tam = vec2(textureSize(sAtlas, 0));
    vec2 rej = max(uEmblema.zw, vec2(1.0));
    vec2 celda = tam / rej;
    if (uEmblema.y > 0.5) {
        vec2 n = vec2(uEmblema.y * celda.x / celda.y, uEmblema.y);
        uv = (floor(uv * n) + 0.5) / n;
    }
    float c = float(iVert.icono);
    float col = mod(c, rej.x);
    float fila = floor(c / rej.x + 1e-3);
    vec2 px = (vec2(col, rej.y - 1.0 - fila) + uv) * celda;    // la fila 0 del atlas, arriba
    vec4 t = texelFetch(sAtlas, ivec2(clamp(px, vec2(0.0), tam - 1.0)), 0);
    if (t.a < 0.5)
        discard;
    vec3 rgb = t.rgb / t.a;
    float luz = clamp(iVert.color.r, 0.0, 1.0);     // comun v88: nunca mas de encendido
    float tt = uEmblema.x;
    if (iVert.modo == 1) {                              // parpadeo de tubo que arranca
        float r = fract(sin(floor(tt * 13.0) * 12.9898 + iVert.semilla) * 43758.5453);
        luz *= r < 0.35 ? 0.15 : 1.0;
    } else if (iVert.modo == 3) {
        luz *= 0.82 + 0.18 * sin(tt * 2.6 + iVert.semilla);
    }
    float brillo = uEmblemaInc.y > 0.0 ? uEmblemaInc.y : 1.0;
    oFragColor[0] = TDOutputSwizzle(vec4(rgb * max(luz, 0.05) * brillo, 1.0));
}
"""


def emblemas_al_dia(base, carpeta, crear=False):
    """comun v87 (fase 39): los emblemas del mal. La geometria 'emblemas_mal' (una lamina
    instanciada desde i_emblemas_mal) con el GLSL MAT mat_emblema (emblema_vertex y
    emblema_pixel), que lee sprites/mal_emblemas.png (Movie File In TOP mal_atlas,
    sampler sAtlas) y se anima con sprite_t de frame_u. Opaco, recortado por alfa,
    escribe profundidad. Con Materialrespaldo, mat_respaldo. True si quedo enlazado."""
    m = base.op('motor').module
    cols, filas = m.ATLAS_MAL
    ruta = carpeta + '/' + MAL_ATLAS
    atlas = get_or_make(base, 'moviefileinTOP', 'mal_atlas', 1180, 420)
    bien = bool(setp_any(atlas, ['file'], ruta))
    setmenu(atlas, ['inputfiltertype'], ['nearest'])
    med = _png_medidas(ruta)
    if med is None:
        fail('mal_atlas: no encuentro %s (copia la carpeta sprites del repositorio en %s)' % (MAL_ATLAS, carpeta))
        bien = False
    vdat = get_or_make(base, 'textDAT', 'emblema_vertex', 1180, 380)
    vdat.text = EMBLEMA_VERTEX
    pdat = get_or_make(base, 'textDAT', 'emblema_pixel', 1180, 340)
    pdat.text = EMBLEMA_PIXEL
    mat = get_or_make(base, 'glslMAT', 'mat_emblema', 1400, 380)
    bien = bool(setp_any(mat, ['vdat', 'vertexdat'], 'emblema_vertex')) and bien
    bien = bool(setp_any(mat, ['pdat', 'pixeldat'], 'emblema_pixel')) and bien
    for seq in ('sampler', 'vec'):
        try:
            sec = getattr(mat.seq, seq)
            if sec.numBlocks < (1 if seq == 'sampler' else 2):
                sec.numBlocks = 1 if seq == 'sampler' else 2
        except Exception:
            pass
    muestra = bool(setp(mat, 'sampler0name', 'sAtlas'))
    muestra = bool(setp_any(mat, ['sampler0top'], 'mal_atlas')) and muestra
    if not muestra:
        info('mat_emblema: pon a mano en Samplers: sAtlas -> mal_atlas')
    inc = 'parent().par.Inclinasprite' if has_par(base, 'Inclinasprite') else '30'
    bri = 'parent().par.Brilloemblema' if has_par(base, 'Brilloemblema') else '1'
    bien = _uniforme(mat, 0, 'uEmblema', (SPRITE_U, '0', str(cols), str(filas))) and muestra and bien
    bien = _uniforme(mat, 1, 'uEmblemaInc', (inc, bri, '0', '0')) and bien
    setp_any(mat, ['blending'], False)
    setp_any(mat, ['depthwriting', 'depthwrite', 'writedepth'], True)
    setmenu(mat, ['cullface'], ['neither'])
    geo = base.op('emblemas_mal')
    if geo is None or crear:
        make_instanced(base, 'emblemas_mal', -440, 2900, 'mat_emblema', sop='rect', quiet=True)
        geo = base.op('emblemas_mal')
    if not setp_any(geo, ['instancea'], 'a'):
        info('emblemas_mal: pon a mano Instance 2 -> Color A = a (el emblema y su modo)')
        bien = False
    setexpr(geo, 'material', _con_respaldo(base, 'mat_emblema'))
    if bien:
        ok('emblemas_mal: los emblemas y demonios del mal en sprite (mat_emblema, GLSL, luz propia); atlas %s '
           '(%d x %d, %d x %d)' % (MAL_ATLAS, med[0], med[1], cols, filas))
    else:
        fail('emblemas_mal: algo no quedo enlazado (atlas, DAT de los shaders, sampler sAtlas o uEmblema)')
    return bien


NUCLEO_R = "parent(2).op('motor').module.nucleo_radius()"


def nucleo_al_dia(base):
    """comun v51: el radio del nucleo es fijo; su expresion ya no lleva absTime.frame,
    asi que la esfera (Sphere SOP de 48 x 48) no se rehace en cada fotograma."""
    geo = base.op('nucleo')
    esfera = geo.op('esfera') if geo is not None else None
    if esfera is None:
        return
    for ax in ('radx', 'rady', 'radz'):
        p = getattr(esfera.par, ax, None)
        if p is not None and 'nucleo_radius(absTime.frame)' in (getattr(p, 'expr', '') or ''):
            setexpr(esfera, ax, NUCLEO_R)


# -----------------------------------------------------------------------------
# BOCETOS (comun v61): el SEQ1, el SEQ2 y las conchas con la esfera, en alambre
# -----------------------------------------------------------------------------
# Tres interruptores en la pagina Bocetos de FASE1 (hasta la v60: conchas,
# construcciones y especies). Cada geometria cambia su material por mat_boceto (un
# Wireframe MAT, o un Constant en alambre) con una expresion que envuelve la que ya
# tenia: "'mat_boceto' if <condicion> else (<la de antes>)". La condicion sale de
# grupo_boceto: las conchas, el terreno y el nucleo, Bocetoconchas; lo demas, segun el
# secuenciador del que sale (motor v79, seqs_de_geometria): Bocetoseq1, Bocetoseq2 o,
# si es de los dos, cualquiera de ellos. piel_al_dia, conchas_al_dia y las geometrias
# de los modelos la ponen con con_boceto; bocetos_al_dia, al final de cada fase, las demas.
# comun v62: el terreno no cambia de material: lo pone en alambre su shader
# (mat_piel_tierra, uniforme uBoceto), que conserva las montanas. Con Bocetoconchas,
# todo el terreno; con Bocetoseq2, el relieve (las montanas son del SEQ2); con
# cualquiera de los dos, los hibridos.

BOCETO_CONCHAS = 'Bocetoconchas'
BOCETO_SEQ1 = 'Bocetoseq1'
BOCETO_SEQ2 = 'Bocetoseq2'
BOCETO_PARS = (BOCETO_SEQ1, BOCETO_SEQ2, BOCETO_CONCHAS)
BOCETO_ESFERA = ('estratos', 'terreno', 'nucleo')     # las conchas y la esfera
BOCETO_SHADER = ('terreno',)        # comun v62: en alambre desde su shader (uBoceto), sin mat_boceto
BOCETO_VIEJOS = ('Bocetoconstrucciones', 'Bocetoespecies')   # hasta la comun v60
MAT_BOCETO = 'mat_boceto'


def _seqs(base, nombre):
    """{1}, {2}, {1, 2} o None (motor v79); sin motor, {1, 2}."""
    try:
        mo = base.op('motor').module
        return mo.seqs_de_geometria(nombre, mo.cfg())
    except Exception:
        return None if nombre in ('reticula', 'luz_conchas', 'diagnostico') else frozenset({1, 2})


def grupo_boceto(base, nombre):
    """La condicion (texto de una expresion) que pone en alambre la geometria
    'nombre', o None si nunca cambia a mat_boceto (la reticula, las luces de las
    conchas y, desde la v62, el terreno, que lo pone en alambre su shader)."""
    if nombre in BOCETO_SHADER:
        return None
    if nombre in BOCETO_ESFERA:
        return 'parent().par.%s' % BOCETO_CONCHAS
    seqs = _seqs(base, nombre)
    if not seqs:
        return None
    if seqs == {1}:
        return 'parent().par.%s' % BOCETO_SEQ1
    if seqs == {2}:
        return 'parent().par.%s' % BOCETO_SEQ2
    return '(parent().par.%s or parent().par.%s)' % (BOCETO_SEQ1, BOCETO_SEQ2)


def boceto_pars(base):
    """La pagina Bocetos de FASE1: SEQ1, SEQ2 y conchas con la esfera (apagados), y el
    color del alambre. Quita los interruptores de antes de la v61."""
    page = get_page(base, 'Bocetos')
    for nm in BOCETO_VIEJOS:
        if has_par(base, nm):
            remove_par(base, nm)
    add_par(base, page, 'toggle', BOCETO_SEQ1, 'SEQ1 en alambre (vegetacion, informal, mina)', False)
    add_par(base, page, 'toggle', BOCETO_SEQ2, 'SEQ2 en alambre (relieve, planificada, energia)', False)
    add_par(base, page, 'toggle', BOCETO_CONCHAS, 'Conchas y esfera en alambre (conchas, terreno, nucleo)',
            False)
    try:
        base.par.Bocetoconchas.label = 'Conchas y esfera en alambre (conchas, terreno, nucleo)'
    except Exception:
        pass
    add_par(base, page, 'rgb', 'Colorboceto', 'Color del alambre', (0.85, 0.85, 0.80))
    # comun v64: lo fino que sale el alambre
    add_par(base, page, 'float', 'Bocetoreticula', 'Pixeles entre las lineas del terreno', 14.0, 4.0, 60.0)
    add_par(base, page, 'float', 'Bocetohojas', 'Parte de las hojas que se dibujan en alambre (0-1)', 0.2,
            0.0, 1.0)


BOCETO_RE = re.compile(r"^'%s' if (.+?) else \((.*)\)$" % MAT_BOCETO, re.S)


def sin_boceto(expr):
    """(condicion, la expresion de debajo) de una expresion ya envuelta, o
    (None, expr) si no lo esta."""
    m = BOCETO_RE.match(expr or '')
    return (m.group(1), m.group(2)) if m else (None, expr)


def con_boceto(base, nombre, expr_base):
    """La expresion del material de 'nombre' con su condicion de Bocetos delante;
    si nunca va en alambre, expr_base tal cual."""
    cond = grupo_boceto(base, nombre)
    if cond is None:
        return expr_base
    boceto_pars(base)
    return "'%s' if %s else (%s)" % (MAT_BOCETO, cond, expr_base)


# comun v64: el alambre, mas fino. mat_boceto es un GLSL MAT con el vertex shader de
# la piel (el vaiven del dosel se conserva) y la pagina Common en Wireframe; su pixel
# shader pinta las lineas del color de Colorboceto (el Wireframe MAT las multiplicaba
# por el color de cada instancia: la vegetacion salia en manchas verde oscuro), quita
# las caras de atras y, en la vegetacion, deja solo una parte de las hojas y de las
# tarjetas de racimo (Bocetohojas: cada hoja trae su variacion en uv.x). Si el GLSL
# MAT no tiene Wireframe en Common, o aun no hay piel (antes del nivel 12), vuelve al
# Wireframe MAT de antes.
BOCETO_PIXEL = r"""// Estratos - boceto (comun v64): las lineas del alambre
uniform vec4 uBocetoCol;    // rgb Colorboceto
uniform vec4 uBocetoHojas;  // x la parte de las hojas y tarjetas de racimo que se dibuja (0-1)

in Vertex {
    vec4 color;
    vec3 wPos;
    vec3 wNorm;
    vec3 oPos;
    vec3 pPos;
    float hrel;
    vec3 hoja;
    vec3 bPos;
    vec3 bNorm;
    flat int inst;
    flat int camIndex;
} iVert;

layout(location = 0) out vec4 oFragColor[TD_NUM_COLOR_BUFFERS];

void main()
{
    TDCheckDiscard();
    float tipo = iVert.hoja.x;
    if (tipo > 1.5 && tipo < 4.0) {
        // una hoja (2 + v) o una tarjeta de racimo (3 + v), v en 0-0,9 por hoja
        if (fract(tipo) >= clamp(uBocetoHojas.x, 0.0, 1.0) * 0.9 + 1e-4)
            discard;
    } else {
        // lo demas, sin las caras de atras (sin normal, se dibuja)
        vec3 cam = uTDMats[iVert.camIndex].camInverse[3].xyz;
        if (dot(iVert.wNorm, cam - iVert.wPos) < -0.02 * length(iVert.wNorm) * length(cam - iVert.wPos))
            discard;
    }
    oFragColor[0] = TDOutputSwizzle(vec4(uBocetoCol.rgb, 1.0));
    for (int i = 1; i < TD_NUM_COLOR_BUFFERS; i++)
        oFragColor[i] = vec4(0.0);
}
"""
BOCETO_UNIFORMES = [
    ('uFamilia', ('1', '0', '0', '0')),          # el vaiven del dosel (solo mueve los ejemplares)
    ('uTerreno', ('0', '1', '0', '0')),
    ('uViento', ("parent().op('frame_u')['viento_amp']", "parent().op('frame_u')['viento_lfo']",
                 "parent().op('frame_u')['humo_t']", '2')),
    ('uBocetoCol', ('parent().par.Colorbocetor', 'parent().par.Colorbocetog', 'parent().par.Colorbocetob', '0')),
    ('uBocetoHojas', ('parent().par.Bocetohojas', '0', '0', '0')),
]


def _boceto_wire(base):
    """El Wireframe MAT de antes (o un Constant MAT en alambre)."""
    try:
        m = mk(base, 'wireframeMAT', MAT_BOCETO, 780, 940)
    except Exception:
        m = mk(base, 'constantMAT', MAT_BOCETO, 780, 940)
        setmenu(m, ['wireframe'], ['openglwire', 'on', 'wire', 'topology'], 1)
    for ch in 'rgb':
        setexpr(m, 'color' + ch, "parent().par.Colorboceto%s" % ch)
    return m


def _boceto_glsl(base):
    """comun v64: el GLSL MAT del alambre, o None si no puede ir en Wireframe."""
    m = mk(base, 'glslMAT', MAT_BOCETO, 780, 940)
    dat = get_or_make(base, 'textDAT', 'boceto_pixel', 560, 940)
    dat.text = BOCETO_PIXEL
    if not setmenu(m, ['wireframe'], ['openglwire', 'opengl', 'on', 'wire'], 1):
        m.destroy()
        return None
    setp_any(m, ['wirewidth', 'linewidth'], 1)
    setp_any(m, ['vdat', 'vertexdat'], 'piel_vertex')
    setp_any(m, ['pdat', 'pixeldat'], 'boceto_pixel')
    try:
        sec = m.seq.vec
        if sec.numBlocks < len(BOCETO_UNIFORMES):
            sec.numBlocks = len(BOCETO_UNIFORMES)
    except Exception:
        pass
    _samplers(m)                        # sAlturas, que declara el vertex shader
    for q, (nombre, valores) in enumerate(BOCETO_UNIFORMES):
        _uniforme(m, q, nombre, valores)
    return m


def mat_boceto(base):
    """El material de los bocetos (comun v64): el GLSL MAT del alambre fino si ya hay
    piel (piel_vertex) y el GLSL MAT puede ir en Wireframe; si no, el Wireframe MAT."""
    m = base.op(MAT_BOCETO)
    glsl = m is not None and 'glsl' in str(getattr(m, 'OPType', '')).lower()
    quiero = base.op('piel_vertex') is not None and not base.fetch('boceto_sin_glsl', False, search=False)
    if quiero and not glsl:
        if m is not None:
            m.destroy()
        m = _boceto_glsl(base)
        if m is None:
            base.store('boceto_sin_glsl', True)
            info('mat_boceto: el GLSL MAT no tiene Wire Frame en la pagina Common; sigue el Wireframe MAT')
            m = _boceto_wire(base)
        else:
            ok('mat_boceto: alambre fino (GLSL MAT en Wireframe, sin el color de la instancia, sin las caras '
               'de atras; Bocetohojas)')
    elif glsl:
        get_or_make(base, 'textDAT', 'boceto_pixel', 560, 940).text = BOCETO_PIXEL
        for q, (nombre, valores) in enumerate(BOCETO_UNIFORMES):
            _uniforme(m, q, nombre, valores)
    elif m is None:
        m = _boceto_wire(base)
    else:
        for ch in 'rgb':
            setexpr(m, 'color' + ch, "parent().par.Colorboceto%s" % ch)
    return m


def bocetos_al_dia(base):
    """Los interruptores, el material y la expresion de cada geometria (sin tocar
    las que ya llevan la condicion que les toca). Devuelve cuantas cambio."""
    boceto_pars(base)
    mat_boceto(base)
    cambiadas = 0
    for g in base.children:
        if not getattr(g, 'isCOMP', False):
            continue
        p = getattr(g.par, 'material', None)
        if p is None:
            continue
        cond = grupo_boceto(base, g.name)
        expr = getattr(p, 'expr', '') or ''
        hoy, debajo = sin_boceto(expr)
        if hoy == cond:
            continue
        if cond is None:                # ya no va en alambre: se le quita la envoltura
            if hoy is not None:
                setexpr(g, 'material', debajo)
                cambiadas += 1
            continue
        expr = debajo
        if not expr:
            try:
                actual = nombre_op(p.eval()) if p.eval() else ''
            except Exception:
                actual = ''
            if not actual:
                continue
            expr = repr(actual)
        setexpr(g, 'material', con_boceto(base, g.name, expr))
        cambiadas += 1
    if cambiadas:
        ok('bocetos: %d geometrias con su interruptor (pagina Vista: Bocetoseq1, Bocetoseq2, '
           'Bocetoconchas)' % cambiadas)
    return cambiadas


def _boceto_en_shader(base, mat):
    """comun v62: 'uBoceto ...' con lo que lee el GLSL MAT mat (el del terreno), o
    por que no lo pondra en alambre."""
    m = base.op(mat) if mat else None
    if m is None or 'glsl' not in str(getattr(m, 'OPType', '')).lower():
        return 'no es el shader de la piel (con Materialrespaldo el terreno no va en alambre)'
    for k in range(64):
        try:
            nm = getattr(m.par, 'vec%dname' % k)
        except Exception:
            break
        if nm is None:
            break
        if str(nm.eval()) == 'uBoceto':
            vals = []
            for c in 'xyz':
                try:
                    vals.append('%g' % float(getattr(m.par, 'vec%dvalue%s' % (k, c)).eval()))
                except Exception:
                    vals.append('?')
            return ('uBoceto seq1 %s (los montes boscosos), seq2 %s (el relieve), conchas %s (todo)'
                    % tuple(vals))
    return 'FALTA el uniforme uBoceto en %s (relanza la fase para rehacer los materiales)' % mat


def diagnostico_bocetos(base):
    """Cada geometria del render, su condicion de Bocetos y el material que lleva
    ahora. FALLO si su condicion se cumple y no va en mat_boceto, o si le falta la
    envoltura; las que nunca van en alambre, aparte."""
    print('DIAGNOSTICO DE LOS BOCETOS')
    print('-' * 66)
    try:
        r = base.op('render')
        nombres = str(r.par.geometry.val).split() if r is not None else []
    except Exception as e:
        print('  FALLO  no pude leer el render: %s' % e)
        return
    estado = {}
    for par in BOCETO_PARS:
        try:
            estado[par] = bool(getattr(base.par, par).eval())
        except Exception:
            estado[par] = None
    print('  interruptores: %s' % '   '.join('%s %s' % (k, {True: 'si', False: 'no', None: '?'}[v])
                                         for k, v in estado.items()))
    mb = base.op(MAT_BOCETO)            # comun v64: que alambre se usa
    if mb is None:
        print('  mat_boceto: no existe')
    elif 'glsl' in str(getattr(mb, 'OPType', '')).lower():
        try:
            hj, rt = float(base.par.Bocetohojas.eval()), float(base.par.Bocetoreticula.eval())
        except Exception:
            hj, rt = -1.0, -1.0
        print('  mat_boceto: GLSL en Wireframe (alambre fino), hojas %d %%, reticula del terreno %g px'
              % (round(100 * hj), rt))
    else:
        print('  mat_boceto: %s (el de antes: lleva el color de cada instancia)' % getattr(mb, 'OPType', '?'))
    nombre_grupo = {'parent().par.%s' % BOCETO_SEQ1: 'SEQ1', 'parent().par.%s' % BOCETO_SEQ2: 'SEQ2',
                    'parent().par.%s' % BOCETO_CONCHAS: 'conchas y esfera'}
    sin_grupo, malas, por_grupo = [], [], {}
    for nm in nombres:
        g = base.op(nm)
        if g is None:
            continue
        cond = grupo_boceto(base, nm)
        try:
            mat = nombre_op(g.par.material.eval())
            expr = getattr(g.par.material, 'expr', '') or ''
        except Exception:
            mat, expr = '?', ''
        if nm in BOCETO_SHADER:         # comun v62: el terreno, en alambre desde su shader
            uni = _boceto_en_shader(base, mat)
            print('  %-17s %s, material %s: %s' % ('terreno (shader)', nm, mat, uni))
            if sin_boceto(expr)[0] is not None:
                malas.append('%s: aun lleva la envoltura de mat_boceto (relanza la fase)' % nm)
            elif not uni.startswith('uBoceto'):
                malas.append('%s: %s' % (nm, uni))
            continue
        if cond is None:
            sin_grupo.append('%s (%s)' % (nm, mat))
            continue
        grupo = nombre_grupo.get(cond, 'SEQ1 o SEQ2')
        por_grupo.setdefault(grupo, []).append(nm)
        envuelta = sin_boceto(expr)[0] == cond
        try:
            encendido = bool(eval(cond, {'parent': lambda: base}))
        except Exception:
            encendido = False
        if not envuelta or (encendido and mat != MAT_BOCETO):
            malas.append('%s (%s): material %s%s' % (nm, grupo, mat,
                                                     '' if envuelta else ', SIN la expresion del boceto'))
    for grupo, gs in por_grupo.items():
        print('  %-17s %3d geometrias: %s%s' % (grupo, len(gs), ' '.join(gs[:6]), ' ...' if len(gs) > 6 else ''))
    for x in malas[:20]:
        print('  FALLO  %s' % x)
    if len(malas) > 20:
        print('  FALLO  ... y %d mas' % (len(malas) - 20))
    print('  nunca en alambre: %s' % (', '.join(sin_grupo) or 'ninguna'))
    print()


def piel_al_dia(base, m):
    """Con la piel ya montada (nivel 12 o mas): el shader de la piel al dia y
    cada geometria de modelo con el material de su familia (motor v32: los
    arboles y brotes pasan del mineral al vegetal, mat_piel_dosel). Sin
    rehacer las geometrias."""
    try:
        c = m.cfg()
        if c['nivel'] < 12 or base.op('mat_piel_dosel') is None:
            return
        materiales_piel(base)
        cambiadas = 0
        for g, mo, mat in m.geometrias_piel(c):
            geo = base.op(g)
            if geo is None or mo.startswith('ciu_'):
                continue
            expr = con_boceto(base, g, "'mat_respaldo' if parent().par.Materialrespaldo else '%s'" % mat)
            p = getattr(geo.par, 'material', None)
            if p is not None and getattr(p, 'expr', '') != expr:
                setexpr(geo, 'material', expr)
                cambiadas += 1
        if cambiadas:
            ok('piel: %d geometrias con el material de su familia (la vegetacion, mat_piel_dosel)'
               % cambiadas)
        if base.op('terreno') is not None:      # fase 11 v5: la malla del relieve, al dia
            setexpr(base.op('terreno'), 'material', con_boceto(base, 'terreno', "'mat_piel_tierra'"))
    except Exception as e:
        info('piel: no pude poner al dia los materiales (%s); relanza fase12_moduladores.py' % e)
    conchas_al_dia(base, m)


def conchas_al_dia(base, m):
    """Desde la fase 15, las losetas de las conchas usan el shader de la piel
    (familia mineral) con la rugosidad de cada loseta en el canal 'a': el
    carbon brilla, el hormigon es mate. Materialrespaldo vuelve a un Phong."""
    try:
        if m.cfg()['nivel'] < 15:
            return False
        geo = base.op('estratos')
        if geo is None or base.op('mat_piel_mineral') is None:
            return False
        bien = bool(setp_any(geo, ['instancea'], 'a'))
        # comun v78: su propio material (mat_piel_estrato, la familia 8): el mismo shader, que en
        # la naturaleza las pinta como capas de tierra (Tierra); hasta que exista, el mineral
        mat = 'mat_piel_estrato' if base.op('mat_piel_estrato') is not None else 'mat_piel_mineral'
        setexpr(geo, 'material', con_boceto(base, 'estratos',
                                            "'mat_respaldo' if parent().par.Materialrespaldo else '%s'" % mat))
        if bien:
            ok('conchas: shader de la piel (carbon brillante, basalto, hormigon mate; rugosidad en a)')
        else:
            fail('estratos no lee la rugosidad: Instance 2 -> Color A = a')
        return bien
    except Exception as e:
        info('conchas: no pude ponerles el shader de la piel (%s)' % e)
        return False


BALIZAS_VIEJAS = ['baliza', 'baliza_chop', 'baliza_callbacks', 'mat_baliza',
                  'baliza2', 'i_baliza2', 'mat_baliza2',
                  'balizas_drum', 'i_balizas_drum', 'mat_balizas_drum',
                  'luz_drum', 'i_luz_drum', 'mat_luz_drum',
                  'luz12_callbacks']    # la luz de las fases 1 y 2 (fase12 v3)


def retirar_balizas(base):
    """Sin balizas: la luz de celda las sustituye. Borra los nodos de las
    versiones anteriores si existen (el mundo vive en el motor: no se toca)."""
    quitados = []
    for nm in BALIZAS_VIEJAS:
        o = base.op(nm)
        if o is None:
            continue
        try:
            o.destroy()
            quitados.append(nm)
        except Exception as e:
            info('no pude borrar %s: %s; apagalo a mano' % (nm, e))
    for nm in ('Tambalizadrum', 'Anillobalizadrum'):
        if remove_par(base, nm):
            quitados.append(nm)
    if quitados:
        ok('balizas retiradas (la luz de celda las sustituye): %s' % ', '.join(quitados))
    set_render(base)


# comun v94: geometrias instanciadas SIN color por instancia. La pradera la instancia el
# Pattern CHOP n_pradera, que solo da el numero (canal chan1): si se le enlaza Color R/G/B
# = r g b, TouchDesigner avisa en cada fotograma "instance attribute 'r' could not be found".
SIN_COLOR_INSTANCIA = ('pradera',)


def quitar_color_instancia(geo):
    """comun v94: la geometria no lee color por instancia (Color R/G/B vacios)."""
    for _, names in INST_COLOR_PARS:
        setp_any(geo, names, '')


def reparar_color_instancias(base):
    """Las geometrias instanciadas creadas antes de comun v10 (formaciones,
    coronas, estratos) y la reticula de fase12_base.py v2 enlazaban su color
    a instancecolorr/g/b, que no existe: salian del color del material. Se
    reparan aqui, en cada relanzamiento de cualquier fase, sin tocar nada
    mas (ni el mundo ni la posicion de las instancias)."""
    reparadas, malas = [], []
    for geo in list(base.children):
        if str(getattr(geo, 'OPType', '')) != 'geometryCOMP':
            continue
        if geo.name in SIN_COLOR_INSTANCIA:      # comun v94: no tienen r g b por instancia
            quitar_color_instancia(geo)
            continue
        try:
            src = str(geo.par.instanceop.eval() or '')
        except Exception:
            src = ''
        if not src:
            continue
        antes, _ = instance_color_ok(geo)
        if antes:
            continue
        set_instance_color(geo, geo.name)
        ahora, det = instance_color_ok(geo)
        (reparadas if ahora else malas).append(geo.name if ahora else '%s (%s)' % (geo.name, det))
    if reparadas:
        ok('color por instancia reparado en: %s' % ', '.join(reparadas))
    for g in malas:
        fail('%s no lee el color por instancia: Instance 2 -> Color R/G/B = r g b, '
             'Color Mode = Replace' % g)
    return not malas


# comun v93 (motor v125): la loseta de luz del centro de la celda, fuera (la de las fases 1 y 2
# la crea fase12_base.py con estos mismos nodos; desde la fase 3 se retira)
LOSETA_VIEJA = ('luz_celda', 'i_luz_celda', 'mat_luz_celda')
LOSETA_PARS = ('Luzcelda', 'Luzceldaopaca')


def install_luz_seq(base):
    """La luz de los secuenciadores: Luzseq (la enciende), Luzespecie (el tinte sobre la
    especie fuera de la naturaleza, comun v92) y la capa de las conchas (luz_conchas).
    Comun v93: retira la loseta de luz del centro de la celda (luz_celda, i_luz_celda,
    mat_luz_celda) y sus parametros (Luzcelda, Luzceldaopaca)."""
    page = get_page(base, 'Fase3')
    add_par(base, page, 'toggle', 'Luzseq', 'Luz de los secuenciadores en las celdas', True)
    add_par(base, page, 'float', 'Luzespecie',
            'Luz de los secuenciadores sobre la especie (ciudad, industria y mezcla)', 0.8, 0.0, 3.0)
    quitados = []
    for nm in LOSETA_VIEJA:
        o = base.op(nm)
        if o is None:
            continue
        try:
            o.destroy()
            quitados.append(nm)
        except Exception as e:
            info('no pude borrar %s: %s; borralo a mano' % (nm, e))
    quitados += [nm for nm in LOSETA_PARS if remove_par(base, nm)]
    if quitados:
        ok('sin loseta de luz en la celda (la nota se ve en la especie y en las conchas): '
           'quitados %s' % ', '.join(quitados))
    install_luz_conchas(base, page)
    set_render(base)


def install_luz_conchas(base, page):
    """La luz de los secuenciadores en las conchas de la celda (motor v25):
    una capa aditiva sobre sus losetas superiores. Se ve desde la fase 8.
    Motor v58: Luzconchas es su intensidad (antes un interruptor y tres
    ajustes: Luzconchaspulso, Luzconchasreposo, Luzconchasalcance)."""
    p = getattr(base.par, 'Luzconchas', None)
    viejo = p is not None and str(getattr(p, 'style', getattr(p, 'kind', ''))).lower() == 'toggle'
    k = 1.0
    if viejo:
        try:
            k = (float(base.par.Luzconchaspulso.eval()) / 0.35 if has_par(base, 'Luzconchaspulso')
                 else 1.0) if bool(p.eval()) else 0.0
        except Exception:
            k = 1.0
        remove_par(base, 'Luzconchas')
    add_par(base, page, 'float', 'Luzconchas',
            'Luz de los secuenciadores en las conchas (0 apagada, 1 normal)', 1.0, 0.0, 3.0)
    if viejo:
        base.par.Luzconchas = round(max(0.0, min(3.0, k)), 3)
    quitados = [nm for nm in ('Luzconchaspulso', 'Luzconchasreposo', 'Luzconchasalcance')
                if remove_par(base, nm)]
    if viejo or quitados:
        ok('Luzconchas (pagina Vista) es ahora la intensidad de la luz de las conchas (%s)%s'
           % (str(round(float(base.par.Luzconchas.eval()), 2)).replace('.', ','),
              '; quitados %s' % ', '.join(quitados) if quitados else ''))
    mat = make_constant(base, 'mat_luz_conchas', 780, 780, (1.0, 1.0, 1.0))
    set_additive(mat)
    geo = make_instanced(base, 'luz_conchas', 520, 780, 'mat_luz_conchas')
    bien, det = instance_color_ok(geo)
    if not bien:
        fail('luz_conchas no lee el color por instancia (%s): Instance 2 -> Color R/G/B = '
             'r g b, Color Mode = Replace' % det)
    return geo


RITMO_GIRO_OLD = """    if spt > 0 and playing() and not paused:
        angle = (angle + dt * 360.0 / spt) % 360.0"""
RITMO_GIRO_NEW = """    if spt > 0 and playing() and not paused:
        angle = (angle + dt * 360.0 / spt * giro_factor()) % 360.0"""
RITMO_GIRO_FN = """def giro_factor():
    # Giro vivo (fase 6): el motor frena el planeta cuando el mundo deja de
    # cambiar. Sin motor, o antes de la fase 6, vale 1.
    try:
        m = op('motor')
        return float(m.module.giro_factor()) if m is not None else 1.0
    except Exception:
        return 1.0


def rotation(frame=None):"""


def patch_ritmo(base):
    """Ensena a 'ritmo' a multiplicar el giro por el giro vivo del motor.
    Solo cambia el texto: el angulo acumulado (storage) se conserva."""
    r = base.op('ritmo')
    if r is None:
        return False
    t = r.text
    if 'giro_factor()' in t:
        return True
    if RITMO_GIRO_OLD not in t or 'def rotation(frame=None):' not in t:
        info('ritmo: no reconozco su texto; el giro vivo no se aplica')
        return False
    t = t.replace(RITMO_GIRO_OLD, RITMO_GIRO_NEW)
    t = t.replace('def rotation(frame=None):', RITMO_GIRO_FN, 1)
    r.text = t
    ok('ritmo: el giro se multiplica por el giro vivo del motor')
    return True


CAM_EXPR = "parent().op('motor').module.cam('%s', %d, absTime.frame)"


# Lo que el motor no mueve de la camara: giro, pivote y escala en su valor
# neutro. Navegar en el visor de la camara (girar, acercar) los cambia; con un
# giro alrededor de un pivote lejano la camara mira a otra parte y no se ve
# nada (comun v28).
CAM_NEUTRO = (('rx', 0.0), ('ry', 0.0), ('rz', 0.0), ('px', 0.0), ('py', 0.0), ('pz', 0.0),
              ('sx', 1.0), ('sy', 1.0), ('sz', 1.0), ('scale', 1.0))


def camara_neutra(cam):
    """Pone giro, pivote y escala de la camara en su valor neutro. Devuelve
    los parametros que estaban movidos."""
    movidos = []
    for ax, v in CAM_NEUTRO:
        p = getattr(cam.par, ax, None)
        if p is None:
            continue
        try:
            if ax in ('rx', 'ry', 'rz') and "cam('rot'" in (p.expr or ''):
                continue                # comun v72: el giro lo da el motor (camara_del_motor)
        except Exception:
            pass
        try:
            if abs(float(p.eval()) - v) > 1e-6:
                movidos.append(ax)
        except Exception:
            pass
        try:
            p.expr = ''
        except Exception:
            pass
        try:
            p.mode = ParMode.CONSTANT
        except Exception:
            pass
        setp(cam, ax, v)
    return movidos


def set_camera(base):
    """Camara de globo (motor v24): el planeta entero, centrado y tan cerca
    como permite el cuadro. Posicion y planos de recorte los da el motor.
    Si existe 'objetivo' (fase 10) mira a el; si no, mira al centro desde +Z.
    Giro, pivote y escala vuelven a su valor neutro (camara_neutra).
    comun v72: si el proyecto tiene Camfov (fase 10 v12, motor v92), el giro y
    el FOV de la camara los da el motor y no hay Look At (camara_del_motor)."""
    cam = base.op('camara')
    if cam is None:
        fail('no encuentro la camara')
        return False
    good = all(setexpr(cam, ax, CAM_EXPR % ('pos', k)) for k, ax in enumerate(('tx', 'ty', 'tz')))
    obj = base.op('objetivo')
    if obj is not None:
        setp(cam, 'lookat', 'objetivo')
    movidos = camara_neutra(cam)
    if movidos:
        info('camara: %s estaban movidos (se navego en su visor); vuelven a cero. Para mirar '
             'el planeta usa el visor del render, no el de la camara' % ' '.join(movidos))
    setexpr(cam, 'near', CAM_EXPR % ('near', 0))
    setexpr(cam, 'far', CAM_EXPR % ('far', 0))
    if has_par(base, 'Camfov'):
        good = camara_del_motor(base) and good
    if good:
        ok('camara: el globo entero y centrado; retrocede a cada enterramiento')
    else:
        fail('no pude enlazar la camara al motor')
    return good


def camara_del_motor(base):
    """comun v72 (fase 10 v12, motor v92): el giro (rx ry rz, orden xyz) y el FOV
    de la camara los entrega el motor, y la camara deja el Look At. Hace falta
    para la camara rasante: su arriba es la vertical del sitio, no el +Y del
    mundo, y su angular no es el del globo. En globo y superficie el motor da
    el mismo giro que daba el Look At a 'objetivo'."""
    cam = base.op('camara')
    if cam is None:
        return False
    bien = all(setexpr(cam, ax, CAM_EXPR % ('rot', k)) for k, ax in enumerate(('rx', 'ry', 'rz')))
    setmenu(cam, ['rord'], ['xyz'])
    bien = setexpr(cam, 'fov', CAM_EXPR % ('fovcam', 0)) and bien
    if bien:
        setp(cam, 'lookat', '')        # solo si el motor ya da el giro
    return bien


def remove_par(base, name):
    """Quita un parametro propio si existe (parametros obsoletos)."""
    try:
        p = getattr(base.par, name, None)
        if p is None:
            return False
        p.destroy()
        return True
    except Exception as e:
        info('no pude quitar %s: %s' % (name, e))
        return False


LEYENDA_LETRA = 9                    # 15 hasta comun v12 (un 40 % menos)
LEYENDA_LETRA_VIEJA = 15


def legend_expr(fuentes):
    """Texto de la leyenda: las fuentes, o nada si Leyenda esta apagado."""
    return ("(" + " + ".join("parent().op('%s').module.legend(absTime.frame)" % f
                             for f in fuentes) + ") if parent().par.Leyenda else ''")


def set_legend_font(rot):
    """Letra de la leyenda: baja de 15 a 9; respeta un tamano puesto a mano."""
    for n in ('fontsizex', 'fontsize', 'fontsizey'):
        p = getattr(rot.par, n, None) if rot is not None else None
        if p is not None:
            try:
                if abs(float(p.eval()) - LEYENDA_LETRA_VIEJA) < 1e-6:
                    p.val = LEYENDA_LETRA
            except Exception:
                pass


def set_legend(base):
    add_par(base, get_page(base, 'Fase1'), 'toggle', 'Leyenda', 'Mostrar leyenda', True)
    rot = base.op('rotulo')
    set_legend_font(rot)
    if setexpr(rot, 'text', legend_expr(['ritmo', 'motor'])):
        ok('leyenda: tempo + motor (nota incluida); Leyenda la oculta')
    else:
        fail('no pude enlazar la leyenda')


# -----------------------------------------------------------------------------
# GEOMETRIA INSTANCIADA
# -----------------------------------------------------------------------------

def make_phong(base, name, x, y, spec=0.3, shin=20, diff=1.0, amb=None, emit=None):
    m = get_or_make(base, 'phongMAT', name, x, y)
    for ch in 'rgb':
        setp_any(m, ['diff' + ch, 'diffuse' + ch], diff)
        setp_any(m, ['spec' + ch, 'specular' + ch], spec)
        if amb is not None:
            setp_any(m, ['amb' + ch, 'ambient' + ch], amb)
        if emit is not None:
            setp_any(m, ['emit' + ch, 'emission' + ch], emit)
    setp_any(m, ['shininess', 'specularexp'], shin)
    return m


def materiales_formas(base):
    """Pulido: reflejo blanco ancho y fuerte, que se ve en cajas pequenas.
    Poroso: sin reflejo, difuso apagado. El motor ademas les da color y
    forma distintos (lo poroso, rugoso y en tramos)."""
    make_phong(base, 'mat_pulido', 780, 380, spec=1.0, shin=14, diff=1.0, amb=0.25, emit=0.04)
    make_phong(base, 'mat_poroso', 780, 300, spec=0.0, shin=1, diff=0.80, amb=0.10, emit=0.0)


def make_constant(base, name, x, y, rgb):
    m = get_or_make(base, 'constantMAT', name, x, y)
    for ch, v in zip(('colorr', 'colorg', 'colorb'), rgb):
        setp(m, ch, v)
    return m


SPIN_EXPR = "parent().op('ritmo').module.rotation(absTime.frame)"
WOBBLE_EXPR = "parent().op('motor').module.wobble(absTime.frame)"
# comun v49: el giro y el balanceo se calculan una vez por fotograma en el Script CHOP
# 'frame_u'; cada geometria los lee con una expresion simple, que TouchDesigner evalua
# sin pasar por Python (antes, dos llamadas a Python por geometria y fotograma)
SPIN_FRAME = "parent().op('frame_u')['ry']"
WOBBLE_FRAME = "parent().op('frame_u')['rx']"


PLANETA = 'planeta'


def planeta_de(base):
    """comun v52: el Null COMP 'planeta' gira, se balancea y se inclina; las
    geometrias del planeta son sus hijas en la jerarquia 3D (conectadas a su
    salida, en la misma red: no cambia ninguna ruta). Antes cada geometria leia
    el giro de frame_u y TouchDesigner cocinaba las ~300 en cada fotograma.
    ry = giro al tempo, rx = balanceo del eje, rz = inclinacion; orden Ry Rx Rz:
    primero gira sobre su eje, luego el eje se balancea hacia la camara y al
    final se inclina."""
    pl = base.op(PLANETA)
    if pl is None:
        pl = mk(base, 'nullCOMP', PLANETA, -880, 80)
    setexpr(pl, 'ry', SPIN_FRAME)
    setexpr(pl, 'rx', WOBBLE_FRAME)
    setexpr(pl, 'rz', 'parent().par.Tilt')
    setmenu(pl, ['rord'], ['yxz'])
    return pl


def constante(o, name, v):
    """El parametro en modo constante con el valor v (quita su expresion)."""
    p = getattr(o.par, name, None)
    if p is None:
        return False
    try:
        p.expr = ''
    except Exception:
        pass
    try:
        p.mode = ParMode.CONSTANT
    except Exception:
        pass
    try:
        p.val = v
        return True
    except Exception:
        return False


def gira_con_planeta(geo):
    """La geometria gira con el planeta: es hija de 'planeta' (comun v52) o, en un
    proyecto anterior, lee el giro en su propio ry."""
    try:
        if any(getattr(x, 'name', '') == PLANETA for x in (geo.inputCOMPs or [])):
            return True
    except Exception:
        pass
    try:
        e = geo.par.ry.expr or ''
    except Exception:
        return False
    return 'rotation(' in e or 'frame_u' in e


def set_spin(geo):
    """La geometria gira con el planeta: hija de 'planeta' en la jerarquia 3D, y su
    propio giro a cero (lo hereda)."""
    pl = planeta_de(geo.parent())
    try:
        if not any(getattr(x, 'name', '') == PLANETA for x in (geo.inputCOMPs or [])):
            geo.inputCOMPConnectors[0].connect(pl)
    except Exception:
        # sin jerarquia 3D: como antes, el giro en la propia geometria
        setexpr(geo, 'ry', SPIN_FRAME)
        setexpr(geo, 'rx', WOBBLE_FRAME)
        setexpr(geo, 'rz', 'parent().par.Tilt')
        return setmenu(geo, ['rord'], ['yxz'])
    for ax in ('rx', 'ry', 'rz'):
        constante(geo, ax, 0.0)
    return setmenu(geo, ['rord'], ['yxz'])


FRAME_U_CB = r'''# Script CHOP 'frame_u' (comun v49): lo que cambia en cada fotograma y leen muchos
# operadores, calculado una sola vez: el giro del planeta (ry), el balanceo del eje
# (rx) y los uniformes de la piel que dependen del mundo (los canales que pide
# materiales_piel, guardados en 'spec'). Lo recuece el latido en cada fotograma.

def onSetupParameters(scriptOp):
    return


def onCook(scriptOp):
    scriptOp.clear()
    try:
        vals = op('motor').module.canales_frame(scriptOp.fetch('spec', []), absTime.frame)
    except Exception:
        vals = [('ry', 0.0), ('rx', 0.0)]
    scriptOp.numSamples = 1
    for nm, v in vals:
        scriptOp.appendChan(nm)[0] = v
    return
'''


def frame_u_al_dia(base):
    """comun v49: el Script CHOP 'frame_u' (giro, balanceo y uniformes de la piel,
    una vez por fotograma). Conserva los canales que ya pedia."""
    cb = get_or_make(base, 'textDAT', 'frame_u_callbacks', -880, -200)
    cb.text = FRAME_U_CB
    fu = get_or_make(base, 'scriptCHOP', 'frame_u', -880, -60)
    setp_any(fu, ['callbacks', 'callbackdat', 'dat'], 'frame_u_callbacks')
    try:
        fu.cook(force=True)
    except Exception:
        pass
    return fu


GRID_PARS = ('Notapolosur', 'Notapolonorte', 'Fuerarango')


def add_grid_pars(base):
    """Rango de notas de la reticula, en la pagina Fase3. Si estaban en
    otra pagina (version anterior), se mueven conservando su valor. Los
    polos van entre do1 (24) y do8 (108)."""
    page = get_page(base, pagina_de('Notapolosur', 'Fase3'))
    keep = {}
    for nm in GRID_PARS:
        try:
            p = getattr(base.par, nm, None)
            if p is not None and p.page.name != page.name:
                keep[nm] = p.eval()
                p.destroy()
        except Exception:
            pass
    add_par(base, page, 'int', 'Notapolosur', 'Polo sur: nota MIDI (24 do1 - 106)', 24, 24, 106, clamp=True)
    add_par(base, page, 'int', 'Notapolonorte', 'Polo norte: nota MIDI (26 - 108 do8)', 108, 26, 108, clamp=True)
    add_par(base, page, 'menu', 'Fuerarango', 'Notas fuera del rango', 'plegar',
            menu=['plegar', 'ignorar', 'limitar'],
            menu_labels=['Plegar por octavas', 'Ignorar', 'Limitar al polo'])
    for nm, lo, hi in (('Notapolosur', 24, 106), ('Notapolonorte', 26, 108)):
        try:
            p = getattr(base.par, nm)
            p.min, p.max, p.normMin, p.normMax = lo, hi, lo, hi
            p.clampMin = p.clampMax = True
            if nm in keep:
                p.val = max(lo, min(hi, int(keep[nm])))
            elif not (lo <= int(p.eval()) <= hi):
                p.val = max(lo, min(hi, int(p.eval())))
        except Exception:
            pass
    if 'Fuerarango' in keep:
        try:
            base.par.Fuerarango = keep['Fuerarango']
        except Exception:
            pass
    ok('pagina ' + page.name + ': Notapolosur (24, do1), Notapolonorte (108, do8), Fuerarango '
       '(plegar / ignorar / limitar). Cambiar el rango vacia el mundo')
    for nm in GRID_PARS:
        try:
            pg = getattr(base.par, nm).page.name
            if pg != page.name:
                info('%s sigue en la pagina %s: no pude moverlo a %s' % (nm, pg, page.name))
        except Exception:
            pass


def apply_wobble(base):
    """Pone el balanceo en todas las geometrias que giran con el planeta
    (nucleo, reticula, balizas, formas, coronas, estratos)."""
    page = get_page(base, 'Fase3')
    add_par(base, page, 'float', 'Balanceo', BALANCEO_LABEL, 60.0, 0.0, 90.0)
    add_par(base, page, 'float', 'Balanceoper', 'Periodo del balanceo (s)', 90.0, 5.0, 600.0)
    if has_par(base, 'Rotextra'):       # hasta la fase 3 v12: Rotextra apagado = Balanceo 0
        try:
            if not bool(base.par.Rotextra.eval()):
                base.par.Balanceo = 0.0
        except Exception:
            pass
        if remove_par(base, 'Rotextra'):
            ok('parametros de la fase 3: quitado Rotextra (Balanceo 0 apaga el balanceo)')
    _relabel(base, 'Balanceo', BALANCEO_LABEL)
    names, sin_orden = [], []
    for g in list(base.children):
        if g.name == PLANETA or not gira_con_planeta(g):
            continue
        if not set_spin(g):
            sin_orden.append(g.name)
        names.append(g.name)
    piel = [n for n in names if n.startswith(PIEL_PREFIJO)]
    resto = [n for n in names if not n.startswith(PIEL_PREFIJO)]
    ok('balanceo del eje en %d geometrias (%s%s): Balanceo, Balanceoper; giran todas con planeta'
       % (len(names), ', '.join(resto), ' y %d de modelos' % len(piel) if piel else ''))
    for n in sin_orden:
        info('%s: no pude fijar Rotate Order = Ry Rx Rz; ponlo a mano' % n)


# El color por instancia se llama instancer/g/b en el Geometry COMP (pagina
# Instance 2). Las versiones anteriores de este archivo usaban
# instancecolorr/g/b, que no existe: las instancias no cogian su color.
INST_COLOR_PARS = (('r', ['instancer', 'instancecolorr']),
                   ('g', ['instanceg', 'instancecolorg']),
                   ('b', ['instanceb', 'instancecolorb']))
INST_COLOR_MODE = ['instancecolormode', 'instcolormode', 'colormode']


def set_instance_color(geo, name=''):
    """Que la geometria pinte cada instancia con sus canales r g b
    (Color Mode = Replace). Devuelve True si quedo configurada."""
    good = True
    for ch, names in INST_COLOR_PARS:
        if not setp_any(geo, names, ch):
            info('%s: no encontre el color de instancia (%s)' % (name or geo.name, names[0]))
            good = False
    if not setmenu(geo, INST_COLOR_MODE, ['replace'], None):
        info('%s: no pude fijar Instance Color Mode = Replace; ponlo a mano' % (name or geo.name))
    return good


def instance_color_ok(geo):
    """(True/False, detalle): la geometria lee r g b por instancia."""
    if geo is None:
        return False, 'no existe'
    for ch, names in INST_COLOR_PARS:
        val = None
        for n in names:
            try:
                p = getattr(geo.par, n, None)
            except Exception:
                p = None
            if p is not None:
                val = str(p.eval())
                break
        if val != ch:
            return False, '%s = %r' % (names[0], val)
    for n in INST_COLOR_MODE:
        try:
            p = getattr(geo.par, n, None)
        except Exception:
            p = None
        if p is not None:
            v = str(p.eval()).lower()
            if 'replace' not in v:
                return False, '%s = %s' % (n, v)
            break
    return True, ''


def set_additive(mat):
    """Material que suma su color a lo que hay detras (luz): nunca oscurece."""
    a = setp_any(mat, ['blending', 'blend'], True)
    b = setmenu(mat, ['srcblend', 'srcblendcolor'], ['one'], None)
    d = setmenu(mat, ['destblend', 'dstblend', 'destblendcolor'], ['one'], None)
    setp_any(mat, ['depthwrite', 'writedepth'], False)
    if not (a and b and d):
        info('%s: no pude fijar la mezcla aditiva (Blending, Src/Dest = One); '
             'ponla a mano' % mat.name)
    return bool(a and b and d)


# comun v95: el tipo de una Sphere SOP. setp_any(..., 'polymesh') no casa con ningun nombre
# del menu Primitive Type de TouchDesigner: no hacia nada y la esfera se quedaba en
# 'prim', una esfera primitiva de un solo punto (sala_virtual v13 con la esfera de LEDs,
# v26 con la bola de los monigotes). Ahora, por nombre (setmenu, comprobando que no quede
# en 'prim') o, si no, por nombre o etiqueta (menu_por_texto).
TIPO_ESFERA = ['type', 'primtype']                   # el parametro Primitive Type
MALLA_ESFERA = ['polymesh', 'polygonmesh', 'mesh']   # los nombres que se prueban, por orden
TEXTO_MALLA = ['mesh', 'poly']                       # y, si ninguno esta, por nombre o etiqueta


def menu_por_texto(o, nombres, textos):
    """Pone el menu en la primera opcion cuyo nombre o etiqueta contenga uno de
    los textos. Devuelve la opcion elegida o None."""
    for n in nombres:
        p = getattr(o.par, n, None) if o is not None else None
        if p is None:
            continue
        try:
            opciones = list(zip(p.menuNames, p.menuLabels))
        except Exception:
            continue
        for tx in textos:
            for nm, et in opciones:
                if tx in str(nm).lower() or tx in str(et).lower():
                    p.val = nm
                    return nm
    return None


def tipo_esfera(esfera):
    """El Primitive Type de una Sphere SOP ('prim', 'mesh'...), o None si no lo tiene."""
    for n in TIPO_ESFERA:
        try:
            p = getattr(esfera.par, n, None)
            if p is not None:
                return str(p.eval()).lower()
        except Exception:
            pass
    return None


def esfera_en_malla(esfera, nombres=MALLA_ESFERA, textos=TEXTO_MALLA):
    """comun v95: pone una Sphere SOP en malla de poligonos (con vertices), no en la
    esfera primitiva de un punto. Devuelve el tipo elegido o None si sigue en 'prim'."""
    if setmenu(esfera, TIPO_ESFERA, list(nombres), None) and tipo_esfera(esfera) not in (None, 'prim'):
        return tipo_esfera(esfera)
    if menu_por_texto(esfera, TIPO_ESFERA, list(textos)) and tipo_esfera(esfera) not in (None, 'prim'):
        return tipo_esfera(esfera)
    return None


def esfera_medida(geo, nombre, radio=1.0, filas=20, cols=20):
    """comun v95: la esfera de una geometria instanciada. Sphere SOP 'bola' en malla de
    poligonos (esfera_en_malla) y un Transform SOP 'a_la_medida' que la deja de radio
    'radio' y centrada en el origen midiendo sus puntos (medir), como la bola de los
    monigotes de la sala (sala_virtual v26). Devuelve el Transform SOP."""
    bola = mk(geo, 'sphereSOP', 'bola', 0, 120)
    for ax in ('radx', 'rady', 'radz'):
        setp(bola, ax, radio)
    for ax in ('tx', 'ty', 'tz'):
        setp(bola, ax, 0.0)
    tipo = esfera_en_malla(bola)
    setp_any(bola, ['rows'], filas)
    setp_any(bola, ['cols'], cols)
    s = mk(geo, 'transformSOP', 'a_la_medida', 200, 0)
    connect(s, bola, 0)
    b = medir(bola)
    if not tipo or b is None or min(b[1] - b[0], b[3] - b[2], b[5] - b[4]) < 1e-3:
        info('%s/bola: sigue siendo una esfera primitiva (tipo %s, medidas %s); pon a mano Primitive '
             'Type = Polygon Mesh o sus instancias no se colocaran bien' % (nombre, tipo_esfera(bola), b))
    else:
        setmenu(s, ['xord'], ['srt'], 0)
        for q, ax in enumerate('xyz'):
            k = 2.0 * radio / (b[2 * q + 1] - b[2 * q])
            setp(s, 's' + ax, k)
            setp(s, 't' + ax, -0.5 * (b[2 * q] + b[2 * q + 1]) * k)
    return s


def esferas_en_prim(base):
    """comun v95: las Sphere SOP de las geometrias instanciadas de base que siguen en
    'prim' (la esfera primitiva de un punto). Para las autopruebas: debe quedar vacia."""
    malas = []
    for g in list(getattr(base, 'children', [])):
        if str(getattr(g, 'OPType', '')) != 'geometryCOMP':
            continue
        try:
            inst = bool(getattr(g.par, 'instancing', None) or getattr(g.par, 'instance', None))
        except Exception:
            inst = False
        if not inst:
            continue
        for s in list(getattr(g, 'children', [])):
            if str(getattr(s, 'OPType', '')) == 'sphereSOP' and tipo_esfera(s) == 'prim':
                malas.append('%s/%s' % (g.name, s.name))
    return malas


def reparar_esferas_prim(base):
    """comun v96: pone en malla las Sphere SOP de las geometrias instanciadas de base que
    siguen en 'prim'. Son las que montaron fases anteriores al comun v95 (monstruo y
    brotes_mal de la fase 33, por ejemplo) y que no se rehacen hasta relanzar su fase:
    la de make_instanced ya era de radio 1 y centrada, asi que basta con cambiarle el tipo.
    Devuelve (reparadas, las que siguen en prim)."""
    hechas = []
    for nombre in esferas_en_prim(base):
        esfera = base.op(nombre)
        if esfera is not None and esfera_en_malla(esfera):
            hechas.append(nombre)
    return hechas, esferas_en_prim(base)


def make_instanced(base, name, x, y, mat, sop='box', quiet=False, filas=20, cols=20):
    """Geometry COMP 'name' + Script CHOP 'i_name' que pide al motor sus
    instancias. Una caja de 1x1x1 con la base en y=0 (o una esfera de radio
    1 centrada, de filas x cols, o con sop='select:<ruta>' el SOP de un modelo),
    escalada, girada y coloreada por instancia."""
    chop = fresh(base, 'scriptCHOP', 'i_' + name, x - 220, y)
    setp_any(chop, ['callbacks', 'callbackdat', 'dat'], 'formas_callbacks')
    geo = fresh(base, 'geometryCOMP', name, x, y)
    for k in list(geo.children):
        try:
            k.render = False
            k.display = False
        except Exception:
            pass
    if sop.startswith('select:'):
        s = mk(geo, 'selectSOP', 'modelo', 0, 0)
        if not setp_any(s, ['sop', 'sops', 'soppath'], sop.split(':', 1)[1]):
            info('%s: no encontre el parametro SOP del Select SOP; pon a mano %s'
                 % (name, sop.split(':', 1)[1]))
    elif sop == 'rect':                  # comun v53: una lamina de 1 x 1 centrada (el humo)
        s = mk(geo, 'rectangleSOP', 'lamina', 0, 0)
        for ax in ('sizex', 'sizey'):
            setp(s, ax, 1.0)
    elif sop == 'sphere':
        # comun v95: malla de poligonos de radio 1 y centrada (esfera_medida). Hasta la v94,
        # setp_any(..., 'polymesh'), que no casa con el menu: la bola se quedaba en 'prim',
        # una esfera primitiva de un punto, y sus instancias no se colocaban bien.
        s = esfera_medida(geo, name, 1.0, filas, cols)
    else:
        s = mk(geo, 'boxSOP', 'bloque', 0, 0)
        for ax in ('sizex', 'sizey', 'sizez'):
            setp(s, ax, 1.0)
        setp(s, 'ty', 0.5)
    for attr in ('render', 'display'):
        try:
            setattr(s, attr, True)
        except Exception:
            pass
    setp(geo, 'instanceop', 'i_' + name)
    setp_any(geo, ['instancing', 'instance'], True)
    for par_name, ch in [('instancetx', 'tx'), ('instancety', 'ty'), ('instancetz', 'tz'),
                         ('instancerx', 'rx'), ('instancery', 'ry'), ('instancerz', 'rz'),
                         ('instancesx', 'sx'), ('instancesy', 'sy'), ('instancesz', 'sz')]:
        if not setp(geo, par_name, ch):
            info('%s: no encontre %s' % (name, par_name))
    setmenu(geo, ['instancerord'], ['xyz'], 0)
    set_instance_color(geo, name)
    set_spin(geo)
    setp(geo, 'material', mat)
    try:
        chop.cook(force=True)
    except Exception:
        pass
    if not quiet:
        ok('%s: geometria instanciada desde i_%s, gira con el planeta' % (name, name))
    return geo


# El color x dimmer de cada luz lo da el motor: la Light COMP llama a su color
# cr cg cb (no lightcolorr...), y asi no depende del nombre.
LUZ_COL = "parent().op('motor').module.luz_color('%s', %d, absTime.frame)"
COLOR_LUZ = ('c%s', 'lightcolor%s')      # nombres del color de una Light COMP, por orden


def color_luz(luz, rgb):
    """Fija el color de una Light COMP (cr cg cb). Devuelve el nombre usado."""
    usado = None
    for ch, v in zip('rgb', rgb):
        usado = setp_any(luz, [pat % ch for pat in COLOR_LUZ], v) or usado
    return usado


def color_luz_expr(luz, exprs):
    """Pone expresiones al color de una Light COMP (cr cg cb)."""
    usado = None
    for ch, e in zip('rgb', exprs):
        for pat in COLOR_LUZ:
            if setexpr(luz, pat % ch, e):
                usado = pat % ch
                break
    return usado


MODULAR_U = "parent().op('motor').module.modular_uniforme('%s', %d, absTime.frame)"
PIEL_U = "parent().op('motor').module.piel_uniforme('%s', %d, absTime.frame)"
PIEL_UNIFORMES = [
    ('uFamilia', ('%d', '0', '0', '0')),
    ('uLuz0', ("parent().op('luz_principal').par.tx", "parent().op('luz_principal').par.ty",
               "parent().op('luz_principal').par.tz", '0')),
    ('uLuz0Col', tuple(LUZ_COL % ('luz_principal', k) for k in range(3)) + ('0',)),
    ('uLuz1', ("parent().op('luz_relleno').par.tx", "parent().op('luz_relleno').par.ty",
               "parent().op('luz_relleno').par.tz", '0')),
    ('uLuz1Col', tuple(LUZ_COL % ('luz_relleno', k) for k in range(3)) + ('0',)),
    ('uLuz2', ("parent().op('luz_destello').par.tx", "parent().op('luz_destello').par.ty",
               "parent().op('luz_destello').par.tz", '0')),
    ('uLuz2Col', tuple(LUZ_COL % ('luz_destello', k) for k in range(3)) + ('0',)),
    ('uAmbiente', ('0.16', '0.16', '0.18', '0')),
    ('uVentanas', ("parent().op('motor').module.ventanas_luz(absTime.frame)", '0', '0', '0')),  # fase 17
    ('uNiebla', tuple(MODULAR_U % ('niebla', k) for k in range(4))),           # fase 19
    ('uNieblaCol', tuple(MODULAR_U % ('nieblacol', k) for k in range(4))),
    ('uGlitch', tuple(MODULAR_U % ('glitch', k) for k in range(4))),
    # fase 11 v5: terreno, pisos, borde tintado y agua (uTerreno.x y .w los pone materiales_piel)
    ('uTerreno', ('0', PIEL_U % ('uTerreno', 1), PIEL_U % ('uTerreno', 2), '0')),
    ('uPisos', tuple(PIEL_U % ('uPisos', k) for k in range(3)) + ('0',)),
    ('uBorde', (PIEL_U % ('uBorde', 0), '0', '0', '0')),
    ('uViento', ("parent().op('frame_u')['viento_amp']", "parent().op('frame_u')['viento_lfo']",
                 "parent().op('frame_u')['humo_t']", '2')),          # motor v77: el vaiven en la GPU
] + [(nm % k, tuple(PIEL_U % (nm % k, q) for q in range(4)))
     for k in range(3) for nm in ('uTinte%d', 'uTinteCol%d')] + [
    ('uAgua', (PIEL_U % ('uAgua', 0), '0', '0', '0')),
    # fase 11 v8: hojas, bancales y mesetas
    ('uHojas', (PIEL_U % ('uHojas', 0), '0', '0', '0')),
    ('uCultivo', tuple(PIEL_U % ('uCultivo', q) for q in range(4))),
    ('uBancal', tuple(PIEL_U % ('uBancal', q) for q in range(4))),
    ('uRiego', tuple(PIEL_U % ('uRiego', q) for q in range(3)) + ('0',)),
    # fase 11 v10: la fachada de la ciudad (alto de planta, ancho de vano) y el tinte de las ventanas
    ('uCiudad', tuple(PIEL_U % ('uCiudad', q) for q in range(3)) + ('0',)),
    ('uSeq1', tuple(PIEL_U % ('uSeq1', q) for q in range(3)) + ('0',)),
    ('uSeq2', tuple(PIEL_U % ('uSeq2', q) for q in range(3)) + ('0',)),
    # comun v62: los bocetos del terreno los dibuja el shader (materiales_piel los deja
    # a 0 en las demas familias)
    ('uBoceto', ('parent().par.Bocetoseq1', 'parent().par.Bocetoseq2', 'parent().par.Bocetoconchas',
                 'parent().par.Bocetoreticula')),
    ('uBocetoCol', ('parent().par.Colorbocetor', 'parent().par.Colorbocetog', 'parent().par.Colorbocetob', '0')),
    ('uNoche', (PIEL_U % ('uNoche', 0), '0', '0', '0')),      # fase 28: la noche de enterramiento
    # comun v75 (motor v97): el oceano y los volcanes (solo mat_piel_tierra; a 0 en las demas)
    ('uOceano', tuple(PIEL_U % ('uOceano', q) for q in range(4))),
    # comun v77 (motor v99): la pradera (solo mat_piel_pradera): cuantas matas y su tamano
    ('uPradera', (PIEL_U % ('uPradera', 0), PIEL_U % ('uPradera', 1), '0', '0')),
    # comun v78 (motor v100): cuanto se ven las conchas como tierra (solo mat_piel_estrato)
    # comun v89 (motor v120): y de que es el suelo de las islas (y: 0 naturaleza, 1 ciudad, 2 industria)
    ('uTierra', (PIEL_U % ('uTierra', 0), PIEL_U % ('uTierra', 1), '0', '0')),
] + [('uVolcan%d' % k, tuple(PIEL_U % ('uVolcan%d' % k, q) for q in range(4))) for k in range(3)]
# comun v67 (fases 25 y 29): plastico (las inclusiones) y vidrio (la fulgurita)
FAMILIAS_PIEL = ['mineral', 'dosel', 'ciudad', 'tierra', 'agua', 'plastico', 'vidrio', 'pradera',     # comun v77: 7, la pradera
                 'estrato',                         # comun v78: 8, las conchas como capas de tierra
                 'mal']                             # comun v82 (fase 33): 9, el juego (brotes del mal y monstruo)
# familias que no necesitan los focos del tinte ni los pisos: constantes (no se evaluan).
# comun v92: la ciudad (y la industria) si se tine con la luz de los secuenciadores; solo
# los pisos le sobran (SIN_PISOS)
SIN_TINTE = ('agua', 'plastico', 'vidrio', 'mal')
SIN_PISOS = ('ciudad',)
PIEL_SAMPLERS = [('sAlturas', 'alturas'), ('sRampa', 'rampa_hipso'), ('sCultivo', 'cultivos')]


_RE_PIEL = re.compile(r"piel_uniforme\('([^']+)', (\d+)")
_RE_LUZ = re.compile(r"luz_color\('([^']+)', (\d+)")
_RE_MOD = re.compile(r"modular_uniforme\('([^']+)', (\d+)")


def _por_frame_u(v, spec):
    """comun v49: un valor de uniforme que llamaba a Python en cada fotograma pasa a
    leer su canal de 'frame_u' (una expresion simple, sin Python); el canal queda
    en spec para que frame_u lo calcule. Los demas valores, tal cual."""
    if not isinstance(v, str) or 'module.' not in v:
        return v
    for rx, tipo in ((_RE_PIEL, 'piel'), (_RE_LUZ, 'luz'), (_RE_MOD, 'mod')):
        mt = rx.search(v)
        if mt:
            canal = '%s_%s_%s' % (tipo, mt.group(1), mt.group(2))
            spec[canal] = (canal, tipo, mt.group(1), int(mt.group(2)))
            return "parent().op('frame_u')['%s']" % canal
    if 'ventanas_luz(' in v:
        spec['ventanas'] = ('ventanas', 'ventanas', '', 0)
        return "parent().op('frame_u')['ventanas']"
    return v


def _uniforme(mat, k, nombre, valores):
    """Uniforme vec4 k del GLSL MAT (pagina Vectors): nombre y cuatro valores,
    numeros o expresiones."""
    bien = setp(mat, 'vec%dname' % k, nombre)
    for comp, v in zip('xyzw', valores):
        par = 'vec%dvalue%s' % (k, comp)
        try:
            bien = setp(mat, par, float(v)) and bien
        except ValueError:
            bien = setexpr(mat, par, v) and bien
    return bien


ALTURAS_CB = r'''# Script TOP 'alturas' (fase 11 v5): el mapa de alturas del relieve que pide
# al motor (lat/lon, 512 x 256, float32): r el relieve sobre el suelo local,
# g el radio del suelo y, desde el motor v80, b de quien es el relieve (1 el SEQ2,
# 0 los montes boscosos del SEQ1). El motor lo recuece solo cuando el mapa cambia.

def onSetupParameters(scriptOp):
    return


def onCook(scriptOp):
    try:
        a = op('motor').module.alturas_array()
    except Exception as e:
        a = None
        print('AVISO  alturas: %s' % e)
    if a is not None:
        scriptOp.copyNumpyArray(a)
    return
'''


CULTIVOS_CB = r'''# Script TOP 'cultivos' (fase 11 v8): los hibridos de la naturaleza que pide
# al motor (lat/lon, 512 x 256, float32): r el relieve sin aterrazar, g el tope
# de los bancales, b desde donde se inundan, a el nivel de la meseta (+10 con
# acequia). El motor lo recuece solo cuando cambia.

def onSetupParameters(scriptOp):
    return


def onCook(scriptOp):
    try:
        a = op('motor').module.cultivos_array()
    except Exception as e:
        a = None
        print('AVISO  cultivos: %s' % e)
    if a is not None:
        scriptOp.copyNumpyArray(a)
    return
'''


def mapas_terreno(base):
    """Las texturas del terreno (fase 11 v5): el Script TOP 'alturas' (el mapa
    de alturas del motor, float32) y el Ramp TOP 'rampa_hipso' con sus claves en
    la tabla 'rampa_hipso_claves' (los pisos de color; el motor la reescribe si
    cambian Limitebosque o Limitenieve). Devuelve True si estan."""
    bien = True
    cb = get_or_make(base, 'textDAT', 'alturas_callbacks', 960, 1180)
    cb.text = ALTURAS_CB
    top = get_or_make(base, 'scriptTOP', 'alturas', 1180, 1180)
    bien = bool(setp_any(top, ['callbacks', 'callbackdat', 'dat'], 'alturas_callbacks')) and bien
    if not (setmenu(top, ['format', 'pixelformat'], ['rgba32float', '32bit float (RGBA)'])
            or setp_any(top, ['format', 'pixelformat'], 'rgba32float')):
        info('alturas: pon a mano Pixel Format = 32-bit float (RGBA) en el Script TOP')
    try:
        top.cook(force=True)
    except Exception:
        pass
    cb2 = get_or_make(base, 'textDAT', 'cultivos_callbacks', 960, 1260)     # fase 11 v8
    cb2.text = CULTIVOS_CB
    cu = get_or_make(base, 'scriptTOP', 'cultivos', 1180, 1260)
    bien = bool(setp_any(cu, ['callbacks', 'callbackdat', 'dat'], 'cultivos_callbacks')) and bien
    if not (setmenu(cu, ['format', 'pixelformat'], ['rgba32float', '32bit float (RGBA)'])
            or setp_any(cu, ['format', 'pixelformat'], 'rgba32float')):
        info('cultivos: pon a mano Pixel Format = 32-bit float (RGBA) en el Script TOP')
    try:
        cu.cook(force=True)
    except Exception:
        pass
    tab = get_or_make(base, 'tableDAT', 'rampa_hipso_claves', 960, 1100)
    try:
        m = base.op('motor').module
        tab.clear()
        for f in m.rampa_filas(m.cfg()):
            tab.appendRow(f)
    except Exception:
        bien = False
    ramp = get_or_make(base, 'rampTOP', 'rampa_hipso', 1180, 1100)
    bien = bool(setp_any(ramp, ['dat'], 'rampa_hipso_claves')) and bien
    setmenu(ramp, ['type'], ['horizontal'])
    setmenu(ramp, ['outputresolution'], ['custom'])
    setp_any(ramp, ['resolutionw'], 256)
    setp_any(ramp, ['resolutionh'], 1)
    return bien


def _samplers(mat):
    """Los samplers de la piel: sAlturas (el mapa de alturas) y sRampa (los
    pisos). True si se pudieron enlazar."""
    try:                             # TouchDesigner 2022+: la pagina Samplers es una secuencia
        sec = mat.seq.sampler
        if sec.numBlocks < len(PIEL_SAMPLERS):
            sec.numBlocks = len(PIEL_SAMPLERS)
    except Exception:
        pass
    bien = True
    for k, (nombre, top) in enumerate(PIEL_SAMPLERS):
        bien = bool(setp(mat, 'sampler%dname' % k, nombre)) and bien
        bien = bool(setp_any(mat, ['sampler%dtop' % k], top)) and bien
        setmenu(mat, ['sampler%dextendu' % k], ['repeat'])
        setmenu(mat, ['sampler%dextendv' % k], ['hold'])
    return bien


def materiales_piel(base):
    """El shader de la piel (fase 12): un GLSL MAT por familia de material
    (mat_piel_mineral, mat_piel_dosel, mat_piel_ciudad; desde la fase 11 v5,
    mat_piel_tierra para el relieve y mat_piel_agua para los rios) que lee la
    rugosidad del alfa de cada instancia, y mat_respaldo (Phong) para
    Materialrespaldo. Tambien las texturas del terreno (mapas_terreno)."""
    boceto_pars(base)                # comun v62: uBoceto lee los interruptores
    vdat = get_or_make(base, 'textDAT', 'piel_vertex', 1180, 1020)
    vdat.text = PIEL_VERTEX
    pdat = get_or_make(base, 'textDAT', 'piel_pixel', 1180, 940)
    pdat.text = PIEL_PIXEL
    mapas = mapas_terreno(base)
    malos, sin_rampa = [], []
    spec = {}                        # comun v49: los canales de frame_u que leen los uniformes
    for k, fam in enumerate(FAMILIAS_PIEL):
        mat = get_or_make(base, 'glslMAT', 'mat_piel_' + fam, 1400, 1020 - 80 * k)
        bien = bool(setp_any(mat, ['vdat', 'vertexdat'], 'piel_vertex'))
        bien = bool(setp_any(mat, ['pdat', 'pixeldat'], 'piel_pixel')) and bien
        try:                         # TouchDesigner 2022+: la pagina Vectors es una secuencia
            sec = mat.seq.vec
            if sec.numBlocks < len(PIEL_UNIFORMES):
                sec.numBlocks = len(PIEL_UNIFORMES)
        except Exception:
            pass
        rampa = _samplers(mat) and mapas
        if not rampa:
            sin_rampa.append(mat.name)
        for q, (nombre, valores) in enumerate(PIEL_UNIFORMES):
            vals = tuple(v % k if '%d' in v else v for v in valores)
            vals = tuple(_por_frame_u(v, spec) for v in vals)     # comun v49
            if nombre == 'uTerreno':
                vals = ('1' if fam == 'tierra' else '0',) + vals[1:3] + ('1' if rampa else '0',)
            elif fam in SIN_TINTE and (nombre.startswith('uTinte') or nombre in ('uPisos', 'uBorde')):
                vals = ('0', '0', '0', '0')
            elif fam in SIN_PISOS and nombre == 'uPisos':                  # comun v92
                vals = ('0', '0', '0', '0')
            elif nombre.startswith('uBoceto') and fam != 'tierra':     # comun v62
                vals = ('0', '0', '0', '0')
            elif nombre.startswith('uVolcan') and fam != 'tierra':     # comun v75
                vals = ('0', '0', '0', '0')
            elif nombre in ('uOceano', 'uPradera') and fam not in ('tierra', 'pradera'):     # comun v77
                vals = ('0', '0', '0', '0')
            elif nombre == 'uTierra' and fam not in ('estrato', 'tierra'):    # comun v78 (v89: y el suelo de las islas)
                vals = ('0', '0', '0', '0')
            bien = _uniforme(mat, q, nombre, vals) and bien
        if not bien:
            malos.append(mat.name)
    fu = frame_u_al_dia(base)        # los uniformes que cambian con el mundo, una vez por fotograma
    try:
        fu.store('spec', sorted(spec.values()))
        fu.cook(force=True)
    except Exception:
        pass
    make_phong(base, 'mat_respaldo', 1400, 780, spec=0.5, shin=24, diff=1.0, amb=0.22, emit=0.03)
    if malos:
        info('%s: no pude fijar los shaders o los uniformes (Vertex/Pixel Shader = piel_vertex / '
             'piel_pixel; Vectors: uFamilia, uLuz0...); si la piel no se ve, Materialrespaldo'
             % ', '.join(malos))
    else:
        ok('shader de la piel: mat_piel_mineral, mat_piel_dosel, mat_piel_ciudad, mat_piel_tierra, '
           'mat_piel_agua, mat_piel_plastico, mat_piel_vidrio y mat_piel_mal (GLSL), mat_respaldo (Phong)')
    if sin_rampa:
        info('%s: no pude enlazar los samplers sAlturas (TOP alturas) y sRampa (TOP rampa_hipso) en la '
             'pagina Samplers; sin ellos no se levanta el relieve' % ', '.join(sin_rampa[:2]))
    return not malos


# -----------------------------------------------------------------------------
# MODELOS DE LA PIEL (fase 11): los SOP de cada modelo, dentro de 'modelos'
# -----------------------------------------------------------------------------
# Cada pieza es un Transform SOP sobre una caja o un prisma hexagonal unidad
# (centrados en el origen, de lado 1); el modelo es su Merge, y su salida el
# Null 'salida'. Las geometrias instanciadas lo traen con un Select SOP.

def unir(src, dst, k):
    try:
        src.outputConnectors[0].connect(dst)
        return True
    except Exception:
        return connect(dst, src, k)


def medir(sop):
    """(xmin, xmax, ymin, ymax, zmin, zmax) de los puntos de un SOP, o None
    si no se pueden leer."""
    try:
        pts = list(sop.points)
        if not pts:
            return None
        xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
        return min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)
    except Exception:
        return None


def a_la_unidad(comp, sop, nombre, ajustadas):
    """Un Transform SOP que deja el SOP en el cubo unidad centrado, midiendo
    sus puntos: si algun parametro de la caja o del prisma no se fijo (radio,
    alto, centro), las piezas no se deforman."""
    aj = mk(comp, 'transformSOP', sop.name + '_unidad', 100, sop.nodeY)
    connect(aj, sop, 0)
    b = medir(sop)
    if b is not None:                # el hexagono no mide lo mismo en x y en z: escala comun
        kxz = 1.0 / max(1e-6, b[1] - b[0], b[5] - b[4])
        k = [kxz, 1.0 / max(1e-6, b[3] - b[2]), kxz]
        c = [(b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0, (b[4] + b[5]) / 2.0]
        if max(abs(v - 1.0) for v in k) > 1e-3 or max(abs(v) for v in c) > 1e-3:
            ajustadas.append('%s/%s' % (nombre, sop.name))
        setmenu(aj, ['xord'], ['srt'], 0)
        for q, ax in enumerate('xyz'):
            setp(aj, 's' + ax, k[q])
            setp(aj, 't' + ax, -c[q] * k[q])
    return aj


def punta_arriba(comp, cono):
    """El cono con la punta hacia +Y: si el Tube SOP deja el radio 0 abajo (el
    orden de rad1 y rad2 depende de la version), se le da la vuelta midiendo
    sus puntos."""
    xf = mk(comp, 'transformSOP', 'cono_arriba', 100, cono.nodeY - 60)
    connect(xf, cono, 0)
    try:
        pts = list(cono.points)
        if pts:
            ys = [p.y for p in pts]
            arriba = [abs(p.x) + abs(p.z) for p in pts if p.y > (max(ys) + min(ys)) / 2.0]
            abajo = [abs(p.x) + abs(p.z) for p in pts if p.y <= (max(ys) + min(ys)) / 2.0]
            if arriba and abajo and max(arriba) > max(abajo):
                setp(xf, 'rx', 180.0)
    except Exception:
        pass
    return xf


def construir_modelo(modelos, nombre, prims, x, y, ajustadas):
    comp = fresh(modelos, 'baseCOMP', nombre, x, y)
    fuentes = {}
    if any(p[0] == 'caja' for p in prims):
        caja = mk(comp, 'boxSOP', 'caja', 0, 0)
        for ax in ('sizex', 'sizey', 'sizez'):
            setp(caja, ax, 1.0)
        for ax in ('tx', 'ty', 'tz'):
            setp(caja, ax, 0.0)
        fuentes['caja'] = a_la_unidad(comp, caja, nombre, ajustadas)
    if any(p[0] == 'hexa' for p in prims):
        hexa = mk(comp, 'tubeSOP', 'hexa', 0, -120)
        bien = all([setp_any(hexa, ['rad1'], 0.5), setp_any(hexa, ['rad2'], 0.5),
                    setp(hexa, 'height', 1.0), setp_any(hexa, ['cols', 'columns'], 6)])
        setp_any(hexa, ['rows'], 2)
        setp_any(hexa, ['caps', 'endcaps', 'capends'], True)
        setmenu(hexa, ['orient', 'orientation'], ['y'], 1)
        for ax in ('tx', 'ty', 'tz'):
            setp(hexa, ax, 0.0)
        if not bien:
            info('%s: no pude fijar el prisma hexagonal (Tube SOP: radio 0,5, alto 1, 6 columnas, '
                 'eje Y, con tapas); ponlo a mano en modelos/%s/hexa' % (nombre, nombre))
        fuentes['hexa'] = a_la_unidad(comp, hexa, nombre, ajustadas)
    if any(p[0] == 'bola' for p in prims):       # fase 11 v5: copas redondas (pocas caras)
        bola = mk(comp, 'sphereSOP', 'bola', 0, -240)
        for ax in ('radx', 'rady', 'radz'):
            setp(bola, ax, 0.5)
        if not esfera_en_malla(bola, ['polygon', 'poly'], ['polygon', 'poly']):   # comun v95: nunca 'prim'
            info('%s: modelos/%s/bola sigue siendo una esfera primitiva; pon a mano Primitive Type = '
                 'Polygon' % (nombre, nombre))
        setp_any(bola, ['rows'], 6)
        setp_any(bola, ['cols'], 10)
        for ax in ('tx', 'ty', 'tz'):
            setp(bola, ax, 0.0)
        fuentes['bola'] = a_la_unidad(comp, bola, nombre, ajustadas)
    if any(p[0] == 'cono' for p in prims):       # fase 11 v5: coniferas (Tube SOP con un radio 0)
        cono = mk(comp, 'tubeSOP', 'cono', 0, -360)
        setp_any(cono, ['rad1'], 0.5)
        setp_any(cono, ['rad2'], 0.0)
        setp(cono, 'height', 1.0)
        setp_any(cono, ['cols', 'columns'], 8)
        setp_any(cono, ['rows'], 2)
        setp_any(cono, ['caps', 'endcaps', 'capends'], True)
        setmenu(cono, ['orient', 'orientation'], ['y'], 1)
        for ax in ('tx', 'ty', 'tz'):
            setp(cono, ax, 0.0)
        fuentes['cono'] = a_la_unidad(comp, punta_arriba(comp, cono), nombre, ajustadas)
    todo = mk(comp, 'mergeSOP', 'todo', 400, 0)
    for k, p in enumerate(prims):
        xf = mk(comp, 'transformSOP', 'p%d' % k, 200, -60 * k)
        connect(xf, fuentes[p[0]], 0)
        for ax, v in zip(('tx', 'ty', 'tz', 'sx', 'sy', 'sz', 'rx', 'ry', 'rz'), p[1:10]):
            setp(xf, ax, float(v))
        setmenu(xf, ['xord'], ['srt'], 0)
        setmenu(xf, ['rord'], ['xyz'], 0)
        unir(xf, todo, k)
    fin = todo
    if nombre in getattr(m_motor_facetados, 'lista', ()):
        # comun v97 (motor v129): normales planas (puntos unicos por cara): el talud de la
        # corta aplastado por la instancia ya no se ve redondeado
        fin = mk(comp, 'facetSOP', 'facetas', 500, 0)
        connect(fin, todo, 0)
        bien = setp_any(fin, ['unique', 'uniquepoints'], True) and \
            setp_any(fin, ['postnml', 'postcomputenml', 'computenormals'], True)
        if not bien:
            info('%s: no pude fijar el Facet SOP (Unique Points y Post-Compute Normals); ponlo a mano en '
                 'modelos/%s/facetas' % (nombre, nombre))
    out = mk(comp, 'nullSOP', 'salida', 600, 0)
    connect(out, fin, 0)
    for attr in ('render', 'display'):
        try:
            setattr(out, attr, True)
        except Exception:
            pass
    return comp


class m_motor_facetados(object):
    """comun v97: los modelos con normales planas (MODELOS_FACETADOS del motor), que
    construir_modelos fija antes de construirlos."""
    lista = ()


EJEMPLAR_CB = r'''# Script SOP de un ejemplar de la biblioteca (fase 11 v8): pide al motor la
# malla del ejemplar con el nombre de su COMP (veg_<modelo>_<variante>_<derivacion>
# y _lod, la version lejana con tarjetas de racimo) y la escribe una vez: ramas
# (tubos de 4 o 5 lados) y hojas facetadas. Atributos: N y uv = (tipo,
# profundidad en la copa, nivel de rama). Solo se recuece si cambia la
# biblioteca (Variantes).
# comun v73 (motor v93): pide cfg_malla() y no cfg(). Un Script SOP queda colgado
# de cada parametro que lee al cocinarse; con cfg() entero se rehacia al cambiar
# cualquiera, y Loncentral (fase 22) cambia en cada fotograma con el planeta
# girando: las 160 mallas, 1 s por fotograma.

def onSetupParameters(scriptOp):
    return


def onCook(scriptOp):
    scriptOp.clear()
    try:
        m = parent(2).op('motor').module
        c = m.cfg_malla() if hasattr(m, 'cfg_malla') else m.cfg()
        P, Nn, U, T = m.malla_ejemplar(scriptOp.parent().name, c)
    except Exception as e:
        print('AVISO  %s: %s' % (scriptOp.parent().name, e))
        return
    for nm in ('N', 'uv'):
        try:
            scriptOp.pointAttribs.create(nm, (0.0, 0.0, 0.0))
        except Exception:
            pass
    pts = []
    for k in range(len(P)):
        p = scriptOp.appendPoint()
        p.P = P[k]
        try:
            p.N = Nn[k]
            p.uv = U[k]
        except Exception:
            pass
        pts.append(p)
    for a, b, c in T:
        poly = scriptOp.appendPoly(3, closed=True, addPoints=False)
        poly[0].point = pts[a]
        poly[1].point = pts[b]
        poly[2].point = pts[c]
    return
'''


def ejemplares_al_dia(base):
    """comun v73: el callback de las mallas de la biblioteca (modelos/ejemplar_callbacks)
    al dia en un proyecto ya montado, lance la fase que lance. Devuelve si lo ha cambiado."""
    mo = base.op('modelos')
    cb = mo.op('ejemplar_callbacks') if mo is not None else None
    if cb is None or cb.text == EJEMPLAR_CB:
        return False
    cb.text = EJEMPLAR_CB
    ok('biblioteca: las mallas ya no dependen de todos los parametros (se rehacian en cada fotograma '
       'con el planeta girando)')
    return True


def construir_ejemplar(modelos, nombre, x, y):
    """Fase 11 v8: el COMP de un ejemplar de la biblioteca, con su Script SOP
    (callbacks: modelos/ejemplar_callbacks) y la salida."""
    comp = fresh(modelos, 'baseCOMP', nombre, x, y)
    s = mk(comp, 'scriptSOP', 'malla', 0, 0)
    setp_any(s, ['callbacks', 'callbackdat', 'dat'], '../ejemplar_callbacks')
    out = mk(comp, 'nullSOP', 'salida', 200, 0)
    connect(out, s, 0)
    for attr in ('render', 'display'):
        try:
            setattr(out, attr, True)
        except Exception:
            pass
    return comp


def construir_modelos(base, m, solo_nuevos=False):
    """Los SOP de cada modelo del motor, dentro de 'modelos' (fase 11). Con
    solo_nuevos conserva los que ya estan y anade los que falten (los de una
    fase posterior). Devuelve (modelos, modelos hechos, piezas, ajustadas)."""
    modelos = base.op('modelos')
    if modelos is None or not solo_nuevos:
        modelos = fresh(base, 'baseCOMP', 'modelos', 1100, 900)
    ajustadas = []
    hechos = piezas = 0
    m_motor_facetados.lista = tuple(getattr(m, 'MODELOS_FACETADOS', ()))     # comun v97
    for k, nm in enumerate(sorted(m.MODELOS)):
        if solo_nuevos and modelos.op(nm) is not None:
            continue
        construir_modelo(modelos, nm, m.MODELOS[nm], (k % 8) * 220, -(k // 8) * 160, ajustadas)
        hechos += 1
        piezas += len(m.MODELOS[nm])
    # fase 11 v8: la biblioteca de ejemplares (un Script SOP por ejemplar)
    cb = get_or_make(modelos, 'textDAT', 'ejemplar_callbacks', -440, 200)
    cb.text = EJEMPLAR_CB
    c = m.cfg()
    m.VARIANTES_TD = 0
    m.biblioteca(c)
    nombres = m.ejemplares_de(c)
    fila0 = len(m.MODELOS) // 8 + 2
    for k, nm in enumerate(nombres):
        if solo_nuevos and modelos.op(nm) is not None:
            continue
        construir_ejemplar(modelos, nm, (k % 12) * 220, -(fila0 + k // 12) * 160)
        hechos += 1
    m.VARIANTES_TD = m.variantes(c)
    try:
        base.op('motor').store('variantes_td', m.VARIANTES_TD)
    except Exception:
        pass
    # comun v47 (fase 11 v10): la biblioteca de la ciudad, un Script SOP por ejemplar
    # (el mismo callback: el motor reconoce edi_<diseno>_<v>)
    m.VARIANTES_CIU_TD = 0
    m.VARIANTES_IND_TD = 0                  # comun v48: la industria, con sus variantes
    m.biblioteca_ciudad(c)
    edis = m.edificios_de(c)
    fila1 = fila0 + len(nombres) // 12 + 2
    for k, nm in enumerate(edis):
        if solo_nuevos and modelos.op(nm) is not None:
            continue
        construir_ejemplar(modelos, nm, (k % 12) * 220, -(fila1 + k // 12) * 160)
        hechos += 1
    m.VARIANTES_CIU_TD = m.variantes_ciudad(c)
    m.VARIANTES_IND_TD = m.variantes_ind(c)
    try:
        base.op('motor').store('variantes_ciu_td', m.VARIANTES_CIU_TD)
        base.op('motor').store('variantes_ind_td', m.VARIANTES_IND_TD)
    except Exception:
        pass
    return modelos, hechos, piezas, ajustadas


def catalogo_al_dia(base, m):
    """La tabla 'catalogo' con las filas por defecto del motor, salvo que se
    haya editado a mano (entonces se conserva y se avisa de lo que no existe).
    Devuelve el numero de filas o None si se conserva la editada."""
    if hasattr(m, 'tablas_releer'):     # comun v98: el motor relee la tabla en este mismo fotograma
        m.tablas_releer()
    filas_def = [list(m.CATALOGO_COLS)] + [[str(x) for x in f] for f in m.CATALOGO_FILAS]
    cat = get_or_make(base, 'tableDAT', 'catalogo', -440, -480)
    actual = [[cell.val for cell in cat.row(r)] for r in range(cat.numRows)]
    if not actual or actual[0][:5] != list(m.CATALOGO_COLS) or actual == cat.fetch('defecto', None):
        cat.clear()
        for f in filas_def:
            cat.appendRow(f)
        cat.store('defecto', filas_def)
        if hasattr(m, 'tablas_releer'):
            m.tablas_releer()
        return len(filas_def) - 1
    if actual == filas_def:
        cat.store('defecto', filas_def)
        return len(filas_def) - 1
    if actual != filas_def:
        for r in actual[1:]:
            if len(r) > 4 and r[4] not in m.MODELOS and r[4] not in m.ETAPAS and r[4] not in m.PLANTAS \
                    and r[4] not in m.FORMAS and r[4] not in m.CIUDAD_FORMAS and r[4] not in m.DISENOS \
                    and not m.es_edificio(r[4]):
                fail('catalogo: el modelo o etapa %r no existe; se ignora' % r[4])
    return None


def instanciar_modelos(base, m):
    """Las geometrias de los modelos de la piel, las que pide el motor para el
    nivel actual: en la fase 11, pulida (mat_pulido) y porosa (mat_poroso);
    desde la fase 12, una por modelo, con el shader de su familia, la
    rugosidad en el canal 'a' y Materialrespaldo para volver a un Phong. Borra
    las que hubiera."""
    c = m.cfg()
    doce = c['nivel'] >= 12
    if doce:
        materiales_piel(base)
    for nm in [o.name for o in base.children if o.name.startswith(PIEL_PREFIJO)]:
        for viejo in (nm, 'i_' + nm):
            o = base.op(viejo)
            if o is not None:
                try:
                    o.destroy()
                except Exception:
                    pass
    modelos = base.op('modelos')
    geos, sin_color, sin_alfa = m.geometrias_piel(c), [], []
    for k, (g, mo, mat) in enumerate(geos):
        geo = make_instanced(base, g, 1400 + (k % 8) * 180, 600 - (k // 8) * 110, mat,
                             sop='select:%s/%s/salida' % (modelos.path, mo), quiet=True)
        if not instance_color_ok(geo)[0]:
            sin_color.append(g)
        if doce and not mo.startswith('ciu_'):
            if not setp_any(geo, ['instancea'], 'a'):
                sin_alfa.append(g)
            setexpr(geo, 'material', con_boceto(base, g, "'mat_respaldo' if parent().par.Materialrespaldo else '%s'"
                                                % mat))
    if doce:
        ok('%d geometrias de modelos (mod_...): una por modelo, con el shader de su familia '
           '(Materialrespaldo: Phong); giran con el planeta' % len(geos))
    else:
        ok('%d geometrias de modelos (mod_...): pulidas con mat_pulido, porosas y obras con mat_poroso; '
           'giran con el planeta' % len(geos))
    for g in sin_color[:3]:
        fail('%s no lee el color por instancia: Instance 2 -> Color R/G/B = r g b, Color Mode = Replace' % g)
    for g in sin_alfa[:3]:
        fail('%s no lee la rugosidad: Instance 2 -> Color A = a' % g)
    return geos


# comun v75: la malla, el doble de fina que el mapa de alturas (antes 256 x 512, un vertice
# por texel): el mapa da la forma y el shader le suma el relieve fino (relieveFino), que
# necesita vertices donde ponerse. Medio millon de vertices: nada para la tarjeta grafica.
# comun v113 (rama feature/optimized): con la tarjeta grafica potente, el doble otra vez
# (1024 x 2048, dos millones de vertices en una sola malla): el relieve fino del shader tiene
# cuatro veces mas vertices donde ponerse. En main sigue en 512 x 1024.
TERRENO_FILAS, TERRENO_COLS = 1024, 2048


RESOLUCIONES = ['720p', '1080p', '1440p', '2160p']
ANTIALIAS = ['1x', '2x', '4x', '8x', '16x']        # comun v109: el menu Antialias de FASE1
ANTIALIAS_DEFECTO = '4x'


def opcion_antialias(menu_names, quiero):
    """La opcion del menu Anti-Alias del Render TOP para quiero ('4x'): la primera cuyo
    nombre lleva ese numero de muestras (aa4x, aa4, aa4xlow...), o None."""
    try:
        n = int(str(quiero).lower().rstrip('x'))
    except Exception:
        return None
    for nm in menu_names:
        mt = re.match(r'^aa(\d+)', str(nm).lower())
        if mt and int(mt.group(1)) == n:
            return nm
    if n == 1:
        return next((nm for nm in menu_names if str(nm).lower() in ('off', 'none', 'aa1', 'aa1x')), None)
    return None


def poner_antialias(r, quiero):
    """comun v109: el Anti-Alias del Render TOP r a quiero ('4x'). Devuelve la opcion puesta o None."""
    p = getattr(r.par, 'antialias', None) if r is not None else None
    if p is None:
        return None
    try:
        nm = opcion_antialias(list(p.menuNames), quiero)
        if nm is None:
            return None
        if str(p.eval()) != nm:
            p.val = nm
        return nm
    except Exception:
        return None
RES_ANCHO = "(1280, 1920, 2560, 3840)[int(parent().par.Resolucion.menuIndex)]"
RES_ALTO = "(720, 1080, 1440, 2160)[int(parent().par.Resolucion.menuIndex)]"


PRADERA_CB = r"""# Script SOP de la mata de la pradera (comun v77, motor v99): la malla que pide al motor
# (malla_pradera), una vez. La geometria 'pradera' la instancia Pradera veces y el vertex
# shader de la piel coloca cada una. Atributos: N y uv, como los ejemplares.

def onSetupParameters(scriptOp):
    return


def onCook(scriptOp):
    scriptOp.clear()
    try:
        P, Nn, U, T = parent(2).op('motor').module.malla_pradera()
    except Exception as e:
        print('AVISO  pradera: %s' % e)
        return
    for nm in ('N', 'uv'):
        try:
            scriptOp.pointAttribs.create(nm, (0.0, 0.0, 0.0))
        except Exception:
            pass
    pts = []
    for k in range(len(P)):
        p = scriptOp.appendPoint()
        p.P = P[k]
        try:
            p.N = Nn[k]
            p.uv = U[k]
        except Exception:
            pass
        pts.append(p)
    for a, b, c in T:
        poly = scriptOp.appendPoly(3, closed=True, addPoints=False)
        poly[0].point = pts[a]
        poly[1].point = pts[b]
        poly[2].point = pts[c]
    return
"""
PRADERA_N = "max(1, int(parent().par.Pradera)) if parent().par.Detalle and str(parent().par.Tema) == 'naturaleza' else 1"


def pradera_al_dia(base):
    """comun v77 (motor v99): la pradera, a cargo de la tarjeta grafica. La geometria
    'pradera' es una mata (Script SOP 'mata', la malla del motor) instanciada Pradera
    veces SIN datos por instancia: el Pattern CHOP 'n_pradera' solo da el numero (no se
    recuece: no depende del mundo) y el vertex shader de la piel (mat_piel_pradera,
    uFamilia 7) coloca cada mata sobre el mapa de alturas. Parametros: Pradera (cuantas;
    0 la apaga) y Mata (tamano), pagina Fase11. Devuelve la geometria."""
    page = get_page(base, 'Fase11')
    add_par(base, page, 'int', 'Pradera', 'Pradera: matas que reparte la tarjeta grafica (0: sin pradera)',
            300000, 0, 1000000)
    add_par(base, page, 'float', 'Mata', 'Tamano de una mata de la pradera', 0.16, 0.02, 0.6)
    cb = get_or_make(base, 'textDAT', 'pradera_callbacks', 300, 1180)
    cb.text = PRADERA_CB
    pat = get_or_make(base, 'patternCHOP', 'n_pradera', 300, 1100)
    setmenu(pat, ['type', 'wavetype'], ['constant', 'const'])
    bien = setexpr(pat, 'length', PRADERA_N)
    geo = base.op('pradera')
    if geo is None or str(getattr(geo, 'OPType', '')) != 'geometryCOMP':
        geo = fresh(base, 'geometryCOMP', 'pradera', 520, 1100)
        for k in list(geo.children):
            try:
                k.destroy()
            except Exception:
                pass
    s = geo.op('mata') or mk(geo, 'scriptSOP', 'mata', 0, 0)
    setp_any(s, ['callbacks', 'callbackdat', 'dat'], '../pradera_callbacks')
    for attr in ('render', 'display'):
        try:
            setattr(s, attr, True)
        except Exception:
            pass
    try:
        s.cook(force=True)
    except Exception:
        pass
    bien = bool(setp(geo, 'instanceop', 'n_pradera')) and bien
    setp_any(geo, ['instancing', 'instance'], True)
    # comun v94: n_pradera no tiene r g b (el color lo pone el shader): Color R/G/B vacios,
    # o TouchDesigner avisa en cada fotograma de que no encuentra 'r', 'g' y 'b'
    quitar_color_instancia(geo)
    # si esta version de TouchDesigner deja fijar el numero de instancias a mano, tambien
    if setmenu(geo, ['instancecountmode'], ['manual']):
        setexpr(geo, 'numinstances', PRADERA_N)
    set_spin(geo)
    setexpr(geo, 'material', con_boceto(base, 'pradera', "'mat_piel_pradera'"))
    if bien:
        ok('pradera: una mata instanciada Pradera veces; cada una la coloca el shader (mat_piel_pradera) '
           'sobre el mapa de alturas: el motor no calcula ninguna')
    else:
        info('pradera: no pude enlazar n_pradera (Pattern CHOP, Length = Pradera) como Default Instance OP '
             'de la geometria pradera; ponlo a mano o deja Pradera a 0')
    return geo


def escala_al_dia(base):
    """comun v77 (motor v99): el planeta es el doble de grande (nucleo 12). Las dos luces
    fijas se alejan al doble, una sola vez por proyecto (se apunta en 'migraciones'): si
    no, quedarian casi dentro del planeta. La camara y el destello ya siguen al motor."""
    clave = 'escala:nucleo12'
    try:
        hechas = set(base.fetch('migraciones', [], search=False) or [])
    except Exception:
        hechas = set()
    if clave in hechas:
        return False
    movidas = []
    for nm in ('luz_principal', 'luz_relleno'):
        luz = base.op(nm)
        if luz is None:
            continue
        for ax in ('tx', 'ty', 'tz'):
            try:
                p = getattr(luz.par, ax)
                if not (getattr(p, 'expr', '') or ''):
                    p.val = 2.0 * float(p.eval())
            except Exception:
                pass
        movidas.append(nm)
    try:
        base.store('migraciones', sorted(hechas | {clave}))
    except Exception:
        pass
    if movidas:
        ok('escala: el planeta es el doble de grande; %s, al doble de distancia' % ' y '.join(movidas))
    return bool(movidas)


def calidad_al_dia(base):
    """comun v75 (motor v97): mas resolucion, a cargo de la tarjeta grafica. El Render
    TOP sube el antialiasing a 16x (cada pixel se muestrea 16 veces: bordes de hojas y
    costas limpios con el mismo tamano de imagen) y su tamano sale del menu Resolucion
    (pagina Fase11; 720p por defecto: es el limite de la licencia no comercial, que
    recorta lo que pase de 1280 pixeles). El rotulo sigue al render."""
    add_par(base, get_page(base, 'Fase11'), 'menu', 'Resolucion', 'Resolucion del render', '720p',
            menu=RESOLUCIONES, menu_labels=['1280 x 720 (licencia no comercial)', '1920 x 1080 (comercial o pro)',
                                            '2560 x 1440 (comercial o pro)', '3840 x 2160 (comercial o pro)'])
    # comun v109: el antialiasing, por el menu Antialias (4x por defecto). Con 16x, en
    # TouchDesigner el render pasaba de ~44 a ~65 ms de GPU (de 19 a 14 fps).
    add_par(base, get_page(base, 'Fase11'), 'menu', 'Antialias', 'Antialiasing del render (16x cuesta ~50% mas GPU)',
            ANTIALIAS_DEFECTO, menu=ANTIALIAS, menu_labels=['%s (cada pixel, %s muestras)' % (a, a[:-1])
                                                           for a in ANTIALIAS])
    r = base.op('render')
    if r is None:
        return False
    try:
        quiero = str(base.par.Antialias.eval())
    except Exception:
        quiero = ANTIALIAS_DEFECTO
    puesto = poner_antialias(r, quiero)
    for o in (r, base.op('rotulo')):
        if o is not None:
            setexpr(o, 'resolutionw', RES_ANCHO)
            setexpr(o, 'resolutionh', RES_ALTO)
    if puesto:
        ok('render: antialiasing %s (menu Antialias; %s) y tamano por el menu Resolucion (720p; mas, con licencia '
           'comercial o pro)' % (quiero, puesto))
    else:
        info('render: no pude poner el antialiasing; ponlo a mano en render -> Anti-Alias (%s)' % quiero)
    return bool(puesto)


def terreno_al_dia(base, m=None):
    """La malla del relieve (fase 11 v5): una sola esfera de radio 1
    ('terreno', Sphere SOP de 256 x 512) que el shader de la piel
    (mat_piel_tierra) desplaza con el mapa de alturas del motor y colorea con
    los pisos. Gira con el planeta. No es instanciada: el relieve de todas
    las celdas es una sola malla. Devuelve la geometria."""
    materiales_piel(base)
    geo = base.op('terreno')
    if geo is None or str(getattr(geo, 'OPType', '')) != 'geometryCOMP':
        geo = fresh(base, 'geometryCOMP', 'terreno', 520, 1020)
        for k in list(geo.children):
            try:
                k.destroy()
            except Exception:
                pass
    s = geo.op('esfera') or mk(geo, 'sphereSOP', 'esfera', 0, 0)
    for ax in ('radx', 'rady', 'radz'):
        setp(s, ax, 1.0)
    esfera_en_malla(s, ['polymesh', 'mesh'])     # comun v95: por nombre o etiqueta, nunca 'prim'
    bien = bool(setp_any(s, ['rows'], TERRENO_FILAS)) and bool(setp_any(s, ['cols'], TERRENO_COLS))
    for attr in ('render', 'display'):
        try:
            setattr(s, attr, True)
        except Exception:
            pass
    set_spin(geo)
    calidad_al_dia(base)             # comun v75: antialiasing y Resolucion
    escala_al_dia(base)              # comun v77: las luces, al doble de distancia (una vez)
    pradera_al_dia(base)             # comun v77: la pradera en la GPU
    setexpr(geo, 'material', con_boceto(base, 'terreno', "'mat_piel_tierra'"))
    if not bien:
        info('terreno: pon a mano Rows %d y Columns %d en terreno/esfera (Sphere SOP, Polygon Mesh)'
             % (TERRENO_FILAS, TERRENO_COLS))
    ok('terreno: la malla del relieve (esfera de %d x %d desplazada por el mapa de alturas en '
       'mat_piel_tierra; texturas alturas y rampa_hipso)' % (TERRENO_FILAS, TERRENO_COLS))
    return geo


def set_render(base):
    names = [n for n in RENDER_ORDER if base.op(n) is not None]
    piel = sorted(o.name for o in base.children if o.name.startswith(PIEL_PREFIJO)
                  and str(getattr(o, 'OPType', '')) == 'geometryCOMP')
    if piel:                         # los modelos de la fase 11, tras las formas
        k = names.index('coronas') if 'coronas' in names else len(names)
        names = names[:k] + piel + names[k:]
    lights = [n for n in LIGHT_ORDER if base.op(n) is not None]
    r = base.op('render')
    a = setp(r, 'geometry', ' '.join(names))
    b = setp(r, 'lights', ' '.join(lights))
    if a:
        resto = [n for n in names if not n.startswith(PIEL_PREFIJO)]
        ok('render dibuja: %s' % ' '.join(resto)
           + ('  y %d geometrias de modelos (mod_...)' % (len(names) - len(resto))
              if len(resto) < len(names) else ''))
    else:
        fail('no pude fijar la geometria del render: pon a mano "%s"' % ' '.join(names))
    return a and b


# --- comun v118: el aviso de la camara en la salida de FASE1 (fase22 v6) ----------------
# Un Text TOP rojo arriba a la derecha (aviso_cam, con el texto de aviso_camara() del motor)
# encima de lo que sale de 'modo': se ve tambien con Modoactuacion. Va entre modo y salida,
# despues de todo lo que el proyector toma (render, con_marcador, con_titulo_capa): no llega
# al proyector. aviso_si lo deja pasar solo con un aviso en pie (sin aviso, ni se cocina).
AVISO_EXPR = "parent().op('motor').module.aviso_camara_texto(absTime.frame)"


def aviso_camara_al_dia(base, x=1180, y=-140):
    """Monta (o vuelve a enchufar) aviso_cam -> con_aviso_cam -> aviso_si -> salida. Lo
    llaman la fase 22 (que lo crea) y la fase 10 (que rehace modo y enchufa salida a modo).
    Devuelve si quedo enchufado."""
    if current_level(base) < 22 or base.op('salida') is None:
        return False
    modo = base.op('modo') or base.op('con_rotulo') or base.op('render')
    salida = base.op('salida')
    if modo is None:
        return False
    txt = get_or_make(base, 'textTOP', 'aviso_cam', x, y + 160)
    setmenu(txt, ['outputresolution'], ['custom'], None)
    setp_any(txt, ['resolutionw'], 720)         # una franja: su fondo rojo es el punto del aviso
    setp_any(txt, ['resolutionh'], 34)
    setp_any(txt, ['font', 'fontfamily'], 'Consolas')
    for n in ('fontsizex', 'fontsize', 'fontsizey'):
        setp(txt, n, 15)
    setp_any(txt, ['alignx'], 'center')
    setp_any(txt, ['aligny'], 'center')
    for ch, v in zip('rgb', (1.0, 1.0, 1.0)):
        setp_any(txt, ['fontcolor' + ch, 'color' + ch], v)
    for ch, v in zip('rgb', (0.85, 0.05, 0.05)):
        setp_any(txt, ['bgcolor' + ch, 'backgroundcolor' + ch], v)
    setp_any(txt, ['bgalpha', 'backgroundalpha', 'bgcolora'], 1.0)
    setexpr(txt, 'text', AVISO_EXPR)
    over = get_or_make(base, 'overTOP', 'con_aviso_cam', x + 160, y + 80)
    for i in (1, 0):
        try:
            over.inputConnectors[i].disconnect()
        except Exception:
            pass
    connect(over, txt, 0)
    connect(over, modo, 1)
    setmenu(over, ['size', 'outputresolution'], ['input2', 'in2'], None)
    setmenu(over, ['prefit'], ['nativeres', 'native'], None)     # a su tamano, arriba a la derecha
    setmenu(over, ['justifyh'], ['right'], None)
    setmenu(over, ['justifyv'], ['top'], None)
    si = get_or_make(base, 'switchTOP', 'aviso_si', x + 320, y)
    for i in (1, 0):
        try:
            si.inputConnectors[i].disconnect()
        except Exception:
            pass
    connect(si, modo, 0)
    connect(si, over, 1)
    setexpr(si, 'index', "1 if parent().op('motor').module.aviso_camara() else 0")
    try:
        salida.inputConnectors[0].disconnect()
    except Exception:
        pass
    connect(salida, si, 0)
    return [x_.name for x_ in salida.inputs] == ['aviso_si']


def leeme(base, fase, text):
    d = get_or_make(base, 'textDAT', 'LEEME_fases', -440, -340)
    secs = d.fetch('secs', {})
    secs[fase] = text
    d.store('secs', secs)
    d.text = '\n\n'.join(secs[k] for k in sorted(secs))


# -----------------------------------------------------------------------------
# AUTOPRUEBA
# -----------------------------------------------------------------------------

class Prueba(object):
    """Guarda el mundo, deja probar, y lo restaura al terminar."""

    def __init__(self, base):
        self.base = base
        self.motor = base.op('motor')
        self.m = self.motor.module
        self.saved = copy.deepcopy(self.motor.fetch('W', None))
        self.checks = []
        self.pars = []
        self.ciclos = None
        tb = base.op('ciclos')
        if tb is not None:
            try:
                self.ciclos = [[cell.val for cell in tb.row(r)] for r in range(tb.numRows)]
            except Exception:
                self.ciclos = None
        try:
            self.nota = int(base.par.Nota)
        except Exception:
            self.nota = None
        try:
            self.nota2 = int(base.par.Nota2)
        except Exception:
            self.nota2 = None
        self._cfg_foto(True)
        self._ruta_sala(True)
        self.a_fabrica()

    def _ruta_sala(self, prueba):
        """comun v118: durante la autoprueba, sala_config.json va a la carpeta temporal: lo que
        la prueba guarde (Guardarsala, Capturarfondo) no pisa la sala de verdad."""
        import os
        try:
            if prueba:
                import tempfile
                self._ruta0 = self.m.SALA_CONFIG_RUTA
                self.m.SALA_CONFIG_RUTA = os.path.join(tempfile.gettempdir(),
                                                       'estratos_sala_config_prueba.json').replace('\\', '/')
                if os.path.exists(self.m.SALA_CONFIG_RUTA):
                    os.remove(self.m.SALA_CONFIG_RUTA)
            elif hasattr(self, '_ruta0'):
                self.m.SALA_CONFIG_RUTA = self._ruta0
        except Exception:
            pass

    def _cfg_foto(self, off):
        """comun v51: la configuracion por fotograma del motor (v72), apagada
        mientras corre la prueba (cambia parametros dentro del mismo fotograma)."""
        try:
            self.m.cfg_foto_pausa(off)
        except Exception:
            pass

    def a_fabrica(self):
        """comun v50: durante la autoprueba, los parametros de las paginas de fase
        en su valor por defecto (la prueba comprueba el codigo, no lo ajustado:
        Umbralram, Costemax, Biomas apagado...). finish() devuelve los tuyos. No
        toca Nivel, los pulsos ni los que van por expresion o exportados."""
        for p in list(getattr(self.base, 'customPars', [])):
            try:
                if p.name == 'Nivel' or getattr(p, 'readOnly', False) or getattr(p, 'isPulse', False) \
                        or getattr(p, 'kind', '') == 'pulse':
                    continue
                modo = getattr(p, 'mode', None)
                if modo is not None and 'CONSTANT' not in str(modo).upper():
                    continue
                if modo is None and getattr(p, 'expr', ''):
                    continue
                v, d = p.val, p.default
                if v != d:
                    p.val = d
                    self.pars.append((p.name, v))     # comun v118: por nombre (ver devolver_pars)
            except Exception:
                pass
        # comun v65: las autopruebas corren sin el sorteo de la presencia (fase 22):
        # prueban lo suyo con todas las senales. La de la fase 22 lo enciende ella.
        try:
            p = getattr(self.base.par, 'Activo', None)
            if p is not None and bool(p.val):
                p.val = False
                self.pars.append(('Activo', True))
        except Exception:
            pass
        # comun v118: Loncentral (fase 22, sigue al giro y al recentrado del juego) quieta durante la
        # prueba, en su defecto (0), como los demas: las partidas de prueba no dependen de hacia donde
        # gire el planeta (asi corrian ya, sin saberlo: devolver_sala la dejaba en modo constante y
        # a_fabrica la ponia en su defecto). Al acabar vuelve su expresion
        try:
            p = getattr(self.base.par, 'Loncentral', None)
            if p is not None and en_expresion(p):
                e = p.expr
                p.val = float(p.default or 0.0)
                self.pars.append(('Loncentral', ExprGuardada(e)))
        except Exception:
            pass
        # comun v70: y sin la noche de enterramiento (fases 23 y 28), que apaga lo que
        # las pruebas de otras fases miran justo despues de enterrar. Las que la prueban
        # (23, 27 y 28) ponen Noche ellas.
        try:
            p = getattr(self.base.par, 'Noche', None)
            if p is not None and float(p.val) != 0.0:
                v = p.val
                p.val = 0.0
                self.pars.append(('Noche', v))
        except Exception:
            pass
        self._reticula()

    def _reticula(self):
        """La reticula sale de Notapolosur y Notapolonorte: se rehace ya, y no
        en la primera llamada a world() (la prueba mezclaria dos tamanos)."""
        try:
            self.m.sync_grid()
        except Exception:
            pass

    def devolver_pars(self):
        """comun v118: devuelve cada parametro POR NOMBRE (getattr ahora), no por el objeto
        Par guardado: si durante la prueba se destruyo y se volvio a crear (mover_par, las
        paginas por temas), el Par viejo esta muerto y escribirle fallaba en silencio: el
        parametro se quedaba en su defecto (Sensor = femto, 16 de diciembre de 2026). Si uno
        no se puede devolver, lo dice: una linea FALLO en la autoprueba."""
        for nombre, v in reversed(self.pars):
            ok_, que = devolver_par(self.base, nombre, v)
            if not ok_:
                self.checks.append((False, 'devolver %s al acabar la prueba' % nombre, que))
        if self.pars:
            self._reticula()
        self.pars = []

    def check(self, label, cond, detail=''):
        self.checks.append((bool(cond), label, detail))

    def midi(self, *byts):
        mm = self.base.op('midi_callbacks').module
        mm.onReceiveMIDI(None, 0, 'raw', 0, 0, 0, True, bytes(byts))

    def finish(self):
        self.devolver_pars()
        self._cfg_foto(False)
        self._ruta_sala(False)
        if self.saved is None:
            self.m.reset_world()
        else:
            self.motor.store('W', self.saved)
        try:
            self.m._CACHE['inst'] = None
            self.m._CACHE['tiles'] = None
            self.m._CACHE['printed'] = {}
        except Exception:
            pass
        tb = self.base.op('ciclos')
        if tb is not None and self.ciclos is not None:
            try:
                tb.clear()
                for fila in self.ciclos:
                    tb.appendRow(fila)
            except Exception:
                pass
        if self.nota is not None:
            try:
                self.base.par.Nota = self.nota
            except Exception:
                pass
        if self.nota2 is not None:
            try:
                self.base.par.Nota2 = self.nota2
            except Exception:
                pass
        log = self.base.op('midi_log')
        if log is not None:
            log.clear()
            log.appendRow(['frame', 'canal', 'nota', 'vel', 'resultado'])
        print('AUTOPRUEBA')
        print('-' * 66)
        good = True
        for passed, label, detail in self.checks:
            good = good and passed
            print('  %-6s %s%s' % ('OK' if passed else 'FALLO', label,
                                   ('   (' + detail + ')') if detail else ''))
        print('-' * 66)
        print('  AUTOPRUEBA %s' % ('OK' if good else 'FALLIDA: pegame este bloque'))
        print('-' * 66)
        return good


# --- la noche de enterramiento (fase 28) -----------------------------------------
# El color de luz_principal (luz_tiempo) y el dimmer de luz_destello (frame_u) ya
# los da el motor, que los multiplica por 1 - noche. El de luz_relleno es una
# constante: aqui se le pone la expresion <su valor> * dia().
DIA_EXPR = "parent().op('motor').module.dia(absTime.frame)"


def noche_al_dia(base):
    """Desde la fase 28, el color de luz_relleno se multiplica por 1 - noche
    (conserva el valor que tuviera). Devuelve si quedo enlazado. comun v85: cuenta
    como enlazado solo si la expresion esta en uso (modo EXPRESSION)."""
    if current_level(base) < 28:
        return False
    luz = base.op('luz_relleno')
    if luz is None:
        return False
    hechos = 0
    for ch in 'rgb':
        for pat in COLOR_LUZ:
            p = getattr(luz.par, pat % ch, None)
            if p is None:
                continue
            if en_expresion(p, DIA_EXPR):
                hechos += 1
                break
            try:                     # comun v85: en modo constante (la fase 10 le da su color con
                v = float(p.val)     # .val) la expresion vieja ya no cuenta: se vuelve a poner
            except Exception:
                v = 1.0
            if setexpr(luz, pat % ch, '%.4f * %s' % (v, DIA_EXPR)):
                hechos += 1
            break
    return hechos == 3


def columna_tabla(t, nombre):
    """Anade la columna a una Table DAT (ciclos...), si no la tiene. Devuelve si
    la ha anadido."""
    if t is None or t.numRows == 0:
        return False
    if nombre in [t[0, k].val for k in range(t.numCols)]:
        return False
    t.appendCol([nombre])
    return True


def pagina_version(base, fase, etiqueta, version):
    """Una fase sin parametros nuevos lleva un solo parametro de solo lectura,
    VersionNN (P10 del plan v5): la version de su script. comun v104: todas en la
    pagina Versiones (antes, cada una en su pagina FaseNN)."""
    nombre = 'Version%d' % fase
    page = get_page(base, PAGINA_VERSIONES)
    add_par(base, page, 'str', nombre, etiqueta, version)
    try:
        p = getattr(base.par, nombre)
        p.readOnly = False
        p.val = version
        p.default = version
        p.readOnly = True
    except Exception as e:
        info('%s: no pude fijarlo (%s)' % (nombre, e))
    ok('pagina %s: %s (solo lectura), %s' % (PAGINA_VERSIONES, nombre, version))
    return nombre


# --- las autopruebas de la sala (fases 24 a 31) --------------------------------

def guardar_sala(base, nombres):
    """Lo que una autoprueba de sala cambia: parametros y la tabla sala_personas.
    comun v91: tambien Godzilla (SalaJuego lo apaga en las autopruebas de las fases 32
    a 39, que prueban a Trumpzilla solo). comun v99: y Nefanyamuto (fase 41). comun v100:
    y Partidalibre (motor v143: las autopruebas juegan rondas con reloj)."""
    guarda = {}
    for nm in list(nombres) + ['Godzilla', 'Nefanyamuto', 'Godzillaazul', 'Partidalibre',    # comun v102: y el azul
                               'Rondagenozilla']:     # comun v103: y la ronda GENoZilla (fase 43)
        try:
            p = getattr(base.par, nm)
            # comun v118: uno por expresion (Loncentral, que sigue al giro) se guarda con su expresion:
            # devolverle su valor de ese momento con .val lo dejaba en modo constante (la sala ya no
            # seguia al giro y los anillos del publico podian caer en la cara de atras del planeta)
            guarda[nm] = ExprGuardada(p.expr) if en_expresion(p) else p.eval()
        except Exception:
            pass
    tb = base.op('sala_personas')
    filas = [[c.val for c in tb.row(r)] for r in range(tb.numRows)] if tb is not None else []
    return guarda, filas


class ExprGuardada(object):
    """comun v118: lo que guardar_sala guarda de un parametro que va por expresion."""

    def __init__(self, expr):
        self.expr = expr

    def __repr__(self):
        return 'la expresion %r' % self.expr


def devolver_par(base, nombre, v):
    """comun v118: le devuelve v al parametro nombre de base, buscandolo ahora por su
    nombre. (bien, texto): si no esta, no se puede escribir o no se queda con v, bien es
    False y el texto dice el valor que tenia y el que tiene. Uno por expresion o exportado
    no se comprueba (su valor no es el que se le escribe)."""
    p = getattr(base.par, nombre, None) if has_par(base, nombre) else None
    if p is None:
        return False, 'ya no esta en %s (tenia %r)' % (base.name, v)
    if isinstance(v, ExprGuardada):
        if not en_expresion(p, v.expr):
            setexpr(base, nombre, v.expr)
            try:
                if not en_expresion(p, v.expr):
                    p.mode = ParMode.EXPRESSION
            except Exception:
                pass
        if not en_expresion(p, v.expr):
            return False, 'tenia %r, esta en modo %s con %r' % (v, getattr(p, 'mode', '?'), p.val)
        return True, ''
    try:
        p.val = v
    except Exception as e:
        return False, 'tenia %r, no pude escribirlo (%s)' % (v, e)
    try:
        modo = getattr(p, 'mode', None)
        if modo is not None and 'CONSTANT' not in str(modo).upper():
            return True, ''
        ahora = p.val
        if isinstance(v, (int, float)) and not isinstance(v, bool) and isinstance(ahora, (int, float)):
            igual = abs(float(ahora) - float(v)) < 1e-6
        else:
            igual = str(ahora) == str(v)
        if not igual:
            return False, 'tenia %r, tiene %r' % (v, ahora)
    except Exception:
        pass
    return True, ''


def devolver_sala(base, m, guarda, filas):
    """comun v118: por nombre y, si uno no se puede devolver, una linea FALLO."""
    for nm, v in guarda.items():
        bien, que = devolver_par(base, nm, v)
        if not bien:
            print('  FALLO  devolver %s al acabar la prueba de la sala: %s' % (nm, que))
    tb = base.op('sala_personas')
    if tb is not None:
        tb.clear()
        for f in filas:
            tb.appendRow(f)
    m.sala_reset()
    m.mic_reset()
    m._SALA['t_img'] = -99.0


def run_test(base, fn):
    """comun v78 (motor v100): las autopruebas corren sin Oceano. Con el, la sedimentacion
    solo cubre lo creado, y casi todas (cortes, eras, huella, escisiones) entierran mundos
    vacios para apilar conchas en todas las celdas. Lo del oceano lo prueba la fase 11, que
    lo enciende ella misma. Al acabar, Oceano vuelve a como estaba.
    comun v104: antes y despues, paginas_al_dia() (las paginas por temas): antes de
    Prueba, que guarda los parametros para devolverlos al acabar.
    comun v116 (motor v178): mientras dura, la vista de la sala fija en la de siempre
    (vista_fija): con la sala en la pantalla, la cara visible depende del giro del fotograma
    en que corre, y cada vez seria otra prueba."""
    try:
        paginas_al_dia(base)
    except Exception as e:
        info('paginas por temas: %s' % e)
    t = Prueba(base)
    oce = None
    try:
        if has_par(base, 'Oceano'):
            oce = bool(base.par.Oceano.eval())
            base.par.Oceano = False
    except Exception:
        oce = None
    mot = base.op('motor')      # comun v116 (motor v178): la vista de la sala, la de siempre
    mot = getattr(mot, 'module', None) if mot is not None else None
    try:
        if mot is not None and hasattr(mot, 'vista_fija'):
            mot.vista_fija(True)
    except Exception:
        mot = None
    try:
        fn(t)
    except Exception as e:
        import traceback
        t.check('la prueba se ejecuto entera', False, '%s' % e)
        traceback.print_exc()
    finally:
        try:
            m_ = base.op('motor').module
            if hasattr(m_, 'vista_fija'):
                m_.vista_fija(False)
        except Exception:
            pass
        if oce is not None:
            try:
                base.par.Oceano = oce
            except Exception:
                pass
    resultado = t.finish()
    try:
        paginas_al_dia(base)        # lo que la prueba haya creado en otra pagina
    except Exception as e:
        print('  ..    paginas por temas: %s' % e)
    return resultado


# --- las autopruebas del juego (fases 32 a 37) -------------------------------------

class SalaJuego(object):
    """comun v82: el mundo y la sala simulada de las autopruebas del juego. El reloj
    avanza a mano; una semicorchea son SEMI s (120 BPM)."""
    SEMI = 0.125

    def __init__(self, base, m, t0, godzilla=False, nefanya=False, azul=False, rondagz=False):
        self.base, self.m = base, m
        self.reloj = [float(t0)]
        self.tb = base.op('sala_personas')
        self.godzilla = godzilla            # comun v91: sin Godzilla (fase 40), salvo que se pida
        self.nefanya = nefanya              # comun v99: sin NefanyaMuto (fase 41), salvo que se pida
        self.azul = azul                    # comun v102: sin el Godzilla azul (fase 42), salvo que se pida
        self.rondagz = rondagz              # comun v103: rondas de siempre, sin la ronda GENoZilla (fase 43)

    @property
    def now(self):
        return self.reloj[0]

    def nuevo(self, conchas=8, juego=True):
        """Un mundo vacio con 'conchas' conchas enterradas y, con juego, Modojuego y
        la ronda 1 empezando ahora."""
        m = self.m
        m.reset_world()
        m.sala_reset()
        if self.tb is not None:
            self.tb.clear()
            self.tb.appendRow(list(m.SALA_COLS))
        try:
            self.base.par.Modojuego = False
        except Exception:
            pass
        if has_par(self.base, 'Godzilla'):
            self.base.par.Godzilla = bool(self.godzilla)
        if has_par(self.base, 'Nefanyamuto'):
            self.base.par.Nefanyamuto = bool(self.nefanya)
        if has_par(self.base, 'Godzillaazul'):
            self.base.par.Godzillaazul = bool(self.azul)
        if has_par(self.base, 'Partidalibre'):     # comun v100: rondas con reloj (la fase 32 prueba la libre)
            self.base.par.Partidalibre = False
        if has_par(self.base, 'Rondagenozilla'):   # comun v103: la ronda GENoZilla, solo si se pide
            self.base.par.Rondagenozilla = bool(self.rondagz)
        W, c = m.world(), m.cfg()
        for _ in range(conchas):
            m.end_cycle(W, c, self.reloj[0])
            self.reloj[0] += 1.0
        if juego:
            self.base.par.Modojuego = True
            c = m.cfg()
            m.juego_al_dia(W, c, self.reloj[0])
        return W, c

    def camara(self, W, c, casillas, seg=None, n=1, juego=False):
        """Imagenes de la camara con una persona en el centro de cada casilla; con
        juego, el juego avanza lo que dura cada imagen."""
        m = self.m
        dt = 1.0 / m.CAM_FPS
        mx = [m.casilla_xy(c, k) + (1.7,) for k in casillas]
        out = None
        for _ in range(n if seg is None else int(round(seg * m.CAM_FPS))):
            self.reloj[0] += dt
            m.sala_mundo(W, c, self.reloj[0], m.tick_personas(W, c, self.reloj[0], mx))
            if juego:
                out = m.juego_avanzar(W, c, self.reloj[0], dt / self.SEMI) or out
        return out

    def semis(self, W, c, k, casillas=None):
        """k semicorcheas de juego, una a una (con casillas, la camara las ve)."""
        m = self.m
        out = None
        for _ in range(int(k)):
            self.reloj[0] += self.SEMI
            if casillas is not None:
                mx = [m.casilla_xy(c, q) + (1.7,) for q in casillas]
                m.sala_mundo(W, c, self.reloj[0], m.tick_personas(W, c, self.reloj[0], mx))
            out = m.juego_avanzar(W, c, self.reloj[0], 1.0) or out
        return out

    def pasos(self, W, c, k, casillas=None):
        """k pasos de juego (Pasojuego semicorcheas cada uno)."""
        return self.semis(W, c, int(k) * int(c['paso_juego']), casillas)

    def sembrar(self, W, c, celda, occ, s=1):
        """La celda, con la ocupacion occ (subir_escalon, como Sembrarzona)."""
        m = self.m
        while W['occ'][celda] < occ:
            m.subir_escalon(W, c, s, celda, 100, self.reloj[0])
        return W['occ'][celda]
