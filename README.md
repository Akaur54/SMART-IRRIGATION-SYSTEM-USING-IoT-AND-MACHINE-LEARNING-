<div align="center">

<img src="docs/banner.jpg" alt="Smart Irrigation System: soil sensor, live weather and a Random Forest model control the pump" />

# 🌱 Smart Irrigation System using IoT and Machine Learning

**Soil sensors, live weather and a Random Forest model decide when crops need water, then switch the pump on automatically.**

[![CI](https://github.com/Akaur54/SMART-IRRIGATION-SYSTEM-USING-IoT-AND-MACHINE-LEARNING-/actions/workflows/ci.yml/badge.svg)](https://github.com/Akaur54/SMART-IRRIGATION-SYSTEM-USING-IoT-AND-MACHINE-LEARNING-/actions/workflows/ci.yml)
![Tests](https://img.shields.io/badge/tests-96-2ea44f?style=flat-square)
![Model accuracy](https://img.shields.io/badge/model%20accuracy-93%25-2ea44f?style=flat-square)
![Coverage](https://img.shields.io/badge/coverage-83%25%20backend%20%C2%B7%20100%25%20frontend-2ea44f?style=flat-square)
<br/>
![Arduino](https://img.shields.io/badge/Arduino-00878F?style=flat-square&logo=arduino&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=flat-square&logo=flask&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js_14-000000?style=flat-square&logo=nextdotjs&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white)

</div>

---

## 📌 Overview

Traditional irrigation wastes water and often under- or over-waters crops, because farmers have to guess with unpredictable weather. This system replaces the guess with data:

- 💧 **Soil moisture sensor** on an Arduino, read every **10 seconds**
- ⛅ **Live weather** (temperature and humidity) from the OpenWeather API
- 🌲 **Random Forest classifier** trained on **13 features**: soil moisture, temperature, humidity and 10 crop types. It reaches **93% accuracy**.
- 🚿 **Automatic pump control**: the model's decision is sent to the Arduino over serial (`PUMP_ON` / `PUMP_OFF`)
- 📊 **Next.js dashboard** that refreshes sensor data every **5 seconds**, with sign-in, prediction history in PostgreSQL, and remote control

**Result:** an estimated **~25% water saving**, because the pump runs only when the model says the crop needs it.

---

## 🧭 How it works

```mermaid
flowchart LR
  S[💧 Soil moisture sensor] -->|analog| A[Arduino]
  A <-->|serial 9600 baud<br/>READ_SOIL · PUMP_ON · PUMP_OFF| F[Flask ML server]
  W[⛅ OpenWeather API] -->|temp, humidity| D
  F <-->|REST /predict<br/>/read-soil-moisture| D[Next.js dashboard]
  D -->|save prediction| DB[(PostgreSQL<br/>Neon + Drizzle)]
  A --> P[🚿 Water pump]
  M[(Random Forest<br/>randomforest.pkl)] --- F
```

<details>
<summary><b>One prediction, step by step</b></summary>

```mermaid
sequenceDiagram
  participant U as Farmer (dashboard)
  participant N as Next.js
  participant O as OpenWeather
  participant F as Flask + model
  participant A as Arduino
  N->>F: GET /read-soil-moisture (every 5 s)
  F->>A: READ_SOIL
  A-->>F: Soil Moisture Level: <reading>
  F-->>N: { soilMoisture: <reading> }
  U->>N: City, country, crop
  N->>O: Current weather
  O-->>N: temperature, humidity
  U->>N: Predict
  N->>F: POST /predict (13 features)
  F-->>N: { prediction: 1 }
  N->>F: POST /control-pump
  F->>A: PUMP_ON
  A-->>F: The Water Pump is ON!
```
</details>

---

## 🤖 The machine learning model

| | |
|---|---|
| **Algorithm** | Random Forest classifier (scikit-learn), 100 trees, max depth 30, entropy criterion |
| **Tuning** | `RandomizedSearchCV`, best cross-validated accuracy **95.1%** |
| **Reported accuracy** | **93%** |
| **Inputs (13)** | Soil moisture, temperature, humidity and a one-hot crop type (Coffee, Garden Flowers, Groundnuts, Maize, Paddy, Potato, Pulse, Sugarcane, Wheat, Cotton) |
| **Output** | `1` = irrigate, `0` = no need |

<table>
  <tr>
    <td width="50%"><img src="docs/feature-importance.png" alt="Feature importance: soil moisture 63.6%, crop type 13.8%, temperature 13.0%, humidity 9.6%" /></td>
    <td width="50%"><img src="docs/decision-map.png" alt="Heatmap of the model's probability to irrigate by soil moisture reading and temperature" /></td>
  </tr>
  <tr>
    <td><sub><b>Soil moisture drives 64% of decisions.</b> Weather and crop type adjust the threshold.</sub></td>
    <td><sub><b>The model irrigates once the soil reading gets dry enough</b>, and sooner on hot days. The hatched band is the 0–255 range the Arduino currently sends (see <a href="#-known-issues">known issues</a>).</sub></td>
  </tr>
</table>

<sub>Both charts are generated from the trained model in <code>ml_flask_server/randomforest.pkl</code>.</sub>

---

## 📷 Screenshots

### 🌍 Web interface

<table>
  <tr>
    <td width="50%"><img src="https://github.com/user-attachments/assets/e4ca7965-6837-436e-8771-30310e83bb4e" alt="Smart Irrigation web interface" /></td>
    <td width="50%"><img src="https://github.com/user-attachments/assets/de37f61e-27b7-423b-9533-67f72a97a26d" alt="Smart Irrigation dashboard" /></td>
  </tr>
</table>

### 🔧 Hardware setup

<table>
  <tr>
    <td width="50%"><img src="https://github.com/user-attachments/assets/c5e1ba87-c306-40aa-b7f4-487f8bff21c4" alt="Arduino, soil moisture sensor and pump wiring" /></td>
    <td width="50%"><img src="https://github.com/user-attachments/assets/611d88cf-f69b-4125-bb9e-e146a1167298" alt="Hardware prototype" /></td>
  </tr>
</table>

| Component | Role |
|---|---|
| Arduino | Reads the sensor and switches the pump on pin 2 |
| Soil moisture sensor (analog, A0) | Measures how wet the soil is |
| Mini submersible pump | Waters the plant on `PUMP_ON` |

---

## 🛠️ Tech stack

| Layer | Tools |
|---|---|
| **Hardware** | Arduino, soil moisture sensor, mini submersible pump, Arduino IDE |
| **Machine learning** | Python, scikit-learn, NumPy, joblib, Google Colab |
| **Backend** | Flask, Flask-CORS, pyserial |
| **Frontend** | Next.js 14, React 18, TypeScript, Tailwind CSS, Clerk (sign-in) |
| **Data** | PostgreSQL (Neon) with Drizzle ORM, OpenWeather API |
| **Quality** | pytest, Vitest, GitHub Actions, Claude code review |

---

## 🧪 Testing & CI

**96 automated tests** across the stack. Test cases TC-01 to TC-55 are documented in [TEST_CASES.md](TEST_CASES.md).

| Suite | Tests | Passed | Known issue (xfail) | Line coverage |
|---|---:|---:|---:|---:|
| Flask server + ML model (`ml_flask_server/tests`) | 63 | 62 | 1 | **83%** |
| Next.js helpers (`capstone/__tests__`) | 33 | 33 | – | **100%** |

- **Backend tests** cover predictions, pump on/off commands, soil moisture parsing, edge values (0, negative numbers, text instead of numbers), a missing model and an unplugged Arduino. A fake serial port is used, so no hardware is needed.
- **Frontend tests** cover the form logic in `capstone/lib/irrigation.ts`: crop encoding, the request body, alerts, weather parsing and input checks.
- **`ci.yml`** runs both suites on every push and pull request, and posts a table of results and coverage on each pull request.
- **`claude-code-review.yml`** reviews each pull request with inline comments. It needs an `ANTHROPIC_API_KEY` repository secret.

---

## 🚀 Getting started

<details>
<summary><b>1. Arduino</b></summary>

Open `finalcode.ino` in the Arduino IDE and upload it. Connect the soil sensor to **A0** and the pump driver to **pin 2**.
</details>

<details>
<summary><b>2. Flask ML server</b></summary>

```bash
cd ml_flask_server
pip install -r requirements.txt
python new_app.py            # http://127.0.0.1:5000, auto-detects the Arduino's USB port
```
</details>

<details>
<summary><b>3. Next.js dashboard</b></summary>

```bash
cd capstone
npm install
# .env.local
# NEXT_PUBLIC_DRIZZLE_DB_URL=postgres://...
# NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_...
# CLERK_SECRET_KEY=sk_...
npm run db:push              # create the table
npm run dev                  # http://localhost:3000
```
</details>

<details>
<summary><b>Run the tests</b></summary>

```bash
cd ml_flask_server && pip install -r requirements-dev.txt && pytest --cov=.
cd capstone && npm install && npm test
```
</details>

### Project structure

```
finalcode.ino            Arduino sketch: reads the sensor, switches the pump
ml_flask_server/         Flask API, trained model (randomforest.pkl), pytest suite
capstone/                Next.js dashboard (Clerk sign-in, history, remote control), Vitest suite
docs/                    README images
.github/workflows/       CI and Claude code review
TEST_CASES.md            Numbered test cases TC-01 … TC-55
```

---

## ⚠️ Known issues

The tests found these. They are tracked rather than hidden:

1. **The pump never turns on from real sensor readings.** `finalcode.ino` sends 0–255 (higher = wetter), but the model was trained on 0–1023 (higher = drier). In the decision map above (humidity 60%, wheat), the model's irrigate probability stays below 0.16 everywhere in the hatched 0–255 band. **Fix:** send the raw `analogRead` value from the Arduino, or retrain on 0–255. Test TC-09 tracks this.
2. **The OpenWeather API key is public.** It is hard-coded in `Form.tsx` and `app/api/perdict/route.js`. Rotate it and move it to an environment variable.
3. **`app.py` can't start.** It opens `COM7` on import and defines two Flask apps in one file. `new_app.py` is the server the dashboard uses.
4. **`npm run build` fails** on 3 existing type errors (`moment` missing from `package.json`, a number passed to `setPrediction`, and `support/contact/page.tsx`). CI runs the tests but not the build until these are fixed.

## 🔭 Roadmap

- [ ] Fix the sensor scale mismatch and retrain on real field readings
- [ ] Move secrets to environment variables
- [ ] Mobile app for farmers
- [ ] Support more crops, and try gradient boosting and deep learning models

---

## 👥 Contributors

**Amanpreet Kaur** · **Prabhleen Kaur** · **Raman Preet Singh** · **Kirti Gupta** · **Panvir Singh**

<div align="center">
<sub>🌿 Empowering farmers with smart technology 🌿</sub>
</div>
