"""
COLUMNAS Y DICCIONARIOS 

-> Columnas utilizadas para los encabezados de los df
-> Diccionarios utilizados para el renombre columnas para el pareo
-> Diccionarios utilizados para mantener el formato de nombres de la base de datos
"""
MARCAS_RELES = {
    'SCHWEITZER'           : ['SEL', 'SCHWEITZER'],
    'SIEMENS'              : ['SIEMENS', 'SIEMENES'],
    'GE'                   : ['GE', 'G.E.', 'GENERAL ELECTRIC'],
    'WHESTINGHOUSE'        : ['WEST.'],
    'TEAM ARTECHE'         : ['TEAM ARTECHE', 'TEAMARTECHE']
}

NOMBRE_SUBESTACIONES = {
    'Zoológico'            : ['ZOOLOGICO'],
    'Feria Exposición'     : ['FERIA', 'FERIA EXP', 'FERIA EXPOSICION'],
    'El Trompillo'         : ['TROMPILLO'], 
    'Villa 1º de Mayo'     : ['VILLA 1ro DE MAYO', 'Villa Primero de Mayo'],
    'Nueva Jerusalem'      : ['NUEVA JERUSALEN'],
    'Urubó'                : ['URUBO 115 kV', 'URUBO'], 
    'Aguaí'                : ['AGUAI'],
    'Tarija'               : ['Tarija 24.9 kV', 'Tarija 24.9 Kv', 'Tarija 115 kV', 'Tarija 230 kV'],
    'La Tablada'           : ['La Tablada 115 kV', 'La Tablada 24,9 kV'],
    'Villa Abaroa'         : ['Villa Abaroa 115 kV', 'Villa Abaroa 24,9 kV', 'Villa Abaroa 6,6 kV'],
    'Villamontes'          : ['Villa Montes 69 kV'],
    'Caiza'                : ['Caiza 69 kV'],
    'Killpani'             : ['KILPANI'],
    'Sud (ORURO)'          : ['Sud'],
    'Pagador'              : ['Pagador 115 kV', 'Pagador 230 kV'],
    'San Ignacio de Moxos' : ['San Ignacio de M.'],
    'Laguna'               : ['Laguna 69 kV', 'Laguna 10,5 kV'],
    'Padilla'              : ['Padilla 115 kV'], 
    'Sucre'                : ['SUCRE (ISA BOLIVIA)', 'Sucre 115 kV'],
    'Warnes'               : ['Warnes 24,9 kV'],
    'San José'             : ['SAN JOSÉ 1', ' SAN JOSÉ 2', 'San Jose', 'San José', 'SAN JOSE'],
    'Tap Colquiri'         : ['Colquiri 69 kV', 'Colquiri 10 kV'],
    'ECEBOL Oruro'         : ['ECEBOL'],
    'ECEBOL Potosí'        : ['ECEBOL Potosí'],
    'Tap Este'             : ['Este'],
    'Tap Norte'            : ['Norte'],
    'Las Lomas'            : ['Las Lomas 230 kV'],
    'Potosí'               : ['Potosi', 'Potosí 115 kV'],
    'San Bartolomé'        : ['San Bartolome'],
    'Avenida Arce'         : ['Av. Arce'],
    'Viacha (SOBOCE)'      : ['SOBOCE'],
    'Achachicala'          : ['Planta Achachicala'],
    'Yacimientos'          : ['YPFB'],
    'Caranavi'             : ['Caranavi 115 kV'],
    'Yucumo'               : ['Yucumo 115 kV'],
    'San Borja'            : ['San Borja 115 kV'],
    'San Ignacio de Moxos' : ['San Ignacio de Moxos 115 kV', 'San Ignacio de M. 115 kV'],
    'Trinidad'             : ['Trinidad 115 kV'],
    'Punutuma'             : ['Punutuma 230 kV', 'Punutuma 115 kV'],
    'Las Carreras'         : ['Las Carreras  230 kV', 'Las Carreras 230 kV'],
    'San Buenaventura'     : ['San Buenaventura 115 kV'],
    'Monteagudo'           : ['Monteagudo 115 kV'],
    'Camiri'               : ['Camiri 115 kV'],
    'Solar Uyuni'          : ['Planta Solar'],
    'Litio'                : ['Litio 230/115 kV', 'Litio 230 kV', 'Salar 115 kV'],
    'Salar'                : ['Salar 115/24,9 kV'],
    'Angostura'            : ['Angostura 115 kV'],
    'Santiváñez 2'         : ['Santivañez II', 'Santivañez II (Barra ETR)'], 
    'Santivañez'           : ['Santivañez (Barra ENDE)', 'Santivañez (Barra ISA)', 'SANTIVAÑEZ', 'Santivañez 230 kV'],
    'Bélgica'              : ['La Bélgica 230 kV', 'La Bélgica'],
    'Los Troncos'          : ['Los Troncos 230 kV'], 
    'Mazocruz'             : ['Mazocruz 230 kV'], 
    'Contorno Bajo'        : ['Contorno Bajo 230 kV'],
    'Entre Ríos II'        : ['Entre Ríos 2'],
    'Entre Ríos I'         : ['Entre Ríos 1'],
    'Vinto'                : ['Vinto 230 kV'],
    'Brechas'              : ['Las Brechas 230 kV'],
    'El Dorado'            : ['El Dorado 230 kV'], 
    'Guarayos'             : ['Guarayos 230 kV'],
    'Paraiso'              : ['Paraíso 230 kV', 'Paraíso 115 kV'],
    'Angostura'            : ['Angostura 115 kV'],
    'Bermejo'              : ['Bermejo 115 kV'],
    'Yaguacua'             : ['Yaguacua 132 kV'],
    'Atocha'               : ['Atocha 115 kV']
    } 

