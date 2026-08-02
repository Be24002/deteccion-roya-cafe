import joblib
import os
import pandas as pd

# 1. Cargamos el modelo desde la carpeta models/
modelo = joblib.load("models/modelo_ia.joblib")


def predecir_hoja(archivo_txt):
  """Simulamos la lectura de una nueva hoja.

  Aquí es donde 'inyectaremos' los datos de las hojas con roya.
  """
  # Cargamos el CSV desde la carpeta data/processed/
  df = pd.read_csv("data/processed/datos_espectroscopia_limpios.csv")

  # Tomamos la primera fila como muestra (solo las columnas de ondas)
  columnas_ondas = [col for col in df.columns if col.endswith("nm")]
  muestra = df.iloc[[0]][columnas_ondas]

  # 2. El modelo hace la predicción
  prediccion = modelo.predict(muestra)
  print(f"Análisis de la muestra: {archivo_txt}")
  print(
      f"Resultado del modelo: Esta hoja se clasifica como ->"
      f" {prediccion[0].upper()}"
  )


# Prueba rápida
predecir_hoja("ejemplo_nueva_hoja.txt")