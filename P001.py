from Lector_id import indices_referencia, concatenacar_lines, limppieza_nombres_se
from Lector_forms import P001_raw
import pandas as pd
from numpy import nan
from pathlib import Path
from Funciones import (coincidir, estandarizar_lista, merge_estandar, buscar_llave, procesar_diccionarios2,
                    convertir_excel, formatear_comentarios, coincidir_se, formateo_porcentual, verificar_existencia, 
                    buscar_diccionario)
from Diccionarios import ( COLUMNAS_AD, DICCIONARIO_P001_D2, COLUMNAS_SBC, DICCIONARIO_P001_D3,
    COLUMNAS_PARAMETROS_P1, DICCIONARIO_P001_DTA, COLUMNAS_COMENTARIOS, DICCIONARIO_P001_COM, 
    FUNCION_RELE, ORDEN_PROTECCION, MARCAS_RELES, MODELOS_RELES, TIPOS_ESQUEMA, TIPOS_OPERACION,
    TIPOS_CURVA, TIPOS_POLARIZ, TIPO_NORMA, AGENTES, NOMBRE_SUBESTACIONES)

(id_agentes, _, _, _, _, _, id_lineas, id_lineas_equivalentes, _, _,
    _, _, _, _, id_subestaciones, id_interruptores, _) = indices_referencia()

id_lineas = concatenacar_lines(id_lineas, id_lineas_equivalentes)
id_subestaciones = limppieza_nombres_se(id_subestaciones)
lista_componentes = id_lineas['NOMBRE_COMPONENTE'].tolist()
lista_agentes = id_agentes["Descripción"].dropna().tolist()

# RUTAS
abreviacion = input('ingrese la abreviacion del agente:\n').strip().lower()
ruta_excel = rf"C:\Users\AUGUSTO\Desktop\Trabajos\4. Pasantia_CNDC_(Operaciones)\3. Formularios\ETR_P001 PROTECCION DISTANCIA LINEAS.xlsx"
ruta_salida = rf"C:\Formularios\1. Tabular\1. P001"
ruta_salida = Path(ruta_salida)

formularios_p001 = P001_raw(ruta_excel)
fp001 = {}
for llave, valor in formularios_p001.items():
    AjstDstRaw, AjstSbcRaw, CmtRaw, PrmtRaw =  valor
    if AjstDstRaw.empty:
        print(f"{llave}: dataframe de ajuste distancia vacío.")
        continue
    if AjstSbcRaw.empty:
        print(f"{llave}: dataframe de sobrecorrinete vacío.")
        continue
    if "valor" not in PrmtRaw.columns:
        print(f"{llave}: no existe la columna 'valor' en parámetros.")
        continue
    datos_parametros = (PrmtRaw["valor"].tolist())
    if len(datos_parametros) < 4:
        print(f"{llave}: parámetros incompletos.")
        continue
    componente_raw = datos_parametros[7]
    componente = coincidir(componente_raw, lista_componentes, "linea", 90)
    fp001[llave] = [AjstDstRaw, AjstSbcRaw, CmtRaw, PrmtRaw,
        componente, componente_raw]

set_aux = set([])
p0011 = {}
p0012 = {}
lista_aux = []

subestaciones = id_subestaciones['nombres_se'].tolist()
lista_subestaciones = [' '.join([palabra for palabra in texto.split() if palabra != 'Subestación']) for texto in subestaciones]

