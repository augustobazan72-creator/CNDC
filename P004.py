from Lector_forms import P004_raw
import pandas as pd
from numpy import nan
from Diccionarios import (COLUMNAS_PARAMETROS_P4, DICCIONARIO_P004_DTA,
        COLUMNAS_ASBC, DICCIONARIO_P004_D2, FUNCION_RELE, MARCAS_RELES, 
        MODELOS_RELES, ORDEN_PROTECCION, COLUMNAS_COMENTARIOS,
        DICCIONARIO_P001_COM, TIPOS_CURVA, AGENTES)
from Lector_id import indices_referencia, equipos_compensacion, limppieza_nombres_se
from Funciones import (coincidir, coincidir_se, estandarizar_lista, merge_estandar, buscar_llave, 
                    convertir_excel, procesar_diccionarios, formatear_comentarios, 
                    buscar_diccionario)

rutas_excel = [rf"C:\Users\AUGUSTO\Desktop\Trabajos\4. Pasantia_CNDC_(Operaciones)\2. Scripts\8. Forms_unidos\Unidos_procesados\UNIDO_4.xlsx"]

(id_agentes, id_autotrafos, id_cap_shunt, id_cap_serie, _, _, _, _,
    id_react_barra, id_react_linea, id_trf_2_devandos, id_trf_3_devandos,
    id_trf_zig_zag, _, id_subestaciones, id_interruptores, _) = indices_referencia()

id_componentes = equipos_compensacion(id_autotrafos, id_cap_shunt, id_cap_serie,  id_react_barra, id_react_linea,
                id_trf_2_devandos, id_trf_3_devandos, id_trf_zig_zag)
id_subestaciones = limppieza_nombres_se(id_subestaciones)
abreviacion = input('ingrese la abreviacion del agente:\n').strip().lower()

formularios_p004 = P004_raw(rutas_excel)
lista_componentes = id_componentes['NOMBRE_COMPONENTE'].tolist()
lista_agentes = id_agentes["Descripción"].dropna().tolist()
subestaciones = id_subestaciones['nombres_se'].tolist()
lista_subestaciones = [' '.join([palabra for palabra in texto.split() if palabra != 'Subestación']) for texto in subestaciones]

fp_p004 = {}
for llave, valor in formularios_p004.items():
    (df_ajuste_sobrecorriente, df_parametros, df_comentarios) = valor
    # Validación parámetros
    if df_parametros.empty:
        print(f"{llave}: dataframe de parámetros vacío.")
        continue
    if "valor" not in df_parametros.columns:
        print(f"{llave}: no existe la columna 'valor' en parámetros.")
        continue
    datos_parametros = (df_parametros["valor"].tolist())
    if len(datos_parametros) < 4:
        print(f"{llave}: parámetros incompletos.")
        continue
    componente_raw = datos_parametros[2]
    componente = coincidir(componente_raw, lista_componentes, "componente", 90)
    fp_p004[llave] = [df_ajuste_sobrecorriente, df_parametros, df_comentarios,
            componente, componente_raw]

