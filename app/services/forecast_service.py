# app/services/forecast_service.py
# ─────────────────────────────────────────────────────────────────
# ML Forecasting Service — PLACEHOLDER for the ML Expert.
#
# INSTRUCTIONS FOR ML EXPERT:
#   1. Install statsmodels (already in requirements.txt).
#   2. Train / load your ARIMA model inside _load_model() or in a
#      separate training script.
#   3. Replace the body of predict() with real model inference.
#   4. Optionally persist models per-product to disk using joblib:
#        import joblib
#        joblib.dump(model, f"models/{product}.pkl")
#        model = joblib.load(f"models/{product}.pkl")
#
# The rest of the backend calls ForecastService.predict() and
# expects a list[ForecastPoint] — do not change the return type.
# ─────────────────────────────────────────────────────────────────

from __future__ import annotations

import logging
from datetime import date, timedelta
from typing import Optional

import numpy as np
import pandas as pd

from app.schemas.price import ForecastPoint

logger = logging.getLogger(__name__)


class ForecastService:
    """Wraps the ARIMA (or any) forecasting model.

    Designed as an injectable dependency so the ML Expert can
    swap the internals without touching the API layer.

    Usage (in a route):
        service = ForecastService()
        points  = service.predict(df, steps=7)
    """

    def __init__(self, model_order: tuple[int, int, int] = (5, 1, 0)):
        """Initialise with ARIMA hyper-parameters.

        Args:
            model_order: ARIMA (p, d, q) order tuple.
                         ML Expert: tune these or load from a config file.
        """
        self.model_order = model_order
        self._model = None   # fitted model lives here after train()

    # ── Training hook ─────────────────────────────────────────────

    def train(self, df: pd.DataFrame) -> None:
        """Fit the ARIMA model on historical data.

        INSTRUCTIONS FOR ML EXPERT:
            from statsmodels.tsa.arima.model import ARIMA

            series = df.set_index("Date")["Avg Price"].asfreq("D").fillna(method="ffill")
            arima  = ARIMA(series, order=self.model_order)
            self._model = arima.fit()
            logger.info("ARIMA model fitted. AIC=%.2f", self._model.aic)

        Args:
            df: Historical DataFrame for ONE product with columns
                ["Date", "Avg Price"], sorted ascending.
        """
        # ── PLACEHOLDER ───────────────────────────────────────────
        logger.warning(
            "ForecastService.train() is a placeholder. "
            "ML Expert: implement ARIMA fitting here."
        )
        # Store raw series so predict() can do a naive forecast
        self._historical = df.sort_values("Date")["Avg Price"].values

    # ── Prediction hook ───────────────────────────────────────────

    def predict(
        self,
        df: pd.DataFrame,
        steps: int = 7,
        last_date: Optional[date] = None,
    ) -> list[ForecastPoint]:
        """Generate a `steps`-day price forecast.

        INSTRUCTIONS FOR ML EXPERT:
            Replace the placeholder body below with real inference:

            result    = self._model.forecast(steps=steps)
            conf_int  = self._model.get_forecast(steps).conf_int()

            points = []
            for i, (pred, (lo, hi)) in enumerate(zip(result, conf_int.values)):
                points.append(ForecastPoint(
                    date=last_date + timedelta(days=i + 1),
                    predicted_avg_price=round(float(pred), 2),
                    lower_bound=round(float(lo), 2),
                    upper_bound=round(float(hi), 2),
                ))
            return points

        Args:
            df:        Historical DataFrame used to (re-)train the model
                       if it has not been trained yet.
            steps:     Number of future days to forecast.
            last_date: The last observed date. Defaults to max(Date) in df.

        Returns:
            list[ForecastPoint] — ready for the API response.
        """
        # ── Fit if not already trained ─────────────────────────────
        if self._model is None:
            self.train(df)

        if last_date is None:
            last_date = pd.to_datetime(df["Date"].max()).date()

        # ── PLACEHOLDER: naive "last-value" forecast ───────────────
        # ML Expert: delete everything below and replace with real ARIMA output.
        logger.warning(
            "ForecastService.predict() is using a NAIVE placeholder. "
            "ML Expert: replace with ARIMA inference."
        )

        last_price = float(df["Avg Price"].iloc[-1]) if not df.empty else 100.0
        # Add tiny random walk to make the placeholder look plausible
        rng = np.random.default_rng(seed=42)
        noise = rng.normal(0, last_price * 0.02, size=steps)

        points: list[ForecastPoint] = []
        for i in range(steps):
            predicted = round(last_price + float(noise[i]), 2)
            points.append(
                ForecastPoint(
                    date=last_date + timedelta(days=i + 1),
                    predicted_avg_price=predicted,
                    lower_bound=round(predicted * 0.92, 2),   # ±8 % band
                    upper_bound=round(predicted * 1.08, 2),
                )
            )
        return points
