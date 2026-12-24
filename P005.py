from Lector_forms import p005_raw
from Lector_id import (indices_referencia, limppieza_nombres_se, equipos_compensacion,
                    concatenacar_lines)
import pandas as pd
from numpy import nan
from Funciones import (coincidir, coincidir_se, estandarizar_lista, merge_estandar, buscar_llave,
                    procesar_diccionarios2, convertir_excel, formatear_comentarios)
from Diccionarios import (COLUMNAS_PARAMETROS_P5, DICCIONARIO_P005_DTA, COLUMNAS_ASIN,
                        DICCIONARIO_P005_D2, FUNCION_RELE, MARCAS_RELES, MODELOS_RELES,
                        ORDEN_PROTECCION, TIPO_TENSION, COLUMNAS_ARC, DICCIONARIO_P005_D3,
                        TIPO_RECIERRE, COLUMNAS_COMENTARIOS, DICCIONARIO_P001_COM)

# Lectura y proceso de ids de componentes
(id_agentes, id_autotrafos, id_cap_shunt, id_cap_serie, _,
                _, id_lineas, id_lineas_equivalentes, id_react_barra, id_react_linea,
                id_trf_2_devandos, id_trf_3_devandos, id_trf_zig_zag, _, id_subestaciones, 
                id_interruptores, _) = indices_referencia()
abreviacion = input('ingrese la abreviacion del agente:\n').strip().lower()

id_subestaciones = limppieza_nombres_se(id_subestaciones)
id_lineas = concatenacar_lines(id_lineas, id_lineas_equivalentes)
id_lineas = id_lineas[['NOMBRE_COMPONENTE', 'PK_COD_COMPONENTE']].copy()
id_componentes = equipos_compensacion(id_autotrafos, id_cap_shunt, id_cap_serie, 
            id_react_barra, id_react_linea, id_trf_2_devandos, id_trf_3_devandos,
            id_trf_zig_zag)
id_interruptores.rename(columns = {'Código' : 'NOMBRE_COMPONENTE'}, inplace = True)
id_componentes = pd.concat([id_lineas, id_componentes, id_interruptores])
lista_componentes = id_componentes['NOMBRE_COMPONENTE'].tolist()
lista_agentes = id_agentes["Descripción"].dropna().tolist()
subestaciones = id_subestaciones['nombres_se'].tolist()
lista_subestaciones = [' '.join([palabra for palabra in texto.split() if palabra != 'Subestación']) for texto in subestaciones]

# Lectura de los formularios
ruta_excel = r"C:\Users\AUGUSTO\Desktop\Trabajos\4. Pasantia_CNDC_(Operaciones)\2. Scripts\2. Forms_procesados\5. P005\P004 RECONEXION Y SINCRONISMO 22_11_2020.xlsx"
formularios_p005 = p005_raw(ruta_excel)

fp_p005 = {}
for llave, valor in formularios_p005.items():
    (df_sin, df_rec, df_data, df_com) = valor
    # Validación parámetros
    if df_data.empty:
        print(f"{llave}: dataframe de parámetros vacío.")
        continue
    if "valor" not in df_data.columns:
        print(f"{llave}: no existe la columna 'valor' en parámetros.")
        continue
    datos_parametros = (df_data["valor"].tolist())
    if len(datos_parametros) < 4:
        print(f"{llave}: parámetros incompletos.")
        continue
    componente_raw = datos_parametros[2]
    componente = coincidir(componente_raw, lista_componentes, "componente", 90)
    fp_p005[llave] = [df_sin, df_rec, df_data, df_com,
            componente, componente_raw]

