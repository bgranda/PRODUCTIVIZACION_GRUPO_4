# Modelo: Madrid Airbnb Price Helper

Origen: https://github.com/mpartovifar/fairnight (codigo MIT, datos Inside Airbnb CC BY 4.0).

## Que es
Un `Pipeline` de scikit-learn (imputacion por mediana + one-hot) seguido de un `LightGBM` regressor.
**No hay scaler separado**: todo el preprocesado va dentro de `final-model.pkl`. En la API basta con
`model.predict(DataFrame)`; no hay que llamar a `scaler.transform`.

## Archivos de `model/`
| Archivo | Para que sirve |
|---|---|
| `final-model.pkl` | Modelo entrenado (cargar con `joblib.load`) |
| `prediction-range.json` | Residuos para el rango tipico: `precio + lower_residual` y `precio + upper_residual` (80 %) |
| `app-metadata.json` | Barrios validos con su `location_score`, tipos de propiedad y orden de las 19 columnas |
| `SHA256SUMS` | Hashes para verificar los ficheros antes de cargar el pickle |

## Entrada (19 columnas, en este orden)
`neighbourhood, location_score, property_type, accommodates, bedrooms, is_studio, beds, bathrooms,
minimum_nights, has_wifi, has_kitchen, has_air_conditioning, has_heating, has_washer, has_elevator,
has_tv, has_workspace, has_dishwasher, has_self_check_in`

El usuario NO envia `location_score` ni `bedrooms`: se calculan (`location_score` desde el barrio en
`app-metadata.json`; `bedrooms` = 0 si es estudio, 1 si no). Ver `build_row` en
`fairnight/examples/flask-api/app.py`, que ya valida la peticion y se puede reutilizar.

Valores validos: barrios Embajadores, Universidad, Palacio, Sol, Cortes, Justicia; tipos
`Entire condo`, `Entire loft`, `Entire rental unit`, `Other`; guests 1-2; beds 1-2; bathrooms 1/1.5/2;
min_nights 1-30. Precio limitado a 20-300 EUR.

## Metricas (test de 242 anuncios, usado una sola vez)
| | MAE (EUR/noche) |
|---|---|
| LightGBM (final) | 33.2 (IC 95 %: 30.0-36.8) |
| Baseline (mediana del barrio) | 36.2 (32.8-40.1) |

Mejora ~3.0 EUR (8.4 %), Wilcoxon p = 0.008. R2 ~ 0.13. El rango del 80 % mide ~118 EUR y cubrio el 85 %.

## Limites (decirlo en la presentacion)
- Solo centro de Madrid (~1.3 km de Puerta del Sol), 1.209 anuncios, un solo snapshot (17-sep-2026).
- Precios publicados, no realizados. Orientativo para un primer anfitrion, no un precio exacto.
- Sobreestima los baratos y subestima los caros. Con datos de junio 2026 el error sube a 42-50 EUR.

## Entrenamiento
Notebook: `notebooks/03-training-evaluation.ipynb` (datos en `01` y limpieza en `02`).
Los datos no estan en el repo original; se descargan de Inside Airbnb (Madrid, 17-sep-2026).

## Versiones
Python 3.12; las del `requirements.txt` de la raiz. Probado: carga y prediccion correctas con ellas.
