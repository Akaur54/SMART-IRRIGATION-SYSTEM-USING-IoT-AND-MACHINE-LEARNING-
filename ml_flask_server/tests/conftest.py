"""Shared fixtures for the Flask server tests.

The servers open a serial port to the Arduino and load the model from a
relative path when they are imported, so every fixture here:
  * runs from the ml_flask_server folder (so 'randomforest.pkl' is found),
  * replaces the real serial port with FakeSerial (no hardware needed),
  * turns time.sleep into a no-op so tests stay fast.
"""
import importlib
import sys
from pathlib import Path

import pytest

SERVER_DIR = Path(__file__).resolve().parent.parent
if str(SERVER_DIR) not in sys.path:
    sys.path.insert(0, str(SERVER_DIR))

CROPS = [
    "Coffee", "Garden Flowers", "Groundnuts", "Maize", "Paddy",
    "Potato", "Pulse", "Sugarcane", "Wheat", "Cotton",
]


class FakeSerial:
    """Stands in for serial.Serial: records writes, replays queued lines."""

    def __init__(self, *args, **kwargs):
        self.args = args
        self.written = []
        self.lines = []
        self.is_open = True
        self.fail_on_read = False

    @property
    def in_waiting(self):
        if self.fail_on_read:
            raise OSError("device unplugged")
        return len(self.lines)

    def queue(self, text):
        self.lines.append((text + "\r\n").encode("utf-8"))

    def readline(self):
        return self.lines.pop(0) if self.lines else b""

    def write(self, data):
        self.written.append(data)
        return len(data)

    def close(self):
        self.is_open = False


def make_payload(soil=500, temp=30, humidity=20, crop="Maize"):
    """Build the same JSON body the Next.js form sends to /predict."""
    body = {"SoilMoisture": soil, "temperature": temp, "Humidity": humidity}
    body.update({c: int(c == crop) for c in CROPS})
    return body


def _load(module_name, monkeypatch):
    monkeypatch.chdir(SERVER_DIR)
    monkeypatch.setattr("time.sleep", lambda *_: None)
    # No USB ports, so connect_to_arduino() returns None at import time.
    monkeypatch.setattr("serial.tools.list_ports.comports", lambda: [])
    sys.modules.pop(module_name, None)
    return importlib.import_module(module_name)


@pytest.fixture
def fake_serial():
    return FakeSerial()


@pytest.fixture
def new_app(monkeypatch, fake_serial):
    module = _load("new_app", monkeypatch)
    monkeypatch.setattr(module, "arduino", fake_serial)
    module.app.config["TESTING"] = True
    return module


@pytest.fixture
def app1(monkeypatch, fake_serial):
    module = _load("app1", monkeypatch)
    monkeypatch.setattr(module, "arduino", fake_serial)
    module.app.config["TESTING"] = True
    return module


@pytest.fixture
def app11(monkeypatch):
    monkeypatch.setattr("serial.Serial", FakeSerial)
    module = _load("app11", monkeypatch)
    module.arduino = None
    module.app.config["TESTING"] = True
    return module


@pytest.fixture
def payload():
    return make_payload
