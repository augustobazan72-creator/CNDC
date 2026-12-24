import openpyxl
import pandas as pd
from pathlib import Path
from numpy import nan

pd.set_option('future.no_silent_downcasting', True)

separadores_p001 = {
        'Tabla_1':['AJUSTES PROTECCIÓN DE LÍNEA', 'AJUSTES PROTECCION DE LINEA'],
        'Tabla_2':['AJUSTES PROTECCIÓN DE DISTANCIA', 'AJUSTES PROTECCION DE DISTANCIA'],
        'Tabla_3':['AJUSTES PROTECCIÓN DE SOBRECORRIENTE', 'AJUSTES PROTECCION DE SOBRECORRIENTE'],
        'Tabla_4':['COMENTARIOS']
                }

encabezados_ajuste_distancia = [
        'Funcion_proteccion',
        'Principal/Respaldo', 'Fabricante', 'Tipo', # DESCRIPCION RELE
        'R_CT', 'R_PT', # RELACIONES 
        '%', 'Z_ohm', 'r_ohm', 'x_ohm', # ALCANCE_ZONA
        'Tiempo_ms', 'C_op', 
        'Esquema', 'Tiempo_ms_tp', # TELEPROTECCION
        'Observaciones'
                ]

encabezados_sobrecorriente_1 = [
        'Funcion_proteccion', 
        'Principal/Respaldo', 'Fabricante', 'Tipo', # DESCRIPCION RELE
        'R_CT', 'R_PT', # RELACIONES 
        'Pickup', 'Dial', 'Curva', 'Norma', 'Polariz', # AJUSTES
        'Pickup_td', 'Tiempo_ms', 'Polariz_td', # TIEMPO DEFINIDO
        'Observaciones'
                ]

posibles_encabezados = [x for y in separadores_p001.values() for x in y]

# --- LECTURA P001 ---
def     P001_raw(ruta_excel):
    print(f'\n{'='*80}')
    print(f'Nombre excel: {Path(ruta_excel).stem}')
    excel = openpyxl.load_workbook(Path(ruta_excel), data_only = True)
    print('='*80)
    nombres_hojas = excel.sheetnames
    diccionario_dfs = {}
    for hoja in nombres_hojas[1:]:
        # activamos la hoja
        hoja_activa = excel[hoja]
        print(f'Leyendo hoja: {hoja}.')
        # Leemos los margenes inferiores de cada tabla de la hoja
        encabezados_tabla = []
        parametros_tabla = {}
        for rango in hoja_activa.merged_cells.ranges:
            min_col, min_row, _, _ = rango.bounds
            contenido_celda = hoja_activa.cell(min_row, min_col).value
            contenido_limpio = str(contenido_celda).strip().upper()
            if contenido_limpio in posibles_encabezados:
                parametros_tabla[contenido_limpio] = [min_row]
                encabezados_tabla.append(contenido_limpio)
            else: continue
        encabezados_tabla.sort()
        parametros_ordenados = dict(sorted(parametros_tabla.items(),key = lambda item: item[1]))
        # Leemos los parametros superiores de las tablas
        items = list(parametros_ordenados.items())
        parametros_nuevos = {}
        for i in range(len(items)):
            clave_actual, principio_actual = items[i]
            if not clave_actual == 'COMENTARIOS':
                _, principio_siguiente = items[i+1]
                final_actual = int(principio_siguiente[0]) - 1
                parametros_nuevos[clave_actual] = {'in':int(principio_actual[0]),
                                                'ou':int(final_actual)}
            else:
                final_actual = hoja_activa.max_row
                parametros_nuevos[clave_actual] = {'in':int(principio_actual[0]),
                                                'ou':int(final_actual)}
        # Separamos por bloque (encabezado)
        bloques_separados = {}
        for llave, valor in parametros_nuevos.items():
            tabla_aux = []
            for fila in hoja_activa.iter_rows( min_row = valor['in'], max_row = valor['ou'],
                                                        values_only= True):
                    tabla_aux.append(fila)
            bloques_separados[llave] = tabla_aux
        # Constuimos las tablas
        # Tabla ajuste de distancia
        datos = bloques_separados[encabezados_tabla[0]][3:]
        df_ad =pd.DataFrame(datos)
        df_ad = df_ad.iloc[:, list(range(0, len(encabezados_ajuste_distancia)))]
        df_ad.columns = encabezados_ajuste_distancia
        df_ad = df_ad.replace("-", nan)
        df_ad = df_ad.dropna(subset = ['Funcion_proteccion'], axis = 0, inplace= False)

        # Tabla ajuste de sobrecorriente
        datos = bloques_separados[encabezados_tabla[2]][3:]
        df_sbc =pd.DataFrame(datos)
        lista_columnas = list(range(0, len(encabezados_sobrecorriente_1)+1))
        lista_columnas.remove(10)
        df_sbc = df_sbc.iloc[:, lista_columnas]
        df_sbc = df_sbc.copy()
        df_sbc.columns = encabezados_sobrecorriente_1
        df_sbc = df_sbc.dropna(subset = ['Funcion_proteccion'], axis = 0, inplace= False)
        df_sbc = df_sbc.replace("-", nan)

        # Tablas de datos de lineas
        datos = bloques_separados[encabezados_tabla[1]][2:]
        df_dp_p1 =pd.DataFrame(datos)
        df_dp_p1 = df_dp_p1.iloc[:, [0,2]]
        df_dp_p1 = df_dp_p1.dropna(subset = df_dp_p1.columns[0], axis = 0, inplace= False)
        df_dp_p1.columns = ["parametro", "valor"]
        df_dp_p2 =pd.DataFrame(datos[1:])
        df_dp_p2 = df_dp_p2.iloc[:, [8,10,11,12, 13, 14]]
        df_dp_p2 = df_dp_p2.dropna(subset = df_dp_p2.columns[0], axis = 0, inplace= False)

        # Informacion de la linea
        parametros_sec_pos = df_dp_p2[10].dropna().tolist()
        r1, x1 = parametros_sec_pos
        parametros_sec_cero = df_dp_p2[12].dropna().tolist()
        r0, x0 = parametros_sec_cero
        factores_compensacion = df_dp_p2[14].dropna().tolist()
        k0, phi_k0 = factores_compensacion
        datos = bloques_separados[encabezados_tabla[3]][1:]
        data = {"parametro" : ['K0', 'PHIK0', 'X1', 'R0', 'X0'], 
                "valor" : [k0, phi_k0, x1, r0, x0]}
        df_prmts = pd.DataFrame(data)
        df_prmts = pd.concat([df_prmts, df_dp_p1], axis = 0, ignore_index= True)

        # Tabla de comentarios
        df_com =pd.DataFrame(datos)
        df_com = df_com.iloc[:, [0]]
        df_com.dropna(axis = 0, inplace= True)
        diccionario_dfs[hoja] = [df_ad, df_sbc, df_com, df_prmts]
    print('='*80)
    return diccionario_dfs