AGENTES = {
    'AGUAÍ ENERGÍA S.A.'                                : ['AGUAI ENERGIA S.A.'],
    'Compañía Eléctrica Sucre S.A.'                     : ['CESSA'],
    'Chaco Energías S.A.'                               : ['CHE S.A.'],
    'Empresa Metalúrgica Vinto'                         : ['EMV'],
    'Coboce Ltda.'                                      : ['COBOCE'],
    'Empresa Eléctrica ENDE Corani S.A.'                : ['ENDE CORANI', 'ENDE CORANI S.A.'],
    'EMPRESA ELÉCTRICA ENDE GUARACACHI S.A'             : ['ENDE GUARACACHI'],
    'Distribuidora de Electricidad ENDE DEORURO S.A.'   : ['DEORURO', 
                                                            'ENDE DEORURO'],
    'ENDE Valle Hermoso S.A.'                           : ['EVH'],
    'Empresa Río Eléctrico S.A.'                        : ['ERESA'],
    'Guabirá Energía S.A.'                              : ['GBE'],
    'Hidroeléctrica Boliviana S.A.'                     : ['HIDROELECTRICA  BOLIVIANA  S.A.',
                                                            'HIDROELECTRICA  BOLIVIANA S.A. '],
    'Interconexión Electrica ISA Bolivia S.A.'          : ['ISA'],
    'Sociedad Industrial Energética y Comercial Andina S.A.' : ['SYNERGIA'],
    'San Cristóbal TESA'                                : ['SAN CRISTOBAL TESA'],
    'Empresa Nacional de Electricidad'                  : ['ENDE'],
    'Servicios Électricos de Tarija'                    : ['SETAR'],
    'Distribuidora de Electricidad de La Paz S.A.'      : ['DELAPAZ'],
    'Empresa de Luz y Fuerza Électrica Cochabamba S.A.' : ['ELFEC'],
    'Cooperativa Rural de Elictrificacion Ltda.'        : ['CRE', 'CRE R.L.'],
    'Import Export Las Lomas Ltda.'                     : ['LAS LOMAS'],
    'Empresa de Distribución de Enérgia Eléctrica Santa cruz S.A.' : ['EMDEECRUZ'],
    'Empresa Nacional de Electricidad Andina S.A.'      : ['ENDE Andina'],
    'DISTRIBUIDORA DE ELECTRICIDAD ENDE DELBENI S.A.M.' : ['ENDE DELBENI SAM'],
    'ENDE Valle Hermoso S.A.'                           : ['ENDE VALLE HERMOSO'],
    'Servicios Eléctricos Potosí S.A.'                  : ['SEPSA'],
    'ENDE TRANSMISION S. A.'                            : ['ENDE TRANSMISION S. A.', 'ENDE TRANSMISION S.A.']
}


