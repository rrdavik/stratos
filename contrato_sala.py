"""
=============================================================================
ESTRATOS - EL CONTRATO ENTRE FASE1 Y LA SALA VIRTUAL
=============================================================================
No es una fase ni se lanza: es el acuerdo que comparten los dos lados. FASE1
(fase44_enlace_sala.py) y la sala virtual (sala_virtual.py) lo cargan, cada uno
en su Text DAT 'contrato_sala', y solo hablan por lo que dice aqui: los mismos
caminos que el hardware de verdad, de modo que la sala puede estar en el mismo
proyecto, en otro proceso de TouchDesigner (Sala.toe) o en otra maquina.

Python puro: ni op() ni parent(). Si cambia algo que el otro lado tiene que
entender, sube CONTRATO_VERSION (los dos lados lo dicen en su leyenda si no
coinciden).

LOS CANALES
-----------
  H  latido       los dos sentidos, OSC, cada LATIDO_CADA s:
                  [quien, version, t, fotograma, fps, eco_t, espera, rx]
                  quien 'fase1' o 'sala'; t, el reloj del que lo manda;
                  eco_t, el t del ultimo latido que recibio del otro, y espera,
                  lo que tardo en contestar: con eso cada lado mide la ida y
                  vuelta sin compartir reloj (latencia = (ahora - eco_t -
                  espera) / 2). rx: lo que le llega del otro, en texto
                  (clave=valor;...), para la prueba del enlace.
                  Sin latido en SIN_ENLACE s, el enlace se da por perdido.
  V  video        FASE1 -> sala: Syphon Spout Out TOP con el nombre SPOUT
                  (NDI, con el nombre NDI, si la sala esta en otra maquina).
  L  luz          FASE1 -> sala: Art-Net. La fase 23 calcula la luz; ademas de
                  su dmx_out (los focos de verdad), FASE1 manda lo mismo a la
                  sala por un segundo DMX Out (dmx_sala) a HOST_SALA, universo
                  UNIVERSO. La sala lo lee con un DMX In CHOP y su tabla
                  dmx_patch (canal, funcion, aparato), la de FASE1 con el
                  nombre de cada aparato de la sala (PATCH_DEFECTO).
  P  personas     sala -> FASE1, OSC, cada fotograma que cambia y al menos cada
                  LATIDO_CADA s: [t, activo, n, x1, z1, h1, ...]: la gente de la
                  sala en metros, con el origen en el centro del suelo (x a la
                  derecha, z hacia la entrada) y su altura; activo 0 = la sala no
                  quiere que FASE1 la vea. FASE1 la pasa a su suelo (a_suelo: x +
                  Anchosala / 2, z + Fondosala / 2) y la escribe en sala_personas
                  con Fuente = simulada; al perder el enlace o con activo 0, vuelve
                  a su Fuente y a su tabla.
  A  oido         sala -> FASE1, OSC (v4): cada bloque de audio del microfono
                  de la sala, no sus muestras sino lo que el detector de FASE1
                  usa de el: la energia de sus BANDAS bandas (bandas(), en dB, la
                  misma cuenta que bandas_mic del motor):
                  [bloque, t, rate, n, b1 .. b16]. FASE1 lo oye (flujo, onset,
                  erosion y ruido de sala) mientras hay enlace y Oirsala; hasta
                  la v3 era el audio entero por Touch (Touch Out -> Touch In), que
                  en TouchDesigner costaba 50 ms por fotograma a FASE1 incluso
                  con la sala cerrada. La alternativa (D4): un cable de audio
                  virtual y Fuentemic = microfono.
  E  estado       FASE1 -> sala, OSC (M3): el director de las demos juega en FASE1
                  y le dice a la sala lo que tiene que dibujar. Dos mensajes:
                    ['estado', json]   unas 10 veces por segundo: si hay demo, cual
                                       y en que caso, el titulo, el rotulo y la
                                       cabecera ya escritos, el ruido del publico,
                                       la demo y el capitulo elegidos en FASE1, lo
                                       que oye su microfono y su reloj (ahora)
                    ['gente', demo, i, json]   los tramos de la persona i cuando
                                       cambian (y todos cada poco): [[t0, t1, x0,
                                       z0, x1, z1, dentro, andando]], en el reloj
                                       de FASE1 (t1 None: sin fin)
                  La sala pasa los tiempos a su reloj (su ahora menos el de E).
                  FASE1 escribe esa gente en su sala_personas directamente: la demo
                  juega aunque la sala este cerrada.
  K  ordenes      sala -> FASE1, OSC (M3): [orden, valores...]
                    demo <nombre>      FASE1 juega esa demo (Demosala)
                    caso <nombre>      GENoZilla: ese capitulo (Capitulosala)
                    siguiente          al caso siguiente
                    salir              ninguna demo (Demosala = vacia)
                    sala <json>        la geometria de la sala (ancho, fondo, alto,
                                       personas y las filas de su tabla equipos):
                                       el director mueve a la gente por ella
                  La palmada (Palmada de la sala) no es una orden: es sonido, y le
                  llega a FASE1 por A como cualquier palmada del publico.
=============================================================================
"""

