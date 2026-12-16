"""
=============================================================================
ESTRATOS - TOUCHDESIGNER SIMULADO (solo para probar, fuera de TouchDesigner)
=============================================================================
Imita lo justo de TouchDesigner para ejecutar los scripts de fase TAL CUAL:
operadores y rutas, parametros (con expresiones), paginas propias, el
storage, el modulo de los Text DAT, Script CHOP y TOP, Table DAT, absTime y el
componente de tiempo del proyecto (/local/time).

Los COMP (base, geometry, camera, light, null) y los operadores de sala de
las fases 21 a 23 (Audio Device In CHOP, Switch CHOP y TOP, Orbbec TOP, Kinect TOP, Corner
Pin TOP, Resolution TOP, GLSL TOP, Movie File In TOP y DMX Out CHOP) solo
aceptan los parametros que tienen en TouchDesigner: un nombre equivocado
devuelve None, como alli, y el script lo avisa con '..'. Los demas SOP, MAT,
TOP, CHOP y DAT aceptan cualquier nombre (no comprobamos sus parametros).

Camara (fase 22): el Orbbec TOP y el Kinect TOP no tienen aparato (el Orbbec,
un error; el Kinect, como en TouchDesigner, ningun error y una imagen de 128 x
128; Sim.camaras = True los enchufa, 640 x 576 y 512 x 424), y un GLSL TOP no
calcula nada. Un Script TOP guarda lo que le copian (copyNumpyArray), y
Resolution, Null y Switch TOP dejan pasar la imagen de su entrada, asi que la
sala simulada (un Script TOP) llega al motor por el mismo camino que la camara.
TOP.save() apunta el archivo en Sim.guardados, sin escribir nada.

Audio: el Audio Device In CHOP no tiene dispositivo (sin canales, como un
ordenador sin microfono) y va en modo Time Slice, como alli: un CHOP que lo
tenga aguas arriba tambien, y un Script CHOP en ese modo no puede fijar
numSamples (deja el aviso de TouchDesigner en Sim.avisos) salvo que ponga
isTimeSlice = False. numpyArray() da las muestras de un CHOP (canales x
muestras): un Script CHOP se cocina antes, una vez por fotograma, y un
Switch pasa la entrada de su index. En un TOP, lo que se le copio.

Geometria (la esfera de la sala virtual): una Sphere SOP en malla da sus
puntos y un uv por vertice; un Script SOP cocina su onCook al pedirle la
geometria (clear, copy, appendPoint, appendPoly y atributos de punto y de
vertice); los demas SOP dejan pasar la de su entrada. Como en TouchDesigner,
solo los SOP y los COMP tienen la bandera render (un DAT no).

Lo que no puede comprobar: el aspecto de la imagen, los nombres exactos de
los parametros de SOP y MAT, y el rendimiento real.
=============================================================================
"""

import fnmatch
import sys
import types

CARPETA_TD = '.'

ROT_ORDERS = ['xyz', 'xzy', 'yxz', 'yzx', 'zxy', 'zyx']
# Parametros que apuntan a un operador: en TouchDesigner, eval() devuelve el
# operador (que se escribe como su ruta completa), no el texto.
OP_PARS = ('material', 'instanceop', 'lookat', 'geometry')
XFORM_ORDERS = ['srt', 'str', 'rst', 'rts', 'tsr', 'trs']

_XFORM = ['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz', 'px', 'py', 'pz', 'scale',
          'lookat', 'upvecx', 'upvecy', 'upvecz']
_MENUS = {'rord': ROT_ORDERS, 'xord': XFORM_ORDERS, 'instancerord': ROT_ORDERS,
          'instancexord': XFORM_ORDERS,
          'instancecolormode': ['replace', 'multiply', 'add', 'subtract'],
          'viewanglemethod': ['horzfov', 'vertfov', 'focalaperture'],
          'projection': ['perspective', 'ortho'], 'lighttype': ['point', 'cone', 'distant']}
_DEFAULTS = {'sx': 1.0, 'sy': 1.0, 'sz': 1.0, 'scale': 1.0, 'rord': 'xyz', 'xord': 'srt',
             'instancerord': 'xyz', 'instancexord': 'srt', 'instancecolormode': 'multiply',
             'fov': 45.0, 'viewanglemethod': 'horzfov', 'focal': 50.0, 'aperture': 36.0,
             'near': 0.1, 'far': 1000.0, 'dimmer': 1.0, 'render': True, 'instancing': False,
             'cr': 1.0, 'cg': 1.0, 'cb': 1.0,
             'resolutionw': 1280, 'resolutionh': 720, 'lighttype': 'point'}
# la pagina Common de un TOP
_TOP_COMUN = ['outputresolution', 'resolutionw', 'resolutionh', 'resmult', 'outputaspect', 'inputfiltertype',
              'fillmode', 'filtertype', 'npasses', 'chanmask', 'format']
STRICT = {
    'baseCOMP': [],
    'nullCOMP': list(_XFORM) + ['xord', 'rord'],
    'geometryCOMP': list(_XFORM) + [
        'xord', 'rord', 'material', 'render', 'drawpriority', 'pickpriority',
        'instancing', 'instanceop', 'instancetx', 'instancety', 'instancetz',
        'instancerx', 'instancery', 'instancerz', 'instancesx', 'instancesy', 'instancesz',
        'instancerord', 'instancexord', 'instancer', 'instanceg', 'instanceb', 'instancea',
        'instancecolormode', 'instancerottox', 'instancerottoy', 'instancerottoz'],
    'cameraCOMP': list(_XFORM) + ['xord', 'rord', 'fov', 'viewanglemethod', 'focal',
                                  'aperture', 'near', 'far', 'projection'],
    'lightCOMP': list(_XFORM) + ['xord', 'rord', 'dimmer', 'cr', 'cg', 'cb', 'lighttype', 'coneangle', 'conedelta'],
    # fase 21 (sala): los parametros de su pagina principal
    'audiodeviceinCHOP': ['active', 'driver', 'device', 'rate', 'bufferlength'],
    # fase 38 v4 (los sonidos de Trumpzilla): sin comprobar en TouchDesigner (el script avisa con '..')
    'audiofileinCHOP': ['file', 'reloadpulse', 'play', 'playmode', 'cue', 'cuepulse', 'cuepoint', 'repeat',
                        'volume'],
    'audiodeviceoutCHOP': ['active', 'driver', 'device', 'volume'],
    'switchCHOP': ['index'],
    'switchTOP': ['index', 'blend'],
    # fase 22 (camara)
    'orbbecTOP': ['active', 'sensor', 'image', 'colorres', 'depthres', 'fps', 'aligntoother', 'mirrorimage']
    + _TOP_COMUN,
    # los nombres del Kinect TOP no estan comprobados en TouchDesigner (el script avisa con '..')
    'kinectTOP': ['active', 'hwversion', 'sensor', 'image', 'remap', 'mirrorimage'] + _TOP_COMUN,
    'cornerpinTOP': ['extractp1x', 'extractp1y', 'extractp2x', 'extractp2y', 'extractp3x', 'extractp3y',
                     'extractp4x', 'extractp4y', 'pinp1x', 'pinp1y', 'pinp2x', 'pinp2y', 'pinp3x', 'pinp3y',
                     'pinp4x', 'pinp4y'] + _TOP_COMUN,
    'resolutionTOP': list(_TOP_COMUN),
    'glslTOP': ['pixeldat', 'vertexdat', 'computedat', 'mode'] + _TOP_COMUN
    + ['vec%d%s' % (k, s) for k in range(8) for s in ('name', 'valuex', 'valuey', 'valuez', 'valuew')],
    'moviefileinTOP': ['file', 'reloadpulse', 'play'] + _TOP_COMUN,
    # fase 23 (luz de sala)
    'dmxoutCHOP': ['active', 'interface', 'device', 'net', 'subnet', 'universe', 'netaddress', 'localaddress',
                   'rate'],
    # la sala en su propio proyecto (fase 44 y sala_virtual v46): los canales del contrato.
    # Sin comprobar en TouchDesigner: los scripts los ponen con setp_any y avisan con '..'
    'oscinDAT': ['active', 'protocol', 'netaddress', 'localaddress', 'port', 'callbacks', 'maxlines', 'clamp'],
    'oscoutDAT': ['active', 'protocol', 'address', 'localaddress', 'port'],
    'syphonspoutoutTOP': ['active', 'sendername'] + _TOP_COMUN,
    'syphonspoutinTOP': ['active', 'sendername'] + _TOP_COMUN,
    'dmxinCHOP': ['active', 'interface', 'netaddress', 'localaddress', 'net', 'subnet', 'universe'],
    'touchoutCHOP': ['active', 'port'],
    'touchinCHOP': ['active', 'address', 'port'],
}
# los valores por defecto de estos, solo en ellos (no en los demas operadores)
_TOP_DEF = dict(outputresolution='useinput', resolutionw=256, resolutionh=256, resmult=True, format='useinput',
                inputfiltertype='linear')