MODELOS_RELES = {
    'REG 630'              : ['REG630'],
    'REG 650'              : ['REG650'],
    'RET 615'              : ['RET615'],
    'SPAU 330C'            : ['SPAU330C'],
    'REF 615'              : ['REF615'],
    'ASPAUD 140C'          : ['ASPAUD140C'],
    'SPAJ 140C'            : ['SPAJ140C'],
    'REL 670'              : ['REL670'],
    'REC 670'              : ['REC670'],
    'SYNCHROTAC 4'         : ['SYNCHROTAC4'],
    'SYN 5201'             : ['SYN5201'],
    'SYN 5100'             : ['SYN5100'],
    'SPAJ 160C'            : ['SPAJ160C'],
    'REB 670'              : ['REB670'],
    'SACE PR332'           : ['SACEPR332'],
    'RED 670'              : ['RED670'],
    'REF 620'              : ['REF620'],
    'RET 650'              : ['RET650'],
    'REL 531'              : ['REL531'],
    'RET 670'              : ['RET670'],
    'SPAJ 111C'            : ['SPAJ111C'],
    'RET 630'              : ['RET630'],
    'REF 630'              : ['REF630'],
    'REQ 650'              : ['REQ650'],
    'PCD2000'              : ['PCD2000'],
    'SEL 751A'             : ['SEL751A'],
    'SEL 321-1'            : ['SEL321-1', 'SEL-321-1', '321', '321-1'],
    'SEL 311C'             : ['SEL311C', '311C', 'SEL-311C  '],
    'SEL 421'              : ['SEL421', '421'],
    'SEL 387E'             : ['SEL387E'],
    'SEL 451'              : ['SEL451'],
    'SEL 487'              : ['SEL487'],
    'SEL 387A'             : ['SEL387A', '387A'],
    'SEL 387'              : ['SEL387'],
    'SEL 411L'             : ['SEL411L', 'SEL-411L', '411L'],
    'SEL 311L'             : ['SEL311L'],
    'SEL 787'              : ['SEL787'],
    'SEL 751'              : ['SEL751'],
    'SEL 487E'             : ['SEL487E', '487E'],
    'SEL 487'              : ['SEL487', '487'],
    'SEL 700G'             : ['SEL700G'],
    'SEL 300G'             : ['SEL300G'],
    'L90'                  : ['L90-1', 'L90-2']
}

TIPOS_CURVA = {
    'Norm. Inv.'           : ['Norm. Inv.', 'N. Inv.', 'NI', 'Normal Inversa',
                            'Normal Inverse', 'US INV', 'N. INV', 'N. Inversa',
                            'NINV', 'N.I.', 'N. I.', 'N I'],
    'Muy Inv.'             : ['Muy Inv.', 'M. Inv.', 'Muy Inv', 'Muy Inversa',
                            'Very Inverse', 'VI', 'MI'],
    'Ext. Inv.'            : ['Ext. Inv.', 'EI', 'Ext Inv', 'Extrem. Inversa',
                            'Extremad. Inversa', 'Extremada Inversa', 'Extremada Inverse',
                            'Extremd. Inversa', 'Extremd Inversa', 'EXTREMADA INVERSA',
                            'EXTREMADA INVERSE', 'EXTREMELY INVERSE'],
    'Inv. Tiem. Largo'     : ['Inv. Tiem. Largo', 'L. Time', 'LI'], 
    'Inv. Tiem. Corto'     : ['Inv. Tiem. Corto'], 
    'Mod. Inv.'            : ['Mod. Inv.'], 
    'Inv.'                 : ['Inv.', 'INV', 'INVERSO', 'INVERSA'], 
}

TIPOS_POLARIZ = {
    'TENSIÓN'              : ['TENSION', 'Tensión', 'U0 ó U2', '3V0',
                            'Voltaje', '3Uo'],
    'CORRIENTE'            : ['CORRIENTE'],
    'CRUZADA'              : ['CRUZADA', 'V2 + I2 (neg. seq.)', 'V0 + V2 + I2']
}

TIPOS_OPERACION = {
    'Cuadrilateral'        : ['CUADRILATERAL'],
    'Cuadrilateral/Mho'    : ['Mho/Cuadrilateral', 'Cuadrilateral/Mho', 'MHO/QUAD', 'Mho/Quad',
                            'MHO Y CUADRILAT', 'MHO/POLIGONAL', 'MHO FASES POLIGONAL_TIERRA', 'MHO FASESPOLIGONAL_TIERRA'],
    'Mho'                  : ['MHO', 'MHO FASES']
}

TIPOS_ESQUEMA = {
    'Bloqueo' : ['BLOQUEO', 'SUB. BLOQUEO'],
    'Escalonado' : ['ESCALONADO'],
    'DUTT' : ['DUTT'],
    'POTT' : ['POTT'],
    'PUTT' : ['PUTT'],
    'Desbloqueo' : ['DESBLOQUEO'],
    ''           : ['_']
    }

