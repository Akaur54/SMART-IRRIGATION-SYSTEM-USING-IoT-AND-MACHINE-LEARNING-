# Test Cases

**96 automated tests** (55 numbered test cases TC-01 to TC-55; some run over several inputs, marked ×N), run on every push and pull request by `.github/workflows/ci.yml`.

| Suite | Tests | Passed | Known issue (xfail) | Line coverage |
|---|---:|---:|---:|---:|
| Flask server + ML model (`ml_flask_server/tests`) | 63 | 62 | 1 | 83% (app1, app11, new_app) |
| Next.js helpers (`capstone/__tests__`) | 33 | 33 | – | 100% (`lib/`) |

Run locally:

```bash
cd ml_flask_server && pip install -r requirements-dev.txt && pytest --cov=.
cd capstone && npm install && npm test
```

## ML model — `test_model.py`

| ID | Test case | Input | Expected |
|---|---|---|---|
| TC-01 | Model file loads | `randomforest.pkl` | Object with `predict()` |
| TC-02 | Feature count | – | 13 features |
| TC-03 | Feature order | – | SoilMoisture, temperature, Humidity, 10 crops |
| TC-04 | Output classes | – | `[0, 1]` |
| TC-05 | Each of 10 crops predicts | soil 500, 30 °C, 50 % | 0 or 1 |
| TC-06 | Dry soil | Maize, soil 700, 30 °C, 20 % | 1 (irrigate) |
| TC-07 | Wet soil | Maize, soil 50, 30 °C, 20 % | 0 (don't irrigate) |
| TC-08 | Batch prediction | 5 rows | 5 predictions |
| TC-09 | ⚠️ Arduino range can trigger irrigation | all crops, soil 0–255 | **Fails today**: see Known issues |

## Main server — `new_app.py` (`test_new_app.py`)

| ID | Test case | Input | Expected |
|---|---|---|---|
| TC-10 | `/predict` happy path | valid form body | 200, `prediction` 0/1 |
| TC-11 | Dry soil | soil 700 | `{"prediction": 1}` |
| TC-12 | Wet soil | soil 50 | `{"prediction": 0}` |
| TC-13 | Pump ON sent | prediction 1 | Arduino gets `PUMP_ON` |
| TC-14 | Pump OFF sent | prediction 0 | Arduino gets `PUMP_OFF` |
| TC-15 | Arduino confirmation read | "The Water Pump is ON!" | line consumed, 200 |
| TC-16 | Missing fields | `{}` | defaults to 0, 200 |
| TC-17 | Every crop type (×10) | each crop | 200 |
| TC-18 | Numeric boundaries (×6) | soil 0, 0.5, 255, 1023, −10, 1 000 000 | 200, 0/1 |
| TC-19 | Non-numeric value | soil `"very wet"` | 500 + error |
| TC-20 | Invalid JSON | `not json` | 500 |
| TC-21 | Model not loaded | `model = None` | 500 "Model not loaded" |
| TC-22 | No Arduino connected | `arduino = None` | prediction still returned |
| TC-23 | Read soil moisture | "Soil Moisture Level: 187" | `{"soilMoisture": "187"}`, sends `READ_SOIL` |
| TC-24 | No serial data | empty buffer | error message |
| TC-25 | Unrelated serial line | pump message | error message |
| TC-26 | Serial port failure | device unplugged | 500 |
| TC-27 | Manual pump control (×2) | prediction 1 / 0 | `PUMP_ON` / `PUMP_OFF` |
| TC-28 | Pump control without prediction | `{}` | 500 "Pump control failed" |
| TC-29 | Pump control, no Arduino | `arduino = None` | 500 "Arduino not connected" |

## Other servers — `app1.py`, `app11.py` (`test_app1_app11.py`)

| ID | Test case | Expected |
|---|---|---|
| TC-30 | app1 `/predict` dry soil | prediction 1, `PUMP_ON` sent |
| TC-31 | app1 read soil moisture | value returned |
| TC-32 | app1 pump OFF | `PUMP_OFF` sent |
| TC-33 | app1 no Arduino | 500 |
| TC-34 | Serial port closed on exit | `is_open` false |
| TC-35 | Auto-detect picks the USB port | `/dev/ttyUSB0` chosen over Bluetooth |
| TC-36 | Busy port | returns `None`, no crash |
| TC-37 | app11 `/on` | 200, `ON` sent |
| TC-38 | app11 `/off` | 200, `OFF` sent |
| TC-39 | app11 Arduino missing | 500 |

## Frontend helpers — `capstone/lib/irrigation.ts`

| ID | Test case | Expected |
|---|---|---|
| TC-40 | Crop encoding size | 10 keys |
| TC-41 | One-hot per crop (×10) | selected = 1, others 0 |
| TC-42 | No crop selected | all 0 |
| TC-43 | Unknown crop | all 0 |
| TC-44 | Case-sensitive names | `maize` ≠ `Maize` |
| TC-45 | Payload keys match Flask | `SoilMoisture`, `temperature`, `Humidity` |
| TC-46 | Payload size | 13 fields = 13 model features |
| TC-47 | Edge numbers kept | 0, −5, 100 unchanged |
| TC-48 | Prediction 0 alert | "No need to irrigate right now." (green) |
| TC-49 | Prediction 1 alert | "Need to irrigate." (yellow) |
| TC-50 | Weather formatting | 28.456 → "28.46" |
| TC-51 | City not found | `null` |
| TC-52 | Malformed weather data | `null` |
| TC-53 | Negative / zero temperature | "-3.20", "0.00" |
| TC-54 | Reading validation (×9) | numbers valid; "", "abc", NaN, ∞ invalid |
| TC-55 | `cn()` class merge | `p-4 text-sm` |

## Known issues found while testing

1. **Sensor scale doesn't match the model (TC-09).** `finalcode.ino` maps readings to 0–255 with *wet = high*. The model was trained on a 0–1023 scale where *high = dry* (it only predicts "irrigate" above roughly 350). Across 62,920 combinations of Arduino-range readings, weather and crop, the model never predicts irrigation. The `jabalpur` override in `Form.tsx` hides this in demos. Fix: send the raw `analogRead` value (0–1023) from the Arduino, or retrain on the 0–255 scale.
2. **API key committed in code.** The OpenWeather key is hard-coded in `Form.tsx` and `app/api/perdict/route.js`. Move it to an environment variable and rotate the key.
3. **`app.py` can't start.** It opens `COM7` on import and defines two Flask apps in one file; it is excluded from coverage.
4. **`npm run build` fails** on 3 pre-existing type errors (`moment` not in `package.json`, `setPrediction` number vs string, `support/contact/page.tsx`), so CI runs tests but not the build yet.
