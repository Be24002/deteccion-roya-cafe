import io
import os
import zipfile
import pandas as pd


def extraer_espectro_inteligente(texto):
    """Lee línea por línea e ignora encabezados de SpectraSuite."""
    espectro = {}
    for linea in texto.split("\n"):
        linea = linea.strip()
        if not linea or linea.startswith(("#", ">", "/", "W", "w", "D", "T")):
            continue

        partes = linea.replace(",", ".").split()

        if len(partes) >= 2:
            try:
                onda = float(partes[0])
                reflectancia = float(partes[1])

                if 300 <= onda <= 1500:
                    nombre_col = f"{round(onda, 1)}nm"
                    espectro[nombre_col] = reflectancia
            except ValueError:
                continue
    return espectro


def obtener_metadatos(ruta_o_nombre, nombre_archivo):
    """Detecta la edad, variedad y semana a partir de las rutas o nombres de archivo."""
    ruta_baja = ruta_o_nombre.lower().replace("\\", "/")
    nombre_baja = nombre_archivo.lower()

    # 1. Edad de la hoja
    if nombre_baja.startswith("m"):
        edad_hoja = "madura"
    elif nombre_baja.startswith("t"):
        edad_hoja = "tierna"
    elif "madura" in ruta_baja:
        edad_hoja = "madura"
    elif "tierna" in ruta_baja:
        edad_hoja = "tierna"
    else:
        edad_hoja = "no_especificado"

    # 2. Variedad de café
    if "pacamara" in ruta_baja:
        variedad = "Pacamara"
    elif "tleco" in ruta_baja or "coca" in ruta_baja:
        variedad = "Coca Tleco"
    elif "bourbon" in ruta_baja:
        variedad = "Bourbon"
    else:
        variedad = "Otra"

    # 3. Identificación de la Semana por fecha
    if "29_06" in ruta_baja:
        semana = "Semana 1 (29/06/2026)"
    elif "06_07" in ruta_baja:
        semana = "Semana 2 (06/07/2026)"
    elif "21_07" in ruta_baja:
        semana = "Semana 3 (21/07/2026)"
    elif "27_07" in ruta_baja:
        semana = "Semana 4 (27/07/2026)"
    else:
        semana = "Otra_fecha"

    return edad_hoja, variedad, semana


def procesar_todo():
    datos_procesados = []
    directorio_raw = "data/raw"

    print("Escaneando carpetas y archivos en data/raw...")

    # 1. LEER DENTRO DE CARPETAS NORMALES EN data/raw
    if os.path.exists(directorio_raw):
        for root, dirs, files in os.walk(directorio_raw):
            if "__pycache__" in root or ".git" in root:
                continue

            for archivo in files:
                if archivo.endswith(".txt") and not archivo.startswith("."):
                    ruta_completa = os.path.join(root, archivo)

                    try:
                        with open(
                            ruta_completa, "r", encoding="utf-8", errors="ignore"
                        ) as f:
                            contenido = f.read()
                            diccionario = extraer_espectro_inteligente(
                                contenido
                            )

                            if diccionario:
                                edad, variedad, semana = obtener_metadatos(
                                    ruta_completa, archivo
                                )
                                diccionario["archivo_origen"] = archivo
                                diccionario["semana"] = semana
                                diccionario["variedad"] = variedad
                                diccionario["edad_hoja"] = edad
                                datos_procesados.append(diccionario)
                    except Exception as e:
                        print(f"Error leyendo {archivo}: {e}")

        # 2. LEER ARCHIVOS .ZIP SI EXISTEN EN data/raw
        archivos_zip = [
            f
            for f in os.listdir(directorio_raw)
            if f.endswith(".zip") and not f.startswith(".")
        ]
        for archivo_zip_nombre in archivos_zip:
            ruta_zip = os.path.join(directorio_raw, archivo_zip_nombre)
            try:
                with zipfile.ZipFile(ruta_zip, "r") as z:
                    for ruta_interna in z.namelist():
                        if (
                            ruta_interna.endswith(".txt")
                            and "__MACOSX" not in ruta_interna
                        ):
                            nombre_txt = ruta_interna.split("/")[-1]
                            with z.open(ruta_interna) as f:
                                contenido = f.read().decode(
                                    "utf-8", errors="ignore"
                                )
                                diccionario = extraer_espectro_inteligente(
                                    contenido
                                )

                                if diccionario:
                                    edad, variedad, semana = obtener_metadatos(
                                        ruta_zip + "/" + ruta_interna,
                                        nombre_txt,
                                    )
                                    diccionario["archivo_origen"] = nombre_txt
                                    diccionario["semana"] = semana
                                    diccionario["variedad"] = variedad
                                    diccionario["edad_hoja"] = edad
                                    datos_procesados.append(diccionario)
            except Exception as e:
                print(f"Error procesando zip {archivo_zip_nombre}: {e}")

    if not datos_procesados:
        print(
            "No se encontraron datos .txt en data/raw ni en carpetas ni en zips."
        )
        return

    # Crear DataFrame final
    df_final = pd.DataFrame(datos_procesados)

    columnas_meta = ["archivo_origen", "semana", "variedad", "edad_hoja"]
    columnas_ondas = [
        col for col in df_final.columns if col not in columnas_meta
    ]

    def limpiar_onda(x):
        try:
            return float(str(x).replace("nm", "").strip())
        except:
            return 0

    columnas_ondas = sorted(columnas_ondas, key=limpiar_onda)
    df_final = df_final[columnas_meta + columnas_ondas]

    # Asegurar que la carpeta processed exista
    os.makedirs("../data/processed", exist_ok=True)

    # Guardar resultado en data/processed
    nombre_salida = "../data/processed/datos_espectroscopia_limpios.csv"
    df_final.to_csv(nombre_salida, index=False)

    print(
        f"\n¡ÉXITO! Se extrajeron {len(df_final)} mediciones en total de todas las carpetas y zips."
    )
    print(f"Guardado actualizado en: '{nombre_salida}'")


if __name__ == "__main__":
    procesar_todo()