_SALA = {'audiodeviceinCHOP': dict(active=True, driver='default', device='', rate=44100.0, bufferlength=0.1),
         'audiofileinCHOP': dict(file='', play=True, playmode='locked', cue=False, cuepoint=0.0, repeat=True,
                                 volume=1.0),
         'audiodeviceoutCHOP': dict(active=True, driver='default', device='', volume=1.0),
         'switchCHOP': dict(index=0.0), 'switchTOP': dict(index=0.0, blend=False),
         'orbbecTOP': dict(_TOP_DEF, active=True, sensor='', image='color', fps=30.0),
         'kinectTOP': dict(_TOP_DEF, active=True, hwversion='version2', sensor='', image='color', remap=False,
                           mirrorimage=False),
         'cornerpinTOP': dict(_TOP_DEF), 'resolutionTOP': dict(_TOP_DEF),
         'glslTOP': dict(_TOP_DEF, pixeldat='', vertexdat='', computedat='', mode='vertexpixel',
                         **dict(('vec%dname' % k, '') for k in range(8))),
         'moviefileinTOP': dict(_TOP_DEF, file='', play=True),
         'dmxoutCHOP': dict(active=True, interface='usbpro', device='', net=0.0, subnet=0.0, universe=0.0,
                            netaddress='255.255.255.255', localaddress='', rate=40.0),
         'oscinDAT': dict(active=True, protocol='udp', netaddress='', localaddress='', port=10000.0, callbacks='',
                          maxlines=10.0, clamp=False),
         'oscoutDAT': dict(active=True, protocol='udp', address='localhost', localaddress='', port=10000.0),
         'syphonspoutoutTOP': dict(_TOP_DEF, active=True, sendername=''),
         'syphonspoutinTOP': dict(_TOP_DEF, active=True, sendername=''),
         'dmxinCHOP': dict(active=True, interface='artnet', netaddress='', localaddress='', net=0.0, subnet=0.0,
                           universe=0.0),
         'touchoutCHOP': dict(active=True, port=7000.0),
         'touchinCHOP': dict(active=True, address='localhost', port=7000.0)}
_MENUS_SALA = dict(driver=['default', 'asio'],
                   outputresolution=['useinput', 'eighth', 'quarter', 'half', '2x', '4x', '8x', 'fit', 'limit',
                                     'custom'],
                   inputfiltertype=['nearest', 'linear', 'mipmap'],
                   format=['useinput', 'rgba8fixed', 'rgba16float', 'rgba32float', 'mono8fixed', 'mono16float',
                           'mono32float'],
                   image=['color', 'depth', 'ir', 'pointcloud'],
                   interface=['usbpro', 'artnet', 'sacn', 'kinet'],
                   protocol=['udp', 'udt', 'tcp'])
# los menus que cambian de un operador a otro (tipo, parametro)
_MENUS_TIPO = {('audiofileinCHOP', 'playmode'): ['locked', 'sequential', 'specify'],
               ('kinectTOP', 'image'): ['color', 'depth', 'infrared', 'playerindex', 'colorpointcloud',
                                        'depthpointcloud'],
               ('kinectTOP', 'hwversion'): ['version1', 'version2'],
               # el tipo de la Sphere SOP: las etiquetas son las de TouchDesigner; los nombres, sin
               # comprobar, salvo uno: 'polymesh' NO es ninguno (sala_virtual v13 y v26, comun v95: con
               # setp 'polymesh' la esfera se quedaba en 'prim'). El de Polygon Mesh no lo sabemos: aqui
               # uno que no casa con ninguna conjetura, para que solo la etiqueta lo encuentre.
               ('sphereSOP', 'type'): ['prim', 'poly', 'polygonmesh_sin_comprobar', 'mesh', 'nurbs', 'bezier']}
_ETIQUETAS_TIPO = {('sphereSOP', 'type'): ['Primitive', 'Polygon', 'Polygon Mesh', 'Mesh', 'NURBS', 'Bezier']}
# menus que, como en TouchDesigner, no aceptan un nombre que no tienen (el valor no cambia)
_MENUS_ESTRICTOS = {('sphereSOP', 'type')}
_CAMARAS = ('orbbecTOP', 'kinectTOP')
# su imagen (ancho, alto) sin aparato y con el: el Kinect TOP sin Kinect no da error,
# saca una imagen de relleno de 128 x 128 (TouchDesigner, 15 de noviembre de 2026)
_CAMARA_PX = {'orbbecTOP': {False: (256, 256), True: (640, 576)},
              'kinectTOP': {False: (128, 128), True: (512, 424)}}


class AbsTime(object):
    def __init__(self):
        self.frame = 1
        self.seconds = 0.0


# -----------------------------------------------------------------------------
# PARAMETROS
# -----------------------------------------------------------------------------

class ParMode(object):
    """Los modos de un parametro, como td.ParMode."""
    class _Modo(object):
        def __init__(self, nombre):
            self.name = nombre

        def __repr__(self):
            return 'ParMode.%s' % self.name
        __str__ = __repr__

    CONSTANT, EXPRESSION, EXPORT, BIND = _Modo('CONSTANT'), _Modo('EXPRESSION'), _Modo('EXPORT'), _Modo('BIND')


class Par(object):
    # Como en TouchDesigner: dar un valor (par.val = x) pone el parametro en modo
    # CONSTANT y conserva el texto de su expresion; dar una expresion (par.expr = e)
    # lo pone en EXPRESSION. eval() usa la expresion solo en modo EXPRESSION.
    def __init__(self, owner, name, val=0.0, page=None, custom=False, kind='float'):
        self.owner, self.name, self._val = owner, name, val
        self.page, self.custom, self.kind = page, custom, kind
        self._expr = ''
        self.mode = ParMode.CONSTANT
        self.default = val
        self.label = name
        self.normMin, self.normMax, self.min, self.max = 0.0, 1.0, 0.0, 1.0
        self.clampMin = self.clampMax = False
        self.readOnly = False
        self.menuNames = list(_MENUS.get(name, [])) if not custom else []
        self.menuLabels = list(self.menuNames)

    @property
    def expr(self):
        return self._expr

    @expr.setter
    def expr(self, e):
        self._expr = e or ''
        if self._expr:
            self.mode = ParMode.EXPRESSION

    # valor
    @property
    def val(self):
        return self._val

    @val.setter
    def val(self, v):
        if getattr(self, '_muerto', False):     # tdError: Invalid Par object (lo quitaron: mover_par...)
            raise RuntimeError('Invalid Par object: %s (el parametro ya no existe)' % self.name)
        prev = self._val
        if self.menuNames and isinstance(v, int) and not isinstance(v, bool):
            v = self.menuNames[max(0, min(len(self.menuNames) - 1, v))]
        if getattr(self, '_menu_estricto', False) and str(v) not in self.menuNames:
            raise ValueError('Invalid menu value %r for parameter %s' % (v, self.name))
        if self.kind == 'int':
            v = int(round(float(v)))
        elif self.kind == 'float':
            try:
                v = float(v)
            except (TypeError, ValueError):
                pass
        elif self.kind == 'toggle':
            v = bool(v)
        if self.kind in ('int', 'float') and isinstance(v, (int, float)):
            if self.clampMin:
                v = max(self.min, v)
            if self.clampMax:
                v = min(self.max, v)
        self._val = v
        self.mode = ParMode.CONSTANT
        self.owner._valor_cambiado(self, prev)

    @property
    def menuIndex(self):
        try:
            return self.menuNames.index(self.eval())
        except ValueError:
            return 0

    @menuIndex.setter
    def menuIndex(self, i):
        self.val = self.menuNames[int(i)]

    def eval(self):
        v = self.owner._eval_expr(self._expr, self) if self._expr and self.mode is ParMode.EXPRESSION else self._val
        if self.name in OP_PARS and not self.custom:
            if not v:
                return None
            return self.owner._op_hermano(str(v)) or self.owner.op(str(v))
        return v

    def pulse(self):
        self.owner._pulsado(self)

    def destroy(self):
        self.owner.par._quitar(self.name)

    # como en TouchDesigner, el parametro se usa como su valor
    def __int__(self):
        return int(float(self.eval()))

    def __float__(self):
        return float(self.eval())

    def __bool__(self):
        return bool(self.eval())

    def __str__(self):
        return str(self.eval())

    def __index__(self):
        return int(self)

    def __eq__(self, o):
        return self.eval() == (o.eval() if isinstance(o, Par) else o)

    def __hash__(self):
        return id(self)

    def __mul__(self, o):
        return float(self) * o

    __rmul__ = __mul__

    def __add__(self, o):
        return float(self) + o

    __radd__ = __add__