set_aux = set([])
p0041 = {}
p0042 = {}
for llave, valor in fp_p004.items():
    (df_ajuste_sobrecorriente, df_parametros, df_comentarios,
            componente, componente_raw) = valor
    print("=" * 80)
    print(f"Procesando hoja: {llave}")
    print(f"Componente original : {componente_raw}")
    print(f"Componente validado : {componente}")
    subestacion_print = df_parametros["valor"].tolist()[1]

    # FILTRO PRINCIPAL
    if componente is None:
        print(f"{llave}: componente no encontrado, Se omite la hoja.")
        continue
    if componente not in lista_componentes:
        print(f"{llave}: el componente [{componente}] de la se [{subestacion_print}] no existe en la base de interruptores.")
        continue

    # PROCESAMIENTO DE PARÁMETROS
    datos_parametros = df_parametros["valor"].tolist()
    agente_raw = datos_parametros[0]
    subestacion_raw = datos_parametros[1]
    agente_raw = buscar_diccionario(agente_raw, AGENTES)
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

    # DF P004 DTA
    datos_parametros[0] = codigo_agente
    datos_parametros[1] = codigo_se
    datos_parametros[2] = componente
    datos_parametros[3] = interruptores
    df_p004_dta = pd.DataFrame([datos_parametros], columns=[
        'agente', 'se', 'componente', 'Interruptor que dispara'])
    df_p004_dta["agente"] = codigo_agente
    df_p004_dta["decl"] = 1
    df_p004_dta["vers"] = 0
    df_p004_dta = merge_estandar(df_p004_dta, id_componentes, lista_componentes,
        componente, COLUMNAS_PARAMETROS_P4, DICCIONARIO_P004_DTA, "NOMBRE_COMPONENTE")
    df_p004_dta["INTERRUPTOR_DISPARA"] = df_p004_dta["INTERRUPTOR_DISPARA"].str.replace('-', ',')
    
    if df_p004_dta.empty:
        df_p004_dta = pd.DataFrame()

    # PROCESAMIENTO AJUSTES FALLA INTERRUPTOR
    if not df_ajuste_sobrecorriente.empty:
        df_ajuste_sobrecorriente = (df_ajuste_sobrecorriente.copy())
        df_ajuste_sobrecorriente["agente"] = codigo_agente
        df_ajuste_sobrecorriente["decl"] = 1
        df_ajuste_sobrecorriente["componente"] = componente
        df_ajuste_sobrecorriente["vers"] = 0
        df_ajuste_sobrecorriente = merge_estandar(df_ajuste_sobrecorriente, id_componentes,
            lista_componentes, componente, COLUMNAS_ASBC, DICCIONARIO_P004_D2, "NOMBRE_COMPONENTE")
        if not df_ajuste_sobrecorriente.empty:
            if ("FUNCION_PROT" in df_ajuste_sobrecorriente.columns):
                df_ajuste_sobrecorriente["FUNCION_PROT"] = (df_ajuste_sobrecorriente["FUNCION_PROT"]
                    .apply(buscar_llave, args=(FUNCION_RELE, False)))
            if ("FUNCION_RELE" in df_ajuste_sobrecorriente.columns):
                df_ajuste_sobrecorriente["FUNCION_RELE"] = (df_ajuste_sobrecorriente["FUNCION_RELE"]
                    .apply(buscar_llave, args=(ORDEN_PROTECCION, False)))
            if ("FABRICANTE" in df_ajuste_sobrecorriente.columns):
                df_ajuste_sobrecorriente["FABRICANTE"] = (df_ajuste_sobrecorriente["FABRICANTE"]
                    .apply(buscar_llave, args=(MARCAS_RELES, True)))
            if ("MODELO" in df_ajuste_sobrecorriente.columns):
                df_ajuste_sobrecorriente["MODELO"] = (df_ajuste_sobrecorriente["MODELO"]
                    .apply(buscar_llave, args=(MODELOS_RELES, True)))
            if ("AJU_CURVA" in df_ajuste_sobrecorriente.columns):
                df_ajuste_sobrecorriente["AJU_CURVA"] = (df_ajuste_sobrecorriente["AJU_CURVA"]
                    .apply(buscar_llave, args=(TIPOS_CURVA, True)))
            if ("OBSERVACIONES" in df_ajuste_sobrecorriente.columns):
                df_ajuste_sobrecorriente["OBSERVACIONES"] = df_ajuste_sobrecorriente["OBSERVACIONES"].apply(formatear_comentarios)
        if df_ajuste_sobrecorriente.empty:
            df_ajuste_sobrecorriente = pd.DataFrame()

    # COMENTARIOS
    if not df_comentarios.empty:
        df_comentarios = (df_comentarios.copy())
        df_comentarios.rename(columns={0: "Comentarios"}, inplace=True)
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
    x = [df_ajuste_sobrecorriente, df_p004_dta, df_comentarios]

    if not {componente}.issubset(set_aux):
        set_aux.add(componente)
        p0041[componente] = x
    else:
        p0042[componente] = x
# EXPORTACIÓN
print("=" * 80)
print("EXPORTANDO RESULTADOS")
print("=" * 80)

AjstSbc1, Prmt1, Cmt1 = procesar_diccionarios(p0041)
AjstSbc2, Prmt2, Cmt2 = procesar_diccionarios(p0042)
ruta_salida = rf"C:\Formularios\1. Tabular\4. P004"

convertir_excel(AjstSbc1, ruta_salida, f'P0041_D2_{abreviacion}.xlsx')
convertir_excel(AjstSbc2, ruta_salida, f'P0042_D2_{abreviacion}.xlsx')
convertir_excel(Prmt1, ruta_salida, f'P0041_DTA_{abreviacion}.xlsx')
convertir_excel(Prmt2, ruta_salida, f'P0042_DTA_{abreviacion}.xlsx')
convertir_excel(Cmt1, ruta_salida, f'P0041_N_{abreviacion}.xlsx')
convertir_excel(Cmt2, ruta_salida, f'P0042_N_{abreviacion}.xlsx')
print("=" * 80)