# --- CONSTANTES ---
separadores_p002 = {
        'Tabla_1':['AJUSTES PROTECCIÓN DE FALLA INTERRUPTOR', 'AJUSTES PROTECCION DE FALLA INTERRUPTOR',
                'AJUSTES PROTECCION FALLA INTERRUPTOR', 'AJUSTES PROTECCION DE FALLA INTERRUPTOR', 'AJUSTES PROTECCÓN DE FALLA INTERRUPTOR',
                'AJUSTES PROTECCIÓN DE FALLA INTERRUPTOR', 'AJUSTES PROTECCION FALLA INTERRUPTOR'],
        'Tabla_2':['FUNCIÓN DE PROTECCIÓN', 'Función', 'FUNCIÓN', 'Función de Protección', 'Función de Proteccion', 
                'FUNCIÓN DE PROTECCION'],
        'Tabla_3':['COMENTARIOS']
                }

encabezados_fi = [
        'Funcion_proteccion',
        'Principal/Respaldo', 'Fabricante', 'Tipo', # DESCRIPCION RELE
        'R_CT', 'Bahia', # RELACIONES 
        'PickUp', 'Tiempo', # AJUSTES
        'Observaciones'
                ]

posibles_encabezados_p002 = [x for y in separadores_p002.values() for x in y]

def P002_raw(rutas):
    diccionario_dfs = {}
    for ruta_excel in rutas:
        print(f'\n{'='*80}')
        print(f'Nombre excel: {Path(ruta_excel).stem}')
        excel = openpyxl.load_workbook(Path(ruta_excel), data_only = True)
        nombres_hojas = excel.sheetnames
        print('='*80)
        for hoja in nombres_hojas[1:]:
            # activamos la hoja
            hoja_activa = excel[hoja]
            print(f'Leyendo hoja: {hoja}.')
            # Leemos los margenes inferiores de cada tabla de la hoja
            encabezados_tabla = []
            parametros_tabla = {}
            for rango in hoja_activa.merged_cells.ranges:
                min_col, min_row, a, b = rango.bounds
                contenido_celda = hoja_activa.cell(min_row, min_col).value
                contenido_limpio = str(contenido_celda).strip().upper()
                if contenido_limpio in posibles_encabezados_p002:
                    parametros_tabla[contenido_limpio] = [min_row]
                    encabezados_tabla.append(contenido_limpio)
                else: continue
            encabezados_tabla.sort()
            parametros_ordenados = dict(sorted(parametros_tabla.items(),key = lambda item: item[1]))
            # Leemos los parametros superiores de las tablas
            items = list(parametros_ordenados.items())
            parametros_nuevos = {}
            for i in range(len(items)):
                clave_actual, principio_actual = items[i]
                if not clave_actual == 'COMENTARIOS':
                    _, principio_siguiente = items[i+1]
                    final_actual = int(principio_siguiente[0]) - 1
                    parametros_nuevos[clave_actual] = {'in':int(principio_actual[0]),
                                                    'ou':int(final_actual)}
                else:
                    final_actual = hoja_activa.max_row
                    parametros_nuevos[clave_actual] = {'in':int(principio_actual[0]),
                                                    'ou':int(final_actual)}
            # Separamos por bloque (encabezado)
            bloques_separados = {}
            for llave, valor in parametros_nuevos.items():
                tabla_aux = []
                for fila in hoja_activa.iter_rows( min_row = valor['in'], max_row = valor['ou'],
                                                            values_only= True):
                    tabla_aux.append(fila)
                bloques_separados[llave] = tabla_aux
            # Constuimos las tablas
            # Tabla parametros
            datos = bloques_separados[encabezados_tabla[0]][1:]
            df_dta =pd.DataFrame(datos)
            columnas_quedan = [df_dta.columns[0], df_dta.columns[2]]
            df_dta = df_dta[columnas_quedan].copy()
            df_dta.columns = ["parametro", "valor"]
            df_dta.dropna(subset=['parametro'], axis=0, inplace= True)

            # Tabla ajuste de falla
            datos = bloques_separados[encabezados_tabla[2]][1:]
            df_fi =pd.DataFrame(datos)
            lista_columnas = list(range(0, len(encabezados_fi)))
            df_fi = df_fi.iloc[:, lista_columnas]
            df_fi = df_fi.copy()
            df_fi.columns = encabezados_fi
            df_fi = df_fi.dropna(subset = ['Funcion_proteccion'], axis = 0, inplace= False)
            df_fi = df_fi.replace("-", nan)

            # Tablas de datos de lineas
            datos = bloques_separados[encabezados_tabla[1]][1:]
            df_com =pd.DataFrame(datos)
            df_com = df_com.iloc[:, [0]]
            df_com.dropna(axis = 0, inplace= True)
            df_com.columns = ['Comentarios']
            diccionario_dfs[hoja] = [df_dta, df_fi, df_com, hoja]
        print('='*80)
    return diccionario_dfs