class ParCollection(object):
    def __init__(self, owner):
        object.__setattr__(self, '_owner', owner)
        object.__setattr__(self, '_pars', {})
        strict = owner.OPType in STRICT
        object.__setattr__(self, '_strict', strict)
        if strict:
            for n in STRICT[owner.OPType]:
                kind = 'menu' if n in _MENUS else ('str' if n in ('material', 'instanceop', 'lookat')
                                                   or n.startswith('instancerotto') else 'float')
                if n in ('render', 'instancing', 'active'):
                    kind = 'toggle'
                if n == 'device':
                    kind = 'str'
                defs = _SALA.get(owner.OPType, _DEFAULTS)
                if owner.OPType in _SALA and isinstance(defs.get(n), bool):
                    kind = 'toggle'
                elif owner.OPType in _SALA and isinstance(defs.get(n), str):
                    kind = 'str'
                menu = _MENUS_TIPO.get((owner.OPType, n), _MENUS_SALA.get(n))
                if menu is not None:
                    kind = 'menu'
                self._pars[n] = Par(owner, n, defs.get(n, '' if kind == 'str' else 0.0), kind=kind)
                if menu is not None:
                    self._pars[n].menuNames = list(menu)
                    self._pars[n].menuLabels = list(menu)

    def __getattr__(self, name):
        if name.startswith('__'):
            raise AttributeError(name)
        p = self._pars.get(name)
        if p is None and not self._strict:
            p = Par(self._owner, name, _DEFAULTS.get(name, 0.0), kind='any')
            if name in _MENUS:
                p._val = _DEFAULTS.get(name, _MENUS[name][0])
            menu = _MENUS_TIPO.get((self._owner.OPType, name))
            if menu is not None:                # un menu propio de este tipo de operador
                p.menuNames = list(menu)
                p.menuLabels = list(_ETIQUETAS_TIPO.get((self._owner.OPType, name), menu))
                p._val = menu[0]
                p._menu_estricto = (self._owner.OPType, name) in _MENUS_ESTRICTOS
            self._pars[name] = p
        if p is None:
            raise AttributeError(name)
        return p

    def __setattr__(self, name, value):
        p = getattr(self, name)
        p.val = value

    def _quitar(self, name):
        p = self._pars.pop(name, None)
        if p is not None:
            p._muerto = True        # como TouchDesigner: el Par de un parametro quitado ya no se escribe

    def _custom(self):
        return [p for p in self._pars.values() if p.custom]

    def __iter__(self):
        return iter(list(self._pars.values()))


class Page(object):
    def __init__(self, owner, name):
        self.owner, self.name = owner, name

    def _append(self, name, kind, label, val):
        if name in self.owner.par._pars:
            raise ValueError('parametro repetido: %s' % name)
        p = Par(self.owner, name, val, page=self, custom=True, kind=kind)
        p.label = label or name
        self.owner.par._pars[name] = p
        return [p]

    def appendFloat(self, name, label=None, size=1):
        return self._append(name, 'float', label, 0.0)

    def appendInt(self, name, label=None, size=1):
        return self._append(name, 'int', label, 0)

    def appendToggle(self, name, label=None):
        return self._append(name, 'toggle', label, False)

    def appendPulse(self, name, label=None):
        return self._append(name, 'pulse', label, False)

    def appendStr(self, name, label=None):
        return self._append(name, 'str', label, '')

    def appendMenu(self, name, label=None):
        return self._append(name, 'menu', label, '')

    def appendHeader(self, name, label=None):
        return self._append(name, 'header', label, '')

    def appendRGB(self, name, label=None):
        ps = [self._append(name + c, 'float', label, 0.0)[0] for c in 'rgb']
        for p in ps:
            p.style = 'RGB'
        return ps

    def sort(self, *names):
        """Como Page.sort de TouchDesigner: los parametros de la pagina en ese orden
        (un RGB, por el nombre del grupo); los que no se nombran, despues."""
        pars = self.owner.par._pars
        mios = [p for p in pars.values() if p.custom and p.page is self]
        orden = []
        for n in names:
            grupo = [p for p in mios if p.name == n] or \
                [p for p in mios if getattr(p, 'style', '') == 'RGB' and p.name[:-1] == n]
            if not grupo:
                raise ValueError('Page.sort: %s no esta en la pagina %s' % (n, self.name))
            orden += [p for p in grupo if not any(p is q for q in orden)]      # Par == compara valores
        orden += [p for p in mios if not any(p is q for q in orden)]
        for p in orden:
            pars.pop(p.name)
        for p in orden:
            pars[p.name] = p

    def destroy(self):
        """Como TouchDesigner: quita la pagina y los parametros que le quedan."""
        for p in [p for p in self.owner.par._custom() if p.page is self]:
            p.destroy()
        if self in self.owner._pages:
            self.owner._pages.remove(self)


# -----------------------------------------------------------------------------
# OPERADORES
# -----------------------------------------------------------------------------

class Connector(object):
    def __init__(self, owner, i):
        self.owner, self.index = owner, i

    def connect(self, src):
        self.owner._inputs[self.index] = src

    @property
    def connections(self):
        """Como TouchDesigner: los conectores de salida enchufados a esta entrada."""
        src = self.owner._inputs.get(self.index)
        return [OutConnector(src)] if src is not None else []

    def disconnect(self):
        self.owner._inputs.pop(self.index, None)


class OutConnector(object):
    """Salida de un operador: connect(op) usa la primera entrada libre."""
    def __init__(self, owner):
        self.owner = owner

    def connect(self, target):
        k = 0
        while k in target._inputs:
            k += 1
        if target.OPType == 'glslTOP' and k >= 3:    # el GLSL TOP: no entra una cuarta (fase 43 v10)
            return
        target._inputs[k] = self.owner


class COMPConnector(object):
    """Conector de jerarquia 3D de un COMP (arriba la entrada, abajo la salida):
    el hijo hereda la transformacion del padre, como en TouchDesigner."""
    def __init__(self, owner, salida):
        self.owner, self.salida = owner, salida

    def connect(self, otro):
        padre, hijo = (self.owner, otro) if self.salida else (otro, self.owner)
        if hijo._padre3d is not None and hijo in hijo._padre3d._hijos3d:
            hijo._padre3d._hijos3d.remove(hijo)
        hijo._padre3d = padre
        if hijo not in padre._hijos3d:
            padre._hijos3d.append(hijo)

    def disconnect(self):
        if self.salida:
            for h in list(self.owner._hijos3d):
                h._padre3d = None
            self.owner._hijos3d = []
        elif self.owner._padre3d is not None:
            self.owner._padre3d._hijos3d.remove(self.owner)
            self.owner._padre3d = None


