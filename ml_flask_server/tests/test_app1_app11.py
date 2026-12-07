"""TC-30 to TC-39: app1.py (earlier server) and app11.py (LED/pump on-off server)."""
import serial


# ---------- app1.py ----------

def test_tc30_app1_predict_and_pump_on(app1, payload, fake_serial):
    res = app1.app.test_client().post("/predict", json=payload(soil=700))
    assert res.get_json() == {"prediction": 1}
    assert fake_serial.written == [b"PUMP_ON\n"]


def test_tc31_app1_read_soil_moisture(app1, fake_serial):
    fake_serial.queue("Soil Moisture Level: 42")
    res = app1.app.test_client().get("/read-soil-moisture")
    assert res.get_json() == {"soilMoisture": "42"}


def test_tc32_app1_control_pump_off(app1, fake_serial):
    res = app1.app.test_client().post("/control-pump", json={"prediction": 0})
    assert res.status_code == 200
    assert fake_serial.written == [b"PUMP_OFF\n"]


def test_tc33_app1_without_arduino(app1):
    app1.arduino = None
    res = app1.app.test_client().post("/control-pump", json={"prediction": 1})
    assert res.status_code == 500


def test_tc34_close_arduino_closes_port(app1, fake_serial):
    app1.close_arduino()
    assert fake_serial.is_open is False


def test_tc35_connect_to_arduino_picks_usb_port(app1, monkeypatch):
    class Port:
        def __init__(self, device, description):
            self.device, self.description = device, description

    opened = []
    monkeypatch.setattr(
        "serial.tools.list_ports.comports",
        lambda: [Port("/dev/ttyS0", "Bluetooth"), Port("/dev/ttyUSB0", "USB Serial")],
    )
    monkeypatch.setattr("serial.Serial", lambda port, *a, **k: opened.append(port) or port)
    assert app1.connect_to_arduino() == "/dev/ttyUSB0"
    assert opened == ["/dev/ttyUSB0"]


def test_tc36_connect_to_arduino_handles_busy_port(app1, monkeypatch):
    class Port:
        device, description = "/dev/ttyUSB0", "USB Serial"

    def busy(*_a, **_k):
        raise serial.SerialException("port busy")

    monkeypatch.setattr("serial.tools.list_ports.comports", lambda: [Port()])
    monkeypatch.setattr("serial.Serial", busy)
    assert app1.connect_to_arduino() is None


# ---------- app11.py ----------

def test_tc37_app11_turn_on(app11):
    res = app11.app.test_client().get("/on")
    assert res.status_code == 200
    assert app11.arduino.written == [b"ON\n"]


def test_tc38_app11_turn_off(app11):
    res = app11.app.test_client().get("/off")
    assert res.status_code == 200
    assert app11.arduino.written == [b"OFF\n"]


def test_tc39_app11_connection_failure_returns_500(app11, monkeypatch):
    def fail(*_a, **_k):
        raise serial.SerialException("no device")

    monkeypatch.setattr("serial.Serial", fail)
    res = app11.app.test_client().get("/on")
    assert res.status_code == 500
    assert res.get_json() == {"error": "Failed to connect to Arduino"}
