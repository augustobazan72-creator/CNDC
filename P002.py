from Lector_id import indices_referencia
from Lector_forms import P002_raw
import pandas as pd
from numpy import nan
from pathlib import Path
from Funciones import coincidir, estandarizar_lista, merge_estandar, buscar_llave, formatear_comentarios, buscar_diccionario

from Diccionarios import ( DICCIONARIO_P002_DTA, COLUMNAS_PARAMETROS_P2, DICCIONARIO_P002_D2,
    COLUMNAS_FI, FUNCION_RELE, ORDEN_PROTECCION, MARCAS_RELES, MODELOS_RELES, COLUMNAS_COMENTARIOS,
    DICCIONARIO_P001_COM, AGENTES)

(id_agentes,_, _, _, _, _, _,_, _, _, _, _, _, _,_,id_interruptores, _) = indices_referencia()

# RUTAS
rutas = [rf"C:\Users\AUGUSTO\Desktop\Trabajos\4. Pasantia_CNDC_(Operaciones)\2. Scripts\8. Forms_unidos\unidos.xlsx"]

ruta_salida = rf"C:\Users\AUGUSTO\Desktop\Trabajos\4. Pasantia_CNDC_(Operaciones)\2. Scripts\8. Forms_unidos"
ruta_salida = Path(ruta_salida)
abreviacion = input('ingrese la abreviacion del agente:\n').strip().lower()

# LECTURA DEL FORMULARIO
formularios_p002 = P002_raw(rutas)

# LISTAS DE REFERENCIA
lista_componentes = id_interruptores["Código"].dropna().tolist()
lista_agentes = id_agentes["Descripción"].dropna().tolist()

# VALIDACIÓN PREVIA DE COMPONENTES
fp_p002 = {}
for llave, valor in formularios_p002.items():
    (df_parametros, df_falla_interruptor, df_comentarios, hoja) = valor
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
    print(hoja)
    componente = coincidir(componente_raw, lista_componentes, "interruptor", 95)
    fp_p002[llave] = [df_parametros, df_falla_interruptor, df_comentarios,
        componente, componente_raw]

# PROCESAMIENTO
fallas_interruptor = []
datas = []
comentarios = []
inexistentes = []