for llave, valor in fp001.items():
    (AjstDstRaw, AjstSbcRaw, CmtRaw, PrmtRaw,
        componente, componente_raw) = valor
    
    print("=" * 80)
    print(f"Procesando hoja: {llave}")
    print(f"Componente original : {componente_raw}")
    print(f"Componente validado : {componente}")
    subestacion_print = PrmtRaw["valor"].tolist()[6]

    # FILTRO PRINCIPAL
    if componente is None:
        print(f"{llave}: componente en la se [{subestacion_print}] no encontrado, Se omite la hoja.")
        continue
    if componente not in lista_componentes:
        print(f"{llave}: el componente [{componente}] no existe en la base de interruptores.")
        continue

    # PROCESAMIENTO DE PARÁMETROS
    datos_parametros = PrmtRaw["valor"].tolist()
    agente_raw = datos_parametros[5]
    agente_raw = buscar_diccionario(agente_raw, AGENTES)
    subestacion_raw = datos_parametros[6]
    subestacion_raw = buscar_diccionario(subestacion_raw, NOMBRE_SUBESTACIONES)
    subestacion = coincidir_se(subestacion_raw, lista_subestaciones, "Subestacion", 80)
    subestacion = f'Subestación {subestacion}'
    """
    entre etr y los demas solo cambia la fila ala qeu ahcemos referencia la busqeuda
    """

    agente = coincidir(agente_raw, lista_agentes, "agente", 80)
    # resultado_estacion = id_subestaciones.loc[id_subestaciones["Código"] == subestacion_raw]
    resultado_estacion = id_subestaciones.loc[id_subestaciones["nombres_se"] == subestacion]
    if resultado_estacion.empty:
        print(f"{llave}: no se encontró la se [{subestacion_raw}] en la base.")
        continue
    codigo_se = str(resultado_estacion.iloc[0]["PK_COD_COMPONENTE"])
    
    if agente is None:
        print(f"{llave}: agente no encontrado, Se omite la hoja.")
        continue

    # Buscar código del agente
    resultado_agente = id_agentes.loc[id_agentes["Descripción"] == agente]
    if resultado_agente.empty:
        print(f"{llave}: no se encontró el agente [{agente}] en la base.")
        continue
    codigo_agente = str(resultado_agente.iloc[0]["PK_COD_COMPONENTE"])

    # Interruptores que dispara
    interruptores_disparan = (datos_parametros[8])
    interruptores_limpios1 = estandarizar_lista(interruptores_disparan)
    int_validados, int_faltantes = verificar_existencia(interruptores_limpios1, id_interruptores)
    print(f'int. no validos: {int_faltantes}')

    # DF P001 DTA
    datos_parametros[5] = codigo_agente
    datos_parametros[6] = codigo_se
    datos_parametros[7] = componente
    datos_parametros[8] = int_validados
    df_p001_dta = pd.DataFrame([datos_parametros], columns=[
        'K0', 'PHIK0', 'X1', 'R0', 'X0', 'agente', 'Subestación / Central',
        'componente', 'Interruptor que dispara'])
    df_p001_dta["agente"] = codigo_agente
    df_p001_dta["decl"] = 1
    df_p001_dta["vers"] = 0
    df_p001_dta = merge_estandar(df_p001_dta, id_lineas, lista_componentes,
        componente, COLUMNAS_PARAMETROS_P1, DICCIONARIO_P001_DTA, "NOMBRE_COMPONENTE")
    if df_p001_dta.empty:
        df_p001_dta = pd.DataFrame()

    # Ajuste distancia
    if not AjstDstRaw.empty:
        AjstDstRaw = (AjstDstRaw.copy())
        AjstDstRaw["agente"] = codigo_agente
        AjstDstRaw["decl"] = 1
        AjstDstRaw["componente"] = componente
        AjstDstRaw["vers"] = 0
        AjstDstRaw = merge_estandar(AjstDstRaw, id_lineas,
            lista_componentes, componente, COLUMNAS_AD, DICCIONARIO_P001_D2, "NOMBRE_COMPONENTE")
        if not AjstDstRaw.empty:
            if ("FUNCION_PROT" in AjstDstRaw.columns):
                AjstDstRaw["FUNCION_PROT"] = (AjstDstRaw["FUNCION_PROT"].apply(buscar_llave, args=(FUNCION_RELE, False)))
            if ("FUNCION_RELE" in AjstDstRaw.columns):
                AjstDstRaw["FUNCION_RELE"] = (AjstDstRaw["FUNCION_RELE"].apply(buscar_llave, args=(ORDEN_PROTECCION, False)))
            if ("DIS_FABRICANTE" in AjstDstRaw.columns):
                AjstDstRaw["DIS_FABRICANTE"] = (AjstDstRaw["DIS_FABRICANTE"].apply(buscar_llave, args=(MARCAS_RELES, True)))
            if ("DIS_MODELO" in AjstDstRaw.columns):
                AjstDstRaw["DIS_MODELO"] = (AjstDstRaw["DIS_MODELO"].apply(buscar_llave, args=(MODELOS_RELES, True)))
            if ("DIS_CARAC" in AjstDstRaw.columns):
                AjstDstRaw["DIS_CARAC"] = (AjstDstRaw["DIS_CARAC"].apply(buscar_llave, args=(TIPOS_OPERACION, True)))
            if ("DIS_ALCANCE" in AjstDstRaw.columns):
                AjstDstRaw["DIS_ALCANCE"] = (AjstDstRaw["DIS_ALCANCE"].apply(formateo_porcentual))
            if ("DIS_ESQ_TELEP" in AjstDstRaw.columns):
                AjstDstRaw["DIS_ESQ_TELEP"] = (AjstDstRaw["DIS_ESQ_TELEP"].apply(buscar_llave, args=(TIPOS_ESQUEMA, True)))
            if ("OBSERVACIONES" in AjstDstRaw.columns):
                AjstDstRaw["OBSERVACIONES"] = AjstDstRaw["OBSERVACIONES"].apply(formatear_comentarios)
            AjstDstRaw = AjstDstRaw.replace(["-", "---", "--"], nan)
            if AjstDstRaw.empty:
                AjstDstRaw = pd.DataFrame()

    # PROCESAMIENTO AJUSTES FALLA INTERRUPTOR
    if not AjstSbcRaw.empty:
        AjstSbcRaw = (AjstSbcRaw.copy())
        AjstSbcRaw["agente"] = codigo_agente
        AjstSbcRaw["decl"] = 1
        AjstSbcRaw["componente"] = componente
        AjstSbcRaw["vers"] = 0
        AjstSbcRaw = merge_estandar(AjstSbcRaw, id_lineas,
            lista_componentes, componente, COLUMNAS_SBC, DICCIONARIO_P001_D3, "NOMBRE_COMPONENTE")
        if not AjstSbcRaw.empty:
            if ("FUNCION_PROT" in AjstSbcRaw.columns):
                AjstSbcRaw["FUNCION_PROT"] = (AjstSbcRaw["FUNCION_PROT"].apply(buscar_llave, args=(FUNCION_RELE, False)))
            if ("FUNCION_RELE" in AjstSbcRaw.columns):
                AjstSbcRaw["FUNCION_RELE"] = (AjstSbcRaw["FUNCION_RELE"].apply(buscar_llave, args=(ORDEN_PROTECCION, False)))
            if ("SOB_FABRICANTE" in AjstSbcRaw.columns):
                AjstSbcRaw["SOB_FABRICANTE"] = (AjstSbcRaw["SOB_FABRICANTE"].apply(buscar_llave, args=(MARCAS_RELES, True)))
            if ("SOB_MODELO" in AjstSbcRaw.columns):
                AjstSbcRaw["SOB_MODELO"] = (AjstSbcRaw["SOB_MODELO"].apply(buscar_llave, args=(MODELOS_RELES, True)))
            if ("SDR_AJU_CURVA" in AjstSbcRaw.columns):
                AjstSbcRaw["SDR_AJU_CURVA"] = (AjstSbcRaw["SDR_AJU_CURVA"].apply(buscar_llave, args=(TIPOS_CURVA, True)))
            if ("SDR_AJU_POLARIZ" in AjstSbcRaw.columns):
                AjstSbcRaw["SDR_AJU_POLARIZ"] = (AjstSbcRaw["SDR_AJU_POLARIZ"].apply(buscar_llave, args=(TIPOS_POLARIZ, True)))
            if ("SDR_AJU_NORMA" in AjstSbcRaw.columns):
                AjstSbcRaw["SDR_AJU_NORMA"] = (AjstSbcRaw["SDR_AJU_NORMA"].apply(buscar_llave, args=(TIPO_NORMA, True)))
            if ("SDR_POLARIZ" in AjstSbcRaw.columns):
                AjstSbcRaw["SDR_POLARIZ"] = (AjstSbcRaw["SDR_POLARIZ"].apply(buscar_llave, args=(TIPOS_POLARIZ, True)))
            if ("OBSERVACIONES" in AjstSbcRaw.columns):
                AjstSbcRaw["OBSERVACIONES"] = AjstSbcRaw["OBSERVACIONES"].apply(formatear_comentarios)
            AjstSbcRaw = AjstSbcRaw.replace(["-", "---", "--"], nan)
            if AjstSbcRaw.empty:
                AjstSbcRaw = pd.DataFrame()

    # COMENTARIOS
    if not CmtRaw.empty:
        CmtRaw = (CmtRaw.copy())
        CmtRaw.rename(columns={0: "Comentarios"}, inplace=True)
        CmtRaw["agente"] = codigo_agente
        CmtRaw["decl"] = 1
        CmtRaw["componente"] = componente
        CmtRaw["vers"] = 0
        CmtRaw["Imagen"] = nan
        CmtRaw = merge_estandar(CmtRaw, id_lineas, lista_componentes,
            componente, COLUMNAS_COMENTARIOS, DICCIONARIO_P001_COM, "NOMBRE_COMPONENTE")
        CmtRaw['COMENTARIO'] = CmtRaw['COMENTARIO'].apply(formatear_comentarios)
        comentarios_unidos = CmtRaw['COMENTARIO'].tolist()
        comentarios_unidos = "\n".join(comentarios_unidos)
        CmtRaw_final = CmtRaw.iloc[[0]].copy()
        CmtRaw_final['COMENTARIO'] = comentarios_unidos
    else:
        CmtRaw = pd.DataFrame()

    # Repartimos la informacion
    x = [df_p001_dta, AjstDstRaw, AjstSbcRaw, CmtRaw]
    if not {componente}.issubset(set_aux):
        set_aux.add(componente)
        p0011[componente] = x
    else:
        p0012[componente] = x

# EXPORTACIÓN
print("=" * 80)
print("EXPORTANDO RESULTADOS")
print("=" * 80)

Prmt1, AjstDst1, AjstSbc1, Cmt1 = procesar_diccionarios2(p0011)
Prmt2, AjstDst2, AjstSbc2, Cmt2 = procesar_diccionarios2(p0012)

convertir_excel(Prmt1, ruta_salida, f'P0011_DTA_{abreviacion}.xlsx')
convertir_excel(AjstDst1, ruta_salida, f'P0011_D2_{abreviacion}.xlsx')
convertir_excel(AjstSbc1, ruta_salida, f'P0011_D3_{abreviacion}.xlsx')
convertir_excel(Cmt1, ruta_salida, f'P0011_N_{abreviacion}.xlsx')
convertir_excel(Prmt2, ruta_salida, f'P0012_DTA_{abreviacion}.xlsx')
convertir_excel(AjstDst2, ruta_salida, f'P0012_D2_{abreviacion}.xlsx')
convertir_excel(AjstSbc2, ruta_salida, f'P0012_D3_{abreviacion}.xlsx')
convertir_excel(Cmt2, ruta_salida, f'P0012_N_{abreviacion}.xlsx')
print("=" * 80)