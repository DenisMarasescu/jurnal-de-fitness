from sqlalchemy import select
from db.seed import seed
from db.session import SessionLocal
from models.sports import IndoorSport, OutdoorSport
from models.user import User


def verifica_cerinta_1():
    print("=== START PROBA DE ACCEPTARE - CERINTA 1 ===")

    # 1. Asigurare date de test
    seed()

    with SessionLocal() as db:
        user = db.scalar(select(User).order_by(User.id))
        indoor_sports = list(db.scalars(select(IndoorSport).limit(2)))
        outdoor_sports = list(db.scalars(select(OutdoorSport).limit(2)))

        assert user is not None, "Eroare: Nu exista utilizatori in baza de date."
        assert len(indoor_sports) == 2, "Eroare: Sunt necesare cel putin 2 sporturi indoor."
        assert len(outdoor_sports) == 2, "Eroare: Sunt necesare cel putin 2 sporturi outdoor."

        # Resetare sporturi pentru a incepe testul de la 0
        user.sports.clear()
        db.commit()

        # 2. Asociere 2 sporturi indoor si 2 outdoor
        user.add_sport(indoor_sports[0])
        user.add_sport(indoor_sports[1])
        user.add_sport(outdoor_sports[0])
        user.add_sport(outdoor_sports[1])
        db.commit()

        assert len(user.sports) == 4, f"Esec: Trebuiau sa fie 4 sporturi, sunt {len(user.sports)}."
        print("[PASUL 1] Asociere 2 indoor + 2 outdoor: REUSIT (4 sporturi prezente)")

        # 3. Verificare duplicate
        user.add_sport(indoor_sports[0])
        db.commit()

        assert len(user.sports) == 4, "Esec: S-a creat duplicat la adaugare repetata."
        print("[PASUL 2] Test duplicat: REUSIT (lista a ramas la 4 sporturi)")

        # 4. Verificare stergere
        sport_sters = outdoor_sports[0]
        user.remove_sport(sport_sters)
        db.commit()

        assert len(user.sports) == 3, f"Esec: Trebuiau sa ramana 3 sporturi, sunt {len(user.sports)}."
        assert sport_sters not in user.sports, f"Esec: Sportul '{sport_sters.name}' inca apare la user."
        print(f"[PASUL 3] Eliminare sport '{sport_sters.name}': REUSIT (au ramas 3 sporturi)")

    print("=== TOATE VERIFICARILE AU TRECUT CU SUCCES ===")


if __name__ == "__main__":
    verifica_cerinta_1()