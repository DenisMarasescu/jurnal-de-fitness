from sqlalchemy import Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base


class Sport(Base):
    __tablename__ = "sports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    calories: Mapped[float | None] = mapped_column(Float, nullable=True)
    type: Mapped[str] = mapped_column(String(30), nullable=False)

    __mapper_args__ = {
        "polymorphic_identity": "sport",
        "polymorphic_on": "type",
    }


class IndoorSport(Sport):
    time: Mapped[int | None] = mapped_column(Integer, nullable=True)

    __mapper_args__ = {
        "polymorphic_identity": "indoor",
    }


class OutdoorSport(Sport):
    km: Mapped[float | None] = mapped_column(Float, nullable=True)

    __mapper_args__ = {
        "polymorphic_identity": "outdoor",
    }