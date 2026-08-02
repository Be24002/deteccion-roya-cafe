import os
import pandas as pd

# Rutas corregidas para buscar dentro de data/raw desde la raíz del proyecto
base_dir = "data/raw"
carpetas = {
    os.path.join(base_dir, "hojas_sanas"): "sana",
    os.path.join(base_dir, "hojas_roya"): "roya",
}
datos_totales = []

print("Procesando archivos en subcarpetas...")

for carpeta_raiz, etiqueta in carpetas.items():
  if not os.path.exists(carpeta_raiz):
    print(f"Advertencia: No se encontró la carpeta {carpeta_raiz}")
    continue

  # Esta función busca archivos en todas las subcarpetas
  for raiz, dirs, archivos in os.walk(carpeta_raiz):
    for archivo in archivos:
      if archivo.endswith(".txt") or archivo.endswith(".csv"):
        ruta_completa = os.path.join(raiz, archivo)
        try:
          with open(ruta_completa, "r", encoding="latin-1") as f:
            lineas = f.readlines()

          inicio = 0
          for i, linea in enumerate(lineas):
            if ">>>>>" in linea:
              inicio = i + 1
              break

          datos_reales = []
          for linea in lineas[inicio:]:
            partes = linea.split()
            if len(partes) >= 2:
              try:
                long = float(partes[0])
                refl = float(partes[1])
                datos_reales.append((round(long, 1), refl))
              except:
                continue

          if datos_reales:
            fila = {"archivo": archivo, "estado": etiqueta}
            for lon, ref in datos_reales:
              fila[f"{lon}nm"] = ref
            datos_totales.append(fila)
        except Exception as e:
          print(f" Error en {archivo}: {e}")

df_final = pd.DataFrame(datos_totales)
df_final.fillna(0, inplace=True)

# Asegurar que la carpeta processed exista y guardar el archivo allí
os.makedirs("data/processed", exist_ok=True)
nombre_salida = "data/processed/dataset_roya_listo.csv"
df_final.to_csv(nombre_salida, index=False)

print("\n" + "=" * 50)
print(f"¡ÉXITO! Se procesaron {len(df_final)} archivos en total.")
print(" Distribución encontrada:")
if len(df_final) > 0:
  print(df_final["estado"].value_counts())
print(f" Guardado en: '{nombre_salida}'")