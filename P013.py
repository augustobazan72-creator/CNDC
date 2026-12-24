from Lector_forms import P013_raw
from Lector_id import (indices_referencia, unir_indices)
import pandas as pd
from numpy import nan
from Funciones import (coincidir, estandarizar_lista, merge_estandar, buscar_llave,
                    convertir_excel, formatear_comentarios)
from Diccionarios import (COLUMNAS_PARAMETROS_P2, DICCIONARIO_P002_DTA, COLUMNAS_ASBF, DICCIONARIO_P013_D2,
                        FUNCION_RELE, MARCAS_RELES, MODELOS_RELES, ORDEN_PROTECCION, COLUMNAS_COMENTARIOS,
                        DICCIONARIO_P001_COM)

# Lectura y proceso de ids de componentes
(id_agentes, id_autotrafos, id_cap_shunt, id_cap_serie, _,
                id_generadoras, id_lineas, id_lineas_equivalentes, id_react_barra, id_react_linea,
                id_trf_2_devandos, id_trf_3_devandos, id_trf_zig_zag, id_unidades_gen, _, 
                _, _) = indices_referencia()
id_generadoras.rename(columns = {'CODIGO_UNICO' : 'NOMBRE_COMPONENTE'}, inplace = True)

id_componentes = unir_indices([id_autotrafos, id_cap_shunt, id_cap_serie, id_lineas,
                id_lineas_equivalentes, id_react_barra, id_react_linea, id_trf_2_devandos,
                id_trf_3_devandos, id_trf_zig_zag, id_generadoras], ['NOMBRE_COMPONENTE', 'PK_COD_COMPONENTE'])
lista_componentes = id_componentes['NOMBRE_COMPONENTE'].tolist()
lista_agentes = id_agentes["Descripción"].dropna().tolist()
abreviacion = input('ingrese la abreviacion del agente:\n').strip().lower()

ruta_excel = rf"C:\Users\AUGUSTO\Documents\Copia de P013 PROTECCION DE BAJA Y SOBREFRECUENCIA.xlsx"
formulario_p013 = P013_raw(ruta_excel)

# VALIDACIÓN PREVIA DE COMPONENTES
fp_p013 = {}
for llave, valor in formulario_p013.items():
    (df_sbf, df_parametros, df_com) = valor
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
    componente = coincidir(componente_raw, lista_componentes, "reactor", 98)
    fp_p013[llave] = [df_sbf, df_parametros, df_com,
            componente, componente_raw]

ajustes_frecuencia, parametros, comentarios = [], [], []

for llave, valor in fp_p013.items():
    (df_sbf, df_parametros, df_com,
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
    # DF P013 DTA
    """
    Lo encabezados son los mismos que si fuera un formulario p002, por lo qeu se usaran esos
    """
    datos_parametros[0] = codigo_agente
    # datos_parametros[1] = codigo_se
    datos_parametros[2] = componente
    datos_parametros[3] = interruptores

    df_p013_dta = pd.DataFrame([datos_parametros], columns=[
            'agente', 'se', 'componente', 'Interruptor que dispara'])
    df_p013_dta.drop(columns=['se'], inplace = True)
    df_p013_dta["agente"] = codigo_agente
    df_p013_dta["decl"] = 1
    df_p013_dta["vers"] = 0
    df_p013_dta = merge_estandar(df_p013_dta, id_componentes, lista_componentes,
        componente, COLUMNAS_PARAMETROS_P2, DICCIONARIO_P002_DTA, "NOMBRE_COMPONENTE")
    if not df_p013_dta.empty:
        if ("PK_COMPONENTE" in df_p013_dta.columns):
            if (df_p013_dta["PK_COMPONENTE"].isna().any()):
                print(f"{llave}: PK_COMPONENTE quedó vacío. No se almacena.")
                df_p013_dta = pd.DataFrame()
            else:
                parametros.append(df_p013_dta)
    # procesamos el df de ajustes
    if not df_sbf.empty:
        df_sbf = (df_sbf.copy())
        df_sbf["agente"] = codigo_agente
        df_sbf["decl"] = 1
        df_sbf["componente"] = componente
        df_sbf["vers"] = 0
        df_sbf = merge_estandar(df_sbf, id_componentes, lista_componentes, 
                    componente, COLUMNAS_ASBF, DICCIONARIO_P013_D2, "NOMBRE_COMPONENTE")
        if not df_sbf.empty:
            if ("FUNCION_PROT" in df_sbf.columns):
                df_sbf["FUNCION_PROT"] = (df_sbf["FUNCION_PROT"]
                    .apply(buscar_llave, args=(FUNCION_RELE, False)))
            if ("FUNCION_RELE" in df_sbf.columns):
                df_sbf["FUNCION_RELE"] = (df_sbf["FUNCION_RELE"]
                    .apply(buscar_llave, args=(ORDEN_PROTECCION, False)))
            if ("FABRICANTE" in df_sbf.columns):
                df_sbf["FABRICANTE"] = (df_sbf["FABRICANTE"]
                    .apply(buscar_llave, args=(MARCAS_RELES, True)))
            if ("MODELO" in df_sbf.columns):
                df_sbf["MODELO"] = (df_sbf["MODELO"]
                    .apply(buscar_llave, args=(MODELOS_RELES, True)))
            if ("OBSERVACIONES" in df_sbf.columns):
                df_sbf["OBSERVACIONES"] = df_sbf["OBSERVACIONES"].apply(formatear_comentarios)
            ajustes_frecuencia.append(df_sbf)
    # COMENTARIOS
    """
    Usaremos lso encabezados de los comentarios de p001
    """
    if not df_com.empty:
        df_com = (df_com.copy())
        df_com.rename(columns={0: "Comentarios"}, inplace=True)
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
ruta_salida= rf"C:\Users\AUGUSTO\Desktop\Trabajos\4. Pasantia_CNDC_(Operaciones)\2. Scripts\3. Forms_quantum\13. P013"

convertir_excel(ajustes_frecuencia, ruta_salida, f'P013_D2_{abreviacion}.xlsx')
convertir_excel(parametros, ruta_salida, f'P013_DTA_{abreviacion}.xlsx')
convertir_excel(comentarios, ruta_salida, f'P013_N_{abreviacion}.xlsx')
print("=" * 80)