CONTRATO_VERSION = 4
CONTRATO = ('contrato_sala v4  (H, V, L, P, A, E y K: latido, imagen por Spout, luz por Art-Net, personas por '
            'OSC, el oido del microfono por OSC (sus bandas), la demo de FASE1 y las ordenes de la sala)')

import json

# donde escucha cada uno (todo en la misma maquina por defecto: D5)
HOST_FASE1 = '127.0.0.1'
HOST_SALA = '127.0.0.1'
PUERTO_FASE1 = 7400         # OSC In de FASE1: H, P y K de la sala
PUERTO_SALA = 7401          # OSC In de la sala: H y E de FASE1
PUERTO_AUDIO = 7402         # hasta la v3: Touch Out de la sala -> Touch In de FASE1 (A); v4, A va por OSC
SPOUT = 'Estratos FASE1'    # Syphon Spout Out de FASE1 -> Syphon Spout In de la sala (V)
NDI = 'Estratos FASE1'      # la alternativa en red (D5)
UNIVERSO = 0                # Art-Net de dmx_sala -> dmx_in de la sala (L)

DIR_H = '/estratos/h'
DIR_P = '/estratos/p'
DIR_E = '/estratos/e'
DIR_K = '/estratos/k'
DIR_A = '/estratos/a'       # v4: el oido del microfono de la sala (sus bandas)

LATIDO_CADA = 0.5           # s entre dos latidos
SIN_ENLACE = 2.0            # s sin latido: el enlace se ha perdido
QUIEN = ('fase1', 'sala')


# -----------------------------------------------------------------------------
# H: el latido
# -----------------------------------------------------------------------------

def latido(quien, t, frame, fps, eco_t=-1.0, espera=0.0, rx=None):
    """Los argumentos OSC de un latido."""
    return [str(quien), int(CONTRATO_VERSION), float(t), int(frame), float(fps), float(eco_t), float(espera),
            rx_texto(rx or {})]


def leer_latido(args):
    """dict(quien, version, t, frame, fps, eco_t, espera, rx) de los argumentos de un
    latido, o None si no lo es."""
    try:
        a = list(args)
        if len(a) < 5 or str(a[0]) not in QUIEN:
            return None
        h = dict(quien=str(a[0]), version=int(float(a[1])), t=float(a[2]), frame=int(float(a[3])),
                 fps=float(a[4]), eco_t=-1.0, espera=0.0, rx={})
        if len(a) >= 7:
            h['eco_t'], h['espera'] = float(a[5]), float(a[6])
        if len(a) >= 8:
            h['rx'] = rx_leer(a[7])
        return h
    except Exception:
        return None


def rx_texto(d):
    """'clave=valor;...' (sin ; ni = en los valores)."""
    return ';'.join('%s=%s' % (k, str(v).replace(';', ',').replace('=', ':')) for k, v in sorted(d.items()))


def rx_leer(s):
    out = {}
    for par in str(s or '').split(';'):
        if '=' in par:
            k, v = par.split('=', 1)
            out[k.strip()] = v.strip()
    return out