class Cell(object):
    def __init__(self, table, r, c):
        self.table, self.row, self.col = table, r, c

    @property
    def val(self):
        return self.table._rows[self.row][self.col]

    @val.setter
    def val(self, v):
        self.table._rows[self.row][self.col] = str(v)

    def __str__(self):
        return self.val


class Channel(object):
    def __init__(self, chop, name):
        self.chop, self.name = chop, name
        self._vals = [0.0] * chop._n

    @property
    def vals(self):
        return list(self._vals)

    @vals.setter
    def vals(self, v):
        self._vals = [float(x) for x in v]

    def __setitem__(self, i, v):
        while len(self._vals) <= i:
            self._vals.append(0.0)
        self._vals[i] = float(v)

    def __getitem__(self, i):
        return self._vals[i]

    def __len__(self):
        return len(self._vals)

    def __float__(self):                # en una expresion, el canal vale su muestra actual
        return float(self._vals[0]) if self._vals else 0.0


# -----------------------------------------------------------------------------
# GEOMETRIA DE LOS SOP (lo justo: la Sphere SOP y el Script SOP)
# -----------------------------------------------------------------------------
# Una Sphere SOP en malla (Polygon Mesh, Mesh, Polygon) da rows x cols puntos con un
# uv por vertice, como en TouchDesigner; la primitiva (prim, por defecto) un solo
# punto. Un Script SOP llama a onCook de su DAT de callbacks: clear, copy,
# appendPoint, appendPoly, points, prims y los atributos de punto y de vertice
# (crear un uv de punto si ya hay uno de vertice da el error de TouchDesigner).
# Los demas SOP dejan pasar la geometria de su entrada, o ninguna.

_MALLA = ('polygonmesh_sin_comprobar', 'mesh', 'polygon', 'poly')


class _Attrib(object):
    def __init__(self, name, default):
        self.name, self.default = name, tuple(default) if isinstance(default, (list, tuple)) else default


class _Attribs(object):
    def __init__(self, geo, clase):
        self._geo, self._clase, self._lista = geo, clase, []

    def create(self, name, default=0.0):
        for otra in ('point', 'vertex', 'prim'):
            if otra != self._clase and name in getattr(self._geo, otra + 'Attribs'):
                raise Exception('%s%s Attribute with that name already exists'
                                % (otra[0].upper(), otra[1:]))
        a = next((x for x in self._lista if x.name == name), None)
        if a is None:
            a = _Attrib(name, default)
            self._lista.append(a)
            for e in self._geo._elementos(self._clase):
                e._attrs.setdefault(name, a.default)
        return a

    def __contains__(self, name):
        return any(a.name == name for a in self._lista)

    def __iter__(self):
        return iter(list(self._lista))

    def __len__(self):
        return len(self._lista)


class _Elemento(object):
    _clase = ''

    def __getattr__(self, name):
        if name.startswith('_'):
            raise AttributeError(name)
        attrs = self.__dict__.get('_attrs', {})
        if name in attrs:
            return attrs[name]
        raise AttributeError(name)

    def __setattr__(self, name, value):
        if name.startswith('_') or name in type(self).__dict__ or name in ('index', 'point', 'closed'):
            object.__setattr__(self, name, value)
            return
        if name not in self._attrs:
            raise AttributeError('%s attribute %s does not exist' % (self._clase, name))
        self._attrs[name] = tuple(value) if isinstance(value, (list, tuple)) else value


class _Punto(_Elemento):
    _clase = 'point'

    def __init__(self, geo, index, pos=(0.0, 0.0, 0.0)):
        object.__setattr__(self, '_attrs', {a.name: a.default for a in geo.pointAttribs})
        self._pos = [float(v) for v in pos]
        self.index = index

    x = property(lambda s: s._pos[0], lambda s, v: s._pos.__setitem__(0, float(v)))
    y = property(lambda s: s._pos[1], lambda s, v: s._pos.__setitem__(1, float(v)))
    z = property(lambda s: s._pos[2], lambda s, v: s._pos.__setitem__(2, float(v)))

    @property
    def P(self):
        return tuple(self._pos)

    @P.setter
    def P(self, v):
        self._pos = [float(c) for c in v][:3]


class _Vertice(_Elemento):
    _clase = 'vertex'

    def __init__(self, geo, punto):
        object.__setattr__(self, '_attrs', {a.name: a.default for a in geo.vertexAttribs})
        self.point = punto


class _Prim(_Elemento):
    _clase = 'prim'

    def __init__(self, geo, n, closed=True):
        object.__setattr__(self, '_attrs', {a.name: a.default for a in geo.primAttribs})
        self._v = [_Vertice(geo, None) for _ in range(n)]
        self.closed = closed

    def __iter__(self):
        return iter(self._v)

    def __len__(self):
        return len(self._v)

    def __getitem__(self, i):
        return self._v[i]


class _Geo(object):
    def __init__(self):
        self.points, self.prims = [], []
        self.pointAttribs = _Attribs(self, 'point')
        self.vertexAttribs = _Attribs(self, 'vertex')
        self.primAttribs = _Attribs(self, 'prim')

    def _elementos(self, clase):
        if clase == 'point':
            return self.points
        if clase == 'prim':
            return self.prims
        return [v for pr in self.prims for v in pr]

    def punto(self, pos=(0.0, 0.0, 0.0)):
        q = _Punto(self, len(self.points), pos)
        self.points.append(q)
        return q

    def poly(self, n, closed=True, puntos=None):
        pr = _Prim(self, n, closed)
        for k, v in enumerate(pr):
            v.point = puntos[k] if puntos else self.punto()
        self.prims.append(pr)
        return pr

    def copia(self):
        g = _Geo()
        for clase in ('point', 'vertex', 'prim'):
            for a in getattr(self, clase + 'Attribs'):
                getattr(g, clase + 'Attribs')._lista.append(_Attrib(a.name, a.default))
        for q in self.points:
            g.punto(q.P)._attrs.update(q._attrs)
        for pr in self.prims:
            nuevo = g.poly(len(pr), pr.closed, [g.points[v.point.index] for v in pr])
            nuevo._attrs.update(pr._attrs)
            for v, w in zip(pr, nuevo):
                w._attrs.update(v._attrs)
        return g


def _esfera(op):
    """La geometria de una Sphere SOP: en malla, rows x cols puntos (de polo a polo)
    con un uv por vertice; si no, la esfera primitiva, de un punto."""
    def num(nm, d):
        try:
            v = float(getattr(op.par, nm).eval())
            return v if v else d
        except Exception:
            return d
    g = _Geo()
    r = (num('radx', 1.0), num('rady', 1.0), num('radz', 1.0))
    c = (num('tx', 0.0), num('ty', 0.0), num('tz', 0.0))
    if str(op.par.type.eval()) not in _MALLA:
        g.punto(c)
        g.poly(1, True, [g.points[0]])
        return g
    import math
    filas, cols = max(2, int(num('rows', 10))), max(3, int(num('cols', 10)))
    for i in range(filas):
        th = math.pi * i / (filas - 1)
        for j in range(cols):
            ph = 2.0 * math.pi * j / cols
            g.punto((c[0] + r[0] * math.sin(th) * math.cos(ph), c[1] + r[1] * math.cos(th),
                     c[2] + r[2] * math.sin(th) * math.sin(ph)))
    g.vertexAttribs.create('uv', (0.0, 0.0, 0.0))
    for i in range(filas - 1):
        for j in range(cols):
            k = [i * cols + j, i * cols + (j + 1) % cols, (i + 1) * cols + (j + 1) % cols, (i + 1) * cols + j]
            pr = g.poly(4, True, [g.points[q] for q in k])
            for v, (di, dj) in zip(pr, ((0, 0), (0, 1), (1, 1), (1, 0))):
                v.uv = ((j + dj) / float(cols), 1.0 - (i + di) / float(filas - 1), 0.0)
    return g


