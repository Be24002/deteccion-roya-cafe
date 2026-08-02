import os
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

print(" Cargando base de datos de espectroscopía del café...")
# Ruta actualizada a la carpeta processed
df = pd.read_csv("data/processed/datos_espectroscopia_limpios.csv")

# 1. LIMPIEZA INICIAL
# Filtramos solo las filas que tengan claramente la edad definida ('madura' o 'tierna')
df_limpio = df[df["edad_hoja"].isin(["madura", "tierna"])].copy()

print(f" Total de hojas listas para entrenar: {len(df_limpio)} muestras\n")

# 2. DEFINIR VARIABLES (X = Espectro de luz, y = Madura/Tierna)
# Todas las columnas que terminan en 'nm' son las mediciones del espectrómetro (nuestra X)
columnas_ondas = [col for col in df_limpio.columns if col.endswith("nm")]

X = df_limpio[columnas_ondas]  # Lo que el modelo ve (reflectancia)
y = df_limpio["edad_hoja"]  # Lo que el modelo debe adivinar (madura o tierna)

# 3. DIVIDIR DATOS: 80% para estudiar (entrenar) y 20% para examen final (prueba)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42, stratify=y
)

print(
    f" Entrenando modelo con {len(X_train)} hojas y apartando {len(X_test)}"
    " hojas para el examen...\n"
)

# 4. ENTRENAR EL MODELO RANDOM FOREST
modelo = RandomForestClassifier(
    n_estimators=100,  # Crea 100 árboles de decisión diferentes
    random_state=42,
    n_jobs=-1,  # Usa todo el poder del procesador de tu PC
)

modelo.fit(X_train, y_train)

# 5. HACER LA PRUEBA (EXAMEN FINAL)
# Le mostramos las hojas del examen (sin decirle la respuesta) y vemos qué predice
predicciones = modelo.predict(X_test)
precision = accuracy_score(y_test, predicciones) * 100

print("=" * 50)
print(f" PRECISIÓN DEL MODELO: {precision:.2f}%")
print("=" * 50)
print(
    "\n¿Qué tan bien identificó cada tipo de hoja? (Reporte detallado):\n"
)
print(classification_report(y_test, predicciones))

# 6. DESCUBRIMIENTO CIENTÍFICO: ¿Qué longitudes de onda son las más importantes?
importancias = pd.DataFrame(
    {"Longitud_de_Onda": columnas_ondas, "Importancia": modelo.feature_importances_}
).sort_values(by="Importancia", ascending=False)

print("\n LAS 5 LONGITUDES DE ONDA MÁS CLAVE PARA DETECTAR LA MADUREZ:")
print(importancias.head(5).to_string(index=False))

# Asegurar que la carpeta models exista y guardar el modelo allí
os.makedirs("models", exist_ok=True)
joblib.dump(modelo, "models/modelo_ia.joblib")
print("\n¡Modelo guardado con éxito en 'models/modelo_ia.joblib'!")