def enlace_nuevo():
    """El estado de un lado del enlace (lo guarda cada modulo)."""
    return dict(t_h=None, h=None, n=0, latencia=None, desde=None, version=None, perdidas=0, vivo=False,
                rx_t=None)


def enlace_latido(enl, h, ahora):
    """Apunta un latido h (leer_latido) que llega en 'ahora' (el reloj de este lado).
    Devuelve si el enlace acaba de volver (estaba perdido)."""
    volvio = not enlace_vivo(enl, ahora)
    enl['t_h'], enl['h'], enl['n'] = ahora, h, enl['n'] + 1
    enl['version'] = h['version']
    enl['rx_t'] = h['t']                    # para el eco del latido siguiente de este lado
    if h['eco_t'] >= 0.0:
        ida_vuelta = ahora - h['eco_t'] - h['espera']
        if 0.0 <= ida_vuelta < 10.0:
            enl['latencia'] = 0.5 * ida_vuelta
    if volvio:
        enl['desde'] = ahora
    enl['vivo'] = True
    return volvio


def enlace_vivo(enl, ahora, plazo=SIN_ENLACE):
    return enl.get('t_h') is not None and 0.0 <= ahora - enl['t_h'] <= plazo


def enlace_mira(enl, ahora):
    """Cada fotograma: devuelve 'perdido' si el enlace se acaba de perder, si no None."""
    if enl.get('vivo') and not enlace_vivo(enl, ahora):
        enl['vivo'] = False
        enl['perdidas'] += 1
        return 'perdido'
    return None


def eco_de(enl, ahora):
    """(eco_t, espera) para el latido que este lado manda ahora."""
    if enl.get('rx_t') is None or enl.get('t_h') is None:
        return -1.0, 0.0
    return enl['rx_t'], max(0.0, ahora - enl['t_h'])


def enlace_texto(enl, ahora, otro):
    """'enlazada ...' o 'sin enlace ...' para las leyendas."""
    if not enlace_vivo(enl, ahora):
        if enl.get('t_h') is None:
            return 'sin enlace (nunca ha llegado un latido de %s)' % otro
        return 'sin enlace (el ultimo latido de %s, hace %.0f s)' % (otro, ahora - enl['t_h'])
    h = enl['h']
    txt = 'enlazada con %s (contrato v%d' % (otro, h['version'])
    if h['version'] != CONTRATO_VERSION:
        txt += ' ; ESTE LADO v%d: relanza el script del otro' % CONTRATO_VERSION
    txt += ')'
    if enl.get('latencia') is not None:
        txt += '   latencia %.0f ms' % (1000.0 * enl['latencia'])
    txt += '   %s a %.0f fps' % (otro, h['fps'])
    return txt


# -----------------------------------------------------------------------------
# P: las personas
# -----------------------------------------------------------------------------

def personas_args(t, activo, personas):
    """Los argumentos OSC de P: personas [(x, z, altura)] en metros (origen en el centro
    del suelo de la sala)."""
    out = [float(t), 1 if activo else 0, len(personas)]
    for x, z, h in personas:
        out += [round(float(x), 3), round(float(z), 3), round(float(h), 2)]
    return out


def leer_personas(args):
    """dict(t, activo, personas [(x, z, h)]) o None."""
    try:
        a = list(args)
        n = int(float(a[2]))
        if n < 0 or len(a) < 3 + 3 * n:
            return None
        ps = [(float(a[3 + 3 * k]), float(a[4 + 3 * k]), float(a[5 + 3 * k])) for k in range(n)]
        return dict(t=float(a[0]), activo=bool(int(float(a[1]))), personas=ps)
    except Exception:
        return None


def a_suelo(ancho_sala, fondo_sala, x, z):
    """(x, y) del suelo que ve la camara de FASE1 (x desde la izquierda, y desde la
    pantalla) del punto (x, z) de la sala, con el origen en su centro."""
    return x + 0.5 * ancho_sala, z + 0.5 * fondo_sala