def _transformar(op, g):
    """Un Transform SOP mueve los puntos de su entrada: escala (s por scale), giro (en
    el orden rord, grados) y traslacion, en el orden xord (srt por defecto). Sin pivote."""
    import math

    def num(nm, d):
        try:
            return float(getattr(op.par, nm).eval())
        except Exception:
            return d
    k = num('scale', 1.0)
    esc = [num('s' + a, 1.0) * k for a in 'xyz']
    gir = {a: math.radians(num('r' + a, 0.0)) for a in 'xyz'}
    tra = [num('t' + a, 0.0) for a in 'xyz']
    xord = str(op.par.xord.eval() or 'srt').lower()
    rord = str(op.par.rord.eval() or 'xyz').lower()

    def girar(p):
        for a in rord:
            c, s = math.cos(gir[a]), math.sin(gir[a])
            x, y, z = p
            if a == 'x':
                p = [x, c * y - s * z, s * y + c * z]
            elif a == 'y':
                p = [c * x + s * z, y, -s * x + c * z]
            else:
                p = [c * x - s * y, s * x + c * y, z]
        return p
    for q in g.points:
        p = list(q._pos)
        for paso in xord:
            if paso == 's':
                p = [v * e for v, e in zip(p, esc)]
            elif paso == 'r':
                p = girar(p)
            elif paso == 't':
                p = [v + d for v, d in zip(p, tra)]
        q._pos = [float(v) for v in p]


# -----------------------------------------------------------------------------
# LA RED (la sala en su propio proyecto: los canales del contrato)
# -----------------------------------------------------------------------------
# Una sola red para todos los Sim de una prueba: un Sim es un proyecto (un proceso de
# TouchDesigner), y dos Sim en la misma red son Estratos.toe y Sala.toe en la misma
# maquina (sim.juntar(otro): fotograma() avanza los dos, cada uno con su reloj).
# Lo que un proyecto manda le llega al otro en su fotograma siguiente:
#   OSC        OSC Out DAT.sendOSC() -> el OSC In DAT activo de ese puerto, en cualquier
#              Sim (su onReceiveOSC, al empezar el fotograma del que recibe)
#   Spout      un Syphon Spout In TOP ve la imagen de la entrada del Syphon Spout Out
#              TOP activo con su mismo nombre (sendername)
#   Art-Net    al acabar cada fotograma, un DMX Out CHOP activo con interfaz artnet y
#              una direccion local (127.0.0.1, localhost o la de difusion) manda su
#              entrada al universo (net, subnet, universe); un DMX In CHOP de ese
#              universo da 512 canales (chan1 ...) con lo ultimo que llego, 0-255
#   Touch      al acabar cada fotograma, un Touch Out CHOP activo manda su entrada a su
#              puerto; el Touch In CHOP de ese puerto da lo ultimo que llego (y su rate)
# Lo que no imita: las perdidas, los cortes y la latencia de verdad (siempre un fotograma).

TIPOS_RED = ('oscinDAT', 'oscoutDAT', 'syphonspoutoutTOP', 'syphonspoutinTOP', 'dmxinCHOP', 'dmxoutCHOP',
             'touchoutCHOP', 'touchinCHOP')
LOCALES = ('127.0.0.1', 'localhost', '', '255.255.255.255', '0.0.0.0')


class _Peer(object):
    def __init__(self, address, port):
        self.address, self.port = address, port


class Red(object):
    def __init__(self):
        self.sims = []
        self.artnet = {}                    # (net, subnet, universo) -> [512 valores 0-255]
        self.artnet_paquetes = {}           # cuantos han llegado a cada universo
        self.touch = {}                     # puerto -> (muestras canales x n, rate, nombres, n del envio)
        self.osc_enviados = 0

    def reset(self):
        self.__init__()

    def _vivos(self, tipo):
        for sim in self.sims:
            for o in sim._red_ops:
                if o.OPType == tipo and not o.destroyed and _activo(o):
                    yield o

    def osc(self, desde, host, puerto, direccion, args):
        self.osc_enviados += 1
        if str(host).strip() not in LOCALES:
            return 0
        n = 0
        for o in self._vivos('oscinDAT'):
            try:
                p = int(float(o.par.port.eval()))
            except Exception:
                continue
            if p == int(puerto):
                o.sim._osc_pendientes.append((o, direccion, list(args), _Peer('127.0.0.1', 50000 + id(desde) % 999)))
                n += 1
        return n

    def spout(self, nombre):
        for o in self._vivos('syphonspoutoutTOP'):
            if str(o.par.sendername.eval()) == str(nombre) and o.inputs:
                return o
        return None


RED = Red()


def _activo(o):
    try:
        return bool(o.par.active.eval())
    except Exception:
        return True


def _universo(o):
    try:
        return (int(float(o.par.net.eval())), int(float(o.par.subnet.eval())), int(float(o.par.universe.eval())))
    except Exception:
        return (0, 0, 0)


