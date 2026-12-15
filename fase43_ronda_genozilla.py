"""
=============================================================================
ESTRATOS - FASE 43: LA RONDA GENOZILLA
=============================================================================
Requiere la fase 42. Cambia como se cuenta la partida en modo juego y le pone
titulos de combate en el centro del mundo.

QUE HACE
--------
  EMPIEZA      la ronda ya no empieza al encender Modojuego: empieza cuando
               aparece el PRIMER MONSTRUO (Trumpzilla, NefanyaMuto o un Godzilla)
               o cuando el MUNDO COLAPSA. Mientras tanto el reloj no corre.
  DURA         Duracionronda (6 min, 360 s).
  COLAPSO      en modo juego el mundo vuelve a poder colapsar: un fin de ciclo
               (la fase 6: estancado, edad maxima, cambio de pattern) o el
               colapso de la sala (fase 23, con Colapsoon). Si colapsa a mitad de
               una ronda, se entierra, la ronda cuenta (recuento, marcada como
               colapso) y empieza otra de 6 min en ese momento.
  FIN          la PARTIDA acaba cuando una ronda llega a sus 6 min o (v17,
               motor v171) en el colapso numero Rondas (3: al tercer colapso;
               cuentan todos, tambien el que la empieza antes del primer
               monstruo): recuento, entierro y espera; gana quien domina el globo
               al final. Nuevapartida empieza otra (esperando al monstruo).
  TITULOS      en el centro del mundo, grandes, en una letra de cartel de
               combate (Impact, con sombra):
                 al empezar     3, 2, 1 y «GENoZilla Begins!!!»
                 tras colapso   «RONDA n» (el mundo colapsa)
                 los 5 s finales  estroboscopio y la cuenta 5, 4, 3, 2, 1 (rojo)
                 al acabar      «Stratos x GENoZilla Ends!!!» y quien gana
               El estroboscopio pasa por el limitador comun (3 destellos por
               segundo como mucho).
  HERENCIA     v2 (motor v148): con Herenciareparto (encendido), al enterrar,
               lo heredado conserva su especie (naturaleza, ciudad, industria)
               y cuenta en el reparto: en el construido, en el globo N/C/I y en
               el tramo con el que empieza el mundo nuevo. Hasta ahora quedaba
               neutro y el mundo nuevo volvia al 100 % naturaleza. Apagado, como
               antes.
  MARCADOR     v3-v8 (motor v149-v152): con Marcador (encendido), en modo
               juego, encima del mundo, arriba, pequeno y sin recuadros:
               SPROUTS OF LIFE n (celdas del publico) y sus monstruos y, debajo
               (v13), EVIL OUTBREAKS n (celdas del mal) y los suyos, y a la
               derecha RONDA n y el reloj (rojo en los 5 s finales). Los
               monstruos salen cuando aparecen en el planeta, en el orden de su
               bando (primero Godzilla verde y Trumpzilla, luego el azul y
               NefanyaMuto), con la cara y la animacion de su sprite del mundo.
               Si el shader no compila, marcador_seguro lo deja transparente.
               v11: el shader lee los cuatro monstruos de un solo atlas
               (sprites/marcador_atlas.png): el GLSL TOP se quedaba con tres de
               los cuatro atlas enchufados (v9 y v10, sin el Godzilla verde).
               v13 (motor v165): un cuarto mas pequeno, los equipos uno debajo
               del otro en la esquina de arriba a la izquierda, y renombrados
               (antes NATURAL EVOLUTION y OUTBREAKS OF EVIL).
               v14: el reloj a la izquierda de la ronda, los dos del mismo
               tamano que los equipos; y
               abajo en el centro, del mismo tamano, CICLO Nº x (el ciclo del
               mundo, ciclo_n del motor: los estratos desde que arranco).
  PARTIDAS     v15 (motor v169): cada partida que acaba deja una linea debajo
               del marcador (debajo de EVIL OUTBREAKS), con su numero y su
               resultado: PARTIDA n   GANA EL BIEN   p - m (las 8 ultimas). La
               lista sigue tras Nuevapartida.
  REINICIO     v15: a los Reiniciopartida s (6 min, 360) del final de una
               partida empieza otra sola (como Nuevapartida: espera al primer
               monstruo). 0 lo apaga. La leyenda dice cuanto falta y (v16,
               motor v170) el reloj del marcador cuenta atras: FIN 5:59 ... 0:00.
  APAGADO      Rondagenozilla apagado: las rondas de siempre (fase 32). La
               partida libre (Partidalibre) tampoco tiene rondas. La demo
               GENoZilla de la sala la apaga mientras dura.
  LEYENDA      JUEGO    GENoZilla   esperando al primer monstruo (o al colapso)
               JUEGO    GENoZilla ronda 2   3:12   publico 38   mal 14   (globo)   colapsos 1
               JUEGO    fin GENoZilla   gana el bien   publico 40   mal 12   (2 rondas, 1 colapso)

OPERADORES (en /project1/FASE1)
-------------------------------
  titulo_juego, titulo_juego_sombra, titulo_juego_sub   Text TOP (1280 x 720)
  con_titulo_sombra, con_titulo_texto, con_titulo_capa  Over TOP: los titulos
               solos, transparentes (v13). con_mundo_marcador (el render con el
               marcador) y con_titulo_juego (los titulos encima): con_rotulo (la
               leyenda) y spout_sala (la sala virtual, fase 44) salen de
               con_titulo_juego. v12: sin out_render (la sala esta en su propio
               proyecto y ve la imagen por Spout). v13: el proyector
               (proyector.py) toma por separado render, con_marcador y
               con_titulo_capa: la mascara recorta el planeta, no el marcador ni
               los titulos.
  marcador_monstruos (GLSL TOP, marcador_pixel; v11: una entrada, marcador_atlas,
  el Movie File In de sprites/marcador_atlas.png con los cuatro atlas en uno),
  marcador_seguro (Switch TOP: transparente, marcador_vacio, si el shader
  falla), marcador_bien, marcador_mal, marcador_ronda, marcador_reloj,
  marcador_ciclo (v14), marcador_partidas (v15) (Text TOP) y con_marcador_* (Over TOP): el marcador en una capa transparente
  (con_marcador; v13: sobre marcador_vacio, no sobre el render).

PARAMETROS (Juego: Partida; Herenciareparto en Crecimiento: Especies y mezcla)
-----------------------------------------------------------------------------
  Rondagenozilla (encendido), Titulojuego (encendido), Herenciareparto
  (encendido). Duracionronda (Fase32), 360 s. v15: Reiniciopartida, 360 s
  (0: la partida siguiente solo con Nuevapartida). v17: Rondas (Fase32), 3: con
  Rondagenozilla, los colapsos que acaban la partida.

PROBAR
------
  Modojuego: la leyenda dice que espera al primer monstruo. Simmonstruo: «3, 2,
  1, GENoZilla Begins!!!» y el reloj de 6:00 empieza. Duracionronda 20 para ver
  el final enseguida: estrobo, 5 ... 1 y «Stratos x GENoZilla Ends!!!».
  Forzarciclo a mitad: el mundo colapsa y empieza la ronda siguiente; con
  Rondas 3, el tercer Forzarciclo acaba la partida (v17).
  v15: al acabar, debajo del marcador sale PARTIDA 1 y quien gana; con
  Reiniciopartida 20, a los 20 s empieza la partida 2 (esperando al monstruo).

COMO USARLO
-----------
  Copia la carpeta sprites del repositorio (v11: marcador_atlas.png) y:
    exec(open('src/fase43_ronda_genozilla.py').read())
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

VERSION = 'fase43 v17  (la partida acaba tambien al colapso numero Rondas, 3)'
banner(VERSION)

base = require_base(43)
motor = install_core(base, CARPETA, 43)
m = motor.module

page = get_page(base, 'Fase43')
add_par(base, page, 'toggle', 'Rondagenozilla', 'Ronda GENoZilla (desde el primer monstruo; 6 min acaban la partida)',
        True)
add_par(base, page, 'toggle', 'Titulojuego', 'Titulos de la ronda en el centro del mundo', True)
add_par(base, page, 'toggle', 'Herenciareparto', 'Lo heredado cuenta en el reparto de especies', True)
add_par(base, page, 'toggle', 'Marcador', 'Marcador de la partida (celdas, ronda y monstruos en pie)', True)
add_par(base, page, 'float', 'Reiniciopartida', 'Otra partida a los ... s del final (0: no)', 360.0, 0.0, 1800.0,
        clamp=True)                     # v15
renew_default(base, 'Rondas', 4, 3)     # v17: con Rondagenozilla, los colapsos que acaban la partida
try:
    base.par.Rondas.label = 'Rondas (GENoZilla: colapsos para acabar)'
except Exception:
    pass
ok('fase 43 v17: Rondas %d (con Rondagenozilla, la partida acaba al colapso numero Rondas)'
   % int(base.par.Rondas.eval()) if has_par(base, 'Rondas') else 'fase 43 v17: sin Rondas (fase 32)')
ok('parametros de la fase 43: Rondagenozilla, Titulojuego, Herenciareparto y Marcador (encendidos), Reiniciopartida '
   '360 s; la ronda dura Duracionronda (%d s)' % int(base.par.Duracionronda.eval()) if has_par(base, 'Duracionronda')
   else 'parametros de la fase 43: Rondagenozilla, Titulojuego, Herenciareparto y Marcador (encendidos), '
   'Reiniciopartida 360 s')


# -----------------------------------------------------------------------------
# OPERADORES: el titulo en el centro del mundo
# -----------------------------------------------------------------------------

def letra(nombres):
    """La primera fuente instalada de la lista (Windows o macOS); si no, Arial."""
    import os
    carpetas = ['C:/Windows/Fonts', os.path.expandvars('%LOCALAPPDATA%/Microsoft/Windows/Fonts'),
                '/Library/Fonts', '/System/Library/Fonts', os.path.expanduser('~/Library/Fonts')]
    hay = []
    for d in carpetas:
        try:
            hay += [f.replace(' ', '').replace('-', '').replace('_', '').lower() for f in os.listdir(d)]
        except Exception:
            pass
    for n in nombres:
        clave = n.replace(' ', '').lower()
        if any(clave in f for f in hay):
            return n
    return 'Arial'


TIT = "parent().op('motor').module.titulo('%s', absTime.frame)"
LETRA_TIT = letra(['Impact', 'Bebas Neue', 'Anton', 'Arial Black'])
LETRA_SUB = letra(['Bahnschrift', 'Arial Black', 'Arial'])
TAM_TIT, TAM_SUB = 140, 30


def titulo_top(nombre, x, y, tam, color, fuente_, dx=0, dy=0, sub=False):
    o = get_or_make(base, 'textTOP', nombre, x, y)
    setmenu(o, ['outputresolution'], ['custom'], None)
    setp_any(o, ['resolutionw'], 1280)
    setp_any(o, ['resolutionh'], 720)
    setp_any(o, ['font', 'fontfamily'], fuente_)
    setp_any(o, ['alignx'], 'center')
    setp_any(o, ['aligny'], 'center')
    setmenu(o, ['positionunit', 'positionunits'], ['pixels'], None)
    setp_any(o, ['positionx', 'textx'], dx)
    setp_any(o, ['positiony', 'texty'], dy)
    for ch in 'rgb':
        setp_any(o, ['bgcolor' + ch, 'backgroundcolor' + ch], 0.0)
    transp = setp_any(o, ['bgalpha', 'backgroundalpha', 'bgcolora'], 0.0)
    setexpr(o, 'text', TIT % ('sub' if sub else 'texto'))
    if sub:
        for n in ('fontsizex', 'fontsize', 'fontsizey'):
            setp(o, n, tam)
    else:                               # entra grande y se asienta (escala)
        for n in ('fontsizex', 'fontsize', 'fontsizey'):
            setexpr(o, n, '%d * %s' % (tam, TIT % 'escala'))
    for ch in 'rgb':
        if color is None:
            setexpr(o, 'fontcolor' + ch, TIT % ch)
        else:
            setp_any(o, ['fontcolor' + ch, 'color' + ch], color['rgb'.index(ch)])
    for n in ('fontalpha', 'fontcolora'):
        setexpr(o, n, TIT % 'alfa')
    return o, bool(transp)


def over(nombre, arriba, abajo, x, y):
    o = get_or_make(base, 'overTOP', nombre, x, y)
    enchufar_en_orden(o, [arriba, abajo])  # v7: arriba en la 0, abajo en la 1, sin correrse
    return o


# -----------------------------------------------------------------------------
# OPERADORES (v4): el marcador encima del mundo
# -----------------------------------------------------------------------------
# v8: arriba, sin recuadros: SPROUTS OF LIFE n y los monstruos del bien que estan
# (Godzilla, el azul) y, debajo (v13), EVIL OUTBREAKS n y los del mal (Trumpzilla, NefanyaMuto),
# cada uno con la cara y la animacion de su sprite del mundo (las mismas cuentas que
# sprite_vertex); a la derecha, la ronda y su reloj. Los monstruos, en un GLSL TOP
# (marcador_monstruos, con los atlas de entrada); los textos, Text TOP. v4: si el GLSL
# TOP no compila, marcador_seguro pasa a transparente (el mundo nunca se tapa).

MAR = "parent().op('motor').module.marcador('%s', absTime.frame)"
ANCHO, ALTO = 1280, 720
# v13: un cuarto mas pequeno (x 0,75) y los equipos uno debajo del otro, arriba a la
# izquierda (con la mascara del proyector, en una linea se cortaba):
#   SPROUTS OF LIFE n  [Godzilla][azul]                         RONDA n  m:ss
#   EVIL OUTBREAKS n   [Trumpzilla][NefanyaMuto]
# Los monstruos salen cuando aparecen en el planeta y en ese orden de bando (primero
# Godzilla verde y Trumpzilla, luego el azul y NefanyaMuto); los que no estan, no salen.
ESCALA_MAR = 0.75
MARGEN = 12
LINEA = 36                              # el alto de cada fila (y de los monstruos); v8-v12: 48
SEPARA = 4                              # entre la fila del bien y la del mal
SPRITE_W, SPRITE_H = 27, 36             # un monstruo (el aspecto del atlas, 0,75)
PAD = 4
TEXTO_W = 190                           # lo que ocupa cada titulo con su numero (Bahnschrift es ancha)
BIEN_TXT_X = MAL_TXT_X = MARGEN
BIEN_SPR_X = MAL_SPR_X = MARGEN + TEXTO_W
CENTRO_Y = MARGEN + LINEA // 2          # el centro de la fila del bien, desde arriba
CENTRO_MAL_Y = CENTRO_Y + LINEA + SEPARA    # el de la fila del mal, debajo
LINEA_Y = ALTO - MARGEN - LINEA         # abajo de la fila del bien (y hacia arriba)
LINEA_MAL_Y = LINEA_Y - LINEA - SEPARA  # abajo de la fila del mal

MARCADOR_PIXEL = """// Estratos - el marcador de la partida (fase 43 v8): en una linea, sin recuadros, los
// monstruos de cada bando que estan en el planeta (los del bien tras SPROUTS OF LIFE,
// los del mal tras EVIL OUTBREAKS, en la fila de debajo; v13), cada uno con la cara del atlas (4 x 3 celdas) y la
// animacion de su sprite del mundo (sprite_vertex), con una sombra suave. Una entrada (v11):
// marcador_atlas, los cuatro atlas en uno.
uniform vec4 uMar;          // x encendido, y los 5 s finales, z el reloj (s)
uniform vec4 uB0;           // por hueco: x atlas (-1 vacio), y cara, z animacion
uniform vec4 uB1;
uniform vec4 uE0;
uniform vec4 uE1;
uniform vec4 uSprB;         // x y (abajo a la izquierda) del primer monstruo del bien; z w ancho alto
uniform vec4 uSprE;         // el del mal
uniform vec4 uPad;          // x la separacion entre monstruos