for llave, valor in fp_p002.items():
    (df_parametros, df_falla_interruptor, df_comentarios, componente,
        componente_raw ) = valor
    if componente == None:
        inexistentes.append(componente_raw)
        print(f'No se proceso: {componente_raw}')
        continue
    print("=" * 80)
    print(f"Procesando hoja: {llave}")
    print(f"Componente original : {componente_raw}")
    print(f"Componente validado : {componente}")
    subestacion_print = df_parametros["valor"].tolist()[1]

    # FILTRO PRINCIPAL
    if componente is None:
        print(f"{llave}: componente no encontrado, en se[{subestacion_print}] Se omite la hoja.")
        continue
    if componente not in lista_componentes:
        print(f"{llave}: el componente [{componente}] no existe en la base de interruptores.")
        continue

    # PROCESAMIENTO DE PARÁMETROS
    datos_parametros = df_parametros["valor"].tolist()
    agente_raw = datos_parametros[0]
    agente_raw = buscar_diccionario(agente_raw, AGENTES)
    agente = coincidir(agente_raw, lista_agentes, "agente", 90)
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
    interruptores_disparan = (datos_parametros[3])
    interruptores = estandarizar_lista(interruptores_disparan)

    # DF P002 DTA
    df_p002_dta = pd.DataFrame([datos_parametros[:4]], columns=[
            "agente", "se", "componente","Interruptor que dispara"])
    df_p002_dta.drop(columns=["se"], inplace=True)
    df_p002_dta["componente"] = componente
    df_p002_dta["agente"] = codigo_agente
    df_p002_dta["Interruptor que dispara"] = interruptores
    df_p002_dta["decl"] = 1
    df_p002_dta["vers"] = 0
    df_p002_dta = merge_estandar(df_p002_dta, id_interruptores, lista_componentes,
        componente, COLUMNAS_PARAMETROS_P2, DICCIONARIO_P002_DTA, "Código")
    if not df_p002_dta.empty:
        if ("PK_COD_COMPONENTE" in df_p002_dta.columns):
            if (df_p002_dta["PK_COD_COMPONENTE"].isna().any()):
                print(f"{llave}: PK_COD_COMPONENTE quedó vacío. No se almacena.")
            else:
                datas.append(df_p002_dta)
        else:
            datas.append(df_p002_dta)

    # PROCESAMIENTO AJUSTES FALLA INTERRUPTOR
    if not df_falla_interruptor.empty:
        df_falla_interruptor = (df_falla_interruptor.copy())
        df_falla_interruptor["agente"] = codigo_agente
        df_falla_interruptor["decl"] = 1
        df_falla_interruptor["componente"] = componente
        df_falla_interruptor["vers"] = 0
        df_falla_interruptor = merge_estandar(df_falla_interruptor, id_interruptores,
            lista_componentes,componente,COLUMNAS_FI, DICCIONARIO_P002_D2, "Código")
        if not df_falla_interruptor.empty:
            if ("FUNCION_PROT" in df_falla_interruptor.columns):
                df_falla_interruptor["FUNCION_PROT"] = (df_falla_interruptor["FUNCION_PROT"]
                    .apply(buscar_llave, args=(FUNCION_RELE, False)))
            if ("FUNCION_RELE" in df_falla_interruptor.columns):
                df_falla_interruptor["FUNCION_RELE"] = (df_falla_interruptor["FUNCION_RELE"]
                    .apply(buscar_llave, args=(ORDEN_PROTECCION, False)))
            if ("FABRICANTE" in df_falla_interruptor.columns):
                df_falla_interruptor["FABRICANTE"] = (df_falla_interruptor["FABRICANTE"]
                    .apply(buscar_llave, args=(MARCAS_RELES, True)))
            if ("MODELO" in df_falla_interruptor.columns):
                df_falla_interruptor["MODELO"] = (df_falla_interruptor["MODELO"]
                    .apply(buscar_llave, args=(MODELOS_RELES, True)))
            if ("OBSERVACIONES" in df_falla_interruptor.columns):
                df_falla_interruptor["OBSERVACIONES"] = df_falla_interruptor["OBSERVACIONES"].apply(formatear_comentarios)
            fallas_interruptor.append(df_falla_interruptor)

    # COMENTARIOS
    df_comentarios = (df_comentarios.copy())
    df_comentarios.rename(columns={0: "Comentarios"}, inplace=True)
    df_comentarios.loc[(len(df_comentarios)), "Comentarios"] = interruptores_disparan
    df_comentarios["agente"] = codigo_agente
    df_comentarios["decl"] = 1
    df_comentarios["componente"] = componente
    df_comentarios["vers"] = 0
    df_comentarios["Imagen"] = nan
    df_comentarios = merge_estandar(df_comentarios, id_interruptores, lista_componentes,
        componente, COLUMNAS_COMENTARIOS, DICCIONARIO_P001_COM, "Código")
    df_comentarios['COMENTARIO'] = df_comentarios['COMENTARIO'].apply(formatear_comentarios)
    if not df_comentarios.empty:
        comentarios.append(df_comentarios)

# EXPORTACIÓN
print("=" * 80)
print("EXPORTANDO RESULTADOS")
print("=" * 80)

# P002 D2
nombre_archivo = (ruta_salida / f"P002_D2_{abreviacion}.xlsx")
if fallas_interruptor:
    fi_g = pd.concat(fallas_interruptor,axis=0, ignore_index=True)
    fi_g.to_excel( nombre_archivo, float_format="%.2f", index=False)
    print(f"P002_D2 exportado:{len(fi_g)} filas.")
else:
    print("No existen datos válidos para P002_D2.")

# P002 DTA
nombre_archivo = (ruta_salida / f"P002_DTA_{abreviacion}.xlsx")
if datas:
    dta_g = pd.concat(datas, axis=0, ignore_index=True)
    if ( "PK_COD_COMPONENTE" in dta_g.columns):
        cantidad_antes = len(dta_g)
        dta_g = dta_g.dropna(subset=["PK_COD_COMPONENTE"])
        cantidad_eliminados = (cantidad_antes - len(dta_g))
        if cantidad_eliminados > 0:
            print(f"Se eliminaron {cantidad_eliminados} filas con PK_COD_COMPONENTE vacío.")
    dta_g.to_excel(nombre_archivo, float_format="%.2f", index=False)
    print(f"P002_DTA exportado: {len(dta_g)} filas.")
else:
    print("No existen datos válidos para P002_DTA.")

# P002 N
nombre_archivo = (ruta_salida / f"P002_N_{abreviacion}.xlsx")
if comentarios:
    com_g = pd.concat(comentarios,axis=0, ignore_index=True)
    com_g.to_excel(nombre_archivo, float_format="%.2f",index=False)
    print(f"P002_N exportado: {len(com_g)} filas.")
else:
    print("No existen comentarios válidos para P002_N.")
print("=" * 80)
print("PROCESAMIENTO FINALIZADO")
print("=" * 80)