class OP(object):
    def __init__(self, sim, optype, name, parent):
        self.sim, self.OPType = sim, optype
        self._name, self._parent = name, parent
        self._children = {}
        self._storage = {}
        self._pages = []
        self._errors = []
        self._inputs = {}
        self._text = ''
        self._module = None
        self._rows = []
        self._chans = []
        self._n = 1
        self.rate = 60.0
        self._cocinado = None
        self._timeslice = None              # None: lo decide su entrada
        self.nodeX = self.nodeY = 0
        self._render = self.display = True
        self._geo = None                    # la geometria de un SOP (al pedirla)
        self.allowCooking = True
        self.cooks = 0
        self.destroyed = False
        self.par = ParCollection(self)
        # como se vio en TouchDesigner (fase 43 v9 y v10): el GLSL TOP se queda con 3 entradas como
        # mucho; inputConnectors[-1] es la tercera, aunque ya tenga algo, y enchufar ahi la sustituye
        self.inputConnectors = [Connector(self, i) for i in range(3 if optype == 'glslTOP' else 4)]
        self.outputConnectors = [OutConnector(self)]
        self._padre3d, self._hijos3d = None, []
        self.tempo, self.signature1, self.play = 120.0, 4, True     # /local/time

    def __repr__(self):
        return '<%s %s>' % (self.OPType, self.path)

    # la bandera render: solo los SOP y los COMP, como en TouchDesigner (un DAT no tiene)
    def _sin_render(self):
        return self.OPType[-3:] in ('DAT', 'TOP', 'MAT') or self.OPType.endswith('CHOP')

    @property
    def render(self):
        if self._sin_render():
            raise AttributeError("'td.%s' object has no attribute 'render'" % self.OPType)
        return self._render

    @render.setter
    def render(self, v):
        if self._sin_render():
            raise AttributeError("'td.%s' object has no attribute 'render'" % self.OPType)
        self._render = bool(v)

    # geometria de los SOP
    def _geometria(self):
        if not self.OPType.endswith('SOP'):
            raise AttributeError('solo un SOP tiene geometria')
        if self._geo is None:
            if self.OPType == 'sphereSOP':
                self._geo = _esfera(self)
            elif self.OPType == 'scriptSOP':
                self._geo = _Geo()
                self._cocinar_script()
            else:
                ins = [i for i in self.inputs if i.OPType.endswith('SOP')]
                self._geo = ins[0]._geometria().copia() if ins else _Geo()
                if self.OPType == 'transformSOP':
                    _transformar(self, self._geo)
        return self._geo

    @property
    def points(self):
        return list(self._geometria().points)

    @property
    def prims(self):
        return list(self._geometria().prims)

    @property
    def pointAttribs(self):
        return self._geometria().pointAttribs

    @property
    def vertexAttribs(self):
        return self._geometria().vertexAttribs

    @property
    def primAttribs(self):
        return self._geometria().primAttribs

    def copy(self, sop, **kw):
        """En un Script SOP: copia la geometria de otro SOP (en un COMP, TouchDesigner
        copiaria el operador: aqui no hace falta). En un Script CHOP: los canales de otro
        CHOP (nombres, muestras y rate), como scriptOp.copy(chop) en TouchDesigner."""
        if self.OPType == 'scriptCHOP' and sop.OPType.endswith('CHOP'):
            arr = sop.numpyArray()
            nombres = [ch.name for ch in sop.chans()] if sop._chans else []
            self._chans = []
            self._n = int(arr.shape[1]) if getattr(arr, 'ndim', 0) == 2 else int(getattr(sop, '_n', 1))
            self.rate = getattr(sop, 'rate', self.rate)
            for k, nm in enumerate(nombres):
                self.appendChan(nm)._vals = [float(v) for v in arr[k]]
            return
        if not self.OPType.endswith('SOP'):
            raise AttributeError('copy: solo en un Script SOP (o un Script CHOP)')
        self._geo = sop._geometria().copia()

    def appendPoint(self):
        return self._geometria().punto()

    def appendPoly(self, n, closed=True, addPoints=True):
        g = self._geometria()
        pr = g.poly(int(n), closed, None if addPoints else [None] * int(n))
        return pr

    def _cocinar_script(self):
        dat = None
        for nm in ('callbacks', 'callbackdat', 'dat'):
            p = self.par._pars.get(nm)
            if p is not None and p.eval():
                dat = self._op_hermano(p.eval())
                break
        if dat is None:
            return
        try:
            dat.module.onCook(self)
        except Exception as e:
            self._errors.append('%s: %s' % (self.OPType, e))
            if self.sim.estricto:
                raise

    def __str__(self):
        return self.path

    # nombre y ruta
    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, new):
        p = self._parent
        if p is not None:
            p._children.pop(self._name, None)
            p._children[new] = self
        self._name = new

    @property
    def path(self):
        if self._parent is None:
            return '/'
        pp = self._parent.path
        return (pp.rstrip('/') + '/' + self._name)

    @property
    def inputs(self):
        return [self._inputs[k] for k in sorted(self._inputs)]

    @property
    def inputCOMPConnectors(self):
        return [COMPConnector(self, False)] if self.isCOMP else []

    @property
    def outputCOMPConnectors(self):
        return [COMPConnector(self, True)] if self.isCOMP else []

    @property
    def inputCOMPs(self):
        return [self._padre3d] if self._padre3d is not None else []

    @property
    def outputCOMPs(self):
        return list(self._hijos3d)

    @property
    def isCOMP(self):
        return self.OPType.endswith('COMP')

    def parent(self, n=1):
        o = self
        for _ in range(int(n)):
            o = o._parent
            if o is None:
                return None
        return o

    @property
    def children(self):
        return list(self._children.values())

    def findChildren(self, name=None, depth=None, type=None, **kw):
        out = []

        def walk(o, d):
            for c in o.children:
                if name is None or fnmatch.fnmatch(c.name, name):
                    out.append(c)
                if depth is None or d + 1 < depth:
                    walk(c, d + 1)
        walk(self, 0)
        return out

    def _resolve(self, path, base):
        if path is None:
            return None
        path = str(path)
        if path.startswith('/'):
            o = self.sim.root
            parts = [p for p in path.split('/') if p]
        else:
            o = base
            parts = [p for p in path.split('/') if p]
        for p in parts:
            if o is None:
                return None
            if p == '..':
                o = o._parent
            elif p == '.':
                continue
            else:
                o = o._children.get(p)
        return o

    def op(self, path):
        """Desde un COMP, relativo a el (sus hijos); desde otro operador,
        relativo a su padre (sus hermanos)."""
        return self._resolve(path, self if self.isCOMP else self._parent)

    def _op_hermano(self, path):
        return self._resolve(path, self._parent)

    def create(self, kind, name=None):
        optype = kind if isinstance(kind, str) else kind.OPType
        name = name or optype + '1'
        base, k = name, 1
        while name in self._children:
            name = '%s%d' % (base, k)
            k += 1
        o = OP(self.sim, optype, name, self)
        self._children[name] = o
        if optype in TIPOS_RED:                 # los canales: la red los encuentra
            self.sim._red_ops.append(o)
        if optype == 'geometryCOMP':           # el relleno por defecto
            t = OP(self.sim, 'torusSOP', 'torus1', o)
            o._children['torus1'] = t
        return o

    def destroy(self):
        if self._parent is not None:
            self._parent._children.pop(self._name, None)
        if self._padre3d is not None and self in self._padre3d._hijos3d:     # la jerarquia 3D
            self._padre3d._hijos3d.remove(self)
        for h in self._hijos3d:
            h._padre3d = None
        self.destroyed = True

    # paginas propias
    def appendCustomPage(self, name):
        pg = Page(self, name)
        self._pages.append(pg)
        return pg

    @property
    def customPages(self):
        return list(self._pages)

    def sortCustomPages(self, *names):
        """Como TouchDesigner: las paginas propias en ese orden; las demas, despues."""
        por = {pg.name: pg for pg in self._pages}
        orden = [por[n] for n in names if n in por]
        self._pages[:] = orden + [pg for pg in self._pages if pg not in orden]

    @property
    def customPars(self):
        return self.par._custom()

    # storage
    def store(self, k, v):
        self._storage[k] = v

    def fetch(self, k, default=None, search=True):
        return self._storage.get(k, default)

    def unstore(self, k):
        self._storage.pop(k, None)

    @property
    def storage(self):
        return self._storage

    # errores
    def errors(self, recurse=False):
        err = list(self._errors[-3:])
        if self.OPType in _CAMARAS and not getattr(self.sim, 'camaras', False) and self.OPType != 'kinectTOP':
            err.insert(0, '%s: no encuentro el aparato (simulado)' % self.OPType)
        return '\n'.join(err)

    def scriptErrors(self, recurse=False):
        return ''

    def warnings(self, recurse=False):
        return ''

    # Text DAT
    @property
    def text(self):
        if self.OPType == 'tableDAT':
            return '\n'.join('\t'.join(r) for r in self._rows)
        return self._text

    @text.setter
    def text(self, t):
        if t != self._text:
            self._text = t
            self._module = None

    @property
    def module(self):
        if self._module is None:
            mod = types.ModuleType(self.name)
            mod.__dict__.update(self.sim.globales_de(self))
            exec(compile(self._text, self.path, 'exec'), mod.__dict__)
            self._module = mod
        return self._module

    # Table DAT
    def appendRow(self, vals=None):
        self._rows.append([str(v) for v in (vals or [])])

    def appendCol(self, vals=None):
        vals = [str(v) for v in (vals or [])]
        for k, fila in enumerate(self._rows):
            fila.append(vals[k] if k < len(vals) else '')

    def deleteRow(self, r):
        del self._rows[r]

    def clear(self, keepSize=False, keepFirstRow=False, keepFirstCol=False):
        if self.OPType.endswith('SOP'):
            self._geo = _Geo()
            return
        if self.OPType.endswith('CHOP'):
            self._chans = []
            return
        self._rows = self._rows[:1] if keepFirstRow else []

    @property
    def numRows(self):
        return len(self._rows)

    @property
    def numCols(self):
        return max([len(r) for r in self._rows] or [0])

    def row(self, r):
        if isinstance(r, str):
            r = [x[0] for x in self._rows].index(r)
        return [Cell(self, r, c) for c in range(len(self._rows[r]))]

    def __getitem__(self, key):
        if self.OPType.endswith('CHOP'):
            if self.OPType in ('dmxinCHOP', 'touchinCHOP') and self._cocinado != self.sim.absTime.frame:
                self._cocinado = self.sim.absTime.frame
                self._red_al_dia()
            for ch in self._chans:
                if ch.name == key:
                    return ch
            if isinstance(key, int) and key < len(self._chans):
                return self._chans[key]
            return None
        r, c = key
        if isinstance(c, str):
            if c not in self._rows[0]:
                return None
            c = self._rows[0].index(c)
        if r >= len(self._rows) or c >= len(self._rows[r]):
            return None
        return Cell(self, r, c)

    # CHOP
    @property
    def numSamples(self):
        return self._n

    @numSamples.setter
    def numSamples(self, n):
        if self.OPType == 'scriptCHOP' and self.isTimeSlice:
            self.sim.avisos.append((self.path, 'tdWarning: Editing numSamples is not supported in Time Slice '
                                    'mode. Disable Time Slice mode by setting CHOP.isTimeSlice=False'))
        self._n = int(n)
        for ch in self._chans:
            ch._vals = (ch._vals + [0.0] * self._n)[:self._n]

    @property
    def isTimeSlice(self):
        """Como en TouchDesigner: el Audio Device In (y el Audio File In) va en Time Slice, y un CHOP
        con una entrada en Time Slice tambien (salvo que se diga lo contrario)."""
        if self._timeslice is not None:
            return self._timeslice
        if self.OPType in ('audiodeviceinCHOP', 'audiofileinCHOP'):
            return True
        return any(getattr(i, 'isTimeSlice', False) for i in self.inputs if i.OPType.endswith('CHOP'))

    @isTimeSlice.setter
    def isTimeSlice(self, v):
        self._timeslice = bool(v)

    @property
    def numChans(self):
        if self.OPType in ('dmxinCHOP', 'touchinCHOP'):
            self._red_al_dia()
        return len(self._chans)

    def chans(self, *patrones):
        # como en TouchDesigner: un metodo (o.chans()), no una lista
        return list(self._chans)

    def appendChan(self, name):
        ch = Channel(self, name)
        self._chans.append(ch)
        return ch

    # la red (los canales de la sala separada)
    def sendOSC(self, address, values=(), asBundle=False, useNonStandardTypes=True):
        """OSC Out DAT: lo manda al OSC In DAT de su puerto (en el fotograma siguiente del que
        lo recibe). Sin Active, nada."""
        if self.OPType != 'oscoutDAT':
            raise AttributeError('sendOSC')
        if not _activo(self):
            return 0
        return RED.osc(self, self.par.address.eval(), int(float(self.par.port.eval())), str(address),
                       list(values))

    def _red_al_dia(self):
        """DMX In y Touch In CHOP: sus canales, de lo ultimo que llego por la red."""
        if self.OPType == 'dmxinCHOP':
            vals = RED.artnet.get(_universo(self)) if _activo(self) else None
            self._chans = []
            self._n = 1
            if vals is not None:
                for k, v in enumerate(vals):
                    self.appendChan('chan%d' % (k + 1))._vals = [float(v)]
        elif self.OPType == 'touchinCHOP':
            self._chans = []
            got = RED.touch.get(int(float(self.par.port.eval()))) if _activo(self) else None
            if got is not None:
                arr, rate, nombres, _ = got
                self.rate = rate
                self._n = int(arr.shape[1]) if arr.ndim == 2 else 1
                for k, nm in enumerate(nombres):
                    self.appendChan(nm)._vals = [float(v) for v in arr[k]]

    # cocinar
    def cook(self, force=False, recurse=False):
        self.cooks += 1
        self._cocinado = self.sim.absTime.frame
        if self.OPType in ('dmxinCHOP', 'touchinCHOP'):
            self._red_al_dia()
            return
        if self.OPType.endswith('SOP'):
            self._geo = None                # se rehace (un Script SOP, su onCook) al pedirla
            return
        if self.OPType in ('scriptCHOP', 'scriptTOP'):
            dat = None
            for nm in ('callbacks', 'callbackdat', 'dat'):
                p = self.par._pars.get(nm)
                if p is not None and p.eval():
                    dat = self._op_hermano(p.eval())
                    break
            if dat is None:
                return
            try:
                dat.module.onCook(self)
            except Exception as e:
                self._errors.append('%s: %s' % (self.OPType, e))
                if self.sim.estricto:
                    raise

    # TOP y CHOP
    def copyNumpyArray(self, a):
        self._np = a

    def save(self, ruta, *a, **kw):
        """TOP.save(): aqui solo se apunta (Sim.guardados); no se escribe nada."""
        self.sim.guardados.append((self.path, str(ruta)))
        return str(ruta)

    def numpyArray(self, delayed=False, **kw):
        if self.OPType == 'syphonspoutinTOP':
            src = RED.spout(self.par.sendername.eval()) if _activo(self) else None
            return src.inputs[0].numpyArray() if src is not None else None
        if self.OPType in ('dmxinCHOP', 'touchinCHOP'):
            self._red_al_dia()
        if not self.OPType.endswith('CHOP'):
            if self.OPType in ('resolutionTOP', 'nullTOP', 'switchTOP'):    # dejan pasar su entrada
                ins = self.inputs
                if not ins:
                    return None
                k = 0
                if self.OPType == 'switchTOP':
                    k = max(0, min(len(ins) - 1, int(float(self.par.index.eval()))))
                a = ins[k].numpyArray()
                if delayed:             # como en TouchDesigner: la imagen de la llamada anterior
                    a, self._np_previa = getattr(self, '_np_previa', None), a
                return a
            return getattr(self, '_np', None)
        import numpy
        if self.OPType == 'switchCHOP':
            ins = self.inputs
            if not ins:
                return numpy.zeros((0, 0))
            k = max(0, min(len(ins) - 1, int(float(self.par.index.eval()))))
            src = ins[k]
            self.rate = src.rate
            return src.numpyArray()
        if self.OPType == 'scriptCHOP' and self._cocinado != self.sim.absTime.frame:
            self._cocinado = self.sim.absTime.frame
            self.cook()
        if not self._chans:
            return numpy.zeros((0, self._n), dtype=numpy.float32)
        return numpy.array([ch.vals for ch in self._chans], dtype=numpy.float32)

    def _switch_entrada(self):
        ins = self.inputs
        if not ins:
            return None
        return ins[max(0, min(len(ins) - 1, int(float(self.par.index.eval()))))]

    def _spout_entrada(self):
        """Syphon Spout In TOP: la entrada del Out del mismo nombre (None: no llega nada)."""
        src = RED.spout(self.par.sendername.eval()) if _activo(self) else None
        return src.inputs[0] if src is not None else None

    @property
    def width(self):
        if self.OPType == 'syphonspoutinTOP':
            e = self._spout_entrada()
            return e.width if e is not None else 0
        if self.OPType == 'switchTOP':              # la de la entrada que elige Index
            e = self._switch_entrada()
            return e.width if e is not None else 0
        if self.OPType in _CAMARAS:
            return _CAMARA_PX[self.OPType][bool(getattr(self.sim, 'camaras', False))][0]
        return int(float(self.par.resolutionw.eval()))

    @property
    def height(self):
        if self.OPType == 'syphonspoutinTOP':
            e = self._spout_entrada()
            return e.height if e is not None else 0
        if self.OPType == 'switchTOP':              # la de la entrada que elige Index
            e = self._switch_entrada()
            return e.height if e is not None else 0
        if self.OPType in _CAMARAS:
            return _CAMARA_PX[self.OPType][bool(getattr(self.sim, 'camaras', False))][1]
        return int(float(self.par.resolutionh.eval()))

    # expresiones y callbacks
    def _eval_expr(self, expr, par):
        g = self.sim.globales_de(self)
        try:
            return eval(expr, g)
        except Exception as e:
            self._errors.append('%s.%s: %s' % (self.name, par.name, e))
            raise

    def _valor_cambiado(self, par, prev):
        if par.custom and self.sim.callbacks_pars:
            for dat in self.sim.parexec_de(self):
                try:
                    fn = getattr(dat.module, 'onValueChange', None)
                    if fn is not None:
                        fn(par, prev)
                except Exception as e:
                    dat._errors.append(str(e))

    def _pulsado(self, par):
        for dat in self.sim.parexec_de(self):
            fn = getattr(dat.module, 'onPulse', None)
            if fn is not None:
                fn(par)