# --- CONSTANTES ---
separadores_p003 = {
        'Tabla_1':['AJUSTES PROTECCIÓN DIFERENCIAL DE LÍNEA', 'AJUSTES PROTECCION DIFERENCIAL DE LINEA'],
        'Tabla_2':['FUNCION DE PROTECCION', 'FUNCIÓN DE PROTECCIÓN'],
        'Tabla_3':['COMENTARIOS']
                }
encabezados_ajuste_diferencial = [
        'Funcion_proteccion',
        'Principal/Respaldo', 'Fabricante', 'Tipo', # DESCRIPCION RELE
        'R_CT', # RELACIONES 
        'im', 'v1', 'v2', 's1', 's2', 'inr', 
        'Observaciones'
                ]
posibles_encabezados_p003 = [x for y in separadores_p003.values() for x in y]

def P003_raw(ruta_excel):
    # --- LECTURA P003 ---
    print(f'\n{'='*80}')
    print(f'Nombre excel: {Path(ruta_excel).stem}')
    excel = openpyxl.load_workbook(Path(ruta_excel), data_only = True)
    print('='*80)
    nombres_hojas = excel.sheetnames
    diccionario_dfs = {}

    for hoja in nombres_hojas[1:]:
        
        # activamos la hoja
        hoja_activa = excel[hoja]
        print(f'Leyendo hoja: {hoja}.')
        
        # Leemos los margenes inferiores de cada tabla de la hoja
        encabezados_tabla = []
        parametros_tabla = {}
        for rango in hoja_activa.merged_cells.ranges:
            min_col, min_row, _, _ = rango.bounds
            contenido_celda = hoja_activa.cell(min_row, min_col).value
            contenido_limpio = str(contenido_celda).strip().upper()
            if contenido_limpio in posibles_encabezados_p003:
                parametros_tabla[contenido_limpio] = [min_row]
                encabezados_tabla.append(contenido_limpio)
            else: continue
        encabezados_tabla.sort()
        parametros_ordenados = dict(sorted(parametros_tabla.items(),key = lambda item: item[1]))
        
        # Leemos los parametros superiores de las tablas
        items = list(parametros_ordenados.items())
        parametros_nuevos = {}
        for i in range(len(items)):
            clave_actual, principio_actual = items[i]
            if not clave_actual == 'COMENTARIOS':
                _, principio_siguiente = items[i+1]
                final_actual = int(principio_siguiente[0]) - 1
                parametros_nuevos[clave_actual] = {'in':int(principio_actual[0]),
                                                'ou':int(final_actual)}
            else:
                final_actual = hoja_activa.max_row
                parametros_nuevos[clave_actual] = {'in':int(principio_actual[0]),
                                                'ou':int(final_actual)}
        
        # Separamos por bloque (encabezado)
        bloques_separados = {}
        for llave, valor in parametros_nuevos.items():
            tabla_aux = []
            for fila in hoja_activa.iter_rows( min_row = valor['in'], max_row = valor['ou'],
                                                values_only= True):
                tabla_aux.append(fila)
            bloques_separados[llave] = tabla_aux
        
        # Constuimos las tablas
        # Tabla ajuste de diferencial
        datos = bloques_separados[encabezados_tabla[2]][1:]
        df_ad =pd.DataFrame(datos)
        df_ad = df_ad.iloc[:, list(range(0, len(encabezados_ajuste_diferencial)))]
        df_ad.columns = encabezados_ajuste_diferencial
        df_ad = df_ad.replace("-", nan)
        df_ad = df_ad.dropna(subset = ['Funcion_proteccion'], axis = 0, inplace= False)

        # Tablas de datos de lineas
        datos = bloques_separados[encabezados_tabla[0]][1:]
        df_dp_p1 =pd.DataFrame(datos)
        df_dp_p1 = df_dp_p1.iloc[:, [0,2]]
        df_dp_p1 = df_dp_p1.dropna(subset = df_dp_p1.columns[0], axis = 0, inplace= False)
        df_dp_p1.columns = ["parametro", "valor"]
        df_dp_p2 =pd.DataFrame(datos[1:])
        df_dp_p2 = df_dp_p2.iloc[:, [6, 8, 9, 10, 11, 12]]
        df_dp_p2 = df_dp_p2.dropna(subset = df_dp_p2.columns[0], axis = 0, inplace= False)
        
        #Informacion de la linea
        parametros_sec_pos = df_dp_p2[8].dropna().tolist()
        r1, x1 = parametros_sec_pos
        parametros_sec_cero = df_dp_p2[10].dropna().tolist()
        r0, x0 = parametros_sec_cero
        factores_compensacion = df_dp_p2[12].dropna().tolist()
        k0, phi_k0 = factores_compensacion
        data = {"parametro" : ['K0', 'PHIK0', 'X1', 'R0', 'X0'], 
                "valor" : [k0, phi_k0, x1, r0, x0]}
        df_prmts = pd.DataFrame(data)
        df_prmts = pd.concat([df_prmts, df_dp_p1], axis = 0, ignore_index= True)

        # Comentarios
        datos = bloques_separados[encabezados_tabla[1]][1:]
        df_com =pd.DataFrame(datos)
        df_com = df_com.iloc[:, [0]]
        df_com.dropna(axis = 0, inplace= True)
        diccionario_dfs[hoja] = [df_ad, df_prmts, df_com]
    print('='*80)
    return diccionario_dfs

