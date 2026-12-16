"""
=============================================================================
ESTRATOS - RECARGAR TODO: todas las fases, en orden, de una vez
=============================================================================
No es una fase: es el atajo para no tener que pensar cual lanzar.

Cada fase carga el motor (estratos_motor.py), las piezas comunes y las
migraciones de los parametros ("al dia") sobre el proyecto, y conserva el
mundo. Despues de tocar cualquier archivo del repositorio basta con esto:

    exec(open('src/recargar_todo.py').read())

QUE HACE
--------
  - Si no existe /project1/FASE1 (proyecto nuevo), empieza por fase12_base.py.
    Si ya existe, NO la lanza (es la que crea el proyecto desde cero).
  - Lanza fase3 ... fase43 en orden, las que haya en la carpeta (las que no
    existan todavia se saltan en silencio), y despues cualquier faseNN_*.py
    posterior que encuentre en la carpeta (una fase nueva entra sola).
  - La sala virtual va en su propio proyecto (Sala.toe, paso M4): en el de
    Estratos (con /project1/FASE1) no se monta; si queda una sala de antes, la
    fase 44 la deja parada y dice como llevarla a Sala.toe.
  - En Sala.toe (sin FASE1, con /project1/SALA o una sala con otro nombre) solo
    relanza sala_virtual.py. Para montar la sala en un proyecto nuevo y vacio,
    SALA = True (si no, un proyecto vacio empieza Estratos: fase12_base.py).
  - En Estratos.toe relanza /project1/PROYECTOR con proyector.py si ya estaba
    montado (la salida del proyector va con FASE1, no en Sala.toe).
  - En Estratos.toe relanza el radar de la camara (radar_camara.py) si ya estaba
    montado (o con RADAR = True), al final: relanzar la fase 10 lo desenchufa.
  - Para en la primera fase que falle (excepcion o linea FALLO / AUTOPRUEBA
    FALLIDA): las siguientes dependen de ella.
  - No lanza ajuste_vista.py (pisa lo ajustado a mano) ni nada que no sea
    una fase.
  - Al final, un resumen: OK o FALLO por fase, con su version.

Una fase suelta (por ejemplo fase21_microfono.py) sigue valiendo para probar
solo lo ultimo: ya recarga el motor y todo lo comun. Esto es para dejarlo
todo al dia de una vez.
=============================================================================
"""

import sys

CARPETA = 'src'   # relativa a la carpeta del .toe: los scripts en src/, junto a Estratos.toe y Sala.toe
try:
    import os as _os
    for _c in (project.folder + '/src', project.folder):   # TouchDesigner: la carpeta del .toe
        if _os.path.isfile(_c + '/estratos_comun.py'):
            CARPETA = _c.replace('\\', '/')
            break
except NameError:
    CARPETA = '.'   # fuera de TouchDesigner (pruebas): la carpeta del repositorio
SALA = False        # True: este proyecto es Sala.toe: montar la sala virtual aunque no exista todavia
RADAR = False       # True: montar el radar de la camara (radar_camara.py) aunque no este

FASES_ORDEN = ['fase3_semilla.py', 'fase4_desborde.py', 'fase5_especies.py',
               'fase6_ciclo.py', 'fase7_erosion.py', 'fase8_conchas.py',
               'fase9_arqueologia.py', 'fase10_direccion.py', 'fase11_piel.py',
               'fase12_moduladores.py', 'fase13_tejido.py', 'fase14_destructores.py',
               'fase15_era.py', 'fase16_cortes.py', 'fase17_tiempo.py',
               'fase18_escenas.py', 'fase19_modular.py', 'fase21_microfono.py',
               'fase22_camara.py', 'fase23_sala.py', 'fase24_personas.py', 'fase25_huella.py',
               'fase26_borrado.py', 'fase27_clasificacion.py', 'fase28_noche.py', 'fase29_fila.py',
               'fase30_relampago.py', 'fase31_historico.py', 'fase32_juego.py', 'fase33_monstruo.py',
               'fase34_zanjas.py', 'fase35_rescate.py', 'fase36_luzjuego.py', 'fase37_armas.py',
               'fase38_trumpzilla.py', 'fase39_mal.py', 'fase40_godzilla.py',
               'fase41_nefanyamuto.py', 'fase42_godzilla_azul.py', 'fase43_ronda_genozilla.py',
               'fase44_enlace_sala.py', 'fase45_demo_sala.py']


def _fases_nuevas():
    """Las fases de la carpeta posteriores a la ultima de FASES_ORDEN (faseNN_*.py),
    en orden: una fase nueva entra sola aunque esta lista no se haya puesto al dia."""
    import os
    import re
    ultima = max(int(re.match(r'fase(\d+)_', f).group(1)) for f in FASES_ORDEN)
    try:
        nombres = os.listdir(CARPETA)
    except Exception:
        return []
    nuevas = []
    for f in nombres:
        r = re.match(r'fase(\d+)_.*\.py$', f)
        if r and int(r.group(1)) > ultima and f not in FASES_ORDEN:
            nuevas.append((int(r.group(1)), f))
    return [f for _, f in sorted(nuevas)]


