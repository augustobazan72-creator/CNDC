from Lector_forms import P008_raw
from Lector_id import (indices_referencia, limppieza_nombres_se, unir_indices)
import pandas as pd
from numpy import nan
from Funciones import (coincidir, estandarizar_lista, merge_estandar, buscar_llave,
                    convertir_excel, formatear_comentarios)
from Diccionarios import (COLUMNAS_PARAMETROS_P2, DICCIONARIO_P002_DTA, COLUMNAS_DIFE, DICCIONARIO_P008_D2,
                        FUNCION_RELE, MARCAS_RELES, MODELOS_RELES, ORDEN_PROTECCION, COLUMNAS_COMENTARIOS,
                        DICCIONARIO_P001_COM)

# Lectura y proceso de ids de componentes
(id_agentes, id_autotrafos, _, _, id_compensadores_sincronos, _, _, _, id_react_barra, id_react_linea,
    id_trf_2_devandos, id_trf_3_devandos, id_trf_zig_zag, _, id_subestaciones, 
    _, _) = indices_referencia()
abreviacion = input('ingrese la abreviacion del agente:\n').strip().lower()

id_subestaciones = limppieza_nombres_se(id_subestaciones)
id_componentes = unir_indices([id_autotrafos, id_react_barra, id_react_linea,
    id_trf_2_devandos, id_trf_3_devandos, id_trf_zig_zag,id_compensadores_sincronos],
        ['NOMBRE_COMPONENTE', 'PK_COD_COMPONENTE'])
lista_componentes = id_componentes['NOMBRE_COMPONENTE'].tolist()
lista_agentes = id_agentes["Descripción"].dropna().tolist()
subestaciones = id_subestaciones['nombres_se'].tolist()
lista_subestaciones = [' '.join([palabra for palabra in texto.split() if palabra != 'Subestación']) for texto in subestaciones]

ruta_excel = rf"C:\Users\AUGUSTO\Desktop\Trabajos\4. Pasantia_CNDC_(Operaciones)\3. Formularios\Agentes_reformateados\Tesa\P008.xlsx"
formulario_p008 = P008_raw(ruta_excel)

# VALIDACIÓN PREVIA DE COMPONENTES
fp_p008 = {}
for llave, valor in formulario_p008.items():
    (df_dif, df_parametros, df_trafo, df_com) = valor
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
    componente = coincidir(componente_raw, lista_componentes, "linea", 98)
    fp_p008[llave] = [df_dif, df_parametros, df_trafo, df_com,
            componente, componente_raw]

ajustes_diferencial, parametros, comentarios = [], [], []