layout(location = 0) out vec4 fragColor;

vec4 atlasFetch(int k, vec2 uv, int cara)
{
    // v11: los cuatro atlas en uno (sprites/marcador_atlas.png, 2 x 2): arriba 0 trumpzilla y
    // 1 nefanyamuto, abajo 2 godzilla y 3 godzilla_azul; cada uno de 4 x 3 caras
    vec4 t = vec4(0.0);
#if TD_NUM_2D_INPUTS > 0
    vec2 tam = vec2(textureSize(sTD2DInputs[0], 0));
    vec2 celda = tam / vec2(8.0, 6.0);
    float col = mod(float(cara), 4.0) + 4.0 * float(k - 2 * (k / 2));
    float fila = floor(float(cara) / 4.0 + 0.001) + 3.0 * float(k / 2);
    vec2 px = (vec2(col, 5.0 - fila) + uv) * celda;      // la fila 0, arriba
    t = texelFetch(sTD2DInputs[0], ivec2(clamp(px, vec2(0.0), tam - 1.0)), 0);
#endif
    return t;
}

vec4 sobre(vec4 abajo, vec4 arriba)
{
    float a = arriba.a + abajo.a * (1.0 - arriba.a);
    vec3 c = vec3(0.0);
    if (a > 0.0)
        c = (arriba.rgb * arriba.a + abajo.rgb * abajo.a * (1.0 - arriba.a)) / a;
    return vec4(c, a);
}

