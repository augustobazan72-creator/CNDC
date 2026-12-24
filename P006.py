from Lector_forms import P006_raw
from Lector_id import (indices_referencia, limppieza_nombres_se,
                    concatenacar_lines, unir_indices)
import pandas as pd
from numpy import nan
from Funciones import (coincidir, coincidir_se, estandarizar_lista, merge_estandar, buscar_llave,
                    procesar_diccionarios, convertir_excel, formatear_comentarios)
from Diccionarios import (COLUMNAS_PARAMETROS_P5, DICCIONARIO_P005_DTA,COLUMNAS_ASBV, DICCIONARIO_P006_D2,
                    FUNCION_RELE, MARCAS_RELES, MODELOS_RELES, ORDEN_PROTECCION, TIPOS_CURVA,
                    COLUMNAS_COMENTARIOS, DICCIONARIO_P001_COM)

# Lectura y proceso de ids de componentes
(id_agentes, id_autotrafos, id_cap_shunt, id_cap_serie, _, _, id_lineas, id_lineas_equivalentes,
    id_react_barra, id_react_linea, id_trf_2_devandos, id_trf_3_devandos,
    id_trf_zig_zag, _, id_subestaciones,  id_interruptores, _) = indices_referencia()
abreviacion = input('ingrese la abreviacion del agente:\n').strip().lower()

id_subestaciones = limppieza_nombres_se(id_subestaciones)
id_interruptores.rename(columns = {'Código' : 'NOMBRE_COMPONENTE'}, inplace = True)
id_lineas = concatenacar_lines(id_lineas, id_lineas_equivalentes)
id_lineas = id_lineas[['NOMBRE_COMPONENTE', 'PK_COD_COMPONENTE']].copy()
id_componentes = unir_indices([id_autotrafos, id_react_barra, id_cap_shunt, id_cap_serie,
        id_react_linea, id_trf_2_devandos, id_trf_3_devandos, id_trf_zig_zag, id_interruptores],
        ['NOMBRE_COMPONENTE', 'PK_COD_COMPONENTE'])
lista_lineas = id_lineas['NOMBRE_COMPONENTE'].tolist()
id_componentes_general = unir_indices([id_lineas, id_componentes],
        ['NOMBRE_COMPONENTE', 'PK_COD_COMPONENTE'])
lista_componentes_res = id_componentes['NOMBRE_COMPONENTE'].tolist()
lista_componentes = lista_componentes_res + lista_lineas
lista_agentes = id_agentes["Descripción"].dropna().tolist()
subestaciones = id_subestaciones['nombres_se'].tolist()
lista_subestaciones = [' '.join([palabra for palabra in texto.split() if palabra != 'Subestación']) for texto in subestaciones]

# Lectura de los formularios
rutas = [rf"C:\Users\AUGUSTO\Desktop\Trabajos\4. Pasantia_CNDC_(Operaciones)\2. Scripts\2. Forms_procesados\6. P006\P004 PROTECCIÓN SOBREVOLTAJE LINEA PUN-UYU, LIT-SCR.xlsx"]
formulario_p006 = P006_raw(rutas)

fp_p006 = {}
for llave, valor in formulario_p006.items():
    (df_dta, df_bsv, df_com) = valor
    if df_dta.empty:
        print(f"{llave}: dataframe de parámetros vacío.")
        continue
    if "valor" not in df_dta.columns:
        print(f"{llave}: no existe la columna 'valor' en parámetros.")
        continue
    datos_parametros = (df_dta["valor"].tolist())
    if len(datos_parametros) < 4:
        print(f"{llave}: parámetros incompletos.")
        continue
    componente_raw = datos_parametros[2]
    componente = coincidir(componente_raw, lista_lineas, "linea", 90)
    if componente == None:
        componente_1 = coincidir(componente_raw, lista_componentes_res, "componente", 90)
        if componente_1 == None:
            identificador = [None, None]
        else:
            identificador = [componente_1, 'DMS']
    else:
        identificador = [componente, 'LT']
    fp_p006[llave] = [df_dta, df_bsv, df_com,
            identificador, componente_raw]