for llave, valor in fp_p008.items():
    (df_dif, df_parametros, df_trafo, df_com,
            componente, componente_raw) = valor
    print("=" * 80)
    print(f"Procesando hoja: {llave}")
    print(f"Componente original : {componente_raw}")
    print(f"Componente validado : {componente}")
    subestacion_print = df_parametros["valor"].tolist()[1]

    # FILTRO PRINCIPAL
    if componente is None:
        print(f"{llave}: componente no encontrado SE [{subestacion_print}], Se omite la hoja.")
        continue
    if componente not in lista_componentes:
        print(f"{llave}: el componente [{componente}] SE [{subestacion_print}] no existe en la base de interruptores.")
        continue

    # PROCESAMIENTO DE PARÁMETROS
    datos_parametros = df_parametros["valor"].tolist()
    agente_raw = datos_parametros[0]
    subestacion_raw = datos_parametros[1]
    agente = coincidir(agente_raw, lista_agentes, "agente", 80)
    # subestacion = coincidir_se(subestacion_raw, lista_subestaciones, "Subestacion", 80)
    # subestacion = f'Subestación {subestacion}'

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
    # resultado_estacion = id_subestaciones.loc[id_subestaciones["nombres_se"] == subestacion]
    # if resultado_estacion.empty:
    #     print(f"{llave}: no se encontró la se [{subestacion}] en la base.")
    #     continue
    # codigo_se = str(resultado_estacion.iloc[0]["PK_COD_COMPONENTE"])

    # Interruptores que dispara
    interruptores_disparan = (datos_parametros[3])
    interruptores = estandarizar_lista(interruptores_disparan)

    # DF P008 DTA
    """
    Lo encabezados son los mismos que si fuera un formulario p002, por lo qeu se usaran esos
    """
    datos_parametros[0] = codigo_agente
    # datos_parametros[1] = codigo_se
    datos_parametros[2] = componente
    datos_parametros[3] = interruptores

    df_p008_dta = pd.DataFrame([datos_parametros], columns=[
            'agente', 'se', 'componente', 'Interruptor que dispara'])
    df_p008_dta.drop(columns=['se'], inplace = True)
    df_p008_dta["agente"] = codigo_agente
    df_p008_dta["decl"] = 1
    df_p008_dta["vers"] = 0
    df_p008_dta = merge_estandar(df_p008_dta, id_componentes, lista_componentes,
        componente, COLUMNAS_PARAMETROS_P2, DICCIONARIO_P002_DTA, "NOMBRE_COMPONENTE")
    if not df_p008_dta.empty:
        if ("PK_COMPONENTE" in df_p008_dta.columns):
            if (df_p008_dta["PK_COMPONENTE"].isna().any()):
                print(f"{llave}: PK_COMPONENTE quedó vacío. No se almacena.")
                df_p008_dta = pd.DataFrame()
            else:
                parametros.append(df_p008_dta)
    # procesamos el df de ajustes
    if not df_dif.empty:
        df_dif = (df_dif.copy())
        df_dif["agente"] = codigo_agente
        df_dif["decl"] = 1
        df_dif["componente"] = componente
        df_dif["vers"] = 0
        df_dif = merge_estandar(df_dif, id_componentes, lista_componentes, 
                    componente, COLUMNAS_DIFE, DICCIONARIO_P008_D2, "NOMBRE_COMPONENTE")
        if not df_dif.empty:
            if ("FUNCION_PROT" in df_dif.columns):
                df_dif["FUNCION_PROT"] = (df_dif["FUNCION_PROT"]
                    .apply(buscar_llave, args=(FUNCION_RELE, False)))
            if ("FUNCION_RELE" in df_dif.columns):
                df_dif["FUNCION_RELE"] = (df_dif["FUNCION_RELE"]
                    .apply(buscar_llave, args=(ORDEN_PROTECCION, False)))
            if ("FABRICANTE" in df_dif.columns):
                df_dif["FABRICANTE"] = (df_dif["FABRICANTE"]
                    .apply(buscar_llave, args=(MARCAS_RELES, True)))
            if ("MODELO" in df_dif.columns):
                df_dif["MODELO"] = (df_dif["MODELO"]
                    .apply(buscar_llave, args=(MODELOS_RELES, True)))
            if ("OBSERVACIONES" in df_dif.columns):
                df_dif["OBSERVACIONES"] = df_dif["OBSERVACIONES"].apply(formatear_comentarios)
            ajustes_diferencial.append(df_dif)
    # COMENTARIOS
    """
    Usaremos lso encabezados de los comentarios de p001
    """
    if not df_com.empty:
        df_com = (df_com.copy())
        df_com.rename(columns={0: "Comentarios"}, inplace=True)
        df_com["ai"] = nan
        df_com["agente"] = codigo_agente
        df_com["decl"] = 1
        df_com["componente"] = componente
        df_com["vers"] = 0
        df_com["Imagen"] = nan
        df_com = merge_estandar(df_com, id_componentes, lista_componentes,
            componente, COLUMNAS_COMENTARIOS, DICCIONARIO_P001_COM, "NOMBRE_COMPONENTE")
        df_com['COMENTARIO'] = df_com['COMENTARIO'].apply(formatear_comentarios)
        comentarios_unidos = df_com['COMENTARIO'].tolist()
        comentarios_unidos = "\n".join(comentarios_unidos)
        df_com_final = df_com.iloc[[0]].copy()
        df_com_final['COMENTARIO'] = comentarios_unidos
        comentarios.append(df_com_final)

# EXPORTACIÓN
print("=" * 80)
print("EXPORTANDO RESULTADOS")
print("=" * 80)
ruta_salida= rf"C:\Users\AUGUSTO\Desktop\Trabajos\4. Pasantia_CNDC_(Operaciones)\2. Scripts\3. Forms_quantum\8. P008"

convertir_excel(ajustes_diferencial, ruta_salida, f'P008_D2_{abreviacion}.xlsx')
convertir_excel(parametros, ruta_salida, f'P008_DTA_{abreviacion}.xlsx')
convertir_excel(comentarios, ruta_salida, f'P008_N_{abreviacion}.xlsx')
print("=" * 80)