set_aux = set([])
p0051 = {}
p0052 = {}
for llave, valor in fp_p005.items():
    (df_sincronismo, df_recierre, df_datos, df_comentarios,
            componente, componente_raw) = valor
    print("=" * 80)
    print(f"Procesando hoja: {llave}")
    print(f"Componente original : {componente_raw}")
    print(f"Componente validado : {componente}")
    subestacion_print = df_datos["valor"].tolist()[1]

    # FILTRO PRINCIPAL
    if componente is None:
        print(f"{llave}: componente no encontrado de la se [{subestacion_print}], Se omite la hoja.")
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
    df_p005_dta = pd.DataFrame([datos_parametros], columns=[
        'agente', 'se', 'componente', 'Interruptor que dispara'])
    df_p005_dta["agente"] = codigo_agente
    df_p005_dta["decl"] = 1
    df_p005_dta["vers"] = 0
    df_p005_dta = merge_estandar(df_p005_dta, id_componentes, lista_componentes,
        componente, COLUMNAS_PARAMETROS_P5, DICCIONARIO_P005_DTA, "NOMBRE_COMPONENTE")
    df_p005_dta["INTERRUPTOR_DISPARA"] = df_p005_dta["INTERRUPTOR_DISPARA"].str.replace('-', ',')
    
    if df_p005_dta.empty:
        df_p005_dta = pd.DataFrame()

    # PROCESAMIENTO AJUSTES FALLA INTERRUPTOR
    if not df_sincronismo.empty:
        df_sincronismo = (df_sincronismo.copy())
        df_sincronismo["agente"] = codigo_agente
        df_sincronismo["decl"] = 1
        df_sincronismo["componente"] = componente
        df_sincronismo["vers"] = 0
        df_sincronismo = merge_estandar(df_sincronismo, id_componentes,
            lista_componentes, componente, COLUMNAS_ASIN, DICCIONARIO_P005_D2, "NOMBRE_COMPONENTE")
        if not df_sincronismo.empty:
            if ("FUNCION_PROT" in df_sincronismo.columns):
                df_sincronismo["FUNCION_PROT"] = (df_sincronismo["FUNCION_PROT"]
                    .apply(buscar_llave, args=(FUNCION_RELE, False)))
            if ("FUNCION_RELE" in df_sincronismo.columns):
                df_sincronismo["FUNCION_RELE"] = (df_sincronismo["FUNCION_RELE"]
                    .apply(buscar_llave, args=(ORDEN_PROTECCION, False)))
            if ("FABRICANTE" in df_sincronismo.columns):
                df_sincronismo["FABRICANTE"] = (df_sincronismo["FABRICANTE"]
                    .apply(buscar_llave, args=(MARCAS_RELES, True)))
            if ("MODELO" in df_sincronismo.columns):
                df_sincronismo["MODELO"] = (df_sincronismo["MODELO"]
                    .apply(buscar_llave, args=(MODELOS_RELES, True)))
            if ("AJU_LVBM" in df_sincronismo.columns):
                df_sincronismo["AJU_LVBM"] = (df_sincronismo["AJU_LVBM"]
                    .apply(buscar_llave, args=(TIPO_TENSION, True)))
            if ("AJU_LMBV" in df_sincronismo.columns):
                df_sincronismo["AJU_LMBV"] = (df_sincronismo["AJU_LMBV"]
                    .apply(buscar_llave, args=(TIPO_TENSION, True)))
            if ("AJU_LVBV" in df_sincronismo.columns):
                df_sincronismo["AJU_LVBV"] = (df_sincronismo["AJU_LVBV"]
                    .apply(buscar_llave, args=(TIPO_TENSION, True)))
            if ("OBSERVACIONES" in df_sincronismo.columns):
                df_sincronismo["OBSERVACIONES"] = df_sincronismo["OBSERVACIONES"].apply(formatear_comentarios)
            if df_sincronismo.empty:
                df_sincronismo = pd.DataFrame()
    
    # PROCESAMIENTO Reclosure
    if not df_recierre.empty:
        df_recierre = (df_recierre.copy())
        df_recierre["agente"] = codigo_agente
        df_recierre["decl"] = 1
        df_recierre["componente"] = componente
        df_recierre["vers"] = 0
        df_recierre = merge_estandar(df_recierre, id_componentes,
            lista_componentes, componente, COLUMNAS_ARC, DICCIONARIO_P005_D3, "NOMBRE_COMPONENTE")
        if not df_recierre.empty:
            if ("FUNCION_PROT" in df_recierre.columns):
                df_recierre["FUNCION_PROT"] = (df_recierre["FUNCION_PROT"]
                    .apply(buscar_llave, args=(FUNCION_RELE, False)))
            if ("FUNCION_RELE" in df_recierre.columns):
                df_recierre["FUNCION_RELE"] = (df_recierre["FUNCION_RELE"]
                    .apply(buscar_llave, args=(ORDEN_PROTECCION, False)))
            if ("FABRICANTE" in df_recierre.columns):
                df_recierre["FABRICANTE"] = (df_recierre["FABRICANTE"]
                    .apply(buscar_llave, args=(MARCAS_RELES, True)))
            if ("MODELO" in df_recierre.columns):
                df_recierre["MODELO"] = (df_recierre["MODELO"]
                    .apply(buscar_llave, args=(MODELOS_RELES, True)))
            if ("T_RECIERRE" in df_recierre.columns):
                df_recierre["T_RECIERRE"] = (df_recierre["T_RECIERRE"]
                    .apply(buscar_llave, args=(TIPO_RECIERRE, True)))
            if ("OBSERVACIONES" in df_recierre.columns):
                df_recierre["OBSERVACIONES"] = df_recierre["OBSERVACIONES"].apply(formatear_comentarios)
            if df_recierre.empty:
                df_recierre = pd.DataFrame()
    
    # COMENTARIOS
    if not df_comentarios.empty:
        df_comentarios = (df_comentarios.copy())
        df_comentarios.rename(columns={0: "Comentarios"}, inplace=True)
        df_comentarios["ai"] = nan
        df_comentarios["agente"] = codigo_agente
        df_comentarios["decl"] = 1
        df_comentarios["componente"] = componente
        df_comentarios["vers"] = 0
        df_comentarios["Imagen"] = nan
        df_comentarios = merge_estandar(df_comentarios, id_componentes, lista_componentes,
            componente, COLUMNAS_COMENTARIOS, DICCIONARIO_P001_COM, "NOMBRE_COMPONENTE")
        df_comentarios['COMENTARIO'] = df_comentarios['COMENTARIO'].apply(formatear_comentarios)
    else:
        df_comentarios = pd.DataFrame()

    # Repartimos la informacion
    x = [df_p005_dta, df_sincronismo, df_recierre, df_comentarios]

    if not {componente}.issubset(set_aux):
        set_aux.add(componente)
        p0051[componente] = x
    else:
        p0052[componente] = x
