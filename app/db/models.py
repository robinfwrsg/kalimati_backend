# app/db/models.py
# ─────────────────────────────────────────────────────────────────
# SQLAlchemy ORM model — PLACEHOLDER for the Database Expert.
#
# INSTRUCTIONS FOR DB EXPERT:
#   1. Set DATABASE_URL in .env (Postgres recommended for production).
#   2. Run:  alembic init migrations
#            alembic revision --autogenerate -m "initial"
#            alembic upgrade head
#   3. Replace the mock data layer in app/db/crud.py with real
#      SQLAlchemy queries that use this model.
# ─────────────────────────────────────────────────────────────────

from sqlalchemy import Column, Date, Float, Integer, String

from .session import Base


class PriceRecord(Base):
    """ORM representation of one row in the Kalimati price table.

    Column names mirror the original CSV headers (underscores
    replace spaces so SQLAlchemy handles them cleanly).
    """

    __tablename__ = "price_records"

    # Primary key — auto-incremented by the DB engine
    id = Column(Integer, primary_key=True, index=True)

    # ── CSV columns (spaces → underscores) ────────────────────────
    date = Column(Date, nullable=False, index=True)          # "Date"
    product = Column(String(200), nullable=False, index=True) # "Product"
    unit = Column(String(50), nullable=False)                 # "Unit"
    max_price = Column(Float, nullable=False)                 # "Max Price"
    min_price = Column(Float, nullable=False)                 # "Min Price"
    avg_price = Column(Float, nullable=False)                 # "Avg Price"

    def __repr__(self) -> str:
        return (
            f"<PriceRecord(id={self.id}, date={self.date}, "
            f"product={self.product!r}, avg={self.avg_price})>"
        )
