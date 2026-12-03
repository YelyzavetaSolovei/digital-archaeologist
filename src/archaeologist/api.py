"""Local API for classifying radiocarbon finds (laboratory exercise only)."""

import asyncio
import os
import re

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from archaeologist.dating import Assessment, Measurement, assess_sample


class FindRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sample_id: str = Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]*$")


class FindResponse(BaseModel):
    sample_id: str
    age_years: float
    uncertainty_years: float
    epoch: str
    status: str


class DemoLaboratory:
    """Deterministic, local-only stand-in; never contacts an external service."""

    def measure(self, sample_id: str) -> Measurement:
        if sample_id == "lab-error":
            raise ValueError("laboratory rejected sample")
        # Vary results without requiring any external dependency.
        bucket = sum(sample_id.encode("utf-8")) % 3
        return (
            Measurement(750, 30),
            Measurement(2_500, 300),
            Measurement(4_200, 80),
        )[bucket]


app = FastAPI(title="Digital Archaeologist Lab API", version="1.0.0")
_laboratory = DemoLaboratory()
_SAMPLE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


async def _classify_with_demo_service(sample_id: str) -> Assessment:
    """Exercise-only service delay/hang controls, all local to this process."""
    hang_seconds = float(os.getenv("LAB_HANG_SECONDS", "0"))
    delay_seconds = float(os.getenv("LAB_DELAY_SECONDS", "0"))
    if hang_seconds > 0:
        await asyncio.sleep(hang_seconds)
    elif delay_seconds > 0:
        await asyncio.sleep(delay_seconds)
    # The demo Laboratory is local and fast; the artificial latency above is
    # asynchronous so it does not block the server event loop.
    return assess_sample(sample_id, _laboratory)


@app.post("/finds/classify", response_model=FindResponse)
async def classify_find(request: FindRequest) -> FindResponse:
    # Keep a defensive business-level check, in addition to the request schema.
    if not _SAMPLE_ID.fullmatch(request.sample_id):
        raise HTTPException(status_code=400, detail="Invalid sample_id")
    try:
        timeout = float(os.getenv("LAB_TIMEOUT_SECONDS", "0.25"))
        assessment = await asyncio.wait_for(
            _classify_with_demo_service(request.sample_id), timeout=timeout
        )
    except asyncio.TimeoutError:
        raise HTTPException(status_code=504, detail="Laboratory request timed out") from None
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    return FindResponse(sample_id=request.sample_id, **assessment.__dict__)
