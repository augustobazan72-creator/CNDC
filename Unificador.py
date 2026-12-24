from pathlib import Path
import pandas as pd

ruta_principal = rf"C:\Users\AUGUSTO\Desktop\Trabajos\4. Pasantia_CNDC_(Operaciones)\2. Scripts\3. Forms_quantum\2. P002"
ruta_principal = Path(ruta_principal)

grupos_archivos = {}
for ruta in ruta_principal.iterdir():
    if Path(ruta).is_file():
        continue
    for archivo in Path(ruta).iterdir():
        partes = archivo.stem.split("_")
        base_name = "_".join(partes[:-1])
        if base_name not in grupos_archivos.keys():
            grupos_archivos[base_name] = [archivo]
        else:
            grupos_archivos[base_name].append(archivo)

for llave, valor in grupos_archivos.items():
    dataframes = []
    for archivo in valor:
        df = pd.read_excel(archivo)
        dataframes.append(df)
    df_concatenado = pd.concat(dataframes, ignore_index=True)
    archivo_salida = ruta_principal / f"{llave}_concatenado.xlsx"
    df_concatenado.to_excel(Path(archivo_salida), index=False)