separadores_p004 = {
        'Tabla_1':['AJUSTES PROTECCIÓN DE SOBRECORRIENTE', 'AJUSTES PROTECCION DE SOBRECORRIENTE',
                'AJUSTES PROTECCIÓN DE SOBRECORRIENTE DE TRANSFORMADORES', 'AJUSTES PROTECCION DE SOBRECORRIENTE DE TRANSFORMADORES',
                'AJUSTES PROTECCION DE SOBRECORRIENTE REACTORES', 'AJUSTES PROTECCION DE SOBRECORRIENTE  REACTORES',
                'AJUSTES PROTECCIÓN DE SOBRECORRIENTE DE REACTORES',
                'AJUSTES PROTECCION DE BANCO DE CAPACITORES'],
        'Tabla_2':['FUNCION DE PROTECCION', 'FUNCIÓN DE PROTECCIÓN', 'FUNCION', 'FUNCIÓN'],
        'Tabla_3':['COMENTARIOS']
                }

encabezados_sobrecorriente = [
        'Funcion_proteccion',
        'Principal/Respaldo', 'Fabricante', 'Tipo', # DESCRIPCION RELE
        'R_CT', # RELACIONES 
        'pu1', 'dial', 'curva', 'norma', 'pu2', 't_ms', 
        'Observaciones'
                ]
posibles_encabezados_p004 = [x for y in separadores_p004.values() for x in y]

def P004_raw(rutas_excel):
    diccionario_dfs = {}

    for excel in rutas_excel:
        # --- LECTURA P003 ---
        print(f'\n{'='*80}')
        print(f'Nombre excel: {Path(excel).stem}')
        excel = openpyxl.load_workbook(Path(excel), data_only = True)
        print('='*80)
        nombres_hojas = excel.sheetnames

        for hoja in nombres_hojas[1:]:
            
            # activamos la hoja
            hoja_activa = excel[hoja]
            print(f'Leyendo hoja: {hoja}.')
            
            # Leemos los margenes inferiores de cada tabla de la hoja
            encabezados_tabla = []
            parametros_tabla = {}
            for rango in hoja_activa.merged_cells.ranges:
                min_col, min_row, _, _ = rango.bounds
                contenido_celda = hoja_activa.cell(min_row, min_col).value
                contenido_limpio = str(contenido_celda).strip().upper()
                if contenido_limpio in posibles_encabezados_p004:
                    parametros_tabla[contenido_limpio] = [min_row]
                    encabezados_tabla.append(contenido_limpio)
                else: continue
            encabezados_tabla.sort()
            parametros_ordenados = dict(sorted(parametros_tabla.items(),key = lambda item: item[1]))
            
            # Leemos los parametros superiores de las tablas
            items = list(parametros_ordenados.items())
            parametros_nuevos = {}
            for i in range(len(items)):
                clave_actual, principio_actual = items[i]
                if not clave_actual == 'COMENTARIOS':
                    _, principio_siguiente = items[i+1]
                    final_actual = int(principio_siguiente[0]) - 1
                    parametros_nuevos[clave_actual] = {'in':int(principio_actual[0]),
                                                    'ou':int(final_actual)}
                else:
                    final_actual = hoja_activa.max_row
                    parametros_nuevos[clave_actual] = {'in':int(principio_actual[0]),
                                                    'ou':int(final_actual)}
            
            # Separamos por bloque (encabezado)
            bloques_separados = {}
            for llave, valor in parametros_nuevos.items():
                tabla_aux = []
                for fila in hoja_activa.iter_rows( min_row = valor['in'], max_row = valor['ou'],
                                                    values_only= True):
                    tabla_aux.append(fila)
                bloques_separados[llave] = tabla_aux

            # Constuimos las tablas
            # Tabla ajuste de sobrecorriente
            datos = bloques_separados[encabezados_tabla[2]][1:]
            df_sbc =pd.DataFrame(datos)
            df_sbc = df_sbc.iloc[:, list(range(0, len(encabezados_sobrecorriente)))]
            df_sbc.columns = encabezados_sobrecorriente
            df_sbc = df_sbc.replace("-", nan)
            df_sbc = df_sbc.dropna(subset = ['Funcion_proteccion'], axis = 0, inplace= False)
            # Tablas de datos de lineas
            datos = bloques_separados[encabezados_tabla[0]][1:]
            df_data =pd.DataFrame(datos)
            df_data = df_data.iloc[:, [0,2]]
            df_data = df_data.dropna(subset = df_data.columns[0], axis = 0, inplace= False)
            df_data.columns = ["parametro", "valor"]
            # Comentarios
            datos = bloques_separados[encabezados_tabla[1]][1:]
            df_com =pd.DataFrame(datos)
            df_com = df_com.iloc[:, [0]]
            diccionario_dfs[hoja] = [df_sbc, df_data, df_com]
            df_com.dropna(axis = 0, inplace= True)
        print('='*80)
    return diccionario_dfs

separadores_p005 = {
        'Tabla_1':['AJUSTES RECONEXIÓN AUTOMÁTICA Y VERIFICACIÓN DE SINCRONISMO',
                'AJUSTES RECONEXION AUTOMATICA Y VERIFICACINN DE SINCRONISMO'],
        'Tabla_2':['AJUSTES SINCRONISMO'],
        'Tabla_3':['AJUSTES RECONEXION', 'AJUSTES RECONEXIÓN'],
        'Tabla_4':['COMENTARIOS']
                }

encabezados_sincronismo = [
        'Funcion_proteccion',
        'Principal/Respaldo', 'Fabricante', 'Tipo',
        'us_l', 'us_b',
        'du', 'df', 'do', 'lv_bm', 'lm_bv', 'lv_bv', 
        'Observaciones'
                ]