# -----------------------------------------------------------------------------
# A: el audio
# -----------------------------------------------------------------------------

CANAL_AUDIO = 'mic'         # el Script CHOP audio_mic de la sala (hasta la v3, tambien por Touch)
CANAL_BLOQUE = 'bloque'

# v4: lo que viaja por A, las bandas de cada bloque. La misma cuenta que bandas_mic del motor
# (fase 21): la autoprueba de la fase 45 comprueba que dan lo mismo
BANDAS = 16
FREC_BANDAS = (200.0, 12000.0)  # las bandas, repartidas en escala logaritmica
PISO_DB = -60.0                 # dB: el silencio


def bandas(bloque, rate, np=None):
    """La energia (dB) de cada banda de un bloque de muestras: una lista de BANDAS
    numeros, o None si el bloque es demasiado corto o no hay numpy."""
    if np is None:
        try:
            import numpy as np
        except Exception:
            return None
    if bloque is None:
        return None
    x = np.asarray(bloque, dtype=float).ravel()
    if x.size < 32 or rate <= 0:
        return None
    X = np.abs(np.fft.rfft(x)) ** 2 / x.size
    f = np.fft.rfftfreq(x.size, 1.0 / float(rate))
    lim = np.geomspace(FREC_BANDAS[0], min(FREC_BANDAS[1], 0.5 * float(rate)), BANDAS + 1)
    e = np.empty(BANDAS)
    for b in range(BANDAS):
        sel = X[(f >= lim[b]) & (f < lim[b + 1])]
        e[b] = sel.mean() if sel.size else 0.0
    return [float(v) for v in np.maximum(PISO_DB, 10.0 * np.log10(e + 1e-12))]


def a_args(bloque, t, rate, n, bs):
    """Los argumentos OSC de A: el numero del bloque, su t (reloj de la sala), su rate,
    cuantas muestras tenia y sus bandas."""
    return [int(bloque) % 1000000, float(t), float(rate), int(n)] + [round(float(v), 2) for v in bs]


def leer_a(args):
    """dict(bloque, t, rate, n, bandas) o None."""
    try:
        a = list(args)
        if len(a) < 4 + BANDAS:
            return None
        return dict(bloque=int(float(a[0])), t=float(a[1]), rate=float(a[2]), n=int(float(a[3])),
                    bandas=[float(v) for v in a[4:4 + BANDAS]])
    except Exception:
        return None


# -----------------------------------------------------------------------------
# L: la luz por DMX (lo que hace la sala con lo que manda la fase 23)
# -----------------------------------------------------------------------------
# La tabla dmx_canales de FASE1 (fase 23) dice que es cada canal: [canal, funcion,
# foco]. La sala tiene la suya, dmx_patch: [canal, funcion, aparato], con el nombre
# del aparato de su tabla equipos. Por defecto, la de fabrica de la fase 23 con
# bano1..bano3 en foco1..foco3 (el rider tecnico: tres focos) y el estrobo en el estrobo.

FUNCIONES_DMX = ['bano_dimmer', 'bano_rojo', 'bano_verde', 'bano_azul', 'bano_r', 'bano_g', 'bano_b', 'estrobo',
                 'relampago']
COLS_PATCH = ['canal', 'funcion', 'aparato']
PATCH_DEFECTO = ([[4 * k + j + 1, f, 'foco%d' % (k + 1)] for k in range(3)      # el rider: tres focos
                  for j, f in enumerate(FUNCIONES_DMX[:4])] + [[17, 'estrobo', 'estrobo']])
UMBRAL_DESTELLO = 128       # un canal de estrobo por encima: destello


def leer_patch(filas):
    """Las filas [canal, funcion, aparato] validas (canal 1-512, funcion conocida)."""
    out = []
    for f in filas:
        try:
            c = int(float(f[0]))
            fn = str(f[1]).strip()
            ap = str(f[2]).strip() if len(f) > 2 else ''
        except Exception:
            continue
        if 1 <= c <= 512 and fn in FUNCIONES_DMX:
            out.append([c, fn, ap])
    return out