ORDEN_PROTECCION = {
    'Principal 1' : ['PP1', 'Principal 1', 'PP1 (Alarma)', 'PP1 (Disparo)',
                    'PP1 (Corta)', 'Sincronismo (PP1)', 'Sincronismo(PP1)', 
                    'Reconexión PP1', 'Reconexión (PP1)', 'Reconexión  (PP1)',
                    'Pricnipal 1', 'Utilizado para reconexión (PP1)',
                    'Utilizado para cierre manual (PP1)'],

    'Principal 2' : ['PP2', 'Principal 2', 'PP2 (Alarma)', 'PP2 (Disparo)',
                    'PP2 (Larga)', 'PP2  (Larga)', 'Sincronismo (PP2)',
                    'Reconexión PP2', 'Reconexión (PP2)', 'Reconexión  (PP2)',
                    'Utilizado para reconexión (PP2)',
                    'Utilizado para cierre manual (PP2)'],
    
    'Principal'   : ['principal', 'Principal', 'Sincronismo', 'Reconexión', 'PP'],
    'Respaldo'    : ['PR', 'Respaldo 1', 'Respaldo 2']
    }

FUNCION_RELE = {
    '21-1' : ['21 -1', '21 - 1', '21- 1', '21-1'],
    '21-2' : ['21 -2', '21 - 2', '21- 2', '21-2'],
    '21-3' : ['21 -3', '21 - 3', '21- 3', '21-3'],
    '21-Reversa' : ['21 -REVERSA', '21 - REVERSA', '21- REVERSA', ' 21- 4Rever.'],
    '21-5' : ['21 -5', '21 - 5', '21- 5', '21-5'],
    '67N'  : ['67N', '67-N', '67- N','67 -N', '67 - N'],
    '67N-CD' : ['67N - CD', '67N-CD', '67N -CD','67N- CD'],
    '50BF' : ['50BF', '50 BF', '50-BF', '50BF-E1', '50BF-E2', '50BF-E0', '50BF-1'],
    '50'   : ['50', '50-2', '50-1', '50G-1'],
    '51'   : ['51', '51 HV', '51 MV'],
    '50N'  : ['50 N', '50N', '50Ns', '50N DESBALANCE', '50-N', 'Desbalanceo'],
    '51N'   : ['51 N', '51N', '51-N'],
    '51-TERCIARIO'   : ['51T', '51Ter', '51TERC', '51TER'],
    '51G'   : ['51-G', '51G', '51G-AT', '51G-BT'],
    '50G'   : ['50G-1'],
    '51/50' : ['51/50', '50/51', '50-51', '50 /51', '50/ 51', '50 / 51', '50 -51', '50- 51',
            '50 - 51'],
    '51G/50G' : ['51G/50G', '50G/51G', '50G-51G', '50G /51G', '50G/ 51G', '50G / 51G',
                    '50G -51G', '50G- 51G', '50G - 51G'],
    '51N/50N' : ['51N/50N', '50N/51N', '50N-51N', '50N /51N', '50N/ 51N', '50N / 51N',
                    '50N -51N', '50N- 51N','50N - 51N'],
    '50G'   : ['50G-1'],
    '25/27' : ['25/27', '25 / 27', '25 /27', '25/ 27',
            '25-27', '25 - 27', '25 -27', '25-1 27', 
            '25.', '25'],
    '79'    : ['7 9', '79'],
    '59'    : ['5 9', '59', '59-1', '59-2', '59 - 1',
            '59 - 2'],
    '81O-1' : ['81-Sobrefrecuencia'],
    '81O-2' : [],
    '81O-3' : [],
    '81U-1' : ['81-Subfrecuencia'],
    '81U-2' : [],
    '81U-3' : [],
}

TIPO_NORMA = {
    'IEC' : ['IEC', 'IEC VI'],
    'ANSI' : ['ANSI'],
}

COLUMNAS_AD = [
    'agente', 'decl', 'vers', 'PK_COD_COMPONENTE',
    'Funcion_proteccion',
    'Principal/Respaldo', 'Fabricante', 'Tipo', # DESCRIPCION RELE
    'R_CT', 'R_PT', # RELACIONES 
    '%', 'Z_ohm', 'r_ohm', 'x_ohm', # ALCANCE_ZONA
    'Tiempo_ms', 'C_op', 
    'Esquema', 'Tiempo_ms_tp', # TELEPROTECCION
    'Observaciones']

