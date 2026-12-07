"""TC-01 to TC-08: the trained Random Forest model (randomforest.pkl)."""
import warnings
from pathlib import Path

import joblib
import numpy as np
import pytest

MODEL_PATH = Path(__file__).resolve().parent.parent / "randomforest.pkl"
EXPECTED_FEATURES = [
    "SoilMoisture", "temperature", "Humidity", "Coffee", "Garden Flowers",
    "Groundnuts", "Maize", "Paddy", "Potato", "Pulse", "Sugarcane", "Wheat",
    "cotton",
]
N_CROPS = 10


@pytest.fixture(scope="module")
def model():
    warnings.filterwarnings("ignore", message="X does not have valid feature names")
    return joblib.load(MODEL_PATH)


def row(soil, temp, humidity, crop_index):
    one_hot = [0] * N_CROPS
    one_hot[crop_index] = 1
    return [soil, temp, humidity, *one_hot]


def test_tc01_model_file_loads(model):
    assert hasattr(model, "predict")


def test_tc02_model_expects_13_features(model):
    assert model.n_features_in_ == 13


def test_tc03_feature_order_matches_server(model):
    # The servers build the feature array by position, so the order matters.
    assert list(model.feature_names_in_) == EXPECTED_FEATURES


def test_tc04_model_is_binary_classifier(model):
    assert sorted(model.classes_.tolist()) == [0, 1]


@pytest.mark.parametrize("crop_index", range(N_CROPS))
def test_tc05_every_crop_returns_0_or_1(model, crop_index):
    result = model.predict(np.array([row(500, 30, 50, crop_index)]))
    assert int(result[0]) in (0, 1)


def test_tc06_dry_soil_needs_irrigation(model):
    # Maize, 30 C, 20 % humidity, high (dry) sensor reading
    assert int(model.predict(np.array([row(700, 30, 20, 3)]))[0]) == 1


def test_tc07_wet_soil_needs_no_irrigation(model):
    # Maize, 30 C, 20 % humidity, low (wet) sensor reading
    assert int(model.predict(np.array([row(50, 30, 20, 3)]))[0]) == 0


def test_tc08_batch_prediction_shape(model):
    batch = np.array([row(s, 30, 50, 0) for s in (0, 250, 500, 750, 1000)])
    assert model.predict(batch).shape == (5,)


@pytest.mark.xfail(
    strict=True,
    reason=(
        "KNOWN ISSUE: finalcode.ino maps the sensor to 0-255 (wet = high), "
        "but the model was trained on a 0-1023 scale where high = dry. "
        "No Arduino reading can ever trigger irrigation."
    ),
)
def test_tc09_arduino_range_can_trigger_irrigation(model):
    batch = np.array([
        row(soil, temp, hum, crop)
        for crop in range(N_CROPS)
        for soil in range(0, 256, 5)
        for temp in range(0, 51, 10)
        for hum in range(0, 101, 20)
    ])
    assert model.predict(batch).sum() > 0
