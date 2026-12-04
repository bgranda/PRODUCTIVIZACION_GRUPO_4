# NUEVA PROPUESTA DEL PROYECTO DE PRODUCTIVIZACIÓN

He realizado el proyecto de productivización sobre el mío de Machine Learning de Cáncer de Mama y se puede simplificar mucho la estructura del GitHub. Esta es la visión general del mi proyecto:

breast-cancer-api/
│
├── app.py
├── model/
│   ├── modelo_cancer.pkl
│   └── scaler.pkl
│
├── requirements.txt
├── README.md
├── .gitignore
└── examples/
    └── peticiones.json

La API haría lo siguiente:

Cliente
   ↓
POST /predict
   ↓
Flask
   ↓
Cargar scaler
   ↓
Transformar datos
   ↓
Modelo ML
   ↓
Predicción
   ↓
JSON respuesta

Estos serían los pasos a seguir, con los documentos que tendríamos que entregar:

PASO 1 - Preparar el modelo para producción

Antes de crear Flask debemos guardar:

- Modelo entrenado
- Scaler (mi modelo es regresión logística y es necesario el scaler)
- Para comprobar fallos de la API, necesitaré también: archivos de datos (X_train.csv, X_test.csv, y_train.csv, y_test.csv) y el notebook donde se entrena los modelos (Train_Test, para visualizar las variables entrenadas, saber el modelo final que has escogido y sus métricas).

PASO 2 - Crear estructura del proyecto

BreastCancerAPI/
│
├── app.py
├── model/
│   ├── modelo_cancer.pkl
│   └── scaler.pkl
│
├── requirements.txt
└── README.md

PASO 3 - Crear la API Flask

El profesor pide:

Obligatorio

✔ /health

✔ Ruta con path parameter

✔ Ruta con query parameter

✔ Ruta con JSON body

Por tanto haremos:

GET /health

GET /patient/<id>

GET /risk?age=55

POST /predict

PASO 4 - Endpoint Health

@app.route("/health")
def health():
    return {
        "status": "ok",
        "model_loaded": True
    }

Prueba:

http://127.0.0.1:5000/health

Respuesta:
JSON

{
   "status":"ok",
   "model_loaded":true
}

PASO 5 - Endpoint Path Parameter

La práctica exige una ruta con path.

Ejemplo:

@app.route("/patient/<int:id>")
def patient(id):
    return {
        "patient_id": id,
        "message": f"Paciente {id}"
    }

Prueba:
/patient/15

Respuesta:
JSON
{
  "patient_id":15,
  "message":"Paciente 15"
}

PASO 6 - Endpoint Query Parameter

La práctica exige query params.

Ejemplo:
@app.route("/risk")
def risk():

    age = request.args.get("age")

    if age is None:
        return {
            "error": "Debe indicar age"
        }, 400

    if int(age) > 50:
        riesgo = "alto"
    else:
        riesgo = "bajo"

    return {
        "age": age,
        "risk": riesgo
    }

Prueba:
/risk?age=55

Respuesta:
JSON
{
   "age":"55",
   "risk":"alto"
}

PASO 7 - Endpoint principal del modelo

Aquí está el corazón del proyecto.
@app.route("/predict", methods=["POST"])
def predict():
Recibirá JSON.

PASO 8 - Cargar modelo y scaler
Al iniciar Flask:
import joblib

model = joblib.load("model/modelo_cancer.pkl")
scaler = joblib.load("model/scaler.pkl")
Esto se hace una sola vez.

PASO 9 - Predicción

Dentro de /predict
data = request.json

Convertimos, escalamos, predicción:
features = np.array([
    [
        data["radius_mean"],
        data["texture_mean"],
        ...
    ]
])

features_scaled = scaler.transform(features)

prediction = model.predict(features_scaled)

PASO 10 - Respuesta JSON

Respuesta:
return {
    "prediction": int(prediction[0]),
    "diagnosis": diagnosis
}

Resultado:
{
    "prediction": 1,
    "diagnosis": "Maligno"
}

PASO 11 - Manejo de errores
try:

   ...

except Exception as e:

   return {
      "error": str(e)
   }, 400

PASO 12 - Ejecutar localmente
pip install flask
pip install numpy
pip install scikit-learn
pip install joblib

python app.py

Ver:
Running on:
http://127.0.0.1:5000

PASO 13 - Probar con Postman
Petición:
POST /predict

Body:
{
  "radius_mean": 17.99,
  "texture_mean": 10.38,
  "perimeter_mean": 122.8,
  "area_mean": 1001
}

Respuesta:
{
  "prediction": 1,
  "diagnosis": "Maligno"
}

PASO 14 - Crear requirements.txt

PASO 15 - Subir a GitHub

PASO 16 - Despliegue en Render

Crear:
render.yaml

Configuración:
Build Command

pip install -r requirements.txt

Start Command

gunicorn app:app

PASO 17 - URL pública
Render generará algo parecido a:
https://breast-cancer-api.onrender.com

Prueba:
https://breast-cancer-api.onrender.com/health

PASO 18 - Entregables que tendrás que generar
Documento 1

✅ Manual completo de instalación y despliegue

Documento 2

✅ Trabajo con Git

ramas
commits
pull requests
Documento 3

✅ Documentación técnica resumida

Documento 4

✅ Ejemplos de peticiones y respuestas

Documento 5

✅ Presentación de 10 minutos

---

Orden recomendado para hacerlo:

Guardar modelo + scaler
Crear API Flask
Crear endpoint /predict
Probar localmente
Crear GitHub
Desplegar en Render
Crear documentación
Crear presentación

En mi proyecto la estructura final del proyecto es la siguiente:

06 flask app/
│
├── app.py
├── requirements.txt
├── Procfile
├── runtime.txt
├── README.md
│
└── model/
    ├── modelo_final.pkl
    └── scaler_final.pkl

Podemos crear una carpeta temporal que luego se eliminará, que se llame por ejemplo: Temporal. Aquí podemos meter todas las instrucciones, que necesitemos copiar para que ejecute la API, el render o lo que necesitemos y no se nos olvidé.

Sería necesario que todos grabásemos las partes que ejecutásemos y salgan bien, como prueba para el día de la exposición. Además, de si podemos terminar el proyecto para el lunes, lo ejecutaríamos entero ese día y lo grabamos.

El martes sería para hacer con la ayuda de la IA todos los documentos de texto. Yo los haría en Markdown, todos, Github los permite visualizar y usa menos 'tokens' la IA para generarlos. La presentación, Pablo ha sugerido hacerla bilingüe en vez de dos presentaciones (todo depende de lo que ocupe la presentación)