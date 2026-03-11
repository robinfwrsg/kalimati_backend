# app/db/crud.py
# ─────────────────────────────────────────────────────────────────
# CRUD helpers — PLACEHOLDER for the Database Expert.
#
# Currently returns mock/empty data so the API layer can be
# developed and tested independently of a real database.
#
# INSTRUCTIONS FOR DB EXPERT:
#   Replace every function body below with real SQLAlchemy queries
#   that operate on the PriceRecord ORM model.
# ─────────────────────────────────────────────────────────────────

from __future__ import annotations

from datetime import date
from typing import Optional

import pandas as pd
from sqlalchemy.orm import Session

from .models import PriceRecord
from app.schemas.price import PriceRecordCreate


# ── Create ─────────────────────────────────────────────────────────

def create_price_record(db: Session, record: PriceRecordCreate) -> PriceRecord:
    """Insert a single price record and return the persisted object.

    DB Expert: use db.add() / db.commit() / db.refresh() pattern.
    """
    db_record = PriceRecord(
        date=record.date,
        product=record.product,
        unit=record.unit,
        max_price=record.max_price,
        min_price=record.min_price,
        avg_price=record.avg_price,
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record


# ── Read ───────────────────────────────────────────────────────────

def get_price_records(
    db: Session,
    product: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    skip: int = 0,
    limit: int = 100,
) -> list[PriceRecord]:
    """Fetch price records with optional filtering.

    DB Expert: replace with a proper SQLAlchemy query, e.g.:
        query = db.query(PriceRecord)
        if product:
            query = query.filter(PriceRecord.product == product)
        ...
        return query.offset(skip).limit(limit).all()
    """
    # ── PLACEHOLDER — returns empty list until DB is wired up ──
    return []


def get_records_as_dataframe(
    db: Session,
    product: str,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> pd.DataFrame:
    """Return filtered records as a Pandas DataFrame.

    The analytics / ML layers consume DataFrames directly, so this
    helper centralises the ORM → DataFrame conversion.

    DB Expert: wire up the query the same way as get_price_records(),
    then build the DataFrame from the result list.
    """
    # ── PLACEHOLDER — returns an empty DataFrame ───────────────────
    columns = ["Date", "Product", "Unit", "Max Price", "Min Price", "Avg Price"]
    return pd.DataFrame(columns=columns)


def get_unique_products(db: Session) -> list[str]:
    """Return a sorted list of distinct product names.

    DB Expert: replace with:
        return [r[0] for r in db.query(PriceRecord.product).distinct().all()]
    """
    return []  # PLACEHOLDER