def _canal(canales, c):
    try:
        return max(0.0, min(255.0, float(canales[c - 1]))) / 255.0
    except Exception:
        return 0.0


def luz_dmx(canales, patch, aparato):
    """(r, g, b, dimmer) 0-1 del aparato con los canales DMX (canales[0] es el canal 1,
    0-255) y el patch. Con bano_dimmer y bano_rojo/verde/azul, el color y la intensidad
    aparte; con bano_r/g/b, la intensidad va en el color. El estrobo y el relampago,
    blancos con su canal de intensidad. Sin filas para el aparato, apagado."""
    fn = {}
    for c, f, ap in patch:
        if ap == aparato:
            fn[f] = max(fn.get(f, 0.0), _canal(canales, c))
    if not fn:
        return (0.0, 0.0, 0.0, 0.0)
    if 'estrobo' in fn or 'relampago' in fn:
        return (1.0, 1.0, 1.0, max(fn.get('estrobo', 0.0), fn.get('relampago', 0.0)))
    if any(k in fn for k in ('bano_r', 'bano_g', 'bano_b')):
        rgb = [fn.get('bano_r', 0.0), fn.get('bano_g', 0.0), fn.get('bano_b', 0.0)]
        d = max(rgb)
        return (tuple(v / d for v in rgb) if d > 0 else (0.0, 0.0, 0.0)) + (d,)
    rgb = (fn.get('bano_rojo', 0.0), fn.get('bano_verde', 0.0), fn.get('bano_azul', 0.0))
    return rgb + (fn.get('bano_dimmer', 0.0),)


def estrobo_dmx(canales, patch):
    """El canal de estrobo mas alto (0-255) de todo el patch: el destello."""
    v = 0.0
    for c, f, ap in patch:
        if f in ('estrobo', 'relampago'):
            v = max(v, 255.0 * _canal(canales, c))
    return v


def resumen_dmx(canales, n=24):
    """Los n primeros canales, en enteros, separados por comas (para el rx del latido)."""
    out = []
    for k in range(n):
        try:
            out.append(str(int(round(float(canales[k])))))
        except Exception:
            out.append('0')
    return ','.join(out)


def leer_resumen_dmx(s):
    try:
        return [int(float(x)) for x in str(s).split(',') if x != '']
    except Exception:
        return []


# -----------------------------------------------------------------------------
# E: la demo de FASE1 (M3)
# -----------------------------------------------------------------------------

def json_corto(d):
    """Un dict o una lista en texto JSON, sin espacios."""
    return json.dumps(d, separators=(',', ':'), sort_keys=True)


def e_estado_args(d):
    return ['estado', json_corto(d)]


def e_gente_args(demo, i, tramos):
    return ['gente', str(demo or ''), int(i), json_corto(tramos)]


def leer_e(args):
    """('estado', dict) o ('gente', demo, i, tramos), o None si no se entiende."""
    try:
        a = list(args)
        if a and a[0] == 'estado' and len(a) >= 2:
            d = json.loads(str(a[1]))
            return ('estado', d) if isinstance(d, dict) else None
        if a and a[0] == 'gente' and len(a) >= 4:
            tr = json.loads(str(a[3]))
            return ('gente', str(a[1]), int(float(a[2])), tr) if isinstance(tr, list) else None
    except Exception:
        return None
    return None


# -----------------------------------------------------------------------------
# K: las ordenes de la sala (M3)
# -----------------------------------------------------------------------------

ORDENES_K = ('demo', 'caso', 'siguiente', 'salir', 'sala')


def k_args(orden, *vals):
    return [str(orden)] + [v if isinstance(v, (int, float)) else str(v) for v in vals]


def leer_k(args):
    """(orden, valores) o None. sala: (sala, dict)."""
    try:
        a = list(args)
        if not a or a[0] not in ORDENES_K:
            return None
        if a[0] == 'sala':
            d = json.loads(str(a[1]))
            return ('sala', d) if isinstance(d, dict) else None
        if a[0] in ('demo', 'caso'):
            return (a[0], str(a[1])) if len(a) >= 2 else None
        return (a[0], None)
    except Exception:
        return None
