"""
=============================================================================
ESTRATOS - KINECT SEGURA: la Kinect v2 del techo, en valores que funcionan
=============================================================================
No es una fase: no cambia el nivel ni el mundo. Es lo mismo que el pulso
Kinectsegura (pagina Sala, seccion Camara cenital), para quien prefiera
lanzarlo a mano desde el Textport de Estratos.toe:

    exec(open('src/kinect_segura.py').read())

QUE HACE
--------
  - Publicosala apagado y Demosala vacia (que la sala virtual o una demo no
    tengan la Fuente), Sensor = kinect, Fuente = camara.
  - Salaalcance, Marcajugador, Marcapublico y Radarcamara encendidos (los que
    haya en el proyecto).
  - Alturamin y Alturamax, solo si estan fuera de lo razonable (0,3 a 1 m y
    1,8 a 2,8 m): 0,6 y 2,5 m. Lo ajustado a mano dentro de eso se respeta.
  - kinect1 como lo deja la fase 22: Kinect 2, nube de puntos, sin remapear.
  - Dice que ha cambiado y, a los 3 s (lo que tarda en llegar la imagen), las
    lineas del radar (radar_diagnostico: Fuente, aparato, suelo vacio,
    alturas...). Si la camara, el suelo y las alturas salen bien, guarda la
    sala en sala_config.json (junto al .toe), como Guardarsala.

Si algo sale con !!, el radar dice en que paso de la cadena se pierde la
senal (radar_camara.py lo pinta encima de la salida de FASE1).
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

VERSION = 'kinect_segura v2  (la llama el pulso Kinectsegura: motor kinect_segura(); guarda la sala si sale bien)'
banner(VERSION)

base = op(COMP_PATH)
if base is None or base.op('motor') is None:
    raise RuntimeError('No encuentro %s con su motor: monta antes Estratos (fase12_base.py y las fases)' % COMP_PATH)
m = base.op('motor').module
if not hasattr(m, 'kinect_segura'):
    raise RuntimeError('El motor de %s es de antes de la v181: relanza fase22_camara.py (o recargar_todo.py)'
                       % COMP_PATH)
if current_level(base) < 22:
    raise RuntimeError('FASE1 esta en el nivel %d: la camara cenital llega con la fase 22' % current_level(base))

cambios = m.kinect_segura()
for linea in cambios:
    ok(linea)
if not cambios:
    ok('ya estaba todo en sus valores seguros')
print_report()
try:
    run("op(%r).module.kinect_segura_informe()" % base.op('motor').path, delayMilliSeconds=3000)
    print('  A los 3 s, el radar en el Textport (y, si sale bien, la sala guardada en %s)' % m.sala_config_ruta())
except NameError:
    m.kinect_segura_informe()
print('=' * 66)