set_aux = set([])
p0061 = {}
p0062 = {}
p0063 = {}

for llave, valor in fp_p006.items():
    (df_datos, BS_tension, df_comentarios,
            identificador, componente_raw) = valor
    componente, tipo = identificador 
    print("=" * 80)
    print(f"Procesando hoja: {llave}")
    print(f"Componente original : {componente_raw}")
    print(f"Componente validado : {componente}")
    # FILTRO PRINCIPAL
    if componente is None:
        print(f"{llave}: componente no encontrado, Se omite la hoja.")
        continue
    if componente not in lista_componentes:
        print(f"{llave}: el componente [{componente}] no existe en la base de interruptores.")
        continue
    # PROCESAMIENTO DE PARÁMETROS
    datos_parametros = df_datos["valor"].tolist()
    agente_raw = datos_parametros[0]
    subestacion_raw = datos_parametros[1]
    agente = coincidir(agente_raw, lista_agentes, "agente", 80)
    subestacion = coincidir_se(subestacion_raw, lista_subestaciones, "Subestacion", 80)
    subestacion = f'Subestación {subestacion}'

    if agente is None:
        print(f"{llave}: agente no encontrado, Se omite la hoja.")
        continue

    # Buscar código del agente
    resultado_agente = id_agentes.loc[id_agentes["Descripción"] == agente]
    if resultado_agente.empty:
        print(f"{llave}: no se encontró el agente [{agente}] en la base.")
        continue
    codigo_agente = str(resultado_agente.iloc[0]["PK_COD_COMPONENTE"])

    # Buscar código de la se
    resultado_estacion = id_subestaciones.loc[id_subestaciones["nombres_se"] == subestacion]
    if resultado_estacion.empty:
        print(f"{llave}: no se encontró la se [{subestacion}] en la base.")
        continue
    codigo_se = str(resultado_estacion.iloc[0]["PK_COD_COMPONENTE"])
    # Interruptores que dispara
    interruptores_disparan = (datos_parametros[3])
    interruptores = estandarizar_lista(interruptores_disparan)
    
    # DF P005 DTA
    datos_parametros[0] = codigo_agente
    datos_parametros[1] = codigo_se
    datos_parametros[2] = componente
    datos_parametros[3] = interruptores
    p006_dta = pd.DataFrame([datos_parametros], columns=[
        'agente', 'se', 'componente', 'Interruptor que dispara'])
    p006_dta["agente"] = codigo_agente
    p006_dta["decl"] = 1
    p006_dta["vers"] = 0
    p006_dta = merge_estandar(p006_dta, id_componentes_general, lista_componentes,
        componente, COLUMNAS_PARAMETROS_P5, DICCIONARIO_P005_DTA, "NOMBRE_COMPONENTE")
    
    if p006_dta.empty:
        p006_dta = pd.DataFrame()

    # PROCESAMIENTO AJUSTES DE BAJA Y SOBRETENSION
    if not BS_tension.empty:
        BS_tension = (BS_tension.copy())
        BS_tension["agente"] = codigo_agente
        BS_tension["decl"] = 1
        BS_tension["componente"] = componente
        BS_tension["vers"] = 0
        BS_tension = merge_estandar(BS_tension, id_componentes_general,
            lista_componentes, componente, COLUMNAS_ASBV, DICCIONARIO_P006_D2, "NOMBRE_COMPONENTE")
        if not BS_tension.empty:
            if ("FUNCION_PROT" in BS_tension.columns):
                BS_tension["FUNCION_PROT"] = (BS_tension["FUNCION_PROT"]
                    .apply(buscar_llave, args=(FUNCION_RELE, False)))
            if ("FUNCION_RELE" in BS_tension.columns):
                BS_tension["FUNCION_RELE"] = (BS_tension["FUNCION_RELE"]
                    .apply(buscar_llave, args=(ORDEN_PROTECCION, False)))
            if ("FABRICANTE" in BS_tension.columns):
                BS_tension["FABRICANTE"] = (BS_tension["FABRICANTE"]
                    .apply(buscar_llave, args=(MARCAS_RELES, True)))
            if ("MODELO" in BS_tension.columns):
                BS_tension["MODELO"] = (BS_tension["MODELO"]
                    .apply(buscar_llave, args=(MODELOS_RELES, True)))
            if ("AJU_CURVA" in BS_tension.columns):
                BS_tension["AJU_CURVA"] = (BS_tension["AJU_CURVA"]
                    .apply(buscar_llave, args=(TIPOS_CURVA, True)))
            # if ("AJU_NORMA" in BS_tension.columns):
            #     BS_tension["AJU_NORMA"] = (BS_tension["AJU_NORMA"]
            #         .apply(buscar_llave, args=(TIPO_TENSION, True)))
            if ("OBSERVACIONES" in BS_tension.columns):
                BS_tension["OBSERVACIONES"] = BS_tension["OBSERVACIONES"].apply(formatear_comentarios)
            if BS_tension.empty:
                BS_tension = pd.DataFrame()
    
    # COMENTARIOS
    if not df_comentarios.empty:
        df_comentarios = (df_comentarios.copy())
        df_comentarios.rename(columns={0: "Comentarios"}, inplace=True)
        df_comentarios["agente"] = codigo_agente
        df_comentarios["decl"] = 1
        df_comentarios["componente"] = componente
        df_comentarios["vers"] = 0
        df_comentarios["Imagen"] = nan
        df_comentarios = merge_estandar(df_comentarios, id_componentes_general, lista_componentes,
            componente, COLUMNAS_COMENTARIOS, DICCIONARIO_P001_COM, "NOMBRE_COMPONENTE")
        df_comentarios['COMENTARIO'] = df_comentarios['COMENTARIO'].apply(formatear_comentarios)
    else:
        df_comentarios = pd.DataFrame()

    # Repartimos la informacion
    x = [p006_dta, BS_tension, df_comentarios]
    if tipo == 'LT':
        if not {componente}.issubset(set_aux):
            set_aux.add(componente)
            p0061[componente] = x
        else:
            p0062[componente] = x
    else:
        p0063[componente] = x

