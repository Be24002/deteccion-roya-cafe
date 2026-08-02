import os
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

print(" Cargando base de datos con mediciones de Roya...")
# Ruta actualizada a la carpeta processed
df = pd.read_csv("data/processed/dataset_roya_listo.csv")

columnas_ondas = [col for col in df.columns if col.endswith("nm")]
X = df[columnas_ondas]
y = df["estado"]

print(
    f"Total de hojas en el estudio: {len(df)} ({sum(y=='roya')} con roya,"
    f" {sum(y=='sana')} sanas)"
)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.30, random_state=42, stratify=y
)

print(f" Entrenando Random Forest con {len(X_train)} muestras...")

modelo = RandomForestClassifier(
    n_estimators=150,
    random_state=42,
    class_weight="balanced",
    n_jobs=-1,
)

modelo.fit(X_train, y_train)

predicciones = modelo.predict(X_test)
precision = accuracy_score(y_test, predicciones) * 100

print("\n" + "=" * 50)
print(f" PRECISIÓN EN DETECCIÓN DE ROYA: {precision:.2f}%")
print("=" * 50)

print("\n Reporte Detallado del Diagnóstico:")
print(classification_report(y_test, predicciones))

print(" Matriz de Confusión (Aciertos y Errores reales):")
print(pd.DataFrame(
    confusion_matrix(y_test, predicciones),
    index=["Real: ROYA", "Real: SANA"],
    columns=["Predijo: ROYA", "Predijo: SANA"]
))

importancias = pd.DataFrame({
    "Longitud_de_Onda": columnas_ondas,
    "Importancia": modelo.feature_importances_
}).sort_values(by="Importancia", ascending=False)

print("\n LAS 5 LONGITUDES DE ONDA CLAVE DONDE EL MODELO DETECTA EL HONGO:")
print(importancias.head(5).to_string(index=False))

# Asegurar que la carpeta models exista y guardar el archivo allí
os.makedirs("models", exist_ok=True)
joblib.dump(modelo, "models/detector_roya.joblib")
print("\n ¡Modelo guardado exitosamente en 'models/detector_roya.joblib'!")