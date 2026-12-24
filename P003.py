import pandas as pd
from Funciones import (coincidir, merge_estandar, buscar_llave, estandarizar_lista, coincidir_se,
                    procesar_diccionarios, convertir_excel, formatear_comentarios, buscar_diccionario)
from numpy import nan
from Lector_forms import P003_raw
from Diccionarios import (COLUMNAS_PARAMETROS_P3,FUNCION_RELE,
                DICCIONARIO_P003_DTA, COLUMNAS_DIF, DICCIONARIO_P003_D2,
                ORDEN_PROTECCION, MARCAS_RELES, MODELOS_RELES, 
                COLUMNAS_COMENTARIOS, DICCIONARIO_P001_COM, AGENTES, NOMBRE_SUBESTACIONES)
from Lector_id import indices_referencia, limppieza_nombres_se, concatenacar_lines

ruta_excel = rf"C:\Users\AUGUSTO\Desktop\Trabajos\4. Pasantia_CNDC_(Operaciones)\2. Scripts\8. Forms_unidos\unido_p003.xlsx"
ruta_salida = rf"C:\Users\AUGUSTO\Desktop\Trabajos\4. Pasantia_CNDC_(Operaciones)\2. Scripts\8. Forms_unidos"
(id_agentes, _, _, _, _, _, id_lineas, id_lineas_equivalentes, _, _,
        _, _, _, _, id_subestaciones, _, _) = indices_referencia()
id_lineas = concatenacar_lines(id_lineas, id_lineas_equivalentes)
id_subestaciones = limppieza_nombres_se(id_subestaciones)
abreviacion = input('ingrese la abreviacion del agente:\n').strip().lower()
formularios_p003 = P003_raw(ruta_excel)

# LISTAS DE REFERENCIA
lista_componentes = id_lineas["NOMBRE_COMPONENTE"].dropna().tolist()
lista_agentes = id_agentes["Descripción"].dropna().tolist()
subestaciones = id_subestaciones['nombres_se'].tolist()
lista_subestaciones = [' '.join([palabra for palabra in texto.split() if palabra != 'Subestación']) for texto in subestaciones]

# VALIDACIÓN PREVIA DE COMPONENTES
fp_p003 = {}
for llave, valor in formularios_p003.items():
    (df_ajuste_diferencial, df_parametros, df_comentarios) = valor
    # Validación parámetros
    if df_parametros.empty:
        print(f"{llave}: dataframe de parámetros vacío.")
        continue
    if "valor" not in df_parametros.columns:
        print(f"{llave}: no existe la columna 'valor' en parámetros.")
        continue
    datos_parametros = (df_parametros["valor"].tolist())
    if len(datos_parametros) < 3:
        print(f"{llave}: parámetros incompletos.")
        continue
    componente_raw = datos_parametros[7]
    componente = coincidir(componente_raw, lista_componentes, "linea", 90)
    fp_p003[llave] = [df_ajuste_diferencial, df_parametros, df_comentarios,
            componente, componente_raw]

set_aux = set([])
p0031 = {}
p0032 = {}