// el texel del monstruo M en p (alfa 0 fuera), con su animacion
vec4 sprite(vec2 p, vec4 M, vec4 S, float slot)
{
    int k = int(M.x + 0.5);
    int cara = int(M.y + 0.5);
    int anim = int(M.z + 0.5);
    float t = uMar.z + 1.7 * slot + 0.9 * M.x;
    vec2 kk = vec2(1.0);
    vec2 d = vec2(0.0);
    float rot = 0.0;
    if (anim == 0) {                                // respira
        kk = vec2(1.0 - 0.012 * sin(t * 2.4), 1.0 + 0.025 * sin(t * 2.4));
    } else if (anim == 1) {                         // camina
        d.y = 0.035 * abs(sin(t * 6.0));
        rot = 0.07 * sin(t * 6.0);
    } else if (anim == 2) {                         // devora
        float mm = sin(t * 9.0);
        kk = vec2(1.0 - 0.04 * mm, 1.0 + 0.06 * mm);
    } else if (anim == 3 || anim == 4) {            // tiembla, hunde
        d = vec2(0.025 * sin(t * 47.0), 0.010 * sin(t * 31.0));
    } else if (anim == 6) {                         // aturdido
        rot = 0.15 * sin(t * 3.0);
    } else if (anim == 7) {                         // lucha
        float g = 0.6 + 0.4 * sin(t * 20.0);
        d = vec2(-0.08 * g, 0.015 * abs(sin(t * 10.0)));
        rot = 0.12 * g;
    } else if (anim == 8) {                         // adios
        rot = 0.06 * sin(t * 2.0);
    } else if (anim == 9) {                         // baile
        float bb = sin(t * 4.0);
        rot = 0.11 * bb;
        d = vec2(0.05 * bb, 0.06 * abs(sin(t * 8.0)));
        kk = vec2(1.0 + 0.03 * sin(t * 8.0), 1.0 - 0.03 * sin(t * 8.0));
    } else if (anim == 10) {                        // anillo
        float g2 = sin(t * 14.0);
        kk = vec2(1.0 + 0.035 * g2);
        d = vec2(0.012 * sin(t * 41.0), 0.0);
    }
    float w = S.z;
    float h = S.w;
    vec2 a0 = vec2(S.x + slot * (S.z + uPad.x), S.y);
    vec2 pie = vec2(a0.x + 0.5 * w, a0.y);
    vec2 q = p - pie - d * vec2(w, h);
    q = vec2(q.x * cos(rot) + q.y * sin(rot), -q.x * sin(rot) + q.y * cos(rot));
    vec2 uv = vec2(q.x / (kk.x * w) + 0.5, q.y / (kk.y * h));
    if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0)
        return vec4(0.0);
    vec4 tx = atlasFetch(k, uv, cara);
    if (tx.a <= 0.5)
        return vec4(0.0);
    vec3 rgb = tx.rgb / tx.a;
    if (anim == 5)
        rgb = vec3(dot(rgb, vec3(0.30, 0.59, 0.11))) * vec3(0.80, 0.78, 0.74);
    else if (anim == 6)
        rgb = mix(rgb, vec3(1.0), 0.35 * step(0.5, fract(uMar.z * 3.0)));
    return vec4(rgb, 1.0);
}

vec4 monstruo(vec2 p, vec4 M, vec4 S, float slot)
{
    if (M.x < -0.5)
        return vec4(0.0);
    vec4 sombra = sprite(p - vec2(2.0, -2.0), M, S, slot);       // una sombra suave, abajo a la derecha
    vec4 res = vec4(0.0, 0.0, 0.0, 0.45 * sombra.a);
    return sobre(res, sprite(p, M, S, slot));
}

