import random

from sqlalchemy import select

from db.session import SessionLocal
from models.sports import IndoorSport, OutdoorSport
from models.user import User

INDOOR_SPORTS_DATA = [
    # Calorii orientative pe 1 oră (60 min)
    {"name": "inot", "category": "Acvatic", "time": 60, "calories": 500.0},
    {"name": "dans", "category": "Cardio", "time": 60, "calories": 380.0},
    {"name": "baschet", "category": "Echipa", "time": 60, "calories": 550.0},
    {"name": "bicicleta de interior", "category": "Cardio", "time": 60, "calories": 480.0},
    {"name": "banda de alergat", "category": "Cardio", "time": 60, "calories": 600.0},
]

OUTDOOR_SPORTS_DATA = [
    # Calorii orientative per 1 km
    {"name": "alergat", "category": "Cardio", "km": 10.0, "calories": 65.0},
    {"name": "mers cu bicicleta", "category": "Cardio", "km": 11.0, "calories": 30.0},
    {"name": "mers pe role", "category": "Cardio", "km": 12.0, "calories": 50.0},
    {"name": "hiking", "category": "Montan", "km": 9.0, "calories": 75.0},
    {"name": "climbing", "category": "Montan", "km": 8.0, "calories": 110.0},
]

FIRST_NAMES = [
    "andrei", "mihai", "alex", "vlad", "ionut", "radu", "bogdan", "cristian",
    "elena", "ioana", "maria", "ana", "diana", "raluca", "bianca", "teodora",
]


def seed_sports(db) -> None:
    for item in INDOOR_SPORTS_DATA:
        existing = db.scalar(select(IndoorSport).where(IndoorSport.name == item["name"]))
        if not existing:
            db.add(IndoorSport(**item))

    for item in OUTDOOR_SPORTS_DATA:
        existing = db.scalar(select(OutdoorSport).where(OutdoorSport.name == item["name"]))
        if not existing:
            db.add(OutdoorSport(**item))


def seed_users(db, count: int = 20, rng: random.Random | None = None) -> None:
    if rng is None:
        rng = random.Random(42)

    existing_usernames = set(db.scalars(select(User.username)).all())
    created = 0
    attempt = 1

    while created < count:
        base = rng.choice(FIRST_NAMES)
        suffix = rng.randint(10, 999)
        username = f"{base}_{suffix}_{attempt}"
        attempt += 1

        if username in existing_usernames:
            continue

        password = f"pass_{rng.randint(100000, 999999)}"
        db.add(User(username=username, password=password))
        existing_usernames.add(username)
        created += 1


def seed() -> None:
    rng = random.Random(42)
    with SessionLocal() as db:
        seed_sports(db)
        seed_users(db, count=20, rng=rng)
        db.commit()


if __name__ == "__main__":
    seed()