DICCIONARIO_P001_D2= {
    'agente'               : 'PK_AGENTE',
    'decl'                 : 'PK_DECLARACION',
    'vers'                 : 'PK_VERSION',
    'PK_COD_COMPONENTE'    : 'PK_COMPONENTE',
    'Funcion_proteccion'   : 'FUNCION_PROT',
    'Principal/Respaldo'   : 'FUNCION_RELE',
    'Fabricante'           : 'DIS_FABRICANTE',
    'Tipo'                 : 'DIS_MODELO',
    'R_CT'                 : 'DIS_RELA_CT',
    'R_PT'                 : 'DIS_RELA_PT', 
    '%'                    : 'DIS_ALCANCE',
    'Z_ohm'                : 'DIS_Z',
    'r_ohm'                : 'DIS_R',
    'x_ohm'                : 'DIS_X',
    'Tiempo_ms'            : 'DIS_TIEMPO',
    'C_op'                 : 'DIS_CARAC', 
    'Esquema'              : 'DIS_ESQ_TELEP',
    'Tiempo_ms_tp'         : 'DIS_T_TELEP',
    'Observaciones'        : 'OBSERVACIONES'
}

COLUMNAS_SBC = [
    'agente', 'decl', 'vers', 'PK_COD_COMPONENTE',
    'Funcion_proteccion', 
    'Principal/Respaldo', 'Fabricante', 'Tipo', # DESCRIPCION RELE
    'R_CT', 'R_PT', # RELACIONES 
    'Pickup', 'Dial', 'Curva', 'Norma', 'Polariz', # AJUSTES
    'Pickup_td', 'Tiempo_ms', 'Polariz_td', # TIEMPO DEFINIDO
    'Observaciones'
]

COLUMNAS_PARAMETROS_P1 =[
    'agente', 'decl', 'vers', 'PK_COD_COMPONENTE',
    'Subestación / Central', 'Interruptor que dispara',
    'K0', 'PHIK0', 'X1', 'R0', 'X0'
]

DICCIONARIO_P001_D3={
    'agente'               : 'PK_AGENTE',
    'decl'                 : 'PK_DECLARACION',
    'vers'                 : 'PK_VERSION',
    'PK_COD_COMPONENTE'    : 'PK_COMPONENTE',
    'Funcion_proteccion'   : 'FUNCION_PROT',
    'Principal/Respaldo'   : 'FUNCION_RELE',
    'Fabricante'           : 'SOB_FABRICANTE',
    'Tipo'                 : 'SOB_MODELO',
    'R_CT'                 : 'SOB_RELA_CT',
    'R_PT'                 : 'SOB_RELA_PT', 
    'Pickup'               : 'SDR_AJU_PICKUP',
    'Dial'                 : 'SDR_AJU_DIAL',
    'Curva'                : 'SDR_AJU_CURVA',
    'Norma'                : 'SDR_AJU_NORMA',
    'Polariz'              : 'SDR_AJU_POLARIZ',
    'Pickup_td'            : 'SDR_PICKUP',
    'Tiempo_ms'            : 'SDR_TIEMPO',
    'Polariz_td'           : 'SDR_POLARIZ',
    'Observaciones'        : 'OBSERVACIONES' 
}

DICCIONARIO_P001_DTA = {
    'agente'               : 'PK_AGENTE',
    'decl'                 : 'PK_DECLARACION',
    'vers'                 : 'PK_VERSION',
    'Subestación / Central': 'PK_SUBESTACION',
    'PK_COD_COMPONENTE'    : 'PK_COMPONENTE',
    'Interruptor que dispara': 'INTERRUPTOR_DISPARA',
    'K0'                   : 'K0',
    'PHIK0'                : 'PHIK0',
    'X1'                   : 'X1',
    'R0'                   : 'R0',
    'X0'                   : 'X0'
}

COLUMNAS_COMENTARIOS = ['agente', 'decl', 'vers', 'PK_COD_COMPONENTE',
                        'Comentarios', 'Imagen']

DICCIONARIO_P001_COM ={
    'agente'               : 'PK_AGENTE',
    'decl'                 : 'PK_DECLARACION',
    'vers'                 : 'PK_VERSION',
    'PK_COD_COMPONENTE'    : 'PK_COMPONENTE',
    'Comentarios'          : 'COMENTARIO', 
    'Imagen'               : 'IMAGEN'
}

COLUMNAS_FI = [
    'agente', 'decl', 'vers', 'PK_COD_COMPONENTE',
    'Funcion_proteccion',
    'Principal/Respaldo', 'Fabricante', 'Tipo', # DESCRIPCION RELE
    'R_CT', # RELACIONES 
    'Bahia', 'PickUp', 'Tiempo', # ALCANCE_ZONA
    'Observaciones']

