from db.base import Base
from db.session import SessionLocal, engine, get_db

# Pe măsură ce creați modele, importați-le aici ca să le vadă Alembic:
from db.base import Base  # noqa: F401
from db.session import SessionLocal, engine  # noqa: F401
from models.sports import IndoorSport, OutdoorSport, Sport  # noqa: F401
from models.user import User  # noqa: F401

__all__ = ["Base", "SessionLocal", "engine", "get_db"]