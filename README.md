# 🌱 Smart Irrigation System using IoT and Machine Learning

## 📌 Overview
The **Smart Irrigation System** is designed to optimize water usage in agriculture using IoT sensors and Machine Learning. By collecting real-time soil moisture data and weather conditions, the system predicts irrigation schedules and automates water distribution, reducing wastage and improving crop yields.

## 🔍 Problem Statement
Traditional irrigation methods cause **water wastage and improper crop hydration**. Farmers struggle to determine the correct water levels due to unpredictable weather patterns, leading to **low yields and high costs**. Our system addresses these challenges through **real-time monitoring and predictive analytics**.

## 🎯 Objective
- Utilize **IoT sensors** to collect soil moisture data in real time.
- Implement a **Random Forest Machine Learning Model** to predict crop water requirements.
- Provide a **user-friendly interface** for farmers to **remotely monitor and control** irrigation.
- Reduce water wastage and improve **crop productivity**.

## 🛠️ Methodology
### **1️⃣ Data Collection**
- Soil moisture sensors collect data.
- Weather API retrieves real-time weather conditions.

### **2️⃣ System Design**
- IoT components integrated with **Arduino**.
- A control system manages the irrigation pump.

### **3️⃣ Machine Learning Implementation**
- **Random Forest Model** trained to predict irrigation schedules.
- The model achieves an **accuracy of 93%**.

### **4️⃣ Automation & Monitoring**
- **Water pump control** based on **sensor data & ML predictions**.
- A **web interface** enables real-time monitoring and adjustments.

## 🖥️ Tech Stack & Tools
- **Hardware:**
  - Arduino IDE
  - Soil Moisture Sensor
  - Mini Submersible Pump
- **Software & Platforms:**
  - Google Colab (for ML model training)
  - Weather API - OpenWeather
  - **Next.js** (for Web Interface)
  - Flask (Backend)
  - PostgreSQL (Database)
  - Visual Studio Code (Development)

## 📷 Project Screenshots
### **🌍 Web Interface**
![image](https://github.com/user-attachments/assets/e4ca7965-6837-436e-8771-30310e83bb4e)
![image](https://github.com/user-attachments/assets/de37f61e-27b7-423b-9533-67f72a97a26d)



### **🔧 Hardware Setup**
![image](https://github.com/user-attachments/assets/c5e1ba87-c306-40aa-b7f4-487f8bff21c4)
![image](https://github.com/user-attachments/assets/611d88cf-f69b-4125-bb9e-e146a1167298)



## ✅ Results
- **93% accuracy** in irrigation prediction.
- **Efficient water management**, reducing costs.
- **Boosted crop yields** with smart irrigation.

## 🧪 Testing & CI

The project has **96 automated tests** (numbered test cases TC-01 to TC-55; the full list is in [TEST_CASES.md](TEST_CASES.md)).

| Suite | Tests | Passed | Known issue (xfail) | Line coverage |
|---|---:|---:|---:|---:|
| Flask server + ML model (`ml_flask_server/tests`) | 63 | 62 | 1 | 83% |
| Next.js helpers (`capstone/__tests__`) | 33 | 33 | – | 100% |

- **Flask server and ML model:** predictions, pump on/off commands, soil moisture reading, edge values (0, negative numbers, text instead of numbers), a missing model and an unplugged Arduino. A fake serial port is used, so no Arduino is needed.
- **Frontend:** the form logic lives in `capstone/lib/irrigation.ts` so it can be tested (crop encoding, request body, alerts, weather parsing, input checks).

### Run the tests locally
```bash
cd ml_flask_server && pip install -r requirements-dev.txt && pytest --cov=.
cd capstone && npm install && npm test
```

### GitHub Actions
- **`.github/workflows/ci.yml`** runs both test suites on every push and pull request. It posts a table of passed, failed and coverage numbers as a comment on each pull request.
- **`.github/workflows/claude-code-review.yml`** has Claude review each pull request and leave inline comments. **Setup:** add a repository secret named `ANTHROPIC_API_KEY` (Settings → Secrets and variables → Actions).

### ⚠️ Known issues found by the tests
1. **The pump never turns on from real sensor readings.** `finalcode.ino` sends values from 0 to 255 (higher = wetter). The model was trained on 0–1023 (higher = drier) and only predicts "irrigate" above roughly 350. Across 62,920 combinations of Arduino-range readings, crops and weather, it never predicts irrigation. The `jabalpur` override in `Form.tsx` hides this in demos. **Fix:** send the raw `analogRead` value (0–1023) from the Arduino, or retrain the model on 0–255. Test TC-09 tracks this.
2. **The OpenWeather API key is public.** It's hard-coded in `Form.tsx` and `app/api/perdict/route.js`. Rotate the key and move it to an environment variable.
3. **`app.py` can't start.** It opens `COM7` on import and defines two Flask apps in one file, so it's left out of coverage. `new_app.py` is the server the dashboard uses.
4. **`npm run build` fails** on 3 existing type errors: `moment` is missing from `package.json`, `setPrediction` gets a number instead of a string, and there's a type error in `support/contact/page.tsx`. CI runs the tests but not the build until these are fixed.

## 🚀 Future Enhancements
- Improve model accuracy with **deep learning techniques**.
- Implement a **mobile application** for better accessibility.
- Expand the system to support **multiple crop types dynamically**.

## 📌 Contributors
- **Amanpreet Kaur**
- **Prabhleen Kaur**
- **Raman Preet Singh**
- **Kirti Gupta**
- **Panvir Singh**

---
🌿 **Empowering Farmers with Smart Technology!** 🌿
