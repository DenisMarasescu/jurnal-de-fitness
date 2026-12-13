from sqlalchemy import select

from db.seed import seed
from db.session import SessionLocal
from models.user import User


def adauga_prieten_dupa_id(db, user_id: int, friend_id: int) -> bool:
    user = db.get(User, user_id)
    friend = db.get(User, friend_id)
    if user is None or friend is None:
        return False
    if user.id == friend.id or friend in user.friends:
        return False
    user.add_friend(friend)
    return True


def elimina_prieten_dupa_id(db, user_id: int, friend_id: int) -> bool:
    user = db.get(User, user_id)
    friend = db.get(User, friend_id)
    if user is None or friend is None:
        return False
    if friend not in user.friends:
        return False
    user.remove_friend(friend)
    return True


def verifica_cerinta_2() -> None:
    print("=== START PROBA DE ACCEPTARE - CERINTA 2 ===")

    seed()

    with SessionLocal() as db:
        users = list(db.scalars(select(User).order_by(User.id).limit(4)))
        assert len(users) >= 4, "Eroare: Sunt necesari cel putin 4 utilizatori in baza de date."

        max_id = db.scalar(select(User.id).order_by(User.id.desc()))
        inexistent_id = (max_id or 0) + 1000

        user_id = users[0].id
        friend_ids = [users[1].id, users[2].id, users[3].id]

        users[0].friends.clear()
        db.commit()

        for fid in friend_ids:
            adaugat = adauga_prieten_dupa_id(db, user_id, fid)
            assert adaugat is True, f"Esec: Prietenul cu ID {fid} nu a putut fi adaugat."
        db.commit()

    with SessionLocal() as db:
        user = db.get(User, user_id)
        assert user is not None

        actual_ids = sorted(f.id for f in user.friends)
        assert actual_ids == sorted(friend_ids), (
            f"Esec: Lista asteptata {sorted(friend_ids)}, obtinuta {actual_ids}."
        )
        print(f"[PASUL 1] Adaugare prieteni dupa ID {friend_ids}: REUSIT")

        auto_adaugare = adauga_prieten_dupa_id(db, user_id, user_id)
        user.add_friend(user)
        db.commit()

        assert auto_adaugare is False, "Esec: Utilizatorul a reusit sa se adauge pe sine."
        assert user_id not in [f.id for f in user.friends], (
            "Esec: Utilizatorul apare in propria lista de prieteni."
        )
        assert len(user.friends) == 3, f"Esec: Trebuiau sa fie 3 prieteni, sunt {len(user.friends)}."
        print("[PASUL 2] Test auto-adaugare: REUSIT (utilizatorul nu se poate adauga pe sine)")

        first_friend = db.get(User, friend_ids[0])
        assert first_friend is not None

        duplicat = adauga_prieten_dupa_id(db, user_id, friend_ids[0])
        user.add_friend(first_friend)
        db.commit()

        assert duplicat is False, "Esec: Adaugarea duplicat nu a fost respinsa."
        assert len(user.friends) == 3, f"Esec: S-a creat duplicat, sunt {len(user.friends)} prieteni."
        print("[PASUL 3] Test duplicat: REUSIT (lista a ramas la 3 prieteni)")

        inexistent = adauga_prieten_dupa_id(db, user_id, inexistent_id)
        assert inexistent is False, "Esec: Un ID inexistent nu trebuia adaugat."
        assert len(user.friends) == 3
        print("[PASUL 4] Test ID inexistent: REUSIT (respins fara eroare)")

        deleted_id = friend_ids[0]
        eliminat = elimina_prieten_dupa_id(db, user_id, deleted_id)
        db.commit()
        assert eliminat is True, f"Esec: Prietenul cu ID {deleted_id} nu a putut fi eliminat."

    with SessionLocal() as db:
        reloaded_user = db.get(User, user_id)
        assert reloaded_user is not None

        after_ids = [f.id for f in reloaded_user.friends]
        assert deleted_id not in after_ids, f"Esec: Prietenul cu ID {deleted_id} inca apare in lista."
        assert len(after_ids) == 2, f"Esec: Trebuiau sa ramana 2 prieteni, sunt {len(after_ids)}."
        assert db.get(User, deleted_id) is not None, (
            f"Esec: Userul cu ID {deleted_id} a fost sters din tabela users."
        )

        eliminare_invalida = elimina_prieten_dupa_id(db, user_id, deleted_id)
        assert eliminare_invalida is False
        print(f"[PASUL 5] Eliminare prieten cu ID {deleted_id}: REUSIT (au ramas 2 prieteni)")

    print("=== TOATE VERIFICARILE AU TRECUT CU SUCCES ===")


if __name__ == "__main__":
    verifica_cerinta_2()