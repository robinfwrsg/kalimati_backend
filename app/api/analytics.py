# app/api/analytics.py
# ─────────────────────────────────────────────────────────────────
# Analytics & Forecasting endpoints.
#
# Base path: /api/v1/analytics
# ─────────────────────────────────────────────────────────────────

from __future__ import annotations

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db import crud
from app.core.analytics import (
    calculate_price_trend,
    calculate_volatility,
    detect_price_spikes,
    get_moving_average,
)
from app.schemas.price import (
    ForecastRequest,
    ForecastResponse,
    PriceSpikeRecord,
    SpikeDetectionResponse,
    VolatilityResponse,
)
from app.services.forecast_service import ForecastService

router = APIRouter(prefix="/analytics", tags=["Analytics"])

# Instantiate service once (singleton per worker process).
# ML Expert: swap this with a pre-trained model loader if needed.
_forecast_service = ForecastService()


# ── GET /analytics/volatility ──────────────────────────────────────

@router.get(
    "/volatility",
    response_model=VolatilityResponse,
    summary="Price volatility for a product",
    description=(
        "Returns the standard deviation of Avg Price over the requested "
        "date window. Higher values indicate a more volatile market."
    ),
)
def get_volatility(
    product: str = Query(..., description="Product name to analyse"),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db),
):
    """Compute and return price volatility (std-dev of Avg Price)."""
    df = crud.get_records_as_dataframe(db, product, start_date, end_date)

    std_dev = calculate_volatility(df)

    return VolatilityResponse(
        product=product,
        unit=df["Unit"].iloc[0] if not df.empty else "N/A",
        start_date=start_date or (df["Date"].min() if not df.empty else date.today()),
        end_date=end_date or (df["Date"].max() if not df.empty else date.today()),
        std_dev_avg_price=round(std_dev, 4),
        record_count=len(df),
    )


# ── GET /analytics/spikes ──────────────────────────────────────────

@router.get(
    "/spikes",
    response_model=SpikeDetectionResponse,
    summary="Detect price spikes",
    description=(
        "Flags days where Avg Price exceeded the rolling N-day average "
        "by more than the configured threshold (default 30 %)."
    ),
)
def get_spikes(
    product: str = Query(..., description="Product name to check"),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    threshold: float = Query(0.30, ge=0.01, le=5.0, description="Spike threshold as a fraction"),
    window: int = Query(7, ge=2, le=90, description="Rolling average window (days)"),
    db: Session = Depends(get_db),
):
    """Return all days flagged as price spikes for the given product."""
    df = crud.get_records_as_dataframe(db, product, start_date, end_date)
    spikes_df = detect_price_spikes(df, threshold=threshold, window=window)

    spike_records = [
        PriceSpikeRecord(
            date=row["Date"],
            product=row["Product"],
            avg_price=row["Avg Price"],
            rolling_avg=round(row["rolling_avg"], 2),
            spike_pct=round(row["spike_pct"], 2),
        )
        for _, row in spikes_df.iterrows()
    ]

    return SpikeDetectionResponse(
        product=product,
        threshold_pct=threshold * 100,
        window_days=window,
        spikes=spike_records,
    )


# ── GET /analytics/trend ───────────────────────────────────────────

@router.get(
    "/trend",
    summary="Price trend summary",
    description="Returns overall % change, highest/lowest price, mean, and volatility.",
)
def get_trend(
    product: str = Query(...),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db),
):
    """Calculate and return a trend summary for the requested product."""
    df = crud.get_records_as_dataframe(db, product, start_date, end_date)
    return calculate_price_trend(df)


# ── GET /analytics/moving-average ─────────────────────────────────

@router.get(
    "/moving-average",
    summary="Moving average time series",
    description="Return the daily Avg Price enriched with a rolling moving average.",
)
def get_moving_avg(
    product: str = Query(...),
    window: int = Query(7, ge=2, le=90),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db),
):
    """Return JSON array of {Date, Avg Price, moving_avg_Nd}."""
    df = crud.get_records_as_dataframe(db, product, start_date, end_date)
    enriched = get_moving_average(df, window=window)
    return enriched.to_dict(orient="records")


# ── POST /analytics/forecast ───────────────────────────────────────

@router.post(
    "/forecast",
    response_model=ForecastResponse,
    summary="ARIMA price forecast",
    description=(
        "Generate a multi-day price forecast. "
        "ML Expert: plug in the real model inside ForecastService.predict()."
    ),
)
def forecast_prices(
    payload: ForecastRequest,
    db: Session = Depends(get_db),
):
    """Call the ML forecasting service and return predicted prices."""
    df = crud.get_records_as_dataframe(db, payload.product)
    forecast_points = _forecast_service.predict(df, steps=payload.steps)

    return ForecastResponse(
        product=payload.product,
        model_used="ARIMA (placeholder — ML Expert replace)",
        forecast=forecast_points,
    )
