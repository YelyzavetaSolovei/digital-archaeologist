"""Radiocarbon dating rules for the Digital Archaeologist project."""

from dataclasses import dataclass
from math import isfinite
from typing import Protocol


MAX_RADIOCARBON_AGE_YEARS = 50_000
REANALYSIS_FRACTION = 0.10


@dataclass(frozen=True)
class Measurement:
    age_years: float
    uncertainty_years: float


@dataclass(frozen=True)
class Assessment:
    age_years: float
    uncertainty_years: float
    epoch: str
    status: str


class Laboratory(Protocol):
    def measure(self, sample_id: str) -> Measurement: ...


def classify_dating(age_years: float, uncertainty_years: float) -> Assessment:
    """Classify an age in years BP using documented, inclusive boundaries."""
    if isinstance(age_years, bool) or not isinstance(age_years, (int, float)):
        raise TypeError("age_years must be a number")
    if not isfinite(age_years):
        raise ValueError("age_years must be finite")
    if age_years < 0 or age_years > MAX_RADIOCARBON_AGE_YEARS:
        raise ValueError("age_years must be between 0 and 50000")
    if isinstance(uncertainty_years, bool) or not isinstance(uncertainty_years, (int, float)):
        raise TypeError("uncertainty_years must be a number")
    if not isfinite(uncertainty_years):
        raise ValueError("uncertainty_years must be finite")
    if uncertainty_years < 0:
        raise ValueError("uncertainty_years cannot be negative")

    if age_years < 1_000:
        epoch = "after 1000 BCE"
    elif age_years < 3_000:
        epoch = "3000–1000 BCE"
    else:
        epoch = "before 3000 BCE"

    status = (
        "requires re-analysis"
        if uncertainty_years > REANALYSIS_FRACTION * age_years
        else "accepted"
    )
    return Assessment(age_years, uncertainty_years, epoch, status)


def assess_sample(sample_id: str, laboratory: Laboratory) -> Assessment:
    """Get a laboratory result and apply the dating rules."""
    if not isinstance(sample_id, str) or not sample_id.strip():
        raise ValueError("sample_id must be a non-empty string")
    measurement = laboratory.measure(sample_id)
    if not isinstance(measurement, Measurement):
        raise TypeError("laboratory must return a Measurement")
    return classify_dating(measurement.age_years, measurement.uncertainty_years)
