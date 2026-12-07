"""TC-10 to TC-29: new_app.py (the main server used by the dashboard)."""
import pytest


@pytest.fixture
def client(new_app):
    return new_app.app.test_client()


# ---------- /predict ----------

def test_tc10_predict_returns_200_and_prediction(client, payload):
    res = client.post("/predict", json=payload())
    assert res.status_code == 200
    assert res.get_json()["prediction"] in (0, 1)


def test_tc11_predict_dry_soil_returns_1(client, payload):
    res = client.post("/predict", json=payload(soil=700, temp=30, humidity=20))
    assert res.get_json() == {"prediction": 1}


def test_tc12_predict_wet_soil_returns_0(client, payload):
    res = client.post("/predict", json=payload(soil=50, temp=30, humidity=20))
    assert res.get_json() == {"prediction": 0}


def test_tc13_predict_sends_pump_on_to_arduino(client, payload, fake_serial):
    client.post("/predict", json=payload(soil=700))
    assert fake_serial.written == [b"PUMP_ON\n"]


def test_tc14_predict_sends_pump_off_to_arduino(client, payload, fake_serial):
    client.post("/predict", json=payload(soil=50))
    assert fake_serial.written == [b"PUMP_OFF\n"]


def test_tc15_predict_reads_arduino_confirmation(client, payload, fake_serial):
    fake_serial.queue("The Water Pump is ON!")
    res = client.post("/predict", json=payload(soil=700))
    assert res.status_code == 200
    assert fake_serial.lines == []  # confirmation line was consumed


def test_tc16_predict_missing_fields_default_to_zero(client):
    res = client.post("/predict", json={})
    assert res.status_code == 200
    assert res.get_json()["prediction"] in (0, 1)


@pytest.mark.parametrize("crop", [
    "Coffee", "Garden Flowers", "Groundnuts", "Maize", "Paddy",
    "Potato", "Pulse", "Sugarcane", "Wheat", "Cotton",
])
def test_tc17_predict_works_for_every_crop(client, payload, crop):
    res = client.post("/predict", json=payload(crop=crop))
    assert res.status_code == 200


@pytest.mark.parametrize("soil", [0, 0.5, 255, 1023, -10, 1e6])
def test_tc18_predict_numeric_boundaries(client, payload, soil):
    res = client.post("/predict", json=payload(soil=soil))
    assert res.status_code == 200
    assert res.get_json()["prediction"] in (0, 1)


def test_tc19_predict_non_numeric_value_returns_500(client, payload):
    res = client.post("/predict", json=payload(soil="very wet"))
    assert res.status_code == 500
    assert "error" in res.get_json()


def test_tc20_predict_invalid_json_returns_500(client):
    res = client.post("/predict", data="not json", content_type="application/json")
    assert res.status_code == 500


def test_tc21_predict_without_model_returns_500(new_app, client, payload):
    new_app.model = None
    res = client.post("/predict", json=payload())
    assert res.status_code == 500
    assert res.get_json() == {"error": "Model not loaded"}


def test_tc22_predict_works_without_arduino(new_app, client, payload):
    new_app.arduino = None
    res = client.post("/predict", json=payload(soil=700))
    assert res.get_json() == {"prediction": 1}


# ---------- /read-soil-moisture ----------

def test_tc23_read_soil_moisture_returns_value(client, fake_serial):
    fake_serial.queue("Soil Moisture Level: 187")
    res = client.get("/read-soil-moisture")
    assert res.get_json() == {"soilMoisture": "187"}
    assert fake_serial.written == [b"READ_SOIL\n"]


def test_tc24_read_soil_moisture_no_data(client):
    res = client.get("/read-soil-moisture")
    assert res.get_json() == {"error": "No data or Arduino not connected"}


def test_tc25_read_soil_moisture_ignores_other_lines(client, fake_serial):
    fake_serial.queue("The Water Pump is ON!")
    res = client.get("/read-soil-moisture")
    assert "error" in res.get_json()


def test_tc26_read_soil_moisture_serial_failure_returns_500(client, fake_serial):
    fake_serial.fail_on_read = True
    res = client.get("/read-soil-moisture")
    assert res.status_code == 500


# ---------- /control-pump ----------

@pytest.mark.parametrize("prediction,command", [(1, b"PUMP_ON\n"), (0, b"PUMP_OFF\n")])
def test_tc27_control_pump_sends_command(client, fake_serial, prediction, command):
    res = client.post("/control-pump", json={"prediction": prediction})
    assert res.get_json() == {"status": "Pump command sent"}
    assert fake_serial.written == [command]


def test_tc28_control_pump_missing_prediction_returns_500(client):
    res = client.post("/control-pump", json={})
    assert res.status_code == 500
    assert res.get_json() == {"error": "Pump control failed"}


def test_tc29_control_pump_without_arduino_returns_500(new_app, client):
    new_app.arduino = None
    res = client.post("/control-pump", json={"prediction": 1})
    assert res.status_code == 500
    assert res.get_json() == {"error": "Arduino not connected"}