class _Eco(object):
    """Deja pasar todo al Textport y se queda con una copia para el resumen."""

    def __init__(self, destino):
        self.destino = destino
        self.texto = []

    def write(self, s):
        self.texto.append(s)
        return self.destino.write(s)

    def flush(self):
        try:
            self.destino.flush()
        except Exception:
            pass


def _lee(archivo):
    try:
        with open(CARPETA + '/' + archivo, encoding='utf-8') as f:
            return f.read()
    except (IOError, OSError):
        return None


def _lanza(archivo, src):
    """Ejecuta un script de fase como desde el Textport. Devuelve
    (bien, version, motivo)."""
    eco = _Eco(sys.stdout)
    viejo = sys.stdout
    sys.stdout = eco
    error = None
    try:
        exec(compile(src, archivo, 'exec'), dict(globals()))
    except Exception as e:
        import traceback
        traceback.print_exc(file=eco)
        error = '%s: %s' % (type(e).__name__, e)
    finally:
        sys.stdout = viejo
    lineas = ''.join(eco.texto).splitlines()
    version = next((l.split('EJECUTANDO:')[1].strip() for l in lineas
                    if 'EJECUTANDO:' in l), '?')
    fallos = [l.strip() for l in lineas if 'FALLO' in l and 'pegame' not in l]
    autos = [l for l in lineas if 'AUTOPRUEBA OK' in l or 'AUTOPRUEBA FALLIDA' in l]
    if error:
        return False, version, error
    if fallos:
        return False, version, fallos[0]
    if not autos:
        return False, version, 'sin AUTOPRUEBA'
    if not all('OK' in a for a in autos):
        return False, version, 'AUTOPRUEBA FALLIDA'
    return True, version, ''


def _hay_sala():
    """Una sala montada en /project1 con otro nombre (un COMP con sala_motor dentro):
    sala_virtual.py la usa, renombrada a SALA."""
    for o_ in op('/project1').children:
        try:
            if o_.isCOMP and o_.op('sala_motor') is not None:
                return True
        except Exception:
            pass
    return False


def _recargar():
    plan = []
    if op('/project1/FASE1') is not None:
        plan += FASES_ORDEN + _fases_nuevas()       # Estratos.toe: sin la sala (va en Sala.toe)
    elif SALA or op('/project1/SALA') is not None or _hay_sala():
        plan.append('sala_virtual.py')               # Sala.toe: solo la sala
    else:
        plan.append('fase12_base.py')                # un proyecto nuevo: Estratos desde cero
        plan += FASES_ORDEN + _fases_nuevas()
    if op('/project1/FASE1') is not None and op('/project1/PROYECTOR') is not None:
        plan.append('proyector.py')                  # Estratos.toe: la salida del proyector, si estaba
    if op('/project1/FASE1') is not None and (RADAR or op('/project1/FASE1/radar_plano') is not None):
        plan.append('radar_camara.py')               # al final: la fase 10 rehace modo y lo desenchufaba

    resumen = []
    faltan = []
    for archivo in plan:
        src = _lee(archivo)
        if src is None:
            faltan.append(archivo)         # no esta en la carpeta: se salta, pero se dice al final
            continue
        print('\n>>>>>> %s' % archivo)
        bien, version, motivo = _lanza(archivo, src)
        resumen.append((bien, archivo, version, motivo))
        if not bien:
            break

    print('\n' + '=' * 70)
    print('RECARGAR TODO')
    for bien, archivo, version, motivo in resumen:
        print('%-6s %-24s %s' % ('OK' if bien else 'FALLO', archivo, version[:60]))
        if not bien:
            print('         %s' % motivo)
    if faltan:
        print('NO ESTAN en %s (saltadas): %s' % (CARPETA, ' '.join(faltan)))
        print('         los scripts van en src/, en la carpeta de Estratos.toe y Sala.toe:'
              ' ponlos ahi y vuelve a lanzar. Ahora se busca en %s'
              % _os.path.abspath(CARPETA).replace('\\', '/'))
    if all(r[0] for r in resumen) and resumen:
        print('RECARGAR TODO OK: %d scripts' % len(resumen))
    else:
        print('RECARGAR TODO PARADO en %s: arregla eso y vuelve a lanzar.'
              % (resumen[-1][1] if resumen else '(nada que lanzar)'))
    try:
        if op('/project1/FASE1') is not None:
            print('NIVEL de FASE1: %d (la ultima fase aplicada)' % int(op('/project1/FASE1').par.Nivel.eval()))
            if _hay_sala():
                print('HAY UNA SALA DE ANTES en este proyecto (parada por la fase 44): llevala a Sala.toe')
        elif resumen:
            print('SALA.TOE: la sala virtual al dia; Estratos.toe, abierto a la vez (fases 44 y 45)')
    except Exception:
        pass
    print('=' * 70)
    return resumen


_RESUMEN = _recargar()