# EXPORTACIÓN
print("=" * 80)
print("EXPORTANDO RESULTADOS")
print("=" * 80)

Prmt1, AjstSin1, AjstRec1, Cmt1 = procesar_diccionarios2(p0051)
Prmt2, AjstSin2, AjstRec2, Cmt2 = procesar_diccionarios2(p0052)
ruta_salida = rf"C:\Users\AUGUSTO\Desktop\Trabajos\4. Pasantia_CNDC_(Operaciones)\2. Scripts\3. Forms_quantum\5. P005"

convertir_excel(Prmt1, ruta_salida, f'P0051_DTA_{abreviacion}.xlsx')
convertir_excel(AjstSin1, ruta_salida, f'P0051_D2_{abreviacion}.xlsx')
convertir_excel(AjstRec1, ruta_salida, f'P0051_D3_{abreviacion}.xlsx')
convertir_excel(Cmt1, ruta_salida, f'P0051_N_{abreviacion}.xlsx')
convertir_excel(Prmt2, ruta_salida, f'P0052_DTA_{abreviacion}.xlsx')
convertir_excel(AjstSin2, ruta_salida, f'P0052_D2_{abreviacion}.xlsx')
convertir_excel(AjstRec2, ruta_salida, f'P0052_D3_{abreviacion}.xlsx')
convertir_excel(Cmt2, ruta_salida, f'P0052_N_{abreviacion}.xlsx')
print("=" * 80)