DICCIONARIO_P002_D2= {
    'agente'               : 'PK_AGENTE',
    'decl'                 : 'PK_DECLARACION',
    'vers'                 : 'PK_VERSION',
    'PK_COD_COMPONENTE'    : 'PK_COMPONENTE',
    'Funcion_proteccion'   : 'FUNCION_PROT',
    'Principal/Respaldo'   : 'FUNCION_RELE',
    'Fabricante'           : 'FABRICANTE',
    'Tipo'                 : 'MODELO',
    'R_CT'                 : 'RELA_CT',
    'Bahia'                : 'BAHIA', 
    'PickUp'               : 'TIM_PICKUP',
    'Tiempo'               : 'TIM_T',
    'Observaciones'        : 'OBSERVACIONES'
}

COLUMNAS_PARAMETROS_P2 =[
    'agente', 'decl', 'vers', 'PK_COD_COMPONENTE',
    'Interruptor que dispara',
]

DICCIONARIO_P002_DTA = {
    'agente'               : 'PK_AGENTE',
    'decl'                 : 'PK_DECLARACION',
    'vers'                 : 'PK_VERSION',
    'PK_COD_COMPONENTE'    : 'PK_COMPONENTE',
    'Interruptor que dispara': 'INTERRUPTOR_DISPARA',
}

COLUMNAS_PARAMETROS_P3 =[
    'agente', 'decl', 'vers', 'PK_COD_COMPONENTE', 'se',
    'Interruptor que dispara', 'k0', 'phik0', 'x1', 'r0', 'x0'
]

DICCIONARIO_P003_DTA = {
    'agente'               : 'PK_AGENTE',
    'decl'                 : 'PK_DECLARACION',
    'vers'                 : 'PK_VERSION',
    'se'                   : 'PK_SUBESTACION',
    'PK_COD_COMPONENTE'    : 'PK_COMPONENTE',
    'Interruptor que dispara': 'INTERRUPTOR_DISPARA',
    'k0'                   : 'K0',
    'phik0'                : 'PHIK0',
    'x1'                   : 'x1',
    'r0'                   : 'R0',
    'x0'                   : 'X0',
}

COLUMNAS_DIF = [
    'agente', 'decl', 'vers', 'PK_COD_COMPONENTE',
    'Funcion_proteccion',
    'Principal/Respaldo', 'Fabricante', 'Tipo', # DESCRIPCION RELE
    'R_CT', # RELACIONES 
    'im', 'v1', 'v2', 's1', 's2', 'inr',
    'Observaciones']

DICCIONARIO_P003_D2= {
    'agente'               : 'PK_AGENTE',
    'decl'                 : 'PK_DECLARACION',
    'vers'                 : 'PK_VERSION',
    'PK_COD_COMPONENTE'    : 'PK_COMPONENTE',
    'Funcion_proteccion'   : 'FUNCION_PROT',
    'Principal/Respaldo'   : 'FUNCION_RELE',
    'Fabricante'           : 'FABRICANTE',
    'Tipo'                 : 'MODELO',
    'R_CT'                 : 'RELA_CT',
    'im'                   : 'AJU_IDMIN',
    'v1'                   : 'AJU_VERTICE1',
    'v2'                   : 'AJU_VERTICE2',
    's1'                   : 'AJU_SLOP_1',
    's2'                   : 'AJU_SLOP2',
    'inr'                  : 'AJU_IDNORESTRING',
    'Observaciones'        : 'OBSERVACIONES'
}

COLUMNAS_PARAMETROS_P4 =[
    'agente', 'decl', 'vers', 'PK_COD_COMPONENTE',
    'Interruptor que dispara']

DICCIONARIO_P004_DTA = {
    'agente'               : 'PK_AGENTE',
    'decl'                 : 'PK_DECLARACION',
    'vers'                 : 'PK_VERSION',
    'PK_COD_COMPONENTE'    : 'PK_COMPONENTE',
    'Interruptor que dispara': 'INTERRUPTOR_DISPARA',
}

COLUMNAS_PARAMETROS_P5 =[
    'agente', 'decl', 'vers', 'se', 'PK_COD_COMPONENTE',
    'Interruptor que dispara']

DICCIONARIO_P005_DTA = {
    'agente'               : 'PK_AGENTE',
    'decl'                 : 'PK_DECLARACION',
    'vers'                 : 'PK_VERSION',
    'se'                   : 'PK_SUBESTACION',
    'PK_COD_COMPONENTE'    : 'PK_COMPONENTE',
    'Interruptor que dispara': 'INTERRUPTOR_DISPARA',
}

COLUMNAS_ASBC = [
    'agente', 'decl', 'vers', 'PK_COD_COMPONENTE',
    'Funcion_proteccion',
    'Principal/Respaldo', 'Fabricante', 'Tipo', # DESCRIPCION RELE
    'R_CT', # RELACIONES 
    'pu1', 'dial', 'curva', 'norma', 'pu2', 't_ms',
    'Observaciones']

