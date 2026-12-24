#%%
from pathlib import Path
import openpyxl

from Lector_id import indices_referencia
from Lector_forms import P002_raw
import pandas as pd
from numpy import nan
from pathlib import Path
from Funciones import coincidir, estandarizar_lista, merge_estandar, buscar_llave, formatear_comentarios

from Diccionarios import ( DICCIONARIO_P002_DTA, COLUMNAS_PARAMETROS_P2, DICCIONARIO_P002_D2,
    COLUMNAS_FI, FUNCION_RELE, ORDEN_PROTECCION, MARCAS_RELES, MODELOS_RELES, COLUMNAS_COMENTARIOS,
    DICCIONARIO_P001_COM)

(id_agentes,_, _, _, _, _, _,_, _, _, _, _, _, _,_,_, id_nodos) = indices_referencia()

# RUTAS
ruta_excel = rf"C:\Users\AUGUSTO\Desktop\Trabajos\4. Pasantia_CNDC_(Operaciones)\2. Scripts\2. Forms_procesados\2. P002\ETR_P002 PROTECCION FALLA INTERRUPTOR.xlsx"

#%%
# --- CONSTANTES ---
separadores_p002 = {
        'Tabla_1':['AJUSTES PROTECCIÓN DE FALLA INTERRUPTOR', 'AJUSTES PROTECCION DE FALLA INTERRUPTOR'],
        'Tabla_2':['FUNCIÓN DE PROTECCIÓN'],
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

print(f'\n{'='*80}')
print(f'Nombre excel: {Path(ruta_excel).stem}')
excel = openpyxl.load_workbook(Path(ruta_excel), data_only = True)
nombres_hojas = excel.sheetnames
print('='*80)
diccionario_dfs = {}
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
    diccionario_dfs[hoja] = [df_dta, df_fi, df_com]
print('='*80)