INSTRUCCIONES EJECUTAR API DESDE TERMINAL

Ponerse en la carpeta del proyecto donde se guarda la APP

He tenido que instalar python 3.12, con la versión 3.10 no se puede ejecutar.

Crear un entorno virtual en la carpeta del proyecto y activarlo:

py -3.12 -m venv venv
venv\Scripts\activate
python --version

Instalar dependencias:
pip install -r requirements.txt

Ejecutar API:
python app.py

Lanzar POST/predict del README

Abrir nueva terminal sin cerrar la anterior:

Opción 1 (más directa, no hace falta estar en la carpeta del proyecto):

$body = @{
  neighbourhood = "Sol"
  property_type = "Entire rental unit"
  accommodates = 2
  beds = 1
  bathrooms = 1
  minimum_nights = 2
  is_studio = $false
  has_wifi = $true
  has_kitchen = $true
  has_air_conditioning = $true
} | ConvertTo-Json

Invoke-RestMethod -Uri http://127.0.0.1:5000/predict -Method Post -ContentType "application/json" -Body $body

Opción 2 (ir a la carpeta del proyecto y debes ejecutar desde donde esté el archivo de body.json; esta opción también tendría que poder leerse bien)

curl.exe -X POST http://127.0.0.1:5000/predict -H "Content-Type: application/json" -d "@body.json"

Opción 3 (hay que probarla pero sería la que se leería bien el texto de pantalla)

Pega esto en la barra de direcciones:

http://127.0.0.1:5000/predict?neighbourhood=Sol&property_type=Entire%20loft&accommodates=2&beds=1&bathrooms=1&minimum_nights=3&is_studio=true&has_wifi=true

Para esta opción, se necesita una herramienta como Postman