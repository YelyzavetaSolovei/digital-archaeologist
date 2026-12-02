import csv

import pytest

from archaeologist.dating import Measurement


class LaboratoryStub:
    """Small fake laboratory with configurable results and call tracking."""

    def __init__(self):
        self.responses = {
            "sample-accepted": Measurement(2_500, 100),
            "sample-review": Measurement(2_500, 300),
            "sample-zero": Measurement(0, 0),
        }
        self.calls = []

    def measure(self, sample_id):
        self.calls.append(sample_id)
        return self.responses[sample_id]


@pytest.fixture
def laboratory_stub():
    return LaboratoryStub()


@pytest.fixture
def cat_schedule_csv(tmp_path):
    """Create a sample CSV and remove it after the test has used it."""
    path = tmp_path / "cat-schedule.csv"
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["cat", "feeding_time"])
        writer.writerow(["Murka", "08:00"])
        writer.writerow(["Barsik", "20:00"])
    try:
        yield path
    finally:
        path.unlink(missing_ok=True)
