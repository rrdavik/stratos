# Estratos · Historial del motor (`estratos_motor.py`)

Lo que llevaba la cabecera de `estratos_motor.py` hasta el motor v165: el bloque NUCLEO
y las notas de cada version, tal cual. Se saco del motor en diciembre de 2026 para que el
Text DAT `motor` no cargue ~530 lineas de comentarios; las notas nuevas van en el commit
(y aqui, si merecen quedar).

```text
  1. NUCLEO     Python puro: ocupacion, desbordamiento, especies, ciclo,
                erosion e impulso, conchas, cortes y la piel tematica (fase 11:
                catalogo de modelos, clusters, compuestos y transitos;
                fase 12: material por la velocidad, vigor por el gate;
                fase 13: rios y carreteras; fase 14: aranazos tematicos,
                escalada, incendio y derrumbes; fase 15: el ciclo como era:
                entierro tematico, registro y herencia; fase 16: lo que
                ensenan los cortes y la union de cortes; fase 17: el tiempo
                en el paisaje: pulso, transporte y frente; fase 18: escenas,
                luz local y capas de diagnostico; fase 19: las senales del
                modular; motor v46: la naturaleza legible, con el relieve en
                un mapa de alturas, bosques por colonizacion del espacio,
                pisos de color por altitud y rios azules por el suelo real;
                motor v52: la vegetacion sale de una biblioteca de ejemplares
                con biomas por latitud, y los hibridos son mesetas construidas:
                arrozal en terrazas y meseta-jardin; motor v53: conchas
                discretas, el suelo oscuro y la tapa neutra; motor v54: el
                SEQ2 con Filtrar2 y Nota2, como el SEQ1 con Filtrar y Nota;
                fase 21, motor v55: el microfono de la sala, un pad 9 de
                erosion que golpea con los onsets del publico; motor v56:
                Fuentemic = chop, el audio de cualquier CHOP, como la sala
                virtual; motor v57: mic_sim y mic_flujo fuera del modo Time
                Slice de su entrada; motor v58: la pagina Fase3 con seis
                parametros menos: Growstep sale de Semillafrac y Umbralram,
                Gatemax 1 apaga el gate, Balanceo 0 apaga el balanceo y
                Luzconchas es la intensidad de la luz de las conchas; motor
                v59: la pagina Fase4 con 4 parametros: los umbrales salen de
                Umbralram y Pasoumbral, Satelite es tamano y altura del
                satelite y la vecina la eligen siempre velocidad + ocupacion;
                motor v60: la pagina Fase6 con 9 parametros: el compas sale
                de la linea de tiempo, Giromin 1 apaga el giro vivo y la
                memoria del territorio queda en 8 compases; motor v61: la
                pagina Fase7 con 12 parametros: Luzdrum 0, Velref 0 y
                Pumpamt 0 apagan la luz, la velocidad y el pumping, y
                Multradio, Pumphold y Pumpvelmin quedan fijos; motor v62: la
                pagina Fase8 con 11: Paletaalterna y Contrasteocupada
                fijos, y la luminosidad de la tapa sale de Paletaluz; motor
                v63: la pagina Fase11 con 35: Rebote, Maxcaosnat, Varangulo,
                Cuantizar30, Inclinacion, Densidadhoja y Muroterraza, fijos;
                motor v64: la pagina Fase13 con 12: el ancho maximo de un
                rio es 3,4 x Anchorio y Pendientemin queda en 0,01; motor
                v65: la pagina Fase21 con 10: Refractariomic (0,12 s) y
                Ventanaruido (60 s), fijos; motor v66: sin la simulacion
                de la fase 21 (mic_sim): Fuentemic es microfono o chop, y
                la sala virtual hace de publico; motor v67, fase 11 v10:
                la ciudad legible: una biblioteca de edificios por
                gramatica (un tipo por etapa, con variantes; la fachada en
                el shader), lenguajes por latitud, la obra entre etapas,
                colonia y marco como construcciones mutantes y torres que
                se buscan en los clusters; motor v68, fase 11 v11: el tema
                industria, con mina y energia, recurso de la concha de abajo,
                epoca por las eras, corta y planta integrada, vias y red
                electrica (fase 13), grisu y apagon (14), y su sitio en las
                fases 15 a 19).
                Motor v81, fase 22: la camara cenital (casilla probable):
                la densidad de cada casilla del suelo, el mapeo sala ->
                planeta y el sorteo (mapa logistico) de cada senal.
                Motor v82, fase 23: la luz de la sala: el balance entre
                erosion y creacion, el bano, el estroboscopio con su
                limitador de destellos, la noche del fin de ciclo y el colapso.
                Motor v83, fase 24 (plan v5): personas: cabezas (maximos de
                altura), seguimiento, ocupacion binaria por casilla y la celda
                que mira a cada casilla.
                Motor v84, fase 25: la huella minima: inclusiones por llegada
                (Probllegada, mapa logistico) y por parada (Tparada), con el
                escalon de su celda; la paleta humana y sus instancias.
                Motor v85, fase 26: el borrado: una inclusion desaparece
                cuando la erosion baja su celda de su escalon (y, en una
                celda sin construir, con cualquier golpe que la alcance).
                Motor v86, fase 27: la clasificacion al enterrar: estrato
                humano o concha limpia, el recuento horneado en el material
                de cada loseta y el colapso como marca de cierre.
                Motor v87, fase 28: la noche de enterramiento: durante Noche
                segundos la esfera se apaga y solo emiten las inclusiones
                recien horneadas (y las escisiones).
                Motor v88, fase 29: la fila (Minfila personas contiguas
                durante Tfila) y la escision colectiva: un hueco permanente
                en la columna de la celda de origen, con su fulgurita.
                Motor v89, fase 30: el relampago: un destello blanco con
                prioridad al abrirse cada escision.
                Motor v90, fase 31: las escisiones en el historico: el
                testigo (la seccion por el origen, dibujada con numpy), la
                columna resumen de la jornada y el registro.
                Motor v91: la sala simulada se lee al momento y la primera
                lectura diferida de la camara tras sala_reset o un cambio de
                Fuente se tira (era la imagen de antes: una sala vacia
                heredaba la densidad de la ultima persona).
                Motor v92, fase 10 v12: la camara rasante (Modocamara =
                rasante): a ras de suelo, con gran angular y anclada al
                planeta, por el paralelo entre dos anillos. El motor entrega
                el giro de la camara (cam('rot'), ya sin Look At) y su FOV
                (cam('fovcam'); el del globo es el parametro Camfov).
                Motor v93: cfg_malla(), la configuracion de las mallas de la
                biblioteca con solo los parametros que las cambian. Sus
                Script SOP pedian cfg() entero y quedaban colgados de todos
                los parametros: Loncentral (fase 22) sigue al giro, y con el
                planeta girando las 160 mallas se rehacian en cada fotograma
                (1 s por fotograma en TouchDesigner).
                Motor v94: la camara rasante, tumbada: por defecto mira al
                cenit (Rasmirada 90) con 140 grados (Rasfov) y flota mas alta
                (Rasaltura 0,6), sobre el suelo mas alto de las celdas de los
                lados, de las de delante y de las de detras (antes solo las
                dos de al lado: la pared de la celda siguiente tapaba el cuadro).
                Motor v95: ojo de pez (Rasojo): con la camara rasante, el
                Render TOP pasa a su modo Fish-Eye (180): un solo render con
                180 grados alrededor de adonde mira la camara (al cenit: el
                horizonte entero en el borde del circulo). Rasfov no cuenta.
                Motor v96: cada camara con sus ajustes (CAMARAS): al elegir
                Modocamara se ponen los de ese modo. Rasojo, apagado de fabrica.
                Motor v97: Sensor = femto (orbbec1) o kinect (kinect1, la
                Kinect v2); sin aparato (errores o avisos en su TOP, o sin
                imagen) la camara no se lee: densidad 0 y 'sin camara'.
                No toca TouchDesigner.
                Motor v97, fase 11 v14: el oceano (Oceano: las celdas vacias son mar
                y cada celda ocupada una isla que crece con la ocupacion, se une a
                sus vecinas por istmos y suelta islotes: archipielagos), los volcanes
                (Volcanes: crater, lava en el canal a del mapa de alturas, penacho y
                erupciones), ocho arboles y dos matorrales mas (23 plantas), cada
                una con su verde, su corteza y sus flores, y Detalle: las hojas de
                verdad tambien desde el globo, con el presupuesto a cargo de la GPU.
                Motor v98 (visto en TouchDesigner): las islas no pasan de su celda
                (con el mundo lleno seguia sin verse el mar) y los istmos son mas
                estrechos y desde 3; el abedul, con mas hoja y la corteza blanca solo
                en el fuste y las ramas madre.
                Motor v99, fase 11 v16: el planeta, el doble de grande (el nucleo de 6 a
                12: las celdas el doble de anchas, con las formaciones del mismo tamano:
                sitio para el detalle); el mapa de alturas se compone por capas guardadas
                (solo se rehace lo que cambia: de mas de 100 ms por nota a unos 15); la
                PRADERA, cientos de miles de matas que coloca la tarjeta grafica (el motor
                no calcula ninguna), y hasta 24 arboles por celda de bosque.
                Motor v100, comun v78, fase 11 v17: tierra en vez de losetas. Con Oceano
                la sedimentacion solo cubre lo que se creo o se desbordo en ese mundo: el
                mar no se entierra, y la tierra sube era a era sobre el. El nivel del mar es
                el del suelo mas bajo (nivel_mar): una celda con sedimento y sin nada encima
                es tierra desnuda, no agua. Las conchas se dibujan como capas de tierra
                (Tierra: mat_piel_estrato) y la celda que suena ilumina su suelo.
                Motor v106 a v111, fases 32 a 37: el juego «El devorador», un modo
                encima del mundo (Modojuego; apagado, todo como antes). v106 (32):
                la ronda, el recuento del globo, Herenciamal y la marca de jugador;
                v107 (33): el monstruo y los brotes del mal (sp = MAL); v108 (34):
                las zanjas de las filas y el agua; v109 (35): el rescate; v110 (36):
                la luz de juego; v111 (37): las armas opcionales. Motor v112
                (fase 38): Trumpzilla, el monstruo en sprite (un atlas de diez
                emociones) que cambia de cara con su estado; la logica, igual.
                Motor v113: leer_modular lee los canales con chans() (en
                TouchDesigner es un metodo; con la lista fallaba con un CHOP).
                Motor v114, fase 11 v19: el nucleo, de 12 a 8 (Radionucleo): con 12 las
                especies se veian a la mitad de tamano desde el globo y su detalle no se
                leia. Mas hoja y mas fina (Densidadhoja 6 -> 10). El AGUA SE DESBORDA: una
                celda de mar que queda encerrada por tierra se llena poco a poco hasta el
                borde mas bajo y de ahi pasa a las hondonadas vecinas, cubriendo lo que haya.
                Motor v115: el agua de las zanjas del juego (fase 34) pasa a llamarse
                inundar_zanjas. Se llamaba inundar, como el agua que se desborda de la
                v101, y al fusionar las dos ramas la del juego tapaba a la otra: tick la
                llamaba en cada fotograma y fallaba sin partida (KeyError: 'juego').
                Motor v116 (fase 38 v2): Trumpzilla mas pequeno (Altosprite 0,8) y sin
                el tinte de noche: lo iluminan las luces de la piel (mat_sprite).
                Motor v117 (fase 39): la ESPECIE DEL MAL. El brote es una valla; si la
                alimenta el SEQ1 abre negocio, si el SEQ2 ocio, si crece rodeada por el
                mal se cierra (encierro). Su biblioteca (la gramatica de la ciudad, con
                la fila 6 de la paleta y cuatro fachadas: neon, torre de neon, muro y
                barracon), la obra que termina encendiendo el neon, los emblemas
                (sprites que flotan encima) y el demonio de cada cluster. Va en
                cualquier tema y no entra en la piel del publico.
                Motor v118 (fase 39 v2): con Oceano, el mal tiene su isla (llana) y sus
                edificios se apoyan en ella (el mar los tapaba y solo quedaban los
                emblemas); el coloso, a la escala del planeta; Trumpzilla solo anda por
                tierra (Montierra): no entra en el mar ni en las hondonadas inundadas.
                Motor v119 (sala v13): guion_demo, el guion de la demo GENoZilla de
                la sala virtual. Prepara cada capitulo (el mundo de cero, siembras,
                brotes, un monstruo ya grande, una zanja hecha, el fin de ronda) y
                pone la musica de la demo. Solo actua con Demo = genozilla en SALA;
                el juego no cambia.
                Motor v120 (fase 11 v21, fase 33 v4, fase 39 v3, comun v89): el OCEANO
                es la primera capa de todos los temas: con Oceano, en la ciudad y la
                industria las celdas vacias son mar y cada celda ocupada un muelle
                (isla llana de costa recta; las vecinas se unen) sobre el que se apoya
                lo construido (base_radius); el mar no sedimenta y el monstruo no lo
                cruza en ningun tema. Biblioteca nueva: tiendas (quiosco, mercadillo,
                colmado, bajos, galeria, bloque con bajos, mercado) y campos de futbol
                (potrero, campo, estadio) en la ciudad; la torre petrolifera, que si se
                sigue construyendo encima se convierte en refineria (RUTA_PETROLEO), y
                termicas de gas, de carbon y el ciclo combinado en la industria; la
                discoteca del mal, con focos que barren el cielo; neon en las
                construcciones finales del mal y sus yates en el mar; los demonios
                grandes, un 30 % mas pequenos. GENoZilla anda un tercio mas lento
                (Pasomonstruo 24, Pasogrande 12; v126: 32 y 16).
                Motor v121 (fase 11 v22): la MEZCLA DE ESPECIES. Tema = auto (de
                fabrica): el mundo empieza en naturaleza y, segun se construye
                terreno (construido, sobre Topeconstruido), la tabla mezcla_especies da
                la cuota de cada especie; la ciudad se funda junto al agua y crece por
                contagio, la industria nace en el borde de la ciudad. Cada celda guarda
                su especie (tema_c) y su familia de piezas (fam) hasta vaciarse del
                todo. Las piezas se cargan por familias (evoluciones completas de una
                linea) con una cola repartida entre fotogramas (Cargaporfotograma) y el
                Render TOP dibuja lo cargado. Con varias especies en el globo, la piel,
                el terreno, los rios, las carreteras, las vias y el trafico se calculan
                por especie sobre vistas del mundo (cada regla, dentro de su mancha);
                las conchas guardan la especie de cada celda. Con Tema fijo, como antes.
                Motor v122 (fase 33 v5): Trumpzilla hace la MITAD DE DANO. Danomonstruo
                (0,5) multiplica los escalones que devora por paso de juego
                (Ritmodevora x 0,5 = 1; Ritmogrande x 0,5 = 1,5: alterna 1 y 2, con un
                resto que se acumula). Sin publico, ganaba la partida entera. En la
                demo, el capitulo 2 lo hace aparecer con 2 ya comidos (llega a grande).
                Fase 11 v23: RESERVANATURALEZA (0,3): un 30 % de lo construido es
                siempre naturaleza (reservar_naturaleza: si la fila de mezcla_especies
                da menos, la ciudad y la industria se reparten el 70 %; la tabla de
                fabrica, 75 % 30/45/25 y 100 % 30/40/30). La GRUA POR PIEZAS
                (filas_grua): ciu_grua es solo el mastil; la pluma, el contrapeso, la
                cabina, el cable y el gancho, en ciu_foso a la escala de la celda (antes
                la pluma se estiraba con la altura: una lamina flotando en el aire).
                Motor v123 (fase 40): GODZILLA, el monstruo de la creacion: hace por
                el mundo lo que Trumpzilla por el mal. Con la sala vacia (Tvacia s;
                Godzillasala = siempre, tambien con gente) y mal en el globo, aparece,
                va a por la celda del mal mas prospera, la devora (mismo ritmo, dano y
                paso que Trumpzilla) y deja un brote de la creacion (occ 1, la especie
                del ultimo secuenciador). Nada (el mar no le para). Si los dos quedan
                en celdas contiguas, se acercan al borde y se dan manotazos Pasoslucha
                pasos (8); luego cada uno vuelve a la celda de la que venia, con una
                tregua de Tregua pasos (16) en que no se cruzan. Si llega gente, se va.
                Motor v124 (fase 10 v17): la camara de SUPERFICIE con los ajustes de la
                captura del 18 de noviembre: Camfov 45, Encuadre 0,85, Camsuave 3,
                Camaltura 1,7 y Camvel 0,6 (antes 89,5, 0,877, 3, 15 y 0,6).
                Motor v124, comun v92: LA LUZ DE LOS SEQ, TRANSPARENTE. La loseta de la
                celda es aditiva (un brillo que se suma, Luzcelda; Luzceldaopaca vuelve a
                la opaca) y casi apagada en reposo; la especie que pinta el SEQ se tine
                en todos los temas (uTinte del shader de la piel, Luzespecie; antes solo
                en la naturaleza), tambien los edificios. Sin geometria nueva.
                Motor v125, comun v93: SIN LOSETA DE LUZ en el centro de la celda: fuera
                cell_lights, la geometria luz_celda (i_luz_celda, mat_luz_celda) y
                Luzcelda y Luzceldaopaca. La nota se ve en la especie y en las conchas.
                Motor v126 (fase 33 v6): GENoZILLA MAS LENTO Y A SALTOS. Pasomonstruo 32
                (8 negras por celda) y Pasogrande 16 (4). pos_monstruo lo dibuja a saltos
                de media celda (destino_mon): en su celda hasta la mitad de need, a media
                celda desde la mitad, la siguiente al llegar; la logica no cambia (sigue
                en su celda hasta llegar: alli le cuentan la zanja, el pisoton, el cerco
                y el agua). Cada salto dura Tiemposalto s (0,15) con una curva suave y un
                bote de Botesalto (0,15) x su alto (bote_monstruo; la sombra del sprite
                se queda en el suelo). seguir_saltos los empieza al final de cada avance
                del juego. Saltosmonstruo apagado: el deslizamiento continuo de antes.
                La linea MONSTRUO, con el avance: paso 5/8 (avance_mon).
                Motor v127 (fase 11 v24): FUERA LA LOSA EN LA CUMBRE. El cluster
                planificado de 7 o mas celdas ya no lleva una losa recta sobre todas
                las torres (a la altura de la mas baja y de varias celdas de largo: en
                el globo curvo atravesaba las torres altas y flotaba en los extremos,
                una plataforma sin sentido). Ahora, la RED DE PASARELAS: cada torre del
                cluster se une a sus vecinas con una pasarela celeste corta, a 0,8 x la
                mas baja de las dos (_pasarela_celeste, la misma de 2-3 celdas).
                Motor v129 (comun v97): LOS BANCOS DE LA CORTA, TALUDES DE TIERRA. El
                anillo de cada banco (ciu_anillo) eran 8 cajas sueltas que, aplastadas
                por la escala de la instancia y con las normales suavizadas, parecian
                granos de cafe en corona. Ahora es un anillo continuo de 16 segmentos
                (talud_anillo): falda exterior, berma llana y cara interior en
                pendiente hasta el pie; las caras de un banco caen sobre la berma del
                siguiente (una ladera escalonada, unos 35 grados). Colores de tierra
                (COL_BANCO, antes mas rojizos). TouchDesigner lo dibuja con normales
                planas (MODELOS_FACETADOS: un Facet SOP en su COMP de modelos).
                Motor v130 (fase 16 v6): LOS RESTOS DE LOS CORTES, DISTINGUIBLES. Lo que
                ensenan los cortes de la ciudad y la industria eran losas grises y pardas
                parecidas (cimientos, sotanos, galeria, vagoneta, pozo). Ahora la ciudad
                ensena esqueletos de edificio (arq_portico: pilares y vigas de hormigon
                rotos con las armaduras al aire; en el fondo, arq_portico_caido) y
                esqueletos humanos en blanco hueso (arq_osario, arq_osario_suelo),
                alternos; la industria, restos de maquinaria en oxido (ind_engranajes:
                una rueda dentada, un pinon, el eje y la biela; ind_engranajes_suelo).
                En la pared no se estiran: van en fila, de 1 a 3 por cara, cada uno tan
                ancho como alto (PROPORCION_EXPUESTA). Donde hubo mal (la concha guarda sp:
                contenido = 'mal', en cualquier tema), signos de dolar dorados y calaveras
                de demonio rojas con cuernos, alternos (arq_dolar, arq_demonio y sus
                _suelo). La calle y la naturaleza, igual.
                cimiento_de (el registro de la tipologia) ya no decide la pieza.
                Motor v128 (fase 11 v25): LA MEZCLA, REESCRITA. La tabla de fabrica:
                hasta el 25 % de construido todo es naturaleza; desde ahi nacen la
                ciudad y la industria y, con el mundo construido entero, quedan
                40/35/25 (v139: 30/40/30). La cuota ya no va a saltos por tramos: cada fila es la
                mezcla de lo construido en su umbral y entre dos filas se interpolan
                las celdas de cada especie (cuota_en: lo que se construye se reparte a
                ritmo constante; del 25 al 100 %, 3 de cada 15 celdas nuevas son
                naturaleza, 7 ciudad y 5 industria; v139: 1, 8 y 6) sobre el pico de construido del
                mundo (W['mezcla']['pico']). La precarga mira la cuota a Precarga
                puntos por delante. TECHONATURALEZA (3): si las notas caen lejos de
                la ciudad, la naturaleza ya no se pasa de su cuota mas de 3 puntos
                (antes podia quedarse en un 50 % con el mundo lleno): pasado ese
                techo, la especie mas lejos de su cuota puede fundar otra mancha. La
                primera industria nace en el borde de la ciudad en cuanto puede (antes
                esperaba a que la ciudad llegara a su cuota). Un rio ya no nace en una
                celda de ciudad o de industria (rios: el relieve no se enmascara).
                Motor v131 (fase 40 v3): GODZILLA SOLO ANDA POR TIERRA, como Trumpzilla
                (en la v123 nadaba): con Oceano y Montierra no entra en el mar ni en
                las hondonadas inundadas, aparece en tierra (si todo lo vacio es mar,
                en una isla) y se retira de la lucha por tierra. Para los dos
                monstruos, las CARRETERAS Y VIAS que cruzan el agua son su puente
                entre tierras: una celda de mar por la que pasa una carretera de la
                ciudad o una via del tren de la industria (celdas_via; W['vias_ind'])
                cuenta como tierra.
                Motor v132 (fase 32 v2): LA MARCA DEL PUBLICO SIN JUEGO. Con Marcapublico
                (encendido), el anillo de cada persona de la sala sale tambien con
                Modojuego apagado (filas_marcas): la sala virtual lo ensena en todas sus
                demos, no solo en GENoZilla. Pocas filas (MARCA_SEGMENTOS por persona) y
                su Script CHOP solo se recocina cuando cambian.
                Motor v133 (sala v16): LA DEMO GENOZILLA SOBRE EL MUNDO DE FASE1. Cada
                capitulo ya no empieza en un mundo vacio: guion_demo recibe el mundo con
                el que entro la demo (base, la copia que guarda la sala) y lo pone en el
                sitio (_demo_mundo). Solo se tocan las celdas que el capitulo necesita
                libres (_demo_despejar: las de la gente de Construir, las vecinas del
                brote, la celda del monstruo del Cerco); las siembras solo suben lo que
                ya hay. Con zanjas (Cebo, Canal, Grito, Relampago), si la cara visible
                tiene menos de DEMO_CONCHAS conchas debajo, se entierran copias de la
                superficie por debajo de ella (_demo_conchas): el mundo se ve igual y
                la fila tiene por donde cavar. En el Cebo, el guion lleva al monstruo a
                la torre (en un mundo lleno habria cebos mejores). Fin de ronda cuenta el
                mundo de verdad (sin la siembra al azar del globo).
                Motor v145: UNA FAMILIA QUE YA NO EXISTE NO ROMPE LA MEZCLA. Al madurar
                (v143) la lista de familias disponibles se congela y se devolvia tal
                cual; si guardaba una que el catalogo ya no tiene (menos variantes
                cargadas que cuando se guardo el mundo: vegetacion:frio:2), cada nota que
                fundaba una celda paraba en un KeyError. Ahora disponibles_al_dia quita de
                la lista lo que no esta en familias(cfg), congelada o no, y
                familias_listas tampoco mira lo que no exista.
                Motor v144: EL MONSTRUO NO SUELTA LO QUE DEVORA. Cada Recalculo pasos el
                monstruo volvia a elegir presa (occ / (1 + coste)) tambien mientras comia:
                la celda que devoraba bajaba y, en un mundo denso, una vecina llena valia
                mas que lo que le quedaba (15 / 2 > 6), asi que la dejaba a medias. Picaba
                la capa de arriba de todo, crecia a forma grande y no vaciaba ninguna:
                sin brotes del mal (GENoZilla 2, Aparece, fallaba en el mundo de FASE1).
                Ahora quien devora una celda que aun puede comer la acaba (no_soltar):
                Trumpzilla, NefanyaMuto y Godzilla. El recalculo sigue (el cerco, la
                sombra de la cara oculta y la tregua mandan como antes).
                Motor v178 (comun v116, fase 22 v3, fase 33 v12, fase 40 v5, fase 45 v8,
                sala_comun v10): LA SALA EN LA PANTALLA. Con Mapeosala = pantalla (por
                defecto) el suelo es lo que se ve del planeta y no gira con el mundo: la
                pared de la pantalla arriba, la izquierda a la izquierda, y el suelo
                cubierto llena el disco del planeta hasta casi su borde, en perspectiva
                desde la camara de globo (lonlat_de_uv_pantalla, uv_de_lonlat_pantalla,
                vista_sala; cara_visible, la media esfera que mira a la camara). Con la
                camara y Salaalcance, el suelo es todo lo que ve el aparato colgado a
                Alturacamara (radar_huella). En el juego la camara recentra cuando el
                monstruo del mal llega a un borde del suelo (en_borde_sala, Recentraborde
                0,12; Recentraespera 0), lo persigue en latitud y longitud yendo con el
                planeta (sin quedarse atras por el giro) y, centrado, se queda quieta: la
                gente casi no cambia de sitio al acabar. Cada movimiento de un monstruo,
                16 pasos de juego (Pasomonstruo y Pasogrande 64); la Tregua, 32. Con
                Mapeosala = latlon, el mapeo de antes (Anchoangular, Latnorte, Latsur).
                La sala va con la camara de juego (dir_sala), no con la que sigue a la
                gente de una demo ni con Siguemal; en la demo GENoZilla no recentra. Las
                demos de la sala ponen Mapeosala = latlon (y GENoZilla, el paso de antes:
                32 y 16) mientras duran: sus coreografias estan medidas para el.
                Las autopruebas (run_test) fijan la vista de la sala en la de siempre
                (vista_fija): la cara visible ya no depende del giro del fotograma.
                Motor v168 (fase 32 v4, fase 41 v3): EL MAL SE HEREDA Y NEFANYAMUTO SALE
                CON EL MAL. Al enterrar en modo juego, el mal deja Herenciamal (ahora 0,5;
                antes 0, D9) de su ocupacion y, como poco, 1 en cada celda del mal: un
                mundo poblado de mal deja mal en la capa siguiente, en los mismos sitios
                (Herenciamal 0: no se hereda). NefanyaMuto sale con Trumpzilla en el
                planeta y el mal en Umbralnefa (ahora 0,15) de la cara visible
                (mal_visible, nefa_puede_salir); antes pedia lo construido por el publico
                al 50 %, que con Trumpzilla devorando casi nunca llegaba, y el Godzilla
                azul, que sale con el, tampoco. Un proyecto con los valores de antes
                (Herenciamal 0, Umbralnefa 0,5) pasa a los nuevos una vez (renew_default).
                Motor v167 (comun v111, fase 45 v7): EN EL JUEGO, LA CAMARA RECENTRA AL
                MONSTRUO DEL MAL. Con Modojuego y Recentra (pagina Camara, encendido) la
                camara ya no lo persigue sin parar: esta quieta (el planeta gira debajo) y,
                si el monstruo se pierde en la cara oscura (mas de Recentraang, 70, grados
                de longitud del centro durante Recentraespera, 1,5 s), gira alrededor del
                eje hasta tenerlo a menos de Recentracentro (5) grados, como mucho a
                Recentravel (45) grados/s, y se vuelve a quedar quieta alli. La sala va con
                ella: Loncentral suma lo girado, asi que el publico pisa la cara que se ve.
                En una ronda nueva o al salir del juego vuelve despacio a CAM_DIR. El foco
                de una demo manda (el recentrado se congela). Fuera del juego, todo como
                antes (Siguemal incluido). recentra_paso, _dir_recentra; la leyenda dice
                RECENTRA. Requerimiento: docs/REQUERIMIENTO_CAMARA_RECENTRA.md.
                Motor v165 (fase 43 v13, proyector v2): EL MARCADOR RENOMBRADO. Los
                equipos se llaman SPROUTS OF LIFE (antes NATURAL EVOLUTION) y EVIL
                OUTBREAKS (antes OUTBREAKS OF EVIL); el marcador, un cuarto mas pequeno
                y con los equipos uno debajo del otro, va en su propia capa para que la
                mascara del proyector no lo corte.
                Motor v164 (radar_camara.py): EL RADAR DE LA CAMARA. Para ver si la camara
                cenital (Kinect v2 o Femto) llega: radar_imagen dibuja el suelo cubierto
                desde el techo (alturas, casillas, densidad, lo que el aparato alcanza a
                Alturacamara, rayado lo que no, y un anillo por cabeza) y radar_diagnostico
                dice en que paso se pierde (Fuente, si la ha tomado la sala virtual por el
                enlace o la demo, el aparato, el suelo vacio, las alturas, el alcance, las
                personas y el micro, y si lo oye de la sala).
                Motor v163 (comun v110): LA CAMARA PERSIGUE AL MONSTRUO DEL MAL. Desde que
                aparece hasta que muere, la camara de globo gira alrededor del planeta para
                tenerlo delante (celdas_monstruo_mal, foco_objetivo), con la suavidad del foco de la
                sala (FOCO_SUAVE) y como mucho Siguemalmax (90) grados. El giro del planeta no
                cambia. Siguemal (pagina Camara, encendido) la apaga; el foco de una demo de la
                sala manda sobre ella.
                Motor v162: LA EXCAVACION Y SU AGUA, IGUAL PARA LA EROSION Y LAS FILAS. Una
                excavacion (un corte de la erosion, una escision de una fila o una zanja del
                juego) topa con el agua si linda con agua (la del terreno, la de una zanja, un
                rio, un lago o el mar abierto) o si se queda sin sustratos (llega al nucleo).
                El agua sube poco a poco hasta cubrirla entera (el borde: la vecina mas baja
                por encima) y pasa a las excavaciones vecinas mas bajas. Si se construye
                encima, se seca. Con o sin Oceano (inundar, inundar_zanjas).
                Motor v161 (sala_comun v4): CEBO Y ZANJA TRAMPA EMPIEZA YA. Al empezar el
                capitulo, el guion entierra una concha completa mas (_demo_enterrar, sumada a
                las que haya). Una fila cava como mucho ZANJA_MAX (3) conchas; si hay menos de
                las que quiere, llega al nucleo y aflora el agua (J['nucleo'], inundar_zanjas),
                aunque no hubiera ninguna; con 3 o mas, la zanja es seca (tierra debajo). Una zanja
                con agua es una trampa: el monstruo puede entrar y se ahoga en el acto (el
                agua fuera de una zanja sigue siendo muro; Godzilla no entra). En ese
                capitulo, el monstruo ahogado vuelve a los CEBO_PASOS (16) pasos en otra celda.
                Motor v160 (comun v109): EL ANTIALIASING, UN MENU. Antialias (pagina Vista,
                Render y rendimiento; 4x por defecto): la fase 11 ya no fuerza 16x, que en
                TouchDesigner subia el render de ~44 a ~65 ms de GPU (de 19 a 14 fps).
                Cambiarlo lo pone en el render al momento (on_value).
                Motor v159 (fase 44 v5, contrato v4): EL MICROFONO DE LA SALA, EN BANDAS. La
                sala virtual ya no manda su audio por Touch (el Touch In costaba 50 ms por
                fotograma, incluso con la sala cerrada): manda las 16 bandas de cada bloque por
                OSC y enlace_sala las pasa a mic_oido (mic_bandas: el flujo, el onset y la
                erosion, como mic_bloque sin la FFT). Mientras, Chopmic = MIC_SALA y mic_flujo
                no lee nada.
                Motor v158 (fase 23 v4): LA TABLA DMX DE FABRICA, AL RIDER: tres focos de bano
                (bano1-3, canales 1 a 12) y el estroboscopio en el 17. DMX_DEFECTO_V157 es la
                de antes (cuatro focos, 1 a 16), para que la fase 23 la reconozca y la cambie.
                Motor v157: MIC_IN PARADO SI EL MICROFONO ES OTRO CHOP. mic_flujo tiene mic_in
                (Audio Device In) de entrada y al recocerlo cada fotograma lo cocinaba tambien,
                aunque Fuentemic = chop (la sala virtual): en TouchDesigner, 60 ms de media por
                fotograma (mic_in hasta 117 ms) con la demo llena. Ahora mic_tick lo deja
                inactivo con Fuentemic = chop y lo vuelve a encender con microfono.
                Motor v156 (fase 43 v12): UN SOLO ATLAS PARA EL MARCADOR. En TouchDesigner el
                GLSL TOP del marcador se quedaba con tres de los cuatro atlas (v9 y v10); ahora lee
                de uno (sprites/marcador_atlas.png, los cuatro en 2 x 2) y 'b0a'... es el
                numero del monstruo en el (MARCADOR_MON). En main fue la v154 (fase 43 v11),
                hecha a la vez que la sala separada (v154 y v155 de aqui). Y el tope del coste
                de la mezcla en su autoprueba, de 0,2 a 1 ms: en TouchDesigner daba 0,69 ms y
                paraba recargar_todo en la fase 11 (un arreglo del 21 de noviembre que no llego
                a main).
                Motor v155 (fase 45): LAS DEMOS DE LA SALA LAS JUEGA FASE1. demo_genozilla()
                mira Demosala de FASE1 (su demo_sala, fase 45), no la Demo de /project1/SALA:
                el motor ya no busca la sala por su ruta. La leyenda, con la linea DEMO de
                demo_sala desde el nivel 45 (motor v154: la linea SALA del enlace, fase 44).
                Motor v153 (fase 43 v9): CADA MONSTRUO CON SU ATLAS, POR NOMBRE. El shader
                del marcador elegia el dibujo por el numero de entrada (0 trumpzilla, 1
                nefanyamuto, 2 godzilla, 3 el azul); en TouchDesigner las entradas
                quedaban en otro orden y salian el azul en el rojo y sin Trumpzilla.
                Ahora 'b0a'... da la entrada de marcador_monstruos que tiene el atlas de
                ese monstruo, buscandolo por su nombre (-1 si no esta enchufado).
                Motor v152 (fase 43 v8): EL MARCADOR EN UNA LINEA. Solo salen los monstruos
                que estan en el planeta, en el orden de su bando (Godzilla verde y luego
                el azul; Trumpzilla y luego NefanyaMuto): marcador 'b0' 'b1' 'e0' 'e1'.
                Motor v151 (fase 43 v6): CASILLAS FIJAS EN EL MARCADOR (hasta la v152). Cada monstruo tiene
                la suya (NATURAL EVOLUTION: Godzilla y el azul; OUTBREAKS OF EVIL:
                Trumpzilla y NefanyaMuto): en accion, con su cara y su animacion; fuera
                del planeta, en gris y quieto (marcador: 'b0' 'b1' 'e0' 'e1' + 'v', 1 en pie).
                Motor v151 (fase 42 v2): EL GODZILLA AZUL SALE CON NEFANYAMUTO. Ya no
                espera a que Trumpzilla y NefanyaMuto esten a la vez: aparece cuando
                NefanyaMuto esta en pie (su rival) y se va cuando NefanyaMuto se ahoga
                o desaparece (nefa_en_pie).
                Motor v150 (fase 43 v4): EL MARCADOR POR BANDOS. Arriba a la izquierda,
                NATURAL EVOLUTION (las celdas del publico y los monstruos del bien en
                accion) y, debajo, OUTBREAKS OF EVIL (las celdas del mal y los suyos);
                arriba a la derecha, el reloj. marcador(): 'b0'/'b1' y 'e0'/'e1' + a c g.
                Motor v149 (fase 43 v3): EL MARCADOR. Con Marcador (encendido), en modo
                juego, encima del mundo: arriba a la izquierda las celdas construidas
                (del publico) y las del mal; a su lado un recuadro con los monstruos en
                pie en cada momento, cada uno con la cara y la animacion de su sprite
                del mundo (marcador_gz: atlas, cara y animacion por casilla); arriba a
                la derecha la ronda y su reloj (rojo en los 5 s finales).
                Motor v148 (fase 43 v2): LO HEREDADO CUENTA EN EL REPARTO. Hasta ahora, al
                enterrar, cada celda heredada quedaba NEUTRA (sin especie hasta su primera
                nota) y el pico de la mezcla volvia a 0: el mundo nuevo empezaba en el
                primer tramo (100 % naturaleza) aunque el globo estuviera medio lleno, y ni
                el construido ni el globo N/C/I de la leyenda contaban lo heredado. Con
                Herenciareparto (encendido) la celda heredada conserva su especie y su
                familia, cuenta en el construido y en el globo, y el pico del mundo nuevo
                empieza en el construido heredado (su tramo y su cuota). Apagado, como antes.
                Motor v147 (fase 43): LA RONDA GENOZILLA. Con Rondagenozilla (encendido)
                la ronda ya no empieza al encender Modojuego: empieza cuando aparece el
                primer monstruo (cualquiera) o cuando el mundo colapsa (un fin de ciclo o
                el colapso de la fase 23, que en modo juego vuelven a contar). Dura
                Duracionronda (6 min). Si el mundo colapsa a mitad, se entierra, la
                ronda cuenta y empieza otra de 6 min; la PARTIDA acaba cuando una ronda
                llega a sus 6 min (Rondas ya no cuenta): gana quien domina el globo al
                final. Titulos en el centro del mundo (titulo_juego): «3, 2, 1» y
                «GENoZilla Begins!!!» al empezar; los 5 s del final, estroboscopio y
                cuenta atras «5, 4, 3, 2, 1» y «Stratos x GENoZilla Ends!!!».
                Motor v146 (fase 42): EL GODZILLA AZUL, el segundo monstruo del bien.
                Con Trumpzilla y NefanyaMuto a la vez el mal hacia mucho dano: solo
                mientras los dos estan en pie sale otro Godzilla (azul cobalto, placas
                de hielo cian) que devora el mal y crea como el verde, y lucha con
                NefanyaMuto (el verde sigue con Trumpzilla). Si queda uno solo, se va.
                Motor v143 (fase 32 v3): LA PARTIDA LIBRE, PARA PRUEBAS. Con Partidalibre
                la partida no tiene reloj ni rondas: el mundo sigue combatiendo hasta
                que gana un bando (victoria_libre). El mal gana cuando tiene Dominio de
                las celdas ocupadas del globo (1: todas, el publico exterminado); el
                bien (el publico), cuando tiene Dominio de
                ellas, el mal ya ha entrado en juego y no queda monstruo del mal en pie
                (Trumpzilla y NefanyaMuto esperando o muertos). Al ganar: recuento,
                entierro como un fin de ronda y espera (Nuevapartida). El guion de
                GENoZilla fuerza su fin de ronda con fin_ya (antes movia t0).
                Motor v142 (fase 41): NEFANYAMUTO, el segundo monstruo del mal (un MUTO con
                la cabeza de NefanyaMuto). Aparece con la cara visible construida al 50 %
                (Umbralnefa) y siembra el mal como Trumpzilla, por su cuenta. Si se
                juntan, bailan Tiemposbaile tiempos (8), uno de los dos lanza su golpe
                especial (Trumpzilla absorbe para el mal las construcciones a dos celdas;
                NefanyaMuto enciende su anillo y abre una zanja de cinco celdas hacia
                Trumpzilla, tres conchas en lo mas hondo), se giran y se van por caminos
                contrarios. Doce caras (las diez y despiste y pasmado).
                Motor v141 (sala v21): EL GUION DE GENOZILLA, SOBRE EL MUNDO VIVO. Con
                vivo (la sala lo pide siempre), guion_demo('inicio') no toca el mundo de
                FASE1: ni lo cambia por la copia de la entrada (_demo_mundo), ni lo vacia
                (_demo_vaciar), ni entierra conchas de golpe (_demo_conchas), ni despeja
                celdas, ni llena el globo en el Fin de ronda (solo suelta las zanjas fijadas
                de la partida de antes: cada capitulo empieza la suya). Solo pone lo del capitulo
                encima (siembras, brote, monstruo, el canal): el planeta sigue su ciclo y su
                giro. Lo que el capitulo necesita y el mundo aun no tiene (conchas que
                cavar) lo mira la sala (losetas_bajo) y espera a que el mundo evolucione.
                Motor v140 (sala v18): LA CAMARA SIGUE A LAS CELDAS. En las demos de la
                sala, la sala dice cada fotograma a que celdas mirar (foco_camara: donde se
                para la gente, la fila, el monstruo...) y la camara de globo gira alrededor
                del planeta hacia ellas, a la MISMA distancia (no cambia de altura ni de
                encuadre), suavizada (FOCO_SUAVE) y como mucho FOCO_MAX grados lejos de la
                direccion de siempre. Sin noticias de la sala en FOCO_VIVE s, vuelve sola.
                El mapeo de la sala (Loncentral) sigue al giro, no a la camara.
                Motor v139: la mitad de los bosques (por celda) crece a un 60 % (BOSQUE_BAJO);
                rascacielos y termicas, un 25 % mas altos (GRANDES, techo_edificio con k); la
                mezcla final de un mundo evolucionado, 30/40/30 naturaleza/ciudad/industria.
                Motor v138: LAS PROPORCIONES DEL GLOBO. El nucleo, de 8 a 10 (Radionucleo):
                mas diametro frente al relieve. Los edificios (ciudad, industria y brotes
                del mal) suben: Alturaplanta 0,08 -> 0,12, y su tope pasa de 2,1 a 1,7 x
                el limite (H_TOPE) con una rodilla suave (techo_edificio: hasta el 60 % el
                alto es el suyo; de ahi se comprime sin llegar al tope, ya no un corte seco).
                Orden de alturas: vegetacion (~1 x el limite) < edificios (hasta 1,7) <
                montanas y cordilleras (1 + Alturamonte = 2).
                Alturafactor 3,75 -> 4,25 (limite 1,875 -> 2,125): las especies, un 13 % mas altas.
                Motor v137: LOS MONSTRUOS, A LA LUZ. Trumpzilla y Godzilla se quedan en la
                cara visible todo lo posible: entre las presas (o el mal) alcanzables
                prefieren las de la cara visible, y pisar la cara oculta cuesta
                MON_SOMBRA. En cuanto se quedan en la oscuridad, caminan en el sentido
                del giro (un paso contra el giro cuesta MON_CONTRA veces mas) hacia una
                celda de la cara visible donde haya sonado un secuenciador (terr: hasta
                MON_PULSO compases atras; la mas cercana, y a igualdad la mas reciente);
                sin pulsos, hacia la celda visible mas cercana. Al pisar la luz, recalculan
                el objetivo de siempre. Cfg 'mon_luz' (1 de fabrica; sin parametro) lo apaga.
                Motor v136: LAS GEOMETRIAS SIN INSTANCIAS NO SE DIBUJAN. Cada geometria
                mod_* dibujaba su fila de relleno aunque el modelo no estuviera en el
                mundo: cientos de dibujados y de preparaciones en el render (15-20 ms
                por fotograma en el Performance Monitor). Al recocer el Script CHOP de
                un modelo, geo_dibujar apaga o enciende la bandera render de su
                geometria segun tenga filas; solo escribe cuando cambia.
                Motor v135 (sala v17): EL PISOTON DE LA DEMO, CON TRES CABEZAS. El
                capitulo 8 de GENoZilla busca para el monstruo, cerca de (6, 4), una celda
                que miren tres casillas o mas (DEMO_PISON): la sala pone un visitante en
                cada una (sitio_pison). Antes, dos compartian casilla a 0,37 m, junto a
                Separacioncabezas (0,35): en TouchDesigner sus cabezas se fundian en una
                y el pisoton no llegaba a tres (acum 12 -> 12).
                Motor v134 (comun v98, fase 11 v26): TABLAS_RELEER. Al relanzar la fase
                11 sobre un proyecto de antes, el motor seguia con el catalogo y la tabla
                de la mezcla viejos todo ese fotograma (los relee cada 30): la leyenda
                daba las cuotas de antes y bocetos_al_dia dejaba mod_arq_sotano en SEQ2
                cuando ya era de los dos (FALLO en el diagnostico de los bocetos).
                Motor v143 (fase 11 v27): LA MEZCLA, TERCERA VERSION (encargo del 24 de
                noviembre). TABLA POR TRAMOS: cada fila de mezcla_especies vale desde su
                umbral hasta el siguiente (0 % 100/0/0, 25 % 60/40/0, 50 % 40/30/30, 75 %
                20/40/40); ya no se interpola. MADUREZ: la primera vez que el construido
                llega a Madurezmezcla (95; Umbralmadurez ya era la madurez del ciclo) el
                mundo madura hasta el entierro: sin cuotas, contagio ni fundacion; cada
                celda que se funda sortea su especie (especie_sorteo, _hash01_mezclado del
                ciclo, la celda y sus fundaciones fund_c) con la fila del construido actual,
                y las familias disponibles quedan congeladas. SUELO FIRME (Suelofirme):
                ciudad e industria solo se fundan donde en este mundo crecio naturaleza
                (huella_nat) o queda una concha con algo construido en la celda
                (tiene_concha), nunca en el agua visible (rio, lago o zanja; agua_visible,
                la del ultimo dibujo); si les toca una celda sin el, naturaleza (por
                contagio, fundacion, paciencia, sorteo o desborde: los satelites tambien).
                La paciencia solo cuenta celdas con suelo firme. Fuera Reservanaturaleza y
                Techonaturaleza. Leyenda: MEZCLA crec ... suelo 48% / MEZCLA madurez ...
                sorteo 20/40/40 ... agua 5.
                Motor v179 (fase 38 v6): LOS SONIDOS DE TRUMPZILLA SUENAN SIEMPRE. En
                TouchDesigner Trumpzilla no sonaba nunca: Carpetasontrump estaba en modo
                expresion con la ruta escrita tal cual (C:\\Users\\...\\sonidos\\trump),
                que no es Python; eval() fallaba y sonar_trump hacia return None sin
                avisar (debajo quedaba el valor de la v4, D:/Docs/..., que no existe). Ahora
                carpeta_trump_par da las candidatas en orden (lo que da eval(), la
                expresion tomada como ruta, el valor constante y SON_TRUMP_DEFECTO,
                sonidos/trump); sonar_trump suena con la primera que tenga mp3
                (sonidos_de_par) y avisa una vez si eval() falla o si suena otra carpeta.
                La fase 38 v6, en cada ejecucion, deja Carpetasontrump en modo constante
                con la primera candidata con mp3 (sonidos/trump si es la del proyecto).
                _say acepta cuantas veces avisa (veces, 8 por defecto).
                Motor v180 (comun v117, fase 38 v7): DELAY Y REVERB EN LOS SONIDOS DE
                TRUMPZILLA. son_trump -> son_trump_fx (Script CHOP en Time Slice, sus
                callbacks solo llaman a son_fx_cook) -> son_trump_out. v = x + Delaytrump
                * delay(x) (d[n] = x[n] + Feedbackdelay * d[n-D], D = Tiempodelay s; la
                linea, 1,5 s + 258 muestras), luego y = v + Reverbtrump * reverb(v): una
                Freeverb reducida por canal (4 peines de 1116, 1188, 1277 y 1356 muestras a
                44,1 kHz, g = 0,7 + 0,28 Salareverb, amortiguado FIR 0,7 y[n-D] + 0,3
                y[n-D-1], entrada x 0,09; 2 pasa todo de 556 y 441, g 0,5; el derecho, 23
                muestras mas). Cada bloque va en trozos de SON_FX_TROZO (256) muestras como
                mucho, menos que el retardo mas corto, y cada filtro realimentado se
                calcula con numpy sin bucle por muestra (son_fx_bloque; el estado en
                _SON_FX, que se rehace si cambian los canales o el rate). Con las dos
                mezclas a 0, la entrada tal cual y sin colas.
                Motor v181 (comun v118, fase22 v6, fase10 v19, radar_camara v2, proyector
                v10, kinect_segura.py): QUE LA KINECT NO DEJE DE VER AL PUBLICO SIN QUE NADIE
                SE ENTERE (docs/REQUERIMIENTO_KINECT_SEGURA.md). El 16 de diciembre de 2026
                el publico dejo de verse en la sala: Sensor habia vuelto a su defecto (femto)
                con la Kinect v2 en el techo, en la misma sesion en que se aplico
                perfil_maximo.py; un parametro en su defecto no deja rastro en el .toe.
                La causa mas probable (comun v118, R1): Prueba.a_fabrica pone en su defecto
                todos los parametros constantes de FASE1 y guardaba los OBJETOS Par;
                devolver_pars les escribia al acabar con un except: pass. Si durante la
                prueba el parametro se destruye y se crea otra vez (mover_par, las paginas
                por temas, que pasan cada parametro a su tema destruyendolo y creandolo con
                su valor de ese momento: el defecto), el Par guardado esta muerto, la
                escritura falla en silencio y el parametro se queda en el defecto. Ahora
                devolver_pars y devolver_sala devuelven POR NOMBRE (devolver_par: getattr en
                el momento) y, si uno no se puede devolver, una linea FALLO con el valor que
                tenia y el que tiene. El simulador no lo reproducia con los scripts de hoy
                (ninguno mueve Sensor a mitad de una prueba); la fase 22 v6 lo prueba
                moviendolo a proposito; el simulador, como TouchDesigner, da error al
                escribir en el Par de un parametro quitado. Las autopruebas guardan
                sala_config.json en la carpeta temporal (no pisan la sala de verdad).
                Del mismo tipo, y confirmado: guardar_sala guardaba el valor evaluado de
                Loncentral (fase 33, PARS33) y devolver_sala lo escribia con .val, que la
                deja en modo constante: desde entonces la sala no seguia al giro. Ahora se
                guarda su expresion (ExprGuardada) y se le devuelve; la fase 22 v6 se la
                pone otra vez si la perdio. Durante cada autoprueba Loncentral se queda
                quieta en su valor (a_fabrica): con la expresion viva el recentrado del
                juego movia la sala a mitad de las partidas de prueba (fase 42).
                La sala a salvo (R2): sala_config_guardar / _leer / _diferencias / _lineas /
                _restaurar; sala_config.json junto al .toe (SALA_CONFIG_PARS y las esquinas
                de cornerpin1, sus parametros extract* y pin*). Guardarsala, y tambien
                Capturarfondo, lo guardan; Restaurarsala lo devuelve; print_report (comun
                v118) dice al relanzar cualquier fase lo que FASE1 tiene distinto
                ('..  Sensor: femto, la sala guardada dice kinect'), una vez por fotograma
                (recargar_todo: una vez). Fuente no se guarda ni se compara mientras la
                tienen la sala virtual o la demo (_sala_virtual_manda).
                El aviso de la camara (R3): sala_tick llama a aviso_camara_tick con
                camara_falla (sin aparato, sin suelo vacio, alturas sin imagen o todo a 0;
                nada con Fuente simulada, la sala virtual o Demosala). Tras Avisocamara s (5)
                imprime 'CAMARA  !! ...' una vez por cambio y 'CAMARA  OK  sin aviso: ...' al
                recuperarse; aviso_camara() / aviso_camara_texto() lo dan a la franja roja
                aviso_cam (comun aviso_camara_al_dia: modo -> aviso_si -> salida, fuera de lo
                que toma el proyector; la fase 10 v19 la vuelve a enchufar al rehacer modo).
                Kinectsegura (y kinect_segura.py): kinect_segura() pone Publicosala apagado,
                Demosala vacia, Sensor kinect, Fuente camara, Salaalcance, Marcajugador,
                Marcapublico y Radarcamara (los que haya), las alturas a 0,6 y 2,5 m solo si
                estan fuera de lo razonable, y kinect1 como lo deja la fase 22;
                kinect_segura_informe, a los 3 s, el radar y, si sale bien, guarda la sala.
                Los textos del radar dicen 'pagina Sala, Camara cenital' (no Fase22, que ya
                no existe desde la comun v104). (Parte de la fase22 v4, con Mapeosala,
                Salaalcance y Alturacamara, y del proyector v9, con Mascarahasta.)
```