void main()
{
    vec2 p = gl_FragCoord.xy;
    vec4 c = vec4(0.0);
    if (uMar.x > 0.5) {
        c = sobre(c, monstruo(p, uB0, uSprB, 0.0));
        c = sobre(c, monstruo(p, uB1, uSprB, 1.0));
        c = sobre(c, monstruo(p, uE0, uSprE, 0.0));
        c = sobre(c, monstruo(p, uE1, uSprE, 1.0));
    }
    fragColor = TDOutputSwizzle(vec4(c.rgb * c.a, c.a));     // premultiplicado, como los TOP
}
"""


def uniforme(o, k, nombre, exprs):
    setp_any(o, ['vec%dname' % k, 'uniname%d' % k], nombre)
    for ch, e in zip('xyzw', exprs):
        if isinstance(e, str):
            setexpr(o, 'vec%dvalue%s' % (k, ch), e)
        else:
            setp(o, 'vec%dvalue%s' % (k, ch), e)


for viejo in ('con_marcador_bien', 'con_marcador_mal', 'con_marcador_ronda'):   # v3: ya no estan
    if base.op(viejo) is not None:
        base.op(viejo).destroy()
px_dat = get_or_make(base, 'textDAT', 'marcador_pixel', 300, -900)
px_dat.text = MARCADOR_PIXEL
mon_top = get_or_make(base, 'glslTOP', 'marcador_monstruos', 300, -800)
setp_any(mon_top, ['pixeldat'], 'marcador_pixel')
setmenu(mon_top, ['outputresolution'], ['custom'], None)
setp_any(mon_top, ['resolutionw'], ANCHO)
setp_any(mon_top, ['resolutionh'], ALTO)
setmenu(mon_top, ['format'], ['rgba8fixed', 'rgba8'], None)


def nombres_entradas(o):
    try:
        return [x.name for x in o.inputs]
    except Exception:
        return []


def enchufar_en_orden(dst, srcs):
    """v7: las entradas de dst, exactamente srcs y en ese orden (la entrada i, el atlas i
    del shader). En TouchDesigner, al desenchufar una entrada las de detras se corren:
    se desenchufa siempre la primera hasta dejarlo vacio y se enchufa cada una en la
    primera libre. Si TouchDesigner tiene setInputs, primero eso. Devuelve los nombres."""
    quiero = [x.name for x in srcs]
    try:
        if hasattr(dst, 'setInputs'):
            dst.setInputs(list(srcs))
    except Exception:
        pass
    if nombres_entradas(dst) == quiero:
        return quiero
    for _ in range(16):
        if not dst.inputs:
            break
        try:
            dst.inputConnectors[0].disconnect()
        except Exception:
            break
    for i, src in enumerate(srcs):
        hecho = False
        try:
            dst.inputConnectors[i].connect(src)
            hecho = True
        except Exception:
            pass
        if not hecho:
            try:
                meter(dst, src)                     # v10: un conector libre o la salida (no pisa ninguna)
            except Exception:
                pass
    return nombres_entradas(dst)


def conector_libre(dst):
    """v10: un conector de entrada de dst sin nada enchufado (None si no queda ninguno)."""
    try:
        for c in dst.inputConnectors:
            if not c.connections:
                return c
    except Exception:
        pass
    return None


def meter(dst, src, modo='libre'):
    """v10: enchufa src en una entrada libre de dst. 'libre': un conector de la lista sin
    nada (si no queda ninguno, la salida de src); 'salida': desde la salida de src
    (TouchDesigner usa la entrada libre). Nunca inputConnectors[-1]: en el GLSL TOP, el
    ultimo de la lista puede tener ya otra y la sustituye (v9: se perdia el Godzilla)."""
    c = conector_libre(dst) if modo == 'libre' else None
    if c is not None:
        c.connect(src)
    else:
        src.outputConnectors[0].connect(dst)


# v11: una sola entrada, los cuatro atlas en uno (sprites/marcador_atlas.png): en TouchDesigner el
# GLSL TOP se quedaba con tres de los cuatro atlas (v9 y v10: sin el Godzilla verde)
ATLAS_MARCADOR = 'sprites/marcador_atlas.png'
atlas_top = get_or_make(base, 'moviefileinTOP', 'marcador_atlas', 80, -800)
setp_any(atlas_top, ['file'], CARPETA + '/' + ATLAS_MARCADOR)
setmenu(atlas_top, ['inputfiltertype'], ['nearest'])
faltan = []
if _png_medidas(CARPETA + '/' + ATLAS_MARCADOR) is None:
    faltan.append(ATLAS_MARCADOR + ' (copia la carpeta sprites del repositorio)')
ENTRADAS = enchufar_en_orden(mon_top, [atlas_top])
if ENTRADAS != ['marcador_atlas']:
    faltan.append('la entrada de marcador_monstruos (%s)' % ', '.join(ENTRADAS or ['ninguna']))
uniforme(mon_top, 0, 'uMar', [MAR % 'on', MAR % 'final', 'absTime.seconds', 0])
for k, nombre in enumerate(('b0', 'b1', 'e0', 'e1')):
    uniforme(mon_top, 1 + k, 'u' + nombre.upper(), [MAR % (nombre + x) for x in 'acg'] + [0])
uniforme(mon_top, 5, 'uSprB', [BIEN_SPR_X, LINEA_Y, SPRITE_W, SPRITE_H])
uniforme(mon_top, 6, 'uSprE', [MAL_SPR_X, LINEA_MAL_Y, SPRITE_W, SPRITE_H])
uniforme(mon_top, 7, 'uPad', [PAD, 0, 0, 0])
for k in (8,):                          # v8: ya no hay uCasilla (v4-v7)
    setp_any(mon_top, ['vec%dname' % k], '')
# v4: si el shader no compila (o le faltan entradas), el marcador se queda transparente
vacio = get_or_make(base, 'constantTOP', 'marcador_vacio', 300, -700)
setmenu(vacio, ['outputresolution'], ['custom'], None)
setp_any(vacio, ['resolutionw'], ANCHO)
setp_any(vacio, ['resolutionh'], ALTO)
for ch in ('colorr', 'colorg', 'colorb'):
    setp(vacio, ch, 0.0)
setp_any(vacio, ['alpha', 'colora'], 0.0)
seguro = get_or_make(base, 'switchTOP', 'marcador_seguro', 410, -750)
for i in (1, 0):
    try:
        seguro.inputConnectors[i].disconnect()
    except Exception:
        pass
connect(seguro, vacio, 0)
connect(seguro, mon_top, 1)
setexpr(seguro, 'index', "0 if (absTime.frame < 0 or parent().op('marcador_monstruos').errors() "
                         "or parent().op('marcador_pixel') is None) else 1")

LETRA_MAR = letra(['Bahnschrift', 'Impact', 'Arial Black', 'Arial'])


def marcador_top(nombre, x, y, que, tam, color, alinea, dx, dy, color_expr=None, alineav='top', texto=None):
    o = get_or_make(base, 'textTOP', nombre, x, y)
    setmenu(o, ['outputresolution'], ['custom'], None)
    setp_any(o, ['resolutionw'], ANCHO)
    setp_any(o, ['resolutionh'], ALTO)
    setp_any(o, ['font', 'fontfamily'], LETRA_MAR)
    for n in ('fontsizex', 'fontsize', 'fontsizey'):
        setp(o, n, tam)
    setp_any(o, ['alignx'], alinea)
    setp_any(o, ['aligny'], alineav)
    setmenu(o, ['positionunit', 'positionunits'], ['pixels'], None)
    setp_any(o, ['positionx', 'textx'], dx)
    setp_any(o, ['positiony', 'texty'], dy)
    for ch in 'rgb':
        setp_any(o, ['bgcolor' + ch, 'backgroundcolor' + ch], 0.0)
    transp = setp_any(o, ['bgalpha', 'backgroundalpha', 'bgcolora'], 0.0)
    for i, ch in enumerate('rgb'):
        if color_expr is not None:
            setexpr(o, 'fontcolor' + ch, color_expr[i])
        else:
            setp_any(o, ['fontcolor' + ch, 'color' + ch], color[i])
    setp_any(o, ['fontalpha', 'fontcolora'], 1.0)
    setexpr(o, 'text', texto or (MAR % que))
    return o, bool(transp)


TAM_TXT = 13                            # v13: x 0,75 (v8-v12: 17)
TAM_RONDA = TAM_RELOJ = TAM_CICLO = TAM_TXT         # v14: como los equipos (v13: 11 y 22)
COLOR_RONDA = (0.92, 0.92, 0.96)        # v14: la ronda, el reloj y el ciclo, del mismo color
LETRA_W, HUECO = 9, 10                  # v14: lo que ocupa una letra a TAM_RONDA (aprox.) y el hueco hasta el reloj
t_bien, b1 = marcador_top('marcador_bien', 300, -980, 'bien', TAM_TXT, (0.55, 1.0, 0.68), 'left', BIEN_TXT_X,
                          -(CENTRO_Y - TAM_TXT // 2 - 2))
t_mal, b2 = marcador_top('marcador_mal', 300, -1060, 'mal', TAM_TXT, (1.0, 0.55, 0.48), 'left', MAL_TXT_X,
                         -(CENTRO_MAL_Y - TAM_TXT // 2 - 2))
t_ronda, b3 = marcador_top('marcador_ronda', 300, -1140, 'ronda', TAM_RONDA, COLOR_RONDA, 'right',
                           -MARGEN, -(CENTRO_Y - TAM_RONDA // 2 - 2))      # v14: la ronda, en el borde
fin_rgb = ["1.0 if %s else %s" % (MAR % 'final', COLOR_RONDA[0]),   # el reloj, rojo en los 5 s finales
           "0.35 if %s else %s" % (MAR % 'final', COLOR_RONDA[1]),
           "0.30 if %s else %s" % (MAR % 'final', COLOR_RONDA[2])]
t_reloj, b4 = marcador_top('marcador_reloj', 300, -1220, 'reloj', TAM_RELOJ, None, 'right', -MARGEN,
                           -(CENTRO_Y - TAM_RELOJ // 2 - 2), color_expr=fin_rgb)
# v14: el reloj, a la izquierda de la ronda: tan lejos del borde como lo que ocupa su texto
for n_ in ('positionx', 'textx'):
    setexpr(t_reloj, n_, '-(%d + %d + %d * len(str(%s)))' % (MARGEN, HUECO, LETRA_W, MAR % 'ronda'))
# v14: abajo en el centro, CICLO Nº x: el ciclo del mundo (ciclo_n), con el marcador encendido
CICLO = ("('CICLO Nº %d' % int(parent().op('motor').module.world().get('ciclo_n', 1))) "
         "if parent().op('motor').module.marcador('on', absTime.frame) else ''")
t_ciclo, b5 = marcador_top('marcador_ciclo', 300, -1300, 'ciclo', TAM_CICLO, COLOR_RONDA, 'center', 0,
                           MARGEN, alineav='bottom', texto=CICLO)
# v15: debajo de EVIL OUTBREAKS, una linea por partida acabada: PARTIDA n   GANA ...   p - m
PARTIDAS_Y = CENTRO_MAL_Y + LINEA // 2 + SEPARA     # lo de arriba de la primera linea, desde arriba
t_partidas, b6 = marcador_top('marcador_partidas', 300, -1380, 'partidas', TAM_TXT, COLOR_RONDA, 'left', MARGEN,
                              -PARTIDAS_Y)
# v14: el mismo formato de letra que la ronda en el reloj y el ciclo (lo que hubiera quedado de antes, fuera)
FORMATO = ('font', 'fontfamily', 'fontfile', 'fontsizex', 'fontsizey', 'fontsize', 'fontsizexunit', 'fontsizeyunit',
           'bold', 'italic', 'fontbold', 'fontitalic', 'fontautosize', 'keepfontratio', 'kerning', 'smoothness',
           'linespacing', 'charsep', 'dpi', 'fontalpha', 'fontcolora')
for o_ in (t_reloj, t_ciclo, t_partidas):    # v15: y las partidas
    for n_ in FORMATO:
        try:
            src_ = getattr(t_ronda.par, n_, None)
            dst_ = getattr(o_.par, n_, None)
            if src_ is None or dst_ is None:
                continue
            dst_.expr = ''
            dst_.val = src_.eval()
        except Exception:
            pass
# v13: el marcador y los titulos, en capas transparentes (con_marcador, con_titulo_capa): el
# proyector las pone encima de su mascara; aqui, encima del render (con_titulo_juego)
h1 = over('con_marcador_fondo', seguro, vacio, 520, -800)
h2 = over('con_marcador_textos', t_bien, h1, 520, -980)
h3 = over('con_marcador_textos2', t_mal, h2, 520, -1060)
h4 = over('con_marcador_textos3', t_ronda, h3, 520, -1140)
h5_ = over('con_marcador_textos4', t_reloj, h4, 520, -1220)
h6_ = over('con_marcador_textos5', t_partidas, h5_, 520, -1300)   # v15: las partidas acabadas
h5 = over('con_marcador', t_ciclo, h6_, 520, -1380)  # v14: el ciclo, encima
if not faltan and b1 and b2 and b3 and b4 and b5 and b6:
    ok('marcador: SPROUTS OF LIFE y, debajo, EVIL OUTBREAKS (arriba a la izquierda: sus celdas y sus monstruos '
       'en accion; marcador_monstruos con el atlas de los cuatro, marcador_atlas) y el reloj de la ronda (arriba a '
       'la derecha, del tamano de los equipos; v14: y abajo en el centro CICLO Nº x; v15: debajo de los equipos, una linea por partida acabada), un cuarto mas pequeno, en una capa transparente (con_marcador); si el shader falla, '
       'transparente (marcador_seguro)')
else:
    info('marcador: falta %s (el shader dibuja solo los de antes) o no pude hacer transparente algun Text TOP'
         % ', '.join(faltan))

render = base.op('render')
sombra, t1 = titulo_top('titulo_juego_sombra', 520, -560, TAM_TIT, (0.0, 0.0, 0.0), LETRA_TIT, dx=7, dy=-7)
texto, t2 = titulo_top('titulo_juego', 520, -640, TAM_TIT, None, LETRA_TIT)
sub, t3 = titulo_top('titulo_juego_sub', 520, -720, TAM_SUB, (0.92, 0.92, 0.96), LETRA_SUB, dy=-120, sub=True)
c1 = over('con_titulo_sombra', sombra, vacio, 740, -560)
c2 = over('con_titulo_texto', texto, c1, 740, -640)
capa = over('con_titulo_capa', sub, c2, 740, -720)          # v13: los titulos solos, transparentes
mundo = over('con_mundo_marcador', h5, render, 960, -800)   # v13: el render con el marcador
c3 = over('con_titulo_juego', capa, mundo, 960, -720)       # y encima los titulos
rot = base.op('con_rotulo')
if rot is not None:
    try:
        rot.inputConnectors[1].disconnect()
    except Exception:
        pass
    connect(rot, c3, 1)
# v12: la sala virtual ve el titulo por Spout (spout_sala, fase 44, sale de con_titulo_juego); hasta
# la v11 se enchufaba aqui out_render, el Out TOP de una sala en este proyecto (lo quita la fase 44 v3)
if t1 and t2 and t3:
    ok('titulo de la ronda en el centro del mundo: titulo_juego (%s %d, con sombra) y titulo_juego_sub (%s); '
       'con_titulo_capa (transparente) sobre render y marcador = con_titulo_juego -> con_rotulo'
       % (LETRA_TIT, TAM_TIT, LETRA_SUB))
else:
    info('titulo_juego: no pude hacer transparente el fondo de algun Text TOP; revisa bgalpha')

set_render(base)

leeme(base, 43, """FASE 43 - LA RONDA GENOZILLA
  Con Rondagenozilla, la ronda empieza cuando aparece el primer monstruo o
  cuando el mundo colapsa (un fin de ciclo o el colapso de la sala, que en modo
  juego vuelven a contar) y dura Duracionronda (6 min). Si el mundo colapsa a
  mitad, se entierra, la ronda cuenta y empieza otra de 6 min. La partida acaba
  cuando una ronda llega a sus 6 min. Titulos en el centro del mundo
  (Titulojuego): 3, 2, 1 y GENoZilla Begins!!!; RONDA n tras un colapso; los
  5 s finales, estroboscopio y 5 ... 1; al acabar, Stratos x GENoZilla Ends!!!
  v2: con Herenciareparto, lo heredado conserva su especie y cuenta en el
  reparto (construido, globo N/C/I y el tramo del mundo nuevo).
  v3-v8: Marcador, arriba y sin recuadros: SPROUTS OF LIFE n y sus monstruos,
  debajo EVIL OUTBREAKS n y los suyos (los que estan, segun aparecen,
  gesticulando como sus sprites) y a la derecha la ronda y su reloj.
  Si el shader falla, el marcador queda transparente. v11: los cuatro
  monstruos en un solo atlas (sprites/marcador_atlas.png): el Godzilla verde
  vuelve a salir. v12: sin out_render; la sala virtual (en Sala.toe) ve el
  titulo por Spout. v13: el marcador un cuarto mas pequeno, con los equipos
  uno debajo del otro; marcador (con_marcador) y titulos (con_titulo_capa) en
  capas transparentes, que el proyector pone encima de su mascara.
  v15: cada partida acabada deja una linea debajo del marcador (PARTIDA n,
  quien gana y el resultado) y a los Reiniciopartida s (6 min) empieza otra
  sola, esperando al primer monstruo. Reiniciopartida 0: solo Nuevapartida.
  v16: mientras tanto, el reloj del marcador cuenta atras (FIN m:ss).
  v17: la partida acaba tambien en el colapso numero Rondas (3, en la pagina
  Fase32; cuentan todos los colapsos de la partida). La leyenda: colapsos n/3.""")

print_report()


# -----------------------------------------------------------------------------
# AUTOPRUEBA
# -----------------------------------------------------------------------------

PARS43 = ('Fuente', 'Probllegada', 'Temaenciclo', 'Modojuego', 'Umbralaparicion', 'Umbralnefa', 'Simbalance',
          'Colapsoon', 'Duracionronda', 'Rondas', 'Rondagenozilla', 'Titulojuego', 'Luzjuego', 'Herenciareparto', 'Marcador', 'Reiniciopartida')


def prueba(t):
    m = t.m
    guarda, filas = guardar_sala(base, PARS43)
    try:
        _prueba(t, m)
    finally:
        devolver_sala(base, m, guarda, filas)


def _poner(m, W, i, occ):
    W['occ'][i], W['carga'][i], W['par'][i] = occ, 0, -1
    W['sp'][i] = W['own'][i] = m.GEO
    W['traza'][i] = 1
    W['h'][i] = m.height_for(m.cfg(), occ)


def _prueba(t, m):
    base.par.Fuente = 'simulada'
    base.par.Temaenciclo = False
    base.par.Probllegada = 0.0
    base.par.Colapsoon = False
    base.par.Simbalance = -1.0
    base.par.Umbralaparicion = 1.0          # Trumpzilla no aparece solo: lo pide la prueba
    base.par.Umbralnefa = 1.0
    base.par.Duracionronda = 20.0
    base.par.Rondas = 4
    base.par.Titulojuego = True
    S = SalaJuego(base, m, absTime.seconds + 9100.0, rondagz=True)
    vis = sorted(m.cara_visible(m.cfg()))
    a = vis[len(vis) // 2]

    # 1. los operadores: el titulo encima del render, la leyenda y la sala encima de el
    rot = base.op('con_rotulo')
    ops = all(base.op(n) is not None for n in ('titulo_juego', 'titulo_juego_sombra', 'titulo_juego_sub',
                                               'con_titulo_juego'))
    cable = rot is None or nombres_entradas(rot)[1:2] == ['con_titulo_juego']
    t.check('titulo_juego, su sombra y titulo_juego_sub encima del render (con_titulo_juego); con_rotulo sale de el',
            ops and cable, 'operadores %s, con_rotulo %s' % (ops, cable))

    # 2. con Modojuego la ronda espera al primer monstruo: el reloj no corre
    W, c = S.nuevo(4)
    for k, x in enumerate(vis[::5]):
        _poner(m, W, x, 2 + k % 3)
    conchas0 = len(W['shells'])
    S.reloj[0] += 60.0                      # tres rondas enteras sin monstruo
    S.pasos(W, c, 2)
    J = W['juego']
    leg0 = m._legend_juego(W, c)
    t.check('sin monstruo la ronda no empieza: 60 s despues, ronda 0, sin entierro, el reloj entero y la leyenda '
            'lo dice; sin titulo',
            J['ronda'] == 0 and not J['gz']['corre'] and len(W['shells']) == conchas0 and J['estado'] == 'juego'
            and abs(m.tiempo_ronda(W, c, S.now) - 20.0) < 1e-9 and 'esperando al primer monstruo' in leg0
            and m.titulo_gz(W, c, S.now) is None, leg0.strip())

    # 3. aparece el primer monstruo: empieza la ronda 1 con «3, 2, 1» y «GENoZilla Begins!!!»
    _poner(m, W, a, 4)
    m.aparecer(W, c, S.now, a)
    S.semis(W, c, 1)
    t_ini = W['juego']['t0']
    tits = [m.titulo_gz(W, c, t_ini + u) for u in (0.3, 1.3, 2.3, 3.5, 3.0 + m.T_BEGINS + 0.5)]
    J = W['juego']
    t.check('el primer monstruo empieza la ronda 1 (6 min de reloj desde ahi): 3, 2, 1 y GENoZilla Begins!!!, '
            'que luego se va',
            J['ronda'] == 1 and J['gz']['corre'] and J['gz']['por'] == 'monstruo'
            and [x['texto'] if x else None for x in tits] == ['3', '2', '1', 'GENoZilla Begins!!!', None]
            and all(x['alfa'] > 0.5 for x in tits[:4]) and m.tiempo_ronda(W, c, t_ini) == 20.0,
            '%s' % [x['texto'] if x else None for x in tits])

    # 4. el mundo colapsa a mitad: entierro, la ronda cuenta y empieza otra de 6 min ya
    S.reloj[0] += 5.0
    S.semis(W, c, 1)
    conchas1 = len(W['shells'])
    ev = m.colapso_gz(W, c, S.now, 'estancado')
    J = W['juego']
    tit = m.titulo_gz(W, c, S.now + 0.5)
    t.check('el mundo colapsa a mitad de la ronda: se entierra (estancado), la ronda 1 cuenta como colapso y '
            'empieza la 2 en ese momento, con su titulo; la partida sigue',
            ev is not None and len(W['shells']) == conchas1 + 1 and J['ronda'] == 2 and J['estado'] == 'juego'
            and J['resultados'][-1].get('colapso') == 'estancado' and abs(J['t0'] - S.now) < 1e-9
            and J['gz']['colapsos'] == 1 and tit is not None and tit['texto'] == 'RONDA 2',
            'ronda %d, resultados %s, titulo %s' % (J['ronda'], J['resultados'], tit and tit['texto']))

    # 5. el fin de ciclo de la fase 6 tambien colapsa el mundo en modo juego (cycle_tick)
    W['cambio_pendiente'] = True
    W['compases_ciclo'] = 10 ** 6
    W['beats'] = float(c['beats_per_bar']) - 1e-3
    W['clock']['last_note_t'] = S.now           # el reloj del ciclo corre: hay notas recientes
    W['clock']['stop_t'] = -1e9
    ev2 = m.cycle_tick(W, c, S.now + 0.1, 0.01, 120.0, True)
    J = W['juego']
    t.check('un fin de ciclo (cambio de pattern) en modo juego tambien colapsa: ronda 3',
            ev2 is not None and J['ronda'] == 3 and J['resultados'][-1].get('colapso') == 'cambio de pattern',
            'ronda %d %s' % (J['ronda'], J['resultados'][-1]))
    W['cambio_pendiente'] = False

    # 6. los 5 s finales: estroboscopio y la cuenta 5 ... 1; a los 6 min, fin de la partida y Ends!!!
    t3 = J['t0']
    S.reloj[0] = t3 + 20.0 - 4.6
    S.semis(W, c, 1)
    q = m.final_gz(W, c, S.now)
    tq = m.titulo_gz(W, c, S.now)
    hz = m.hz_juego(W, c, False, S.now)
    antes = m.final_gz(W, c, t3 + 10.0)
    luz = []
    for k in range(int(4.0 * 60)):
        now = S.now + k / 60.0
        m.sala_luz_tick(W, c, now)
        luz.append(m.destellos_ventana(W, now))
    S.reloj[0] = t3 + 20.0 + 0.01
    fin = S.semis(W, c, 1)
    J = W['juego']
    te = m.titulo_gz(W, c, S.now + 1.0)
    rp = m.resultado_partida(J)
    leg = m._legend_juego(W, c)
    t.check('los 5 s finales: estrobo (por el limitador) y la cuenta 5 ... 1 en rojo; a los 20 s (Duracionronda) '
            'la partida acaba (no hay ronda 4 aunque Rondas sea 4) con Stratos x GENoZilla Ends!!! y quien gana',
            antes is None and q == 5 and tq is not None and tq['texto'] == '5' and hz > 0.0
            and 0 < max(luz) <= m.DESTELLOS_MAX and fin is not None and J['estado'] == 'espera'
            and te is not None and te['texto'] == 'Stratos x GENoZilla Ends!!!' and 'GANA' in te['sub']
            and rp['gana'] == J['resultados'][-1]['gana'] and 'fin GENoZilla' in leg,
            'q %s hz %.1f destellos %d fin %s | %s | %s' % (q, hz, max(luz), J['estado'], te and te['sub'],
                                                         leg.strip()))

    # 7. el colapso antes del primer monstruo empieza la ronda 1
    W, c = S.nuevo(4)
    for k, x in enumerate(vis[::5]):
        _poner(m, W, x, 2 + k % 3)
    m.colapso_gz(W, c, S.now, 'edad maxima')
    J = W['juego']
    tb = m.titulo_gz(W, c, S.now + 1.5)
    t.check('antes del primer monstruo, el colapso del mundo empieza la ronda 1 (con 3, 2, 1)',
            J['ronda'] == 1 and J['gz']['corre'] and J['gz']['por'] == 'colapso' and J['resultados'] == []
            and tb is not None and tb['texto'] == '2', 'ronda %d por %s' % (J['ronda'], J['gz'].get('por')))

    # 8. Rondagenozilla apagado: la ronda de la fase 32 (empieza con Modojuego, Rondas rondas)
    S2 = SalaJuego(base, m, absTime.seconds + 9900.0)
    W, c = S2.nuevo(4)
    S2.reloj[0] += 20.5
    S2.semis(W, c, 1)
    J = W['juego']
    t.check('Rondagenozilla apagado: la ronda de siempre (empieza con Modojuego; a los 20 s, la ronda 2) y sin '
            'titulos',
            J.get('gz') is None and J['ronda'] == 2 and J['estado'] == 'juego' and m.titulo_gz(W, c, S2.now) is None,
            'ronda %d' % J['ronda'])


    # 9. v2: lo heredado conserva su especie y cuenta en el reparto (Herenciareparto)
    def enterrar(sigue):
        c9 = m._mezcla_cfg(m.cfg(), nivel=43, herencia_reparto=sigue)
        W9 = m._mezcla_mundo(c9)
        for k, x in enumerate(range(0, m.N, 2)):
            W9['occ'][x], W9['own'][x], W9['sp'][x] = 2, m.GEO, m.GEO
            W9['tema_c'][x] = (m.NAT, m.CIU, m.IND)[k % 3]
        antes = list(m.celdas_de(W9))
        m.mezcla_enterrar(W9, c9)
        e = m.mezcla_estado(W9, c9, avanzar=False)
        return antes, list(m.celdas_de(W9)), e
    a1, d1, e1 = enterrar(1)
    a0, d0, e0 = enterrar(0)
    t.check('Herenciareparto: al enterrar, lo heredado conserva su especie (N/C/I), cuenta en el construido y el '
            'mundo nuevo empieza en su tramo; apagado, neutro y en el primer tramo, como antes',
            d1 == a1 and sum(d1) > 0 and e1['construido'] > 0.0 and abs(e1['pico'] - e1['construido']) < 1e-9
            and e1['tramo'] > 0 and d0 == [0, 0, 0] and e0['pico'] == 0.0 and e0['tramo'] == 0,
            'con: %s -> %s, construido %.0f %%, tramo %d; sin: %s, tramo %d'
            % (a1, d1, e1['construido'], e1['tramo'], d0, e0['tramo']))

    # 10. v3: el marcador (los operadores, las celdas, la ronda y los monstruos en pie)
    base.par.Marcador = True
    S3 = SalaJuego(base, m, absTime.seconds + 10400.0, rondagz=True)
    W, c = S3.nuevo(4)
    for k, x in enumerate(vis[::5]):
        _poner(m, W, x, 2 + k % 3)
    S3.semis(W, c, 1)
    M0 = m.marcador_gz(W, c, S3.now)
    rec0 = dict(W['juego']['recuento'])
    _poner(m, W, a, 4)
    mo = m.aparecer(W, c, S3.now, a)
    S3.semis(W, c, 1)
    M1 = m.marcador_gz(W, c, S3.now)
    cara, anim = m.emocion_mon(W, c, mo, S3.now)
    sh = base.op('con_titulo_sombra')
    ops = all(base.op(n) is not None for n in ('marcador_monstruos', 'marcador_pixel', 'marcador_seguro',
                                               'marcador_bien', 'marcador_mal', 'marcador_ronda', 'marcador_reloj',
                                               'marcador_ciclo', 'con_marcador'))
    bajo_titulo = nombres_entradas(sh) if sh is not None else []
    entradas = nombres_entradas(base.op('marcador_monstruos'))
    cable = (len(bajo_titulo) > 1 and bajo_titulo[1] == 'marcador_vacio' and entradas == ['marcador_atlas']
             and nombres_entradas(base.op('con_mundo_marcador')) == ['con_marcador', 'render']
             and nombres_entradas(base.op('con_titulo_juego')) == ['con_titulo_capa', 'con_mundo_marcador']
             and nombres_entradas(base.op('con_marcador_fondo')) == ['marcador_seguro', 'marcador_vacio'])
    vals = [m.marcador_valor(M1, q) for q in ('bien', 'mal', 'e0a', 'e0c', 'e0g', 'e0v', 'e1a', 'e1v', 'b1a',
                                                'b1g', 'b1v')]
    # v8: en la linea, los de cada bando que estan y en su orden (verde y azul; Trumpzilla y NefanyaMuto)
    Mx = dict(M1, monstruos=[(3, 0, 0, 'bien'), (1, 0, 0, 'mal'), (2, 0, 0, 'bien'), (0, 0, 0, 'mal')])
    orden = [m.marcador_valor(Mx, q) for q in ('b0a', 'b1a', 'e0a', 'e1a')]
    My = dict(M1, monstruos=[(1, 0, 0, 'mal'), (3, 0, 0, 'bien')])
    solo_nefa = [m.marcador_valor(My, q) for q in ('e0a', 'e1a', 'b0a', 'b1a')]
    # v11: el atlas de cada uno, su numero en el atlas combinado (MARCADOR_MON), que mide 1152 x 1152
    por_nombre = [m.marcador_valor(Mx, q) for q in ('b0a', 'b1a', 'e0a', 'e1a')]
    med = _png_medidas(CARPETA + '/' + ATLAS_MARCADOR)
    base.par.Marcador = False
    apagado = m.marcador_gz(W, m.cfg(), S3.now)
    t.check('el marcador: construidas y mal (el recuento), ESPERANDO sin monstruo; con Trumpzilla, RONDA 1, su '
            'reloj y su casilla con la cara y la animacion de su sprite; el marcador y los titulos en capas '
            'transparentes, encima del render en con_titulo_juego; Marcador apagado, nada',
            ops and cable and M0 is not None and M0['ronda'] == 'ESPERANDO' and M0['monstruos'] == []
            and M0['publico'] == rec0['publico'] and M0['mal'] == rec0['mal'] and M1['ronda'] == 'RONDA 1'
            and M1['reloj'] == '0:20' and len(M1['monstruos']) == 1 and M1['monstruos'][0][0] == 0
            and M1['monstruos'][0][1] == m.EMOCIONES_MON.index(cara)
            and M1['monstruos'][0][2] == m.ANIMS_MON.index(anim) and M1['monstruos'][0][3] == 'mal'
            and apagado is None
            and vals == ['SPROUTS OF LIFE   %d' % M1['publico'], 'EVIL OUTBREAKS   %d' % M1['mal'], 0.0,
                         float(m.EMOCIONES_MON.index(cara)), float(m.ANIMS_MON.index(anim)), 1.0, -1.0, 0.0, -1.0,
                         0.0, 0.0]
            and orden == [2.0, 3.0, 0.0, 1.0] and solo_nefa == [1.0, -1.0, 3.0, -1.0]
            and por_nombre == [2.0, 3.0, 0.0, 1.0] and med == (1152, 1152),
            'operadores %s cable %s (con_titulo_sombra <- %s; marcador_monstruos <- %s) | %s | %s | %s | %s %s %s %s'
            % (ops, cable, bajo_titulo, entradas, M0, M1, vals, orden, solo_nefa, por_nombre, med))

    # 11. v14: el reloj a la izquierda de la ronda, los dos del tamano de los equipos; abajo en el
    # centro, CICLO Nº x (el ciclo_n del mundo)
    def _par(nombre, pn):
        o = base.op(nombre)
        p = getattr(o.par, pn, None) if o is not None else None
        return p
    rl_x = _par('marcador_reloj', 'positionx') or _par('marcador_reloj', 'textx')
    ci_t = _par('marcador_ciclo', 'text')
    ci_ax, ci_ay = _par('marcador_ciclo', 'alignx'), _par('marcador_ciclo', 'aligny')
    def _tam(nombre):
        p = _par(nombre, 'fontsizex') or _par(nombre, 'fontsize')
        return float(p.eval()) if p is not None else None
    tams = [_tam(n) for n in ('marcador_bien', 'marcador_ronda', 'marcador_reloj', 'marcador_ciclo')]
    capa = nombres_entradas(base.op('con_marcador'))
    t.check('v14: el reloj a la izquierda de la ronda (su x sigue a lo largo del texto de la ronda), la ronda, el '
            'reloj y el ciclo del tamano de los equipos; abajo en el centro CICLO Nº x (ciclo_n), encima en '
            'con_marcador',
            rl_x is not None and "'ronda'" in rl_x.expr and ci_t is not None and 'ciclo_n' in ci_t.expr
            and ci_ax is not None and str(ci_ax.eval()) == 'center' and ci_ay is not None
            and str(ci_ay.eval()) == 'bottom' and len(set(tams)) == 1 and tams[0] is not None
            and capa == ['marcador_ciclo', 'con_marcador_textos5']
            and nombres_entradas(base.op('con_marcador_textos5')) == ['marcador_partidas', 'con_marcador_textos4']
            and nombres_entradas(base.op('con_marcador_textos4')) == ['marcador_reloj', 'con_marcador_textos3'],
            'reloj x %s | ciclo %s (%s, %s) | tamanos %s | con_marcador <- %s'
            % (rl_x.expr if rl_x is not None else None, ci_t.expr if ci_t is not None else None,
               ci_ax.eval() if ci_ax is not None else None, ci_ay.eval() if ci_ay is not None else None,
               tams, capa))

    # 12. v15: cada partida acabada deja su linea debajo del marcador; la siguiente empieza sola a los
    # Reiniciopartida s del final (aqui 30) y sigue esperando al primer monstruo
    base.par.Marcador = True
    base.par.Reiniciopartida = 30.0
    S4 = SalaJuego(base, m, absTime.seconds + 11400.0, rondagz=True)
    W, c = S4.nuevo(4)
    for k, x in enumerate(vis[::5]):
        _poner(m, W, x, 2 + k % 3)
    lineas = []
    esperas = []
    relojes = []
    for n_ in (1, 2):
        _poner(m, W, a, 4)
        m.aparecer(W, c, S4.now, a)
        S4.semis(W, c, 1)
        S4.reloj[0] = W['juego']['t0'] + 20.0 + 0.01
        S4.semis(W, c, 1)
        J = W['juego']
        t_fin = J.get('t_fin')
        lineas.append(m.marcador_valor(m.marcador_gz(W, c, S4.now), 'partidas'))
        Mf = m.marcador_gz(W, c, t_fin + 10.0)      # v16: el reloj cuenta atras hasta la siguiente
        relojes.append((Mf['ronda'], Mf['reloj']))
        S4.reloj[0] = t_fin + 29.0
        S4.semis(W, c, 1)
        esperas.append(W['juego']['estado'])
        S4.reloj[0] = t_fin + 30.0
        S4.semis(W, c, 1)
        J = W['juego']
        esperas.append((J['estado'], J['ronda'], J['gz']['corre']))
    ult = W['partidas'][-1]
    bien = (lineas[0] == m.linea_partida(W['partidas'][0]) and lineas[0].startswith('PARTIDA 1   GANA ')
            and lineas[1].split('\n') == [m.linea_partida(r) for r in W['partidas']]
            and len(W['partidas']) == 2 and ult['n'] == 2
            and esperas == ['espera', ('juego', 0, False), 'espera', ('juego', 0, False)]
            and relojes == [('FIN', '0:20'), ('FIN', '0:20')])
    base.par.Reiniciopartida = 0.0
    c0 = m.cfg()
    _poner(m, W, a, 4)
    m.aparecer(W, c0, S4.now, a)
    S4.semis(W, c0, 1)
    S4.reloj[0] = W['juego']['t0'] + 20.0 + 0.01
    S4.semis(W, c0, 1)
    S4.reloj[0] += 4000.0
    S4.semis(W, c0, 1)
    sin = W['juego']['estado']
    reloj0 = m.marcador_gz(W, c0, S4.now)['reloj']     # v16: sin reinicio, 0:00
    o = base.op('marcador_partidas')
    t.check('v15: al acabar cada partida, una linea debajo del marcador (PARTIDA n, quien gana y el resultado; '
            'se acumulan); a los Reiniciopartida s (30) empieza otra sola, esperando al primer monstruo, y el reloj '
            'cuenta atras hasta ella (v16); con 0, no (y el reloj en 0:00)',
            bien and sin == 'espera' and reloj0 == '0:00' and o is not None and "'partidas'" in o.par.text.expr,
            '%s | %s | %s | sin reinicio: %s %s' % ([x.replace('\n', ' / ') for x in lineas], esperas, relojes, sin,
                                                   reloj0))

    # 13. v17: la partida acaba tambien al colapso numero Rondas (aqui 2): el primero sigue, el segundo acaba
    base.par.Reiniciopartida = 0.0
    base.par.Rondas = 2
    S5 = SalaJuego(base, m, absTime.seconds + 16400.0, rondagz=True)
    W, c = S5.nuevo(4)
    for k, x in enumerate(vis[::5]):
        _poner(m, W, x, 2 + k % 3)
    _poner(m, W, a, 4)
    m.aparecer(W, c, S5.now, a)
    S5.semis(W, c, 1)
    S5.reloj[0] += 3.0
    S5.semis(W, c, 1)
    m.colapso_gz(W, c, S5.now, 'estancado')
    J = W['juego']
    uno = (J['estado'], J['ronda'], J['gz']['colapsos'], m._legend_juego(W, c))
    S5.reloj[0] += 3.0
    S5.semis(W, c, 1)
    m.colapso_gz(W, c, S5.now, 'edad maxima')
    J = W['juego']
    te = m.titulo_gz(W, c, S5.now + 1.0)
    dos = (J['estado'], J['ronda'], J['gz']['colapsos'])
    t.check('v17: con Rondas 2, el primer colapso empieza la ronda 2 (leyenda colapsos 1/2) y el segundo acaba la '
            'partida: Stratos x GENoZilla Ends!!!, su linea y espera',
            uno[:3] == ('juego', 2, 1) and 'colapsos 1/2' in uno[3] and dos == ('espera', 2, 2)
            and te is not None and te['texto'] == 'Stratos x GENoZilla Ends!!!' and J['gz']['titulo']['por'] == 'colapso'
            and len(W.get('partidas', [])) >= 1 and J['resultados'][-1].get('colapso') == 'edad maxima',
            'tras el 1: %s | tras el 2: %s | %s' % (uno[:3], dos, W.get('aviso')))


run_test(base, prueba)
print('  Ahora: Modojuego; la ronda empieza con el primer monstruo (Simmonstruo) o el colapso del mundo.')
print('  Duracionronda 20 para ver el final: estrobo, 5 ... 1 y Stratos x GENoZilla Ends!!!')
print('=' * 66)
