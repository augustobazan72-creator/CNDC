import pandas as pd
from rapidfuzz import process, utils, fuzz
import re
import unicodedata
from pathlib import Path
from numpy import nan

def coincidir(valor, lista, tipo, proximidad=90):
    if pd.isna(valor):
        return None
    valor = str(valor).strip()
    if valor == "":
        return None
    equivalencias = {str(x).strip().upper(): x for x in lista if not pd.isna(x)}
    valor_normalizado = valor.upper()
    if valor_normalizado in equivalencias:
        return equivalencias[valor_normalizado]
    # Si no existe coincidencia exacta, buscamos el aproximado
    resultado = process.extractOne(valor, lista, scorer=fuzz.ratio,
        processor = utils.default_process)
    if resultado is None:
        print(f"No se encontró ninguna coincidencia para [{valor}] en {tipo}.")
        return None
    coincidencia, puntaje, indice = resultado
    if puntaje >= proximidad:
        return coincidencia
    print(f"\nLa coincidencia más cercana para [{valor}] es [{coincidencia}], con proximidad de {puntaje:.2f}.")
    x = input(f"Ingrese el {tipo} correcto o presione ENTER para omitir:\n").strip()
    if x == "":
        return None
    x_normalizado = x.upper()
    if x_normalizado in equivalencias:
        return equivalencias[x_normalizado]
    print(f"El valor [{x}] no existe en la base de referencia.")
    return None

def coincidir_se(valor, lista, tipo, proximidad=90):
    if pd.isna(valor):
        return None
    valor = str(valor).strip()
    if valor == "":
        return None
    equivalencias = { str(x).strip().upper(): x for x in lista if not pd.isna(x)}
    valor_normalizado = valor.upper()
    if valor_normalizado in equivalencias:
        return equivalencias[valor_normalizado]
    # Si no existe coincidencia exacta, buscamos el aproximado
    resultado = process.extractOne(valor, lista, scorer=fuzz.partial_ratio, score_cutoff=proximidad)
    print(f': {resultado}')
    if resultado is None:
        print(f"No se encontró ninguna coincidencia para [{valor}] en {tipo}.")
        return None
    coincidencia, puntaje, indice = resultado
    if puntaje >= proximidad:
        return coincidencia
    print(f"\nLa coincidencia más cercana para [{valor}] es [{coincidencia}], con proximidad de {puntaje:.2f}.")
    x = input(f"Ingrese el {tipo} correcto o presione ENTER para omitir:\n").strip()
    if x == "":
        return None
    x_normalizado = x.upper()
    if x_normalizado in equivalencias:
        return equivalencias[x_normalizado]
    print(f"El valor [{x}] no existe en la base de referencia.")
    return None

def estandarizar_lista(texto):
    if not isinstance(texto, str):
        return texto
    texto = re.sub(r"\s+[yY]\s+", ", ", texto)
    texto = re.sub(r",\s*", ", ", texto)
    texto = re.sub(r"\s+", " ",texto).strip()
    return texto

def merge_estandar(df1, df2, lista, componente, columnas, diccionario, encab):
    if componente is None:
        return pd.DataFrame()
    if componente not in lista:
        return pd.DataFrame()
    df1 = df1.copy()
    df1["componente"] = componente
    df = pd.merge( df1, df2, left_on="componente", right_on=encab, how="left")
    if encab in df.columns:
        if df[encab].isna().all():
            e =f"Advertencia: no se pudo realizar correctamente el merge para el componente [{componente}]."
            print(e)
            return pd.DataFrame()
    df = df.reindex(columns=columnas)
    df_final = df.rename(columns=diccionario)
    return df_final

def buscar_llave(valor, diccionario, capitalizar=False):
    if pd.isna(valor):
        return nan
    try:
        x = str(int(valor.strip()))
    except:
        x = str(valor).strip()
    if capitalizar:
        x = x.upper()
    for llave, lista_valores in diccionario.items():
        for valor_diccionario in lista_valores:
            valor_comparacion = str(valor_diccionario).strip()
            if capitalizar:
                valor_comparacion = (valor_comparacion.upper())
            if x == valor_comparacion:
                return llave
    return x

