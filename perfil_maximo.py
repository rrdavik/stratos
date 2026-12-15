"""
=============================================================================
ESTRATOS - PERFIL MAXIMO (tarjeta grafica potente)       rama feature/optimized
=============================================================================
No es una fase: no cambia el nivel ni el mundo. Pone en FASE1 los parametros
de calidad que ya tiene el proyecto en su valor mas alto, para una maquina
con una tarjeta grafica potente. No anade parametros nuevos ni toca los de
diseno (paleta, umbrales, conchas, camara, escenas...). Dice en el Textport
que ha cambiado (antes -> ahora) y deja escrita la linea para volver atras.

QUE CAMBIA
----------
  RENDER     Resolucion 2160p (3840 x 2160; licencia Pro) y Antialias 16x
             (el menu de la comun v109; en la tarjeta vieja costaba ~50 % mas
             de GPU, por eso su defecto es 4x). El rotulo sigue al render.
  TERRENO    la malla del relieve a 1024 x 2048 (comun v113 en esta rama;
             en main, 512 x 1024): el relieve fino del shader, mas nitido.
  NATURALEZA Detalle encendido (hojas de verdad desde el globo), Ligero
             apagado (arboles completos: 10 puntos del disco, ramas a los
             dos lados y matorral entre todos), Impostores apagado (nunca
             tarjetas de racimo aunque se pase del presupuesto de hojas),
             Lodnat 0, Pradera 1.000.000 matas (con Tema = naturaleza) y
             Variantes 8 por modelo.
  CIUDAD E   Lodciudad 0 y Lodind 0 (los remates pequenos, siempre),
  INDUSTRIA  Variantesciudad 6, Variantesind 6 y Maxhumo 20.000 particulas.
  CORTES     Detalleexpuesto 12 piezas por celda del corte (antes 6).

QUE NO TOCA (Y POR QUE)
-----------------------
  Refrescopiel, Turnos, Cachearq y Cargaporfotograma: la piel la calcula el
  motor en Python, en la CPU. La tarjeta nueva no la acelera; si la piel
  sigue a saltos, es la CPU. Se quedan como estaban (0,25 s por turnos).

COMO USARLO
-----------
  1) Este script, desde Estratos.toe:
       exec(open('src/perfil_maximo.py').read())
  2) Despues, para la geometria de las variantes nuevas (Variantes 8,
     Variantesciudad 6, Variantesind 6) y la malla nueva del terreno:
       exec(open('src/recargar_todo.py').read())
     recargar_todo conserva el mundo y no pisa estos valores.
  3) Medir: pruebas/diagnostico_fps.py dos veces, con 10 s entre una y otra,
     con Modocamara = globo y con rasante.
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

VERSION = 'perfil_maximo v1  (tarjeta grafica potente: render 2160p, antialiasing maximo, naturaleza completa)'
banner(VERSION)

base = require_base(3)
motor = install_core(base, CARPETA, current_level(base))   # motor al dia, sin tocar el nivel
m = motor.module

# (parametro, valor maximo de calidad). Solo parametros que ya existen en FASE1.
PERFIL = [
    ('Resolucion', '2160p'), ('Antialias', '16x'),
    ('Detalle', 1), ('Ligero', 0), ('Impostores', 0),
    ('Lodnat', 0.0), ('Lodciudad', 0.0), ('Lodind', 0.0),
    ('Pradera', 1000000), ('Maxhumo', 20000),
    ('Variantes', 8), ('Variantesciudad', 6), ('Variantesind', 6),
    ('Detalleexpuesto', 12),
]


def _es_menu(p):
    try:
        return bool(p.isMenu)
    except Exception:
        try:
            return len(list(p.menuNames)) > 0
        except Exception:
            return False


def _texto(v):
    if isinstance(v, str):
        return repr(v)
    v = float(v)
    return str(int(v)) if v.is_integer() else str(round(v, 4))


cambios = []
for nombre, valor in PERFIL:
    if not has_par(base, nombre):
        info('%s: todavia no existe (aplica su fase); no se ajusta' % nombre)
        continue
    p = getattr(base.par, nombre)
    if _es_menu(p) or isinstance(valor, str):
        antes = str(p.eval())
        if antes == valor:
            ok('%s ya estaba en %s' % (nombre, valor))
            continue
        try:
            p.val = valor
        except Exception as e:
            fail('%s: no pude ponerlo en %s (%s)' % (nombre, valor, e))
            continue
        cambios.append((nombre, antes))
        ok('%s: %s -> %s' % (nombre, antes, valor))
        continue
    antes = float(p.eval())
    if abs(antes - float(valor)) < 1e-6:
        ok('%s ya estaba en %s' % (nombre, _texto(valor)))
        continue
    p.val = valor
    cambios.append((nombre, antes))
    ok('%s: %s -> %s' % (nombre, _texto(antes), _texto(valor)))

# el render: el Antialias y el tamano por Resolucion, ya (comun v109)
calidad_al_dia(base)

# la malla del relieve, ya (recargar_todo la deja igual: comun v113)
ter = base.op('terreno')
esf = ter.op('esfera') if ter is not None else None
if esf is not None:
    bien = bool(setp_any(esf, ['rows'], TERRENO_FILAS)) and bool(setp_any(esf, ['cols'], TERRENO_COLS))
    if bien:
        ok('terreno: malla de %d x %d' % (TERRENO_FILAS, TERRENO_COLS))
    else:
        info('terreno: pon a mano Rows %d y Columns %d en terreno/esfera' % (TERRENO_FILAS, TERRENO_COLS))
else:
    info('terreno: todavia no hay malla (fase 11); la tendra de %d x %d' % (TERRENO_FILAS, TERRENO_COLS))

c = m.cfg()
if getattr(m, 'VARIANTES_TD', 0) and int(c.get('variantes', 1)) > int(m.VARIANTES_TD):
    info('Variantes %d: hay geometria para %d; lanza recargar_todo.py (o fase11_piel.py) para las demas'
         % (int(c['variantes']), int(m.VARIANTES_TD)))
info('la piel la calcula la CPU: Refrescopiel, Turnos, Cachearq y Cargaporfotograma no se tocan')

if cambios:
    deshacer = "b = op('%s'); " % COMP_PATH + '; '.join(
        'b.par.%s = %s' % (n, _texto(a)) for n, a in cambios)
    info('para volver a lo de antes, pega en el Textport:')
    report.append('    ' + deshacer)

print_report()
print('  Ahora: recargar_todo.py (geometria de las variantes nuevas) y despues')
print('  diagnostico_fps.py para medir los fotogramas con globo y con rasante.')
print('=' * 66)
