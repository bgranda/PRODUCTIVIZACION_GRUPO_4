**🇪🇸 Español** | [🇬🇧 English](MODELO.en.md)

# Modelo: Madrid Airbnb Price Helper

Origen: https://github.com/mpartovifar/fairnight (codigo MIT, datos Inside Airbnb CC BY 4.0).

Cita:

> Partovifar, M. A. *Madrid Airbnb Price Helper* [Computer software]. https://github.com/mpartovifar/fairnight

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
`app-metadata.json`; `bedrooms` = 0 si es estudio, 1 si no). La validacion esta en `build_row`, en `API/app.py`.

Valores validos: barrios Embajadores, Universidad, Palacio, Sol, Cortes, Justicia; tipos
`Entire condo`, `Entire loft`, `Entire rental unit`, `Other`; accommodates 1-2; beds 1-2; bathrooms 1/1.5/2;
minimum_nights 1-30. Precio limitado a 20-300 EUR.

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

## Aporte: paso 1, preparar el modelo para producción (Arman)

Commit `ee939d3`, [PR #1](https://github.com/bgranda/PRODUCTIVIZACION_GRUPO_4/pull/1) (rama `feature/modelo`, integrada en `main`).

### Objetivo
Dejar el modelo listo para que la API pudiera usarlo. La pregunta que responde:
¿qué precio por noche debería poner un anfitrión nuevo con un estudio o un piso de un dormitorio,
para 2 personas como máximo, en el centro de Madrid?

El modelo y su análisis proceden del proyecto fairnight (ver la cita al principio). Mi paso fue
incorporarlo a este repositorio, documentarlo y definir cómo comprobarlo.

### Qué entregué
| Entrega | Para qué sirve |
|---|---|
| `model/` | Modelo entrenado, rango de precios, valores válidos y hashes |
| `examples/peticiones.json` | 5 peticiones válidas y 3 con error, con la respuesta esperada |
| `notebooks/` | Cómo se obtuvieron y limpiaron los datos y cómo se evaluó el modelo |
| `requirements.txt` | Versiones fijadas (Python 3.12) |

### De los datos al modelo
1. **Datos:** Inside Airbnb, Madrid, 17-sep-2026: 23.109 anuncios.
2. **Filtrado:** alojamientos enteros y pequeños, con precio válido, activos, con valoración de 4,0 o más
   y a menos de 1,3 km de Sol. Quedan **1.209 anuncios**.
3. **Análisis:** precio mediano de 163 EUR. El barrio influye (de 151 EUR en Embajadores a 175 EUR en Cortes).
   Lavavajillas y ascensor se asocian a precios más altos (asociación, no causa).
4. **Entrenamiento:** 80 % para entrenar y 20 % para test. Se compararon 6 modelos con validación cruzada
   y se eligió LightGBM antes de mirar el test.

### Resultado
- Error medio de **33,2 EUR** por noche, frente a 36,2 EUR usando solo la mediana del barrio (8,4 % mejor).
- La mejora es modesta (R2 de 0,13) y los 6 modelos rinden de forma muy parecida.
- Por eso la respuesta incluye un rango orientativo y no solo un precio.

### Cómo lo usa la API
El cliente envía las características del piso. La API valida los datos, completa las 19 columnas,
llama a `model.predict` y devuelve el precio y el rango.

Campos obligatorios: `neighbourhood`, `property_type`, `accommodates`, `beds`, `minimum_nights`.
El resto es opcional.

Petición a `POST /predict`:

```json
{"neighbourhood": "Sol", "property_type": "Entire rental unit", "accommodates": 2, "beds": 1,
 "bathrooms": 1, "minimum_nights": 2, "is_studio": true, "has_wifi": true, "has_kitchen": true}
```

Respuesta (resumida):

```json
{"predicted_price_eur": 164.09, "typical_range_eur": {"low": 111.5, "high": 229.19, "coverage": "80%"}}
```

Todos los ejemplos, con sus respuestas completas, están en `examples/peticiones.json`.

### Decisiones del modelo y por qué
- **Preprocesado dentro del pipeline:** no hace falta un scaler aparte y se evita fuga de datos del test.
- **Solo barrio, sin coordenadas:** es más fácil para el usuario y el error casi no cambia.
- **Versiones fijadas:** un `.pkl` puede fallar al cargarse con otras versiones.

### Incidencias y lecciones aprendidas
- **Hashes:** en mi commit, los de `prediction-range.json` y `app-metadata.json` no coincidían con los
  ficheros (el del modelo sí), y la API no arrancaba. Garloo lo corrigió en el commit `df15d87`.
  Lección: ejecutar `sha256sum -c SHA256SUMS` antes de hacer commit.
- **Nombres de campos:** mis primeros ejemplos usaban nombres distintos a los de la API. Los he adaptado.
  Lección: acordar el formato de la petición antes de programar.
