[🇪🇸 Español](MODELO.md) | **🇬🇧 English**

# Model: Madrid Airbnb Price Helper

Source: https://github.com/mpartovifar/fairnight (code MIT, data Inside Airbnb CC BY 4.0).

Citation:

> Partovifar, M. A. *Madrid Airbnb Price Helper* [Computer software]. https://github.com/mpartovifar/fairnight

## What it is
A scikit-learn `Pipeline` (median imputation + one-hot encoding) followed by a `LightGBM` regressor.
**There is no separate scaler**: all preprocessing is inside `final-model.pkl`. The API only needs
`model.predict(DataFrame)`; there is no `scaler.transform` call.

## Files in `model/`
| File | Purpose |
|---|---|
| `final-model.pkl` | Trained model (load with `joblib.load`) |
| `prediction-range.json` | Residuals for the typical range: `price + lower_residual` and `price + upper_residual` (80%) |
| `app-metadata.json` | Valid neighbourhoods with their `location_score`, property types and order of the 19 columns |
| `SHA256SUMS` | Hashes to verify the files before loading the pickle |

## Input (19 columns, in this order)
`neighbourhood, location_score, property_type, accommodates, bedrooms, is_studio, beds, bathrooms,
minimum_nights, has_wifi, has_kitchen, has_air_conditioning, has_heating, has_washer, has_elevator,
has_tv, has_workspace, has_dishwasher, has_self_check_in`

The user does NOT send `location_score` or `bedrooms`: they are computed (`location_score` from the
neighbourhood in `app-metadata.json`; `bedrooms` = 0 for a studio, otherwise 1). Validation is in
`build_row`, in `API/app.py`.

Valid values: neighbourhoods Embajadores, Universidad, Palacio, Sol, Cortes, Justicia; types
`Entire condo`, `Entire loft`, `Entire rental unit`, `Other`; accommodates 1-2; beds 1-2; bathrooms 1/1.5/2;
minimum_nights 1-30. Price limited to 20-300 EUR.

## Metrics (test set of 242 listings, used once)
| | MAE (EUR/night) |
|---|---|
| LightGBM (final) | 33.2 (95% CI: 30.0-36.8) |
| Baseline (neighbourhood median) | 36.2 (32.8-40.1) |

Improvement of ~3.0 EUR (8.4%), Wilcoxon p = 0.008. R2 ~ 0.13. The 80% range is ~118 EUR wide and covered 85%.

## Limits (mention them in the presentation)
- Central Madrid only (~1.3 km around Puerta del Sol), 1,209 listings, a single snapshot (17 Sep 2026).
- Listed prices, not realised ones. A guide for a first-time host, not an exact price.
- Overestimates cheap listings and underestimates expensive ones. On June 2026 data the error rises to 42-50 EUR.

## Training
Notebook: `notebooks/03-training-evaluation.ipynb` (data in `01`, cleaning in `02`).
The data is not in the source repo; it is downloaded from Inside Airbnb (Madrid, 17 Sep 2026).

## Versions
Python 3.12; the versions in the root `requirements.txt`. Tested: the model loads and predicts correctly with them.

## Contribution: step 1, preparing the model for production (Arman)

Commit `ee939d3`, [PR #1](https://github.com/bgranda/PRODUCTIVIZACION_GRUPO_4/pull/1) (branch `feature/modelo`, merged into `main`).

### Goal
Get the model ready for the API to use. The question it answers: what nightly price should a new host
with a studio or one-bedroom apartment, for up to 2 people, charge in central Madrid?

The model and its analysis come from the fairnight project (see the citation at the top). My step was to
bring it into this repository, document it and define how to check it.

### What I delivered
| Deliverable | Purpose |
|---|---|
| `model/` | Trained model, price range, valid values and hashes |
| `examples/peticiones.json` | 5 valid requests and 3 with errors, with the expected response |
| `notebooks/` | How the data was obtained and cleaned, and how the model was evaluated |
| `requirements.txt` | Pinned versions (Python 3.12) |

### From data to model
1. **Data:** Inside Airbnb, Madrid, 17 Sep 2026: 23,109 listings.
2. **Filtering:** small entire homes with a valid price, active, rated 4.0 or higher and within 1.3 km of Sol.
   **1,209 listings** remain.
3. **Analysis:** median price of 163 EUR. The neighbourhood matters (from 151 EUR in Embajadores to 175 EUR
   in Cortes). Dishwasher and elevator go with higher prices (association, not cause).
4. **Training:** 80% for training and 20% for testing. 6 models were compared with cross-validation and
   LightGBM was chosen before looking at the test set.

### Result
- Average error of **33.2 EUR** per night, against 36.2 EUR using only the neighbourhood median (8.4% better).
- The improvement is modest (R2 of 0.13) and the 6 models perform very similarly.
- That is why the response includes a typical range and not just a price.

### How the API uses it
The client sends the apartment's features. The API validates them, fills in the 19 columns, calls
`model.predict` and returns the price and the range.

Required fields: `neighbourhood`, `property_type`, `accommodates`, `beds`, `minimum_nights`.
The rest are optional.

Request to `POST /predict`:

```json
{"neighbourhood": "Sol", "property_type": "Entire rental unit", "accommodates": 2, "beds": 1,
 "bathrooms": 1, "minimum_nights": 2, "is_studio": true, "has_wifi": true, "has_kitchen": true}
```

Response (shortened):

```json
{"predicted_price_eur": 164.09, "typical_range_eur": {"low": 111.5, "high": 229.19, "coverage": "80%"}}
```

All examples, with their full responses, are in `examples/peticiones.json`.

### Model decisions and why
- **Preprocessing inside the pipeline:** no separate scaler is needed and test data cannot leak.
- **Neighbourhood only, no coordinates:** easier for the user and the error barely changes.
- **Pinned versions:** a `.pkl` can fail to load with other versions.