for llave, valor in fp_p003.items():
    (df_ajuste_diferencial, df_parametros, df_comentarios,
        componente, componente_raw) = valor
    if componente == None:
        continue
    print("=" * 80)
    print(f"Procesando hoja: {llave}")
    print(f"Componente original : {componente_raw}")
    print(f"Componente validado : {componente}")
    subestacion_print = df_parametros["valor"].tolist()[6]

    # FILTRO PRINCIPAL
    if componente is None:
        print(f"{llave}: componente no encontrado, Se omite la hoja.")
        continue
    if componente not in lista_componentes:
        print(f"{llave}: el componente [{componente}] de la SE [{subestacion_print}] no existe en la base de interruptores.")
        continue

    # PROCESAMIENTO DE PARÁMETROS
    datos_parametros = df_parametros["valor"].tolist()
    agente_raw = datos_parametros[5]
    subestacion_raw = datos_parametros[6]
    subestacion_raw = buscar_diccionario(subestacion_raw, NOMBRE_SUBESTACIONES)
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
    interruptores_disparan = (datos_parametros[8])
    interruptores = estandarizar_lista(interruptores_disparan)

    # DF P003 DTA
    datos_parametros[5] = codigo_agente
    datos_parametros[6] = codigo_se
    datos_parametros[7] = componente
    datos_parametros[8] = interruptores

    df_p003_dta = pd.DataFrame([datos_parametros], columns=[
            'k0', 'phik0', 'x1', 'r0', 'x0', 'agente', 'se', 'componente',
            'Interruptor que dispara'])
    df_p003_dta["agente"] = codigo_agente
    df_p003_dta["decl"] = 1
    df_p003_dta["vers"] = 0
    df_p003_dta = merge_estandar(df_p003_dta, id_lineas, lista_componentes,
        componente, COLUMNAS_PARAMETROS_P3, DICCIONARIO_P003_DTA, "NOMBRE_COMPONENTE")
    if not df_p003_dta.empty:
        if ("PK_COD_COMPONENTE" in df_p003_dta.columns):
            if (df_p003_dta["PK_COD_COMPONENTE"].isna().any()):
                print(f"{llave}: PK_COD_COMPONENTE quedó vacío. No se almacena.")
                df_p003_dta = pd.DataFrame()

    # PROCESAMIENTO AJUSTES FALLA INTERRUPTOR
    if not df_ajuste_diferencial.empty:
        df_ajuste_diferencial = (df_ajuste_diferencial.copy())
        df_ajuste_diferencial["agente"] = codigo_agente
        df_ajuste_diferencial["decl"] = 1
        df_ajuste_diferencial["componente"] = componente
        df_ajuste_diferencial["vers"] = 0
        df_ajuste_diferencial = merge_estandar(df_ajuste_diferencial, id_lineas,
            lista_componentes,componente, COLUMNAS_DIF, DICCIONARIO_P003_D2, "NOMBRE_COMPONENTE")
        if not df_ajuste_diferencial.empty:
            if ("FUNCION_PROT" in df_ajuste_diferencial.columns):
                df_ajuste_diferencial["FUNCION_PROT"] = (df_ajuste_diferencial["FUNCION_PROT"]
                    .apply(buscar_llave, args=(FUNCION_RELE, False)))
            if ("FUNCION_RELE" in df_ajuste_diferencial.columns):
                df_ajuste_diferencial["FUNCION_RELE"] = (df_ajuste_diferencial["FUNCION_RELE"]
                    .apply(buscar_llave, args=(ORDEN_PROTECCION, False)))
            if ("FABRICANTE" in df_ajuste_diferencial.columns):
                df_ajuste_diferencial["FABRICANTE"] = (df_ajuste_diferencial["FABRICANTE"]
                    .apply(buscar_llave, args=(MARCAS_RELES, True)))
            if ("MODELO" in df_ajuste_diferencial.columns):
                df_ajuste_diferencial["MODELO"] = (df_ajuste_diferencial["MODELO"]
                    .apply(buscar_llave, args=(MODELOS_RELES, True)))
            if ("OBSERVACIONES" in df_ajuste_diferencial.columns):
                df_ajuste_diferencial["OBSERVACIONES"] = df_ajuste_diferencial["OBSERVACIONES"].apply(formatear_comentarios)
        else:
            df_ajuste_diferencial = pd.DataFrame()

    # COMENTARIOS
    if not df_comentarios.empty:
        df_comentarios = (df_comentarios.copy())
        df_comentarios.rename(columns={0: "Comentarios"}, inplace=True)
        df_comentarios["agente"] = codigo_agente
        df_comentarios["decl"] = 1
        df_comentarios["componente"] = componente
        df_comentarios["vers"] = 0
        df_comentarios["Imagen"] = nan
        df_comentarios = merge_estandar(df_comentarios, id_lineas, lista_componentes,
            componente, COLUMNAS_COMENTARIOS, DICCIONARIO_P001_COM, "NOMBRE_COMPONENTE")
        df_comentarios['COMENTARIO'] = df_comentarios['COMENTARIO'].apply(formatear_comentarios)
        if df_comentarios.empty:
            df_comentarios = pd.DataFrame()

    # Repartimos la informcion
    x = [df_ajuste_diferencial, df_p003_dta, df_comentarios]
    if not{componente}.issubset(set_aux):
        set_aux.add(componente)
        p0031[componente] = x
    else:
        p0032[componente] = x 

# EXPORTACIÓN
print("=" * 80)
print("EXPORTANDO RESULTADOS")
print("=" * 80)

AjstDif1, Prmt1, Cmt1 = procesar_diccionarios(p0031)
AjstDif2, Prmt2, Cmt2 = procesar_diccionarios(p0032)

convertir_excel(AjstDif1, ruta_salida, f'P0031_D2_{abreviacion}.xlsx')
convertir_excel(AjstDif2, ruta_salida, f'P0032_D2_{abreviacion}.xlsx')
convertir_excel(Prmt1, ruta_salida, f'P0031_DTA_{abreviacion}.xlsx')
convertir_excel(Prmt2, ruta_salida, f'P0032_DTA_{abreviacion}.xlsx')
convertir_excel(Cmt1, ruta_salida, f'P0031_N_{abreviacion}.xlsx')
convertir_excel(Cmt2, ruta_salida, f'P0032_N_{abreviacion}.xlsx')
print("=" * 80)