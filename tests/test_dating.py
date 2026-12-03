import csv
from unittest.mock import Mock

import pytest

from archaeologist.dating import Assessment, Measurement, assess_sample, classify_dating


@pytest.mark.parametrize(
    ("age", "expected_epoch"),
    [
        (0, "after 1000 BCE"),
        (999, "after 1000 BCE"),
        (1_000, "3000–1000 BCE"),
        (2_999, "3000–1000 BCE"),
        (3_000, "before 3000 BCE"),
        (50_000, "before 3000 BCE"),
    ],
)
def test_epoch_boundaries(age, expected_epoch):
    assert classify_dating(age, 0).epoch == expected_epoch


@pytest.mark.parametrize(
    ("age", "uncertainty", "expected_status"),
    [
        (1_000, 99, "accepted"),
        (1_000, 100, "accepted"),
        (1_000, 101, "requires re-analysis"),
        (0, 0, "accepted"),
        (0, 1, "requires re-analysis"),
    ],
)
def test_uncertainty_decision_boundary(age, uncertainty, expected_status):
    assert classify_dating(age, uncertainty).status == expected_status


@pytest.mark.parametrize("age", [-1, 50_001])
def test_rejects_age_outside_radiocarbon_range(age):
    with pytest.raises(ValueError) as error:
        classify_dating(age, 0)
    assert str(error.value) == "age_years must be between 0 and 50000"


@pytest.mark.parametrize(
    ("uncertainty", "expected_message"),
    [
        (-0.1, "uncertainty_years cannot be negative"),
        (float("inf"), "uncertainty_years must be finite"),
        (float("nan"), "uncertainty_years must be finite"),
    ],
)
def test_rejects_invalid_uncertainty(uncertainty, expected_message):
    with pytest.raises(ValueError) as error:
        classify_dating(100, uncertainty)
    assert str(error.value) == expected_message


@pytest.mark.parametrize(
    ("age", "expected_error", "expected_message"),
    [
        (True, TypeError, "age_years must be a number"),
        ("100", TypeError, "age_years must be a number"),
        (float("inf"), ValueError, "age_years must be finite"),
        (float("nan"), ValueError, "age_years must be finite"),
    ],
)
def test_rejects_invalid_age_type_or_value(age, expected_error, expected_message):
    with pytest.raises(expected_error) as error:
        classify_dating(age, 0)
    assert str(error.value) == expected_message


def test_rejects_boolean_uncertainty():
    with pytest.raises(TypeError) as error:
        classify_dating(100, True)
    assert str(error.value) == "uncertainty_years must be a number"


def test_returns_complete_assessment():
    assert classify_dating(250, 10) == Assessment(250, 10, "after 1000 BCE", "accepted")


def test_stub_returns_varied_lab_results(laboratory_stub):
    accepted = assess_sample("sample-accepted", laboratory_stub)
    review = assess_sample("sample-review", laboratory_stub)
    assert accepted.status == "accepted"
    assert review.status == "requires re-analysis"
    assert laboratory_stub.calls == ["sample-accepted", "sample-review"]


def test_mock_verifies_external_service_invocation():
    laboratory = Mock()
    laboratory.measure.return_value = Measurement(500, 10)
    result = assess_sample("specimen-7", laboratory)
    assert result.epoch == "after 1000 BCE"
    laboratory.measure.assert_called_once_with("specimen-7")


@pytest.mark.parametrize("sample_id", ["", "   ", None])
def test_invalid_sample_id_does_not_call_service(sample_id):
    laboratory = Mock()
    with pytest.raises(ValueError) as error:
        assess_sample(sample_id, laboratory)
    assert str(error.value) == "sample_id must be a non-empty string"
    laboratory.measure.assert_not_called()


def test_rejects_unexpected_service_response():
    laboratory = Mock()
    laboratory.measure.return_value = {"age": 100}
    with pytest.raises(TypeError) as error:
        assess_sample("specimen-7", laboratory)
    assert str(error.value) == "laboratory must return a Measurement"
    laboratory.measure.assert_called_once_with("specimen-7")


@pytest.mark.slow
def test_cat_schedule_csv_fixture(cat_schedule_csv):
    with cat_schedule_csv.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    assert rows == [
        {"cat": "Murka", "feeding_time": "08:00"},
        {"cat": "Barsik", "feeding_time": "20:00"},
    ]
