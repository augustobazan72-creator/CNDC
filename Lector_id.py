import pandas as pd
from pathlib import Path

#--- Lectura Indices ---

ruta_indices = rf'C:\Users\AUGUSTO\Desktop\Trabajos\4. Pasantia_CNDC_(Operaciones)\2. Scripts\1. Indices de referencia'
ruta_indices = Path(ruta_indices)
encabezados_1 = ['NOMBRE_AGENTE', 'NOMBRE_COMPONENTE', 'PK_COD_COMPONENTE', 'DESCRIPCION_COMPONENTE']
encabezados_2 = ['NOMBRE_COMPONENTE', 'PK_COD_COMPONENTE', 'DESCRIPCION_COMPONENTE']
encabezados_3 = ['CODIGO_UNICO', 'PK_COD_COMPONENTE', 'DESCRIPCION']

diccionario_equivalencias = {
    'id_Agentes.xlsx'   : ['id_agentes', ['PK_COD_COMPONENTE', 'Código', 'Descripción']],
    'id_Atrf.xlsx'      : ['id_autotrafos', encabezados_1],
    'id_CapShn.xlsx'    : ['id_cap_shunt', encabezados_1],
    'id_CapSre.xlsx'    : ['id_cap_serie', encabezados_1],
    'id_CompSta.xlsx'   : ['id_compensadores_sincronos', encabezados_2],
    'id_gen.xlsx'       : ['id_generadoras', encabezados_3],
    'id_Lne.xlsx'       : ['id_lineas', encabezados_1],
    'id_LneEq.xlsx'     : ['id_lineas_equivalentes', encabezados_1],
    'id_ReacBus.xlsx'   : ['id_react_barra', encabezados_1],
    'id_ReacLne.xlsx'   : ['id_react_linea', encabezados_1],
    'id_Tr2.xlsx'       : ['id_trf_2_devandos', encabezados_1],
    'id_Tr3.xlsx'       : ['id_trf_3_devandos', encabezados_1],
    'id_TrZZ.xlsx'      : ['id_trf_zig_zag', encabezados_1],
    'id_UndGen.xlsx'    : ['id_unidades_gen', encabezados_1],
    'id_Se.xlsx'        : ['id_subestaciones', ['Código', 'Descripción', 'PK_COD_COMPONENTE']],
    'id_Int.xlsx'       : ['id_interruptores', ['Código', 'PK_COD_COMPONENTE']],
    'id_barras.xlsx'    : ['id_nodos', ['Código', 'PK_COD_COMPONENTE']]
}

def indices_referencia():
    print('='*80)
    print('Lectura de indices')
    print('='*80)
    
    dfs_id = {}
    for llave, valor in diccionario_equivalencias.items():
        print(f'archivo: {valor[0]}')
        ruta_archivo = ruta_indices/llave
        df = pd.read_excel(Path(ruta_archivo), usecols=valor[1])
        dfs_id[valor[0]] = df

    #--- Desempaquetado del diccionario ---
    id_agentes = dfs_id['id_agentes']
    id_autotrafos = dfs_id['id_autotrafos']
    id_cap_shunt = dfs_id['id_cap_shunt']
    id_cap_serie = dfs_id['id_cap_serie']
    id_compensadores_sincronos = dfs_id['id_compensadores_sincronos']
    id_generadoras = dfs_id['id_generadoras']
    id_lineas = dfs_id['id_lineas']
    id_lineas_equivalentes = dfs_id['id_lineas_equivalentes']
    id_react_barra = dfs_id['id_react_barra']
    id_react_linea = dfs_id['id_react_linea']
    id_trf_2_devandos = dfs_id['id_trf_2_devandos']
    id_trf_3_devandos = dfs_id['id_trf_3_devandos']
    id_trf_zig_zag = dfs_id['id_trf_zig_zag']
    id_unidades_gen = dfs_id['id_unidades_gen']
    id_subestaciones = dfs_id['id_subestaciones']
    id_interruptores = dfs_id['id_interruptores']
    id_nodos = dfs_id['id_nodos']
    print('='*80)
    return (id_agentes, id_autotrafos, id_cap_shunt, id_cap_serie, id_compensadores_sincronos,
                id_generadoras, id_lineas, id_lineas_equivalentes, id_react_barra, id_react_linea,
                id_trf_2_devandos, id_trf_3_devandos, id_trf_zig_zag, id_unidades_gen, id_subestaciones, 
                id_interruptores, id_nodos)

def limppieza_nombres_se(df: pd.DataFrame):
    df['nombres_se'] = df['Descripción'].astype(str).str[11:]
    df['nombres_se'] = df['Descripción'].astype(str).str.strip()
    df.drop(columns = ['Descripción' ], inplace  = True)
    return df

def concatenacar_lines(id_lineas, id_lineas_equivalentes):
    df = pd.concat([id_lineas, id_lineas_equivalentes], axis=0, ignore_index = False)
    return df

def equipos_compensacion(id_autotrafos, id_cap_shunt, id_cap_serie,  id_react_barra, id_react_linea,
                id_trf_2_devandos, id_trf_3_devandos, id_trf_zig_zag):
    
    encabezados = ['NOMBRE_COMPONENTE', 'PK_COD_COMPONENTE']
    lista = [id_autotrafos, id_cap_shunt, id_cap_serie,  id_react_barra, id_react_linea,
                id_trf_2_devandos, id_trf_3_devandos, id_trf_zig_zag]
    dfs_procesados = []
    for tabla in lista:
        df = tabla[encabezados].copy()
        dfs_procesados.append(df)
    df = pd.concat(dfs_procesados, ignore_index= True)
    return df

def unir_indices(lista_dfs, encabezados):
    lista = []
    for df in lista_dfs:
        dfn = df[encabezados].copy()
        lista.append(dfn)
    df_junto =  pd.concat(lista, ignore_index=True)
    return df_junto