# EXPORTACIÓN
print("=" * 80)
print("EXPORTANDO RESULTADOS")
print("=" * 80)

Prmt1, AjstBYSV1, Cmt1 = procesar_diccionarios(p0061)
Prmt2, AjstBYSV2, Cmt2 = procesar_diccionarios(p0062)
Prmt3, AjstBYSV3, Cmt3 = procesar_diccionarios(p0063)

ruta_salida = rf"C:\Users\AUGUSTO\Desktop\Trabajos\4. Pasantia_CNDC_(Operaciones)\2. Scripts\3. Forms_quantum\6. P006"

convertir_excel(Prmt1, ruta_salida, f'P0061_DTA_{abreviacion}.xlsx')
convertir_excel(AjstBYSV1, ruta_salida, f'P0061_D2_{abreviacion}.xlsx')
convertir_excel(Cmt1, ruta_salida, f'P0061_N_{abreviacion}.xlsx')
convertir_excel(Prmt2, ruta_salida, f'P0062_DTA_{abreviacion}.xlsx')
convertir_excel(AjstBYSV2, ruta_salida, f'P0062_D2_{abreviacion}.xlsx')
convertir_excel(Cmt2, ruta_salida, f'P0062_N_{abreviacion}.xlsx')
convertir_excel(Prmt3, ruta_salida, f'P0063_DTA_{abreviacion}.xlsx')
convertir_excel(AjstBYSV3, ruta_salida, f'P0063_D2_{abreviacion}.xlsx')
convertir_excel(Cmt3, ruta_salida, f'P0063_N_{abreviacion}.xlsx')
print("=" * 80)