DICCIONARIO_P004_D2= {
    'agente'               : 'PK_AGENTE',
    'decl'                 : 'PK_DECLARACION',
    'vers'                 : 'PK_VERSION',
    'PK_COD_COMPONENTE'    : 'PK_COMPONENTE',
    'Funcion_proteccion'   : 'FUNCION_PROT',
    'Principal/Respaldo'   : 'FUNCION_RELE',
    'Fabricante'           : 'FABRICANTE',
    'Tipo'                 : 'MODELO',
    'R_CT'                 : 'RELA_CT',
    'pu1'                  : 'AJU_PICKUP',
    'dial'                 : 'AJU_DIAL',
    'curva'                : 'AJU_CURVA',
    'norma'                : 'AJU_NORMA',
    'pu2'                  : 'TIM_PICKUP',
    't_ms'                 : 'TIM_T',
    'Observaciones'        : 'OBSERVACIONES'
}

COLUMNAS_ASIN = [
    'agente', 'decl', 'vers', 'PK_COD_COMPONENTE',
    'Funcion_proteccion',
    'Principal/Respaldo', 'Fabricante', 'Tipo', # DESCRIPCION RELE
    'us_l', 'us_b',
    'du', 'df', 'do', 'lv_bm', 'lm_bv', 'lv_bv', 
    'Observaciones']

DICCIONARIO_P005_D2= {
    'agente'               : 'PK_AGENTE',
    'decl'                 : 'PK_DECLARACION',
    'vers'                 : 'PK_VERSION',
    'PK_COD_COMPONENTE'    : 'PK_COMPONENTE',
    'Funcion_proteccion'   : 'FUNCION_PROT',
    'Principal/Respaldo'   : 'FUNCION_RELE',
    'Fabricante'           : 'FABRICANTE',
    'Tipo'                 : 'MODELO',
    'us_l'                 : 'SEC_LINEA',
    'us_b'                 : 'SEC_BARRA',
    'du'                   : 'AJU_DU',
    'df'                   : 'AJU_DF',
    'do'                   : 'AJU_DFA',
    'lv_bm'                : 'AJU_LVBM',
    'lm_bv'                : 'AJU_LMBV',
    'lv_bv'                : 'AJU_LVBV', 
    'Observaciones'        : 'OBSERVACIONES'
}

TIPO_TENSION = {
    'Si' : ['SI', 'SÍ'], 
    'No' : ['NO'] 
}

COLUMNAS_ARC = [
    'agente', 'decl', 'vers', 'PK_COD_COMPONENTE',
    'Funcion_proteccion',
    'Principal/Respaldo', 'Fabricante', 'Tipo', # DESCRIPCION RELE
    'n_int', 't1', 't2', 't3', 'tr',
    'tipo_rec', 'Observaciones']

DICCIONARIO_P005_D3= {
    'agente'               : 'PK_AGENTE',
    'decl'                 : 'PK_DECLARACION',
    'vers'                 : 'PK_VERSION',
    'PK_COD_COMPONENTE'    : 'PK_COMPONENTE',
    'Funcion_proteccion'   : 'FUNCION_PROT',
    'Principal/Respaldo'   : 'FUNCION_RELE',
    'Fabricante'           : 'FABRICANTE',
    'Tipo'                 : 'MODELO',
    'n_int'                : 'NUM_INTENTOS',
    't1'                   : 'T_MUERTO1',
    't2'                   : 'T_MUERTO2',
    't3'                   : 'T_MUERTO3',
    'tr'                   : 'T_RECLAMO',
    'tipo_rec'             : 'T_RECIERRE',
    'Observaciones'        : 'OBSERVACIONES'
}

TIPO_RECIERRE = {
    'Monofásico'           : ['Monofásico', 'Monofasico'],
    'Trifásico'            : ['Trifasico', 'Trifásica', 'Trifásico']
}

COLUMNAS_DIFE = [
    'agente', 'decl', 'vers', 'PK_COD_COMPONENTE',
    'Funcion_proteccion',
    'Principal/Respaldo', 'Fabricante', 'Tipo', # DESCRIPCION RELE
    'rct_at', 'rct_mt', 'rct_bt', # RELACIONES 
    'pu1', 's1', 's2', 'pu2', 't_ms', # ALCANCE_ZONA
    'Observaciones']