# -----------------------------------------------------------------------------
# EL TOUCHDESIGNER SIMULADO
# -----------------------------------------------------------------------------

class _Tipo(object):
    def __init__(self, optype):
        self.OPType = optype


class _TD(types.ModuleType):
    def __getattr__(self, name):
        if name.startswith('__'):
            raise AttributeError(name)
        return _Tipo(name)


class Sim(object):
    def __init__(self, carpeta_repo, fps=60.0):
        self.carpeta = carpeta_repo.rstrip('/\\')
        self.fps = fps
        self.absTime = AbsTime()
        self.estricto = False
        self.callbacks_pars = True
        self.avisos = []                    # [(ruta, texto)] de lo que TouchDesigner avisaria
        self.guardados = []                 # [(ruta del TOP, archivo)] de los TOP.save()
        self._red_ops = []                  # los operadores de los canales (la red los busca aqui)
        self._osc_pendientes = []           # (OSC In DAT, direccion, args, peer) para el fotograma siguiente
        self._diferidos = []                # run(): (fotograma, segundos, script)
        RED.sims.append(self)
        self.grupo = [self]                 # juntar(): los proyectos que corren a la vez (Estratos.toe y Sala.toe)
        self.abierto = True                 # cerrar() / abrir(): el proyecto cerrado no avanza ni esta en la red
        self.root = OP(self, 'baseCOMP', '', None)
        self.root._name = ''
        local = self.root.create('baseCOMP', 'local')
        local.create('timeCOMP', 'time')
        self.root.create('baseCOMP', 'project1')
        td = _TD('td')
        sys.modules['td'] = td
        self.td = td

    # rutas relativas a la raiz del proyecto (CARPETA = '.') -> la carpeta del repositorio
    def open(self, path, *a, **kw):
        p = str(path).replace('\\', '/')
        if p == CARPETA_TD or p.startswith(CARPETA_TD + '/'):
            p = self.carpeta + p[len(CARPETA_TD):]
        return open(p, *a, **kw)

    def op(self, path):
        return self.root._resolve(path, self.root)

    def globales_de(self, o):
        return dict(op=o._op_hermano if not o.isCOMP else o.op, parent=o.parent, me=o,
                    absTime=self.absTime, td=self.td, open=self.open, run=self.run, __name__=o.name)

    def run(self, script, *args, delayFrames=0, delayMilliSeconds=0, fromOP=None, **kw):
        """run() de TouchDesigner: el script (un texto) en un fotograma posterior: delayFrames
        o delayMilliSeconds (como poco, el siguiente)."""
        f = self.absTime.frame + max(1, int(delayFrames))
        t = self.absTime.seconds + max(0.0, float(delayMilliSeconds) / 1000.0)
        self._diferidos.append((f, t, script, args))

    def _correr_diferidos(self):
        listos = [d for d in self._diferidos if d[0] <= self.absTime.frame and d[1] <= self.absTime.seconds + 1e-9]
        self._diferidos = [d for d in self._diferidos if d not in listos]
        for _, _, script, args in listos:
            g = dict(op=self.op, td=self.td, absTime=self.absTime, open=self.open, run=self.run, args=args,
                     __name__='__main__', __builtins__=__builtins__)
            exec(compile(script, 'run', 'exec'), g)

    def _entregar_osc(self):
        """Los mensajes OSC que llegaron: el onReceiveOSC del DAT de Callbacks de cada OSC In."""
        pend, self._osc_pendientes = self._osc_pendientes, []
        for o, direccion, args, peer in pend:
            if o.destroyed or not _activo(o):
                continue
            msg = ' '.join([direccion] + [str(a) for a in args])
            o._rows.append([msg])
            try:
                tope = int(float(o.par.maxlines.eval()))
                if tope > 0 and len(o._rows) > tope:
                    del o._rows[:-tope]
            except Exception:
                pass
            cb = None
            try:
                nm = o.par.callbacks.eval()
                cb = o._op_hermano(nm) if nm else None
            except Exception:
                cb = None
            fn = getattr(cb.module, 'onReceiveOSC', None) if cb is not None else None
            if fn is not None:
                try:
                    fn(o, len(o._rows) - 1, msg, b'', self.absTime.seconds, direccion, args, peer)
                except Exception as e:
                    o._errors.append('onReceiveOSC: %s' % e)
                    if self.estricto:
                        raise

    def _enviar_red(self):
        """Al acabar el fotograma: lo que mandan los DMX Out (Art-Net) y los Touch Out CHOP."""
        import numpy
        for o in self._red_ops:
            if o.destroyed or not _activo(o):
                continue
            if o.OPType == 'dmxoutCHOP':
                try:
                    artnet = str(o.par.interface.eval()) == 'artnet'
                    local = str(o.par.netaddress.eval()).strip() in LOCALES
                except Exception:
                    artnet = local = False
                if not (artnet and local and o.inputs):
                    continue
                src = o.inputs[0]
                try:
                    src.cook(force=True)
                except Exception:
                    pass
                arr = src.numpyArray()
                vals = [0.0] * 512
                if arr is not None and arr.size:
                    for k in range(min(512, arr.shape[0])):
                        vals[k] = max(0.0, min(255.0, float(arr[k][-1])))
                u = _universo(o)
                RED.artnet[u] = vals
                RED.artnet_paquetes[u] = RED.artnet_paquetes.get(u, 0) + 1
            elif o.OPType == 'touchoutCHOP' and o.inputs:
                src = o.inputs[0]
                try:
                    src.cook(force=True)
                except Exception:
                    pass
                arr = src.numpyArray()
                if arr is None:
                    continue
                arr = numpy.array(arr, dtype=numpy.float32)
                if arr.ndim == 1:
                    arr = arr[numpy.newaxis, :]
                previo = RED.touch.get(int(float(o.par.port.eval())))
                RED.touch[int(float(o.par.port.eval()))] = (arr, float(getattr(src, 'rate', 60.0) or 60.0),
                                                           [ch.name for ch in src._chans] or ['chan1'],
                                                           (previo[3] + 1) if previo else 1)

    def parexec_de(self, comp):
        out = []
        for d in comp.findChildren(depth=1):
            if d.OPType != 'parameterexecuteDAT':
                continue
            try:
                target = d.par.op.eval()
            except Exception:
                target = ''
            if str(target) in (comp.path, comp.name):
                out.append(d)
        return out

    def ejecutar(self, archivo):
        """Ejecuta un script de fase como desde el Textport."""
        g = dict(op=self.op, td=self.td, absTime=self.absTime, open=self.open, run=self.run,
                 __name__='__main__', __builtins__=__builtins__)
        with self.open(CARPETA_TD + '/' + archivo, encoding='utf-8') as f:
            src = f.read()
        exec(compile(src, archivo, 'exec'), g)
        return g

    def juntar(self, otro):
        """Dos proyectos abiertos a la vez en la misma maquina (Estratos.toe y Sala.toe): desde
        aqui, fotograma() en cualquiera de los dos avanza los dos, en el orden en que se juntaron
        (cada uno con su reloj: absTime no es comun, como en dos procesos de TouchDesigner)."""
        for s in otro.grupo:
            if s not in self.grupo:
                self.grupo.append(s)
        for s in self.grupo:
            s.grupo = self.grupo

    def fotograma(self, dt=None):
        for s in list(self.grupo):
            if s.abierto:
                s._fotograma(dt)

    def cerrar(self):
        """Cerrar el proyecto (salir de TouchDesigner): no avanza y sus canales desaparecen de la
        red (lo que ya mando sigue alli, como el ultimo paquete Art-Net o Touch)."""
        self.abierto = False
        if self in RED.sims:
            RED.sims.remove(self)
        self._osc_pendientes = []

    def abrir(self):
        """Volver a abrirlo tal como estaba (su reloj sigue donde se quedo)."""
        self.abierto = True
        if self not in RED.sims:
            RED.sims.append(self)

    def _fotograma(self, dt=None):
        dt = 1.0 / self.fps if dt is None else dt
        self.absTime.frame += 1
        self.absTime.seconds += dt
        self._entregar_osc()
        self._correr_diferidos()
        for o in self.op('/project1').findChildren(depth=None):
            if o.OPType == 'executeDAT' and o.par.active.eval():
                fs = None
                for nm in ('framestart', 'onframestart'):
                    if nm in o.par._pars:
                        fs = o.par._pars[nm].eval()
                if fs:
                    o.module.onFrameStart(self.absTime.frame)
        self._enviar_red()

    def expresiones(self, raiz='/project1'):
        """Evalua todas las expresiones de todos los parametros. Devuelve
        [(ruta, parametro, error)]."""
        malas = []
        for o in self.op(raiz).findChildren(depth=None):
            for p in list(o.par._pars.values()):
                if p.expr:
                    try:
                        p.eval()
                    except Exception as e:
                        malas.append((o.path, p.name, '%s' % e))
        return malas
