# app/api/prices.py
# ─────────────────────────────────────────────────────────────────
# Price CRUD endpoints.
#
# Base path: /api/v1/prices
# ─────────────────────────────────────────────────────────────────

from __future__ import annotations

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db import crud
from app.schemas.price import PriceRecordCreate, PriceRecordRead

router = APIRouter(prefix="/prices", tags=["Prices"])


# ── GET /prices ────────────────────────────────────────────────────

@router.get(
    "/",
    response_model=list[PriceRecordRead],
    summary="List price records",
    description=(
        "Fetch paginated price records. Filter by product name and/or "
        "a date range (YYYY-MM-DD). Results are ordered by Date ascending."
    ),
)
def list_prices(
    product: Optional[str] = Query(
        None,
        description="Filter by exact product name, e.g. 'Tomato Big(Nepali)'"
    ),
    start_date: Optional[date] = Query(None, description="Inclusive start date"),
    end_date: Optional[date] = Query(None, description="Inclusive end date"),
    skip: int = Query(0, ge=0, description="Records to skip (pagination)"),
    limit: int = Query(100, ge=1, le=1000, description="Max records to return"),
    db: Session = Depends(get_db),
):
    """Return a list of price records with optional filters."""
    records = crud.get_price_records(
        db,
        product=product,
        start_date=start_date,
        end_date=end_date,
        skip=skip,
        limit=limit,
    )
    return records


# ── GET /prices/products ───────────────────────────────────────────

@router.get(
    "/products",
    response_model=list[str],
    summary="List distinct products",
    description="Return a sorted list of all unique product names in the database.",
)
def list_products(db: Session = Depends(get_db)):
    """Return all unique product names."""
    return crud.get_unique_products(db)


# ── GET /prices/{record_id} ────────────────────────────────────────

@router.get(
    "/{record_id}",
    response_model=PriceRecordRead,
    summary="Get a single price record by ID",
)
def get_price(record_id: int, db: Session = Depends(get_db)):
    """Retrieve one price record by its primary key.

    DB Expert: add a crud.get_price_by_id() helper that queries
    db.query(PriceRecord).filter(PriceRecord.id == record_id).first()
    """
    # PLACEHOLDER — DB Expert wires the real query
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="DB Expert: implement crud.get_price_by_id() to enable this endpoint.",
    )


# ── POST /prices ───────────────────────────────────────────────────

@router.post(
    "/",
    response_model=PriceRecordRead,
    status_code=status.HTTP_201_CREATED,
    summary="Insert a new price record",
    description=(
        "Accept a JSON body matching the Kalimati CSV columns "
        "(use the alias names: 'Date', 'Product', 'Unit', "
        "'Max Price', 'Min Price', 'Avg Price')."
    ),
)
def create_price(
    payload: PriceRecordCreate,
    db: Session = Depends(get_db),
):
    """Create a new price record in the database."""
    return crud.create_price_record(db, payload)