encabezados_reconexion = [
        'Funcion_proteccion',
        'Principal/Respaldo', 'Fabricante', 'Tipo',
        'n_int', 't1', 't2', 't3', 'tr', 
        'tipo_rec', 'sob1', 'sob2', 'Observaciones'
                ]

posibles_encabezados_p005 = [x for y in separadores_p005.values() for x in y]
def p005_raw(ruta_excel):
    # --- LECTURA P003 ---
    print(f'\n{'='*80}')
    print(f'Nombre excel: {Path(ruta_excel).stem}')
    excel = openpyxl.load_workbook(Path(ruta_excel), data_only = True)
    print('='*80)
    nombres_hojas = excel.sheetnames

    diccionario_dfs = {}
    for hoja in nombres_hojas[1:]:
        # activamos la hoja
        hoja_activa = excel[hoja]
        print(f'Leyendo hoja: {hoja}.')
        
        # Leemos los margenes inferiores de cada tabla de la hoja
        encabezados_tabla = []
        parametros_tabla = {}
        for rango in hoja_activa.merged_cells.ranges:
            min_col, min_row, _, _ = rango.bounds
            contenido_celda = hoja_activa.cell(min_row, min_col).value
            contenido_limpio = str(contenido_celda).strip().upper()
            if contenido_limpio in posibles_encabezados_p005:
                parametros_tabla[contenido_limpio] = [min_row]
                encabezados_tabla.append(contenido_limpio)
            else: continue
        encabezados_tabla.sort()
        parametros_ordenados = dict(sorted(parametros_tabla.items(),key = lambda item: item[1]))
        # Leemos los parametros superiores de las tablas
        items = list(parametros_ordenados.items())
        parametros_nuevos = {}
        for i in range(len(items)):
            clave_actual, principio_actual = items[i]
            if not clave_actual == 'COMENTARIOS':
                _, principio_siguiente = items[i+1]
                final_actual = int(principio_siguiente[0]) - 1
                parametros_nuevos[clave_actual] = {'in':int(principio_actual[0]),
                                                'ou':int(final_actual)}
            else:
                final_actual = hoja_activa.max_row
                parametros_nuevos[clave_actual] = {'in':int(principio_actual[0]),
                                                'ou':int(final_actual)}
        # Separamos por bloque (encabezado)
        bloques_separados = {}
        for llave, valor in parametros_nuevos.items():
            tabla_aux = []
            for fila in hoja_activa.iter_rows( min_row = valor['in'], max_row = valor['ou'],
                                                values_only= True):
                tabla_aux.append(fila)
            bloques_separados[llave] = tabla_aux
        # Constuimos las tablas
        # Tabla ajuste de sincronismo
        datos = bloques_separados[encabezados_tabla[2]][2:]
        df_sin =pd.DataFrame(datos)
        df_sin = df_sin.iloc[:, list(range(0, len(encabezados_sincronismo)))]
        df_sin.columns = encabezados_sincronismo
        df_sin = df_sin.mask(df_sin == "-", nan)
        df_sin = df_sin.dropna(subset = ['Funcion_proteccion'], axis = 0, inplace= False)
        # Tabla ajuste de reconexion
        datos = bloques_separados[encabezados_tabla[0]][2:]
        df_rec =pd.DataFrame(datos)
        df_rec = df_rec.iloc[:, list(range(0, len(encabezados_reconexion)))]
        df_rec.columns = encabezados_reconexion
        df_rec.drop(columns=['sob1', 'sob2'], inplace= True)
        df_rec = df_rec.mask(df_rec == "-", nan)
        df_rec = df_rec.dropna(subset = ['Funcion_proteccion'], axis = 0, inplace= False)
        # Tablas de datos de lineas
        datos = bloques_separados[encabezados_tabla[1]][1:]
        df_data =pd.DataFrame(datos)
        df_data = df_data.iloc[:, [0,2]]
        df_data = df_data.dropna(subset = df_data.columns[0], axis = 0, inplace= False)
        df_data.columns = ["parametro", "valor"]
        # Comentarios
        datos = bloques_separados[encabezados_tabla[3]][1:]
        df_com =pd.DataFrame(datos)
        df_com = df_com.iloc[:, [0]]
        diccionario_dfs[hoja] = [df_sin, df_rec, df_data, df_com]
        df_com.dropna(axis = 0, inplace= True)
    print('='*80)
    return diccionario_dfs

separadores_p006 = {
        'Tabla_1':['AJUSTES PROTECCIÓN DE BAJO Y SOBREVOLTAJE', 'AJUSTES PROTECCION DE BAJO Y SOBREVOLTAJE',
                'AJUSTES PROTECCION DE BAJO Y SOBRE VOLTAJE', 'AJUSTES PROTECCIÓN DE BAJA Y SOBRETENSIÓN'],
        'Tabla_2':['FUNCIÓN DE PROTECCIÓN', 'FUNCIÓN'],
        'Tabla_3':['COMENTARIOS']
                }

encabezados_bsv = [
        'Funcion_proteccion',
        'Principal/Respaldo', 'Fabricante', 'Tipo', # DESCRIPCION RELE
        'R_PT', # RELACIONES 
        'pu1', 'dial', 'curva', 'norma', 'pu2', 'ts',
        'Observaciones'
]

posibles_encabezados_p006 = [x for y in separadores_p006.values() for x in y]