def convertir_excel(lista_dfs: list, ruta: str, archivo : str):
    nombre_archivo = (Path(ruta) / archivo)
    if lista_dfs:
            df_g = pd.concat(lista_dfs, axis=0, ignore_index=True)
            df_g.to_excel(nombre_archivo, float_format="%.2f", index=False)
            print(f"{archivo} exportado:{len(df_g)} filas.")
    else:
            print(f"No existen datos válidos para {archivo}.")

def procesar_diccionarios (diccionario: dict):
    lista1, lista2, lista3 = [], [], []
    for _, valor in diccionario.items():
        df1, df2, df3 = valor
        if not df1.empty:
            lista1.append(df1)
        if not df2.empty:
            lista2.append(df2)
        if not df3.empty:
            lista3.append(df3)
    return lista1, lista2, lista3

def estandarizar_lista(texto):
    if not isinstance(texto, str):
        return texto
    texto = re.sub(r"\s+[yY]\s+", ", ", texto)
    texto = re.sub(r",\s*", ", ", texto)
    texto = re.sub(r"\s+", " ",texto).strip()
    return texto

def merge_estandar(df1, df2, lista, componente, columnas, diccionario, encab):
    if componente is None:
        return pd.DataFrame()
    if componente not in lista:
        return pd.DataFrame()
    df1 = df1.copy()
    df1["componente"] = componente
    df = pd.merge( df1, df2, left_on="componente", right_on=encab, how="left")
    if encab in df.columns:
        if df[encab].isna().all():
            e =f"Advertencia: no se pudo realizar correctamente el merge para el componente [{componente}]."
            print(e)
            return pd.DataFrame()
    df = df.reindex(columns=columnas)
    df_final = df.rename(columns=diccionario)
    return df_final

def buscar_llave(valor, diccionario, capitalizar=False):
    if pd.isna(valor):
        return nan
    x = str(valor).strip()
    if capitalizar:
        x = x.upper()
    for llave, lista_valores in diccionario.items():
        for valor_diccionario in lista_valores:
            valor_comparacion = str(valor_diccionario).strip()
            if capitalizar:
                valor_comparacion = (valor_comparacion.upper())
            if x == valor_comparacion:
                return llave
    return x

def procesar_diccionarios2 (diccionario: dict):
    lista1, lista2, lista3, lista4 = [], [], [], []
    for _, valor in diccionario.items():
        df1, df2, df3, df4 = valor
        if not df1.empty:
            lista1.append(df1)
        if not df2.empty:
            lista2.append(df2)
        if not df3.empty:
            lista3.append(df3)
        if not df4.empty:
            lista4.append(df4)
    return lista1, lista2, lista3, lista4

def formatear_comentarios(x):
    if x is None:
        return ""
    comentario = str(x).strip()
    if comentario.strip() == "":
        return ""
    else:
        return " ".join(comentario.split())

def formateo_porcentual(valor):
    if valor is None:
        return ""
    else:
        try:
            if valor * 100 > 5000:
                valor_porcentual = int(valor)
            else:
                valor_porcentual = int(valor * 100)
            nuevo_valor = f'{valor_porcentual:.2f}'
        except:
            nuevo_valor = str(valor)
        return nuevo_valor

def normalizar_texto(texto):
    texto = texto.lower().strip()
    nfkd_form = unicodedata.normalize('NFKD', texto)
    texto_sin_acentos = "".join([c for c in nfkd_form if unicodedata.category(c) != 'Mn'])
    return texto_sin_acentos

def buscar_diccionario( busqueda, diccionario):
    if pd.isna(busqueda):
        return busqueda
    for llave, valor in diccionario.items():
        if busqueda.strip() in valor:
            return llave
    return busqueda.strip()

def verificar_existencia(interruptores_limpios1, id_interruptores):
    lista_interruptores = id_interruptores['Código'].tolist()
    lista_int_formulario = interruptores_limpios1.split(",")
    int_faltantes = []
    int_validados = []
    for interruptor in lista_int_formulario:
        if not interruptor.strip() in lista_interruptores:
            int_faltantes.append(interruptor)
        else:
            int_validados.append(interruptor)
    return int_validados, int_faltantes