DICCIONARIO_P008_D2= {
    'agente'               : 'PK_AGENTE',
    'decl'                 : 'PK_DECLARACION',
    'vers'                 : 'PK_VERSION',
    'PK_COD_COMPONENTE'    : 'PK_COMPONENTE',
    'Funcion_proteccion'   : 'FUNCION_PROT',
    'Principal/Respaldo'   : 'FUNCION_RELE',
    'Fabricante'           : 'FABRICANTE',
    'Tipo'                 : 'MODELO',
    'rct_at'               : 'RELA_CT_AT',
    'rct_mt'               : 'RELA_CT_MT', 
    'rct_bt'               : 'RELA_CT_BT',
    'pu1'                  : 'AJUSTE_PICKUP',
    's1'                   : 'AJUSTE_SLOPE1',
    's2'                   : 'AJUSTE_SLOPE2',
    'pu2'                  : 'TIEMPO_PICKUP',
    't_ms'                 : 'TIEMPO_T', 
    'Observaciones'        : 'OBSERVACIONES'
}

COLUMNAS_DIF_R = [
    'agente', 'decl', 'vers', 'PK_COD_COMPONENTE',
    'Funcion_proteccion',
    'Principal/Respaldo', 'Fabricante', 'Tipo', # DESCRIPCION RELE
    'rct_at', 'rct_bt', # RELACIONES 
    'pu1', 's1', 's2', 'pu2', 't_ms', # ALCANCE_ZONA
    'Observaciones']

DICCIONARIO_P009_D2= {
    'agente'               : 'PK_AGENTE',
    'decl'                 : 'PK_DECLARACION',
    'vers'                 : 'PK_VERSION',
    'PK_COD_COMPONENTE'    : 'PK_COMPONENTE',
    'Funcion_proteccion'   : 'FUNCION_PROT',
    'Principal/Respaldo'   : 'FUNCION_RELE',
    'Fabricante'           : 'FABRICANTE',
    'Tipo'                 : 'MODELO',
    'rct_at'               : 'RELA_CT_AT',
    'rct_bt'               : 'RELA_CT_BT',
    'pu1'                  : 'AJUSTE_PICKUP',
    's1'                   : 'AJUSTE_SLOPE1',
    's2'                   : 'AJUSTE_SLOPE2',
    'pu2'                  : 'TIEMPO_PICKUP',
    't_ms'                 : 'TIEMPO_T', 
    'Observaciones'        : 'OBSERVACIONES'
}

COLUMNAS_ASBV = [
    'agente', 'decl', 'vers', 'PK_COD_COMPONENTE',
    'Funcion_proteccion',
    'Principal/Respaldo', 'Fabricante', 'Tipo', # DESCRIPCION RELE
    'R_PT', # RELACIONES 
    'pu1', 'dial', 'curva', 'norma', 'pu2', 't_ms',
    'Observaciones']

DICCIONARIO_P006_D2= {
    'agente'               : 'PK_AGENTE',
    'decl'                 : 'PK_DECLARACION',
    'vers'                 : 'PK_VERSION',
    'PK_COD_COMPONENTE'    : 'PK_COMPONENTE',
    'Funcion_proteccion'   : 'FUNCION_PROT',
    'Principal/Respaldo'   : 'FUNCION_RELE',
    'Fabricante'           : 'FABRICANTE',
    'Tipo'                 : 'MODELO',
    'R_PT'                 : 'RELA_PT',
    'pu1'                  : 'AJU_PICKUP',
    'dial'                 : 'AJU_DIAL',
    'curva'                : 'AJU_CURVA',
    'norma'                : 'AJU_NORMA',
    'pu2'                  : 'TIM_PICKUP',
    't_ms'                 : 'TIM_T',
    'Observaciones'        : 'OBSERVACIONES'
}

COLUMNAS_ASBF = [
    'agente', 'decl', 'vers', 'PK_COD_COMPONENTE',
    'Funcion_proteccion',
    'Principal/Respaldo', 'Fabricante', 'Tipo', # DESCRIPCION RELE
    'frec', 'grad', 't_ms', 'Observaciones']

DICCIONARIO_P013_D2= {
    'agente'               : 'PK_AGENTE',
    'decl'                 : 'PK_DECLARACION',
    'vers'                 : 'PK_VERSION',
    'PK_COD_COMPONENTE'    : 'PK_COMPONENTE',
    'Funcion_proteccion'   : 'FUNCION_PROT',
    'Principal/Respaldo'   : 'FUNCION_RELE',
    'Fabricante'           : 'FABRICANTE',
    'Tipo'                 : 'MODELO',
    'frec'                   : 'AJUSTE_FRECUENCIA',
    'grad'                   : 'AJUSTE_GRADIENTE',
    't_ms'                 : 'AJUSTE_TIEMPO',
    'Observaciones'        : 'OBSERVACIONES'
}