def P006_raw(lista_rutas):
    diccionario_dfs = {}

    for ruta in lista_rutas:
        ruta_excel = Path(ruta)
        print(f'\n{'='*80}')
        print(f'Nombre excel: {Path(ruta_excel).stem}')
        excel = openpyxl.load_workbook(Path(ruta_excel), data_only = True)
        nombres_hojas = excel.sheetnames
        print('='*80)
        for hoja in nombres_hojas[1:]:
            # activamos la hoja
            hoja_activa = excel[hoja]
            print(f'Leyendo hoja: {hoja}.')
            # Leemos los margenes inferiores de cada tabla de la hoja
            encabezados_tabla = []
            parametros_tabla = {}
            for rango in hoja_activa.merged_cells.ranges:
                min_col, min_row, a, b = rango.bounds
                contenido_celda = hoja_activa.cell(min_row, min_col).value
                contenido_limpio = str(contenido_celda).strip().upper()
                if contenido_limpio in posibles_encabezados_p006:
                    parametros_tabla[contenido_limpio] = [min_row]
                    encabezados_tabla.append(contenido_limpio)
                else: continue
            encabezados_tabla.sort()
            parametros_ordenados = dict(sorted(parametros_tabla.items(),key = lambda item: item[1]))
            # Leemos los parametros superiores de las tablas
            items = list(parametros_ordenados.items())
            parametros_nuevos = {}
            for i in range(len(items)):
                clave_actual, principio_actual = items[i]
                if not clave_actual == 'COMENTARIOS':
                    _, principio_siguiente = items[i+1]
                    final_actual = int(principio_siguiente[0]) - 1
                    parametros_nuevos[clave_actual] = {'in':int(principio_actual[0]),
                                                    'ou':int(final_actual)}
                else:
                    final_actual = hoja_activa.max_row
                    parametros_nuevos[clave_actual] = {'in':int(principio_actual[0]),
                                                    'ou':int(final_actual)}
            # Separamos por bloque (encabezado)
            bloques_separados = {}
            for llave, valor in parametros_nuevos.items():
                tabla_aux = []
                for fila in hoja_activa.iter_rows( min_row = valor['in'], max_row = valor['ou'],
                                                            values_only= True):
                    tabla_aux.append(fila)
                bloques_separados[llave] = tabla_aux
            # Constuimos las tablas
            # Tabla parametros
            datos = bloques_separados[encabezados_tabla[0]][1:]
            df_dta =pd.DataFrame(datos)
            columnas_quedan = [df_dta.columns[0], df_dta.columns[2]]
            df_dta = df_dta[columnas_quedan].copy()
            df_dta.columns = ["parametro", "valor"]
            df_dta.dropna(subset=['parametro'], axis=0, inplace= True)
            # Tabla bajo y sobe voltaje
            datos = bloques_separados[encabezados_tabla[2]][1:]
            df_bsv =pd.DataFrame(datos)
            lista_columnas = list(range(0, len(encabezados_bsv)))
            df_bsv = df_bsv.iloc[:, lista_columnas]
            df_bsv = df_bsv.copy()
            df_bsv.columns = encabezados_bsv
            df_bsv = df_bsv.dropna(subset = ['Funcion_proteccion'], axis = 0, inplace= False)
            df_bsv = df_bsv.replace("-", nan)
            # Tablas de datos de lineas
            datos = bloques_separados[encabezados_tabla[1]][1:]
            df_com =pd.DataFrame(datos)
            df_com = df_com.iloc[:, [0]]
            df_com.dropna(axis = 0, inplace= True)
            df_com.columns = ['Comentarios']
            diccionario_dfs[hoja] = [df_dta, df_bsv, df_com]
        print('='*80)
    return diccionario_dfs

separadores_p008 = {
        'Tabla_1':['AJUSTES PROTECCION DIFERENCIAL DE TRANSFORMADORES', 'AJUSTES PROTECCIÓN DIFERENCIAL DE TRANSFORMADORES'],
        'Tabla_2':['FUNCION DE PROTECCION', 'FUNCIÓN DE PROTECCIÓN', 'FUNCION', 'FUNCIÓN'],
        'Tabla_3':['COMENTARIOS']
                }

encabezados_diferencial_tr = [
        'Funcion_proteccion',
        'Principal/Respaldo', 'Fabricante', 'Tipo', # DESCRIPCION RELE
        'rct_at', 'rct_mt','rct_bt', # RELACIONES 
        'pu1', 's1', 's2', 'pu2', 't_ms', 
        'Observaciones'
                ]

posibles_encabezados_p008 = [x for y in separadores_p008.values() for x in y]

def P008_raw(ruta_excel):
    diccionario_dfs = {}
    # --- LECTURA P003 ---
    print(f'\n{'='*80}')
    print(f'Nombre excel: {Path(ruta_excel).stem}')
    excel = openpyxl.load_workbook(Path(ruta_excel), data_only = True)
    print('='*80)
    nombres_hojas = excel.sheetnames

    for hoja in nombres_hojas[1:]:
        
        # activamos la hoja
        hoja_activa = excel[hoja]
        print(f'Leyendo hoja: {hoja}.')
        
        # Leemos los margenes inferiores de cada tabla de la hoja
        encabezados_tabla = []
        parametros_tabla = {}
        for rango in hoja_activa.merged_cells.ranges:
            min_col, min_row, _, _ = rango.bounds
            contenido_celda = hoja_activa.cell(min_row, min_col).value
            contenido_limpio = str(contenido_celda).strip().upper()
            if contenido_limpio in posibles_encabezados_p008:
                parametros_tabla[contenido_limpio] = [min_row]
                encabezados_tabla.append(contenido_limpio)
            else: continue
        encabezados_tabla.sort()
        parametros_ordenados = dict(sorted(parametros_tabla.items(),key = lambda item: item[1]))
        
        # Leemos los parametros superiores de las tablas
        items = list(parametros_ordenados.items())
        parametros_nuevos = {}
        for i in range(len(items)):
            clave_actual, principio_actual = items[i]
            if not clave_actual == 'COMENTARIOS':
                _, principio_siguiente = items[i+1]
                final_actual = int(principio_siguiente[0]) - 1
                parametros_nuevos[clave_actual] = {'in':int(principio_actual[0]),
                                                'ou':int(final_actual)}
            else:
                final_actual = hoja_activa.max_row
                parametros_nuevos[clave_actual] = {'in':int(principio_actual[0]),
                                                'ou':int(final_actual)}
        
        # Separamos por bloque (encabezado)
        bloques_separados = {}
        for llave, valor in parametros_nuevos.items():
            tabla_aux = []
            for fila in hoja_activa.iter_rows( min_row = valor['in'], max_row = valor['ou'],
                                                values_only= True):
                tabla_aux.append(fila)
            bloques_separados[llave] = tabla_aux
        # Constuimos las tablas
        # Tabla ajuste de diferencial de tranformadores
        datos = bloques_separados[encabezados_tabla[2]][2:]
        df_dif =pd.DataFrame(datos)
        df_dif = df_dif.iloc[:, list(range(0, len(encabezados_diferencial_tr)))]
        df_dif.columns = encabezados_diferencial_tr
        df_dif = df_dif.replace("-", nan)
        df_dif = df_dif.dropna(subset = ['Funcion_proteccion'], axis = 0, inplace= False)
        # Tablas de datos de trafo
        datos = bloques_separados[encabezados_tabla[0]][1:]
        df_data =pd.DataFrame(datos)
        df_parametros = df_data.iloc[:, [0,2]]
        df_parametros = df_parametros.dropna(subset = df_parametros.columns[0], axis = 0, inplace= False)
        df_parametros.columns = ["parametro", "valor"]
        df_trafo = df_data.iloc[:, [6,8,10,12]]
        col1 = df_trafo[df_trafo.columns.tolist()[0]].tolist()
        col2 = df_trafo[df_trafo.columns.tolist()[1]].tolist()
        col3 = df_trafo[df_trafo.columns.tolist()[2]].tolist()
        col4 = df_trafo[df_trafo.columns.tolist()[3]].tolist()
        col_n1 = col1 + col3
        col_n2 = col2 + col4
        df_trafo = pd.DataFrame()
        df_trafo['descripcion'] = col_n1
        df_trafo['valores'] = col_n2
        df_trafo = df_trafo.dropna(subset=['descripcion'])
        # Comentarios
        datos = bloques_separados[encabezados_tabla[1]][1:]
        df_com =pd.DataFrame(datos)
        df_com = df_com.iloc[:, [0]]
        df_com.dropna(axis = 0, inplace= True)
        diccionario_dfs[hoja] = [df_dif, df_parametros, df_trafo, df_com]
    print('='*80)
    return diccionario_dfs

separadores_p009 = {
        'Tabla_1':['AJUSTES PROTECCION DIFERENCIAL DE REACTORES', 'AJUSTES PROTECCIÓN DIFERENCIAL DE REACTORES'],
        'Tabla_2':['FUNCION DE PROTECCION', 'FUNCIÓN DE PROTECCIÓN', 'FUNCION', 'FUNCIÓN'],
        'Tabla_3':['COMENTARIOS']
                }

encabezados_diferencial_reactores = [
        'Funcion_proteccion',
        'Principal/Respaldo', 'Fabricante', 'Tipo', # DESCRIPCION RELE
        'rct_at','rct_bt', # RELACIONES 
        'pu1', 's1', 's2', 'pu2', 't_ms', 
        'Observaciones'
                ]

posibles_encabezados_p009 = [x for y in separadores_p009.values() for x in y]
def P009_raw(ruta_excel):
    diccionario_dfs = {}
    # --- LECTURA P003 ---
    print(f'\n{'='*80}')
    print(f'Nombre excel: {Path(ruta_excel).stem}')
    excel = openpyxl.load_workbook(Path(ruta_excel), data_only = True)
    print('='*80)
    nombres_hojas = excel.sheetnames

    for hoja in nombres_hojas[1:]:
        
        # activamos la hoja
        hoja_activa = excel[hoja]
        print(f'Leyendo hoja: {hoja}.')
        
        # Leemos los margenes inferiores de cada tabla de la hoja
        encabezados_tabla = []
        parametros_tabla = {}
        for rango in hoja_activa.merged_cells.ranges:
            min_col, min_row, _, _ = rango.bounds
            contenido_celda = hoja_activa.cell(min_row, min_col).value
            contenido_limpio = str(contenido_celda).strip().upper()
            if contenido_limpio in posibles_encabezados_p009:
                parametros_tabla[contenido_limpio] = [min_row]
                encabezados_tabla.append(contenido_limpio)
            else: continue
        encabezados_tabla.sort()
        parametros_ordenados = dict(sorted(parametros_tabla.items(),key = lambda item: item[1]))
        
        # Leemos los parametros superiores de las tablas
        items = list(parametros_ordenados.items())
        parametros_nuevos = {}
        for i in range(len(items)):
            clave_actual, principio_actual = items[i]
            if not clave_actual == 'COMENTARIOS':
                _, principio_siguiente = items[i+1]
                final_actual = int(principio_siguiente[0]) - 1
                parametros_nuevos[clave_actual] = {'in':int(principio_actual[0]),
                                                'ou':int(final_actual)}
            else:
                final_actual = hoja_activa.max_row
                parametros_nuevos[clave_actual] = {'in':int(principio_actual[0]),
                                                'ou':int(final_actual)}
        
        # Separamos por bloque (encabezado)
        bloques_separados = {}
        for llave, valor in parametros_nuevos.items():
            tabla_aux = []
            for fila in hoja_activa.iter_rows( min_row = valor['in'], max_row = valor['ou'],
                                                values_only= True):
                tabla_aux.append(fila)
            bloques_separados[llave] = tabla_aux
        
        # Constuimos las tablas
        # Tabla ajuste de diferencial de reactores
        datos = bloques_separados[encabezados_tabla[2]][2:]
        df_dif_R =pd.DataFrame(datos)
        df_dif_R.drop(columns = df_dif_R.columns.tolist()[5], inplace = True)
        df_dif_R = df_dif_R.iloc[:, list(range(0, len(encabezados_diferencial_reactores)))]
        df_dif_R.columns = encabezados_diferencial_reactores
        df_dif_R = df_dif_R.replace("-", nan)
        df_dif_R = df_dif_R.dropna(subset = ['Funcion_proteccion'], axis = 0, inplace= False)
        
        # Tablas de datos de trafo
        datos = bloques_separados[encabezados_tabla[0]][1:]
        df_data =pd.DataFrame(datos)
        df_parametros = df_data.iloc[:, [0,2]]
        df_parametros = df_parametros.dropna(subset = df_parametros.columns[0], axis = 0, inplace= False)
        df_parametros.columns = ["parametro", "valor"]
        
        # Comentarios
        datos = bloques_separados[encabezados_tabla[1]][1:]
        df_com =pd.DataFrame(datos)
        df_com = df_com.iloc[:, [0]]
        df_com.dropna(axis = 0, inplace= True)
        diccionario_dfs[hoja] = [df_dif_R, df_parametros, df_com]
    print('='*80)
    return diccionario_dfs

separadores_p013 = {
        'Tabla_1':['AJUSTES PROTECCION DE BAJA  Y SOBRE FRECUENCIA', 'AJUSTES PROTECCIÓN DE BAJA Y SOBRE FRECUENCIA',
                'AJUSTES PROTECCIÓN DE BAJA Y SOBRE FRECUENCIA'],
        'Tabla_2':['FUNCION DE PROTECCION', 'FUNCIÓN DE PROTECCIÓN', 'FUNCION', 'FUNCIÓN'],
        'Tabla_3':['COMENTARIOS']
                }

encabezados_bs_frecuencia = [
        'Funcion_proteccion',
        'Principal/Respaldo', 'Fabricante', 'Tipo', # DESCRIPCION RELE
        'frec','grad', 't_ms', 'Observaciones'
                ]

posibles_encabezados_p013 = [x for y in separadores_p013.values() for x in y]

def P013_raw(ruta_excel):
    diccionario_dfs = {}
    # --- LECTURA P003 ---
    print(f'\n{'='*80}')
    print(f'Nombre excel: {Path(ruta_excel).stem}')
    excel = openpyxl.load_workbook(Path(ruta_excel), data_only = True)
    print('='*80)
    nombres_hojas = excel.sheetnames

    for hoja in nombres_hojas[1:]:
        
        # activamos la hoja
        hoja_activa = excel[hoja]
        print(f'Leyendo hoja: {hoja}.')
        
        # Leemos los margenes inferiores de cada tabla de la hoja
        encabezados_tabla = []
        parametros_tabla = {}
        for rango in hoja_activa.merged_cells.ranges:
            min_col, min_row, _, _ = rango.bounds
            contenido_celda = hoja_activa.cell(min_row, min_col).value
            contenido_limpio = str(contenido_celda).strip().upper()
            if contenido_limpio in posibles_encabezados_p013:
                parametros_tabla[contenido_limpio] = [min_row]
                encabezados_tabla.append(contenido_limpio)
            else: continue
        encabezados_tabla.sort()
        parametros_ordenados = dict(sorted(parametros_tabla.items(),key = lambda item: item[1]))
        
        # Leemos los parametros superiores de las tablas
        items = list(parametros_ordenados.items())
        parametros_nuevos = {}
        for i in range(len(items)):
            clave_actual, principio_actual = items[i]
            if not clave_actual == 'COMENTARIOS':
                _, principio_siguiente = items[i+1]
                final_actual = int(principio_siguiente[0]) - 1
                parametros_nuevos[clave_actual] = {'in':int(principio_actual[0]),
                                                'ou':int(final_actual)}
            else:
                final_actual = hoja_activa.max_row
                parametros_nuevos[clave_actual] = {'in':int(principio_actual[0]),
                                                'ou':int(final_actual)}
        
        # Separamos por bloque (encabezado)
        bloques_separados = {}
        for llave, valor in parametros_nuevos.items():
            tabla_aux = []
            for fila in hoja_activa.iter_rows( min_row = valor['in'], max_row = valor['ou'],
                                                values_only= True):
                tabla_aux.append(fila)
            bloques_separados[llave] = tabla_aux
        # Constuimos las tablas
        # Tabla ajuste de diferencial de reactores
        datos = bloques_separados[encabezados_tabla[2]][2:]
        df_sbf =pd.DataFrame(datos)
        df_sbf = df_sbf.iloc[:, list(range(0, len(encabezados_bs_frecuencia)))]
        df_sbf.columns = encabezados_bs_frecuencia
        df_sbf = df_sbf.replace("-", nan)
        df_sbf = df_sbf.dropna(subset = ['Funcion_proteccion'], axis = 0, inplace= False)
        # Tablas de datos de trafo
        datos = bloques_separados[encabezados_tabla[0]][1:]
        df_data =pd.DataFrame(datos)
        df_parametros = df_data.iloc[:, [0,2]]
        df_parametros = df_parametros.dropna(subset = df_parametros.columns[0], axis = 0, inplace= False)
        df_parametros.columns = ["parametro", "valor"]
        # Comentarios
        datos = bloques_separados[encabezados_tabla[1]][1:]
        df_com =pd.DataFrame(datos)
        df_com = df_com.iloc[:, [0]]
        df_com.dropna(axis = 0, inplace= True)
        diccionario_dfs[hoja] = [df_sbf, df_parametros, df_com]
    print('='*80)
    return diccionario_dfs