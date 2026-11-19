from pathlib import Path

from sqlalchemy import select

from calories_report import run_report
from db.seed import seed
from db.session import SessionLocal
from models.sports import IndoorSport, OutdoorSport, Sport
from models.user import User

FRIENDS_BY_USER_ID: dict[int, list[int]] = {
    1: [10, 20, 15, 12],
    2: [3, 7, 14, 19],
    3: [1, 8, 11, 16],
    4: [2, 9, 13, 18],
    5: [6, 10, 14, 17],
    6: [4, 5, 11, 20],
    7: [1, 2, 12, 15],
    8: [3, 9, 13, 19],
    9: [4, 8, 16, 17],
    10: [1, 5, 12, 18],
    11: [3, 6, 15, 20],
    12: [1, 7, 10, 14],
    13: [4, 8, 16, 19],
    14: [2, 5, 12, 17],
    15: [1, 7, 11, 18],
    16: [3, 9, 13, 20],
    17: [5, 9, 14, 19],
    18: [4, 10, 15, 20],
    19: [2, 8, 13, 17],
    20: [1, 6, 11, 16, 18],
}

LAST_USER_FILE = Path(".last_user_id")


def get_next_user_id(user_ids: list[int]) -> int:
    """Returnează următorul user_id de testat la fiecare rulare, rotind prin lista de useri."""
    if not user_ids:
        raise RuntimeError("Nu există useri în baza de date.")

    if LAST_USER_FILE.exists():
        try:
            last_id = int(LAST_USER_FILE.read_text(encoding="utf-8").strip())
            if last_id in user_ids:
                next_index = (user_ids.index(last_id) + 1) % len(user_ids)
                next_id = user_ids[next_index]
                LAST_USER_FILE.write_text(str(next_id), encoding="utf-8")
                return next_id
        except ValueError:
            pass

    first_id = user_ids[0]
    LAST_USER_FILE.write_text(str(first_id), encoding="utf-8")
    return first_id


def populate_friends_and_sports() -> int:
    """Populează DB-ul cu seed, asociază prieteni și sporturi și rulează raportul pentru următorul user."""
    seed()

    with SessionLocal() as db:
        users = list(db.scalars(select(User).order_by(User.id)))
        indoor_sports = list(db.scalars(select(IndoorSport).order_by(IndoorSport.id)))
        outdoor_sports = list(db.scalars(select(OutdoorSport).order_by(OutdoorSport.id)))

        if len(indoor_sports) < 2 or len(outdoor_sports) < 2:
            raise RuntimeError("Sunt necesare cel puțin 2 sporturi indoor și 2 outdoor.")

        users_by_id = {u.id: u for u in users}

        # Adaugă prietenii după ID pentru fiecare user conform dicționarului FRIENDS_BY_USER_ID
        for user_id, friend_ids in FRIENDS_BY_USER_ID.items():
            user = users_by_id.get(user_id)
            if not user:
                continue

            for friend_id in friend_ids:
                friend = users_by_id.get(friend_id)
                if friend:
                    user.add_friend(friend)

        n_indoor = len(indoor_sports)
        n_outdoor = len(outdoor_sports)

        # Adaugă câte 2 sporturi indoor și 2 sporturi outdoor pentru fiecare user
        for idx, user in enumerate(users):
            chosen_indoor = [
                indoor_sports[(idx * 2) % n_indoor],
                indoor_sports[(idx * 2 + 1) % n_indoor],
            ]
            chosen_outdoor = [
                outdoor_sports[(idx * 2) % n_outdoor],
                outdoor_sports[(idx * 2 + 1) % n_outdoor],
            ]

            for sport in [*chosen_indoor, *chosen_outdoor]:
                user.add_sport(sport)

        db.commit()

        user_ids = [u.id for u in users]
        current_user_id = get_next_user_id(user_ids)

    run_report(current_user_id)
    return current_user_id


def test_delete_friend(user_id: int) -> None:
    """
    Testează ștergerea unui prieten din lista userului și persistența modificării în DB:
    1. Se asigură că userul are cel puțin un prieten și salvează lista inițială de ID-uri.
    2. Șterge primul prieten folosind `user.remove_friend(...)` și face `db.commit()`.
    3. Reîncarcă userul într-o sesiune nouă și verifică că prietenul nu mai apare în `user.friends`,
       dar userul respectiv există în continuare în tabela `users`.
    """
    with SessionLocal() as db:
        user = db.get(User, user_id)
        if not user:
            raise AssertionError(f"Userul cu id={user_id} nu există.")

        if not user.friends:
            fallback_friend = db.scalar(select(User).where(User.id != user.id))
            assert fallback_friend is not None, "Nu există alt user pentru testul de ștergere prieten."
            user.add_friend(fallback_friend)
            db.commit()

        friend_to_delete = user.friends[0]
        deleted_friend_id = friend_to_delete.id
        before_ids = [f.id for f in user.friends]

        # Șterge prietenul din relația many-to-many și persistă în DB
        user.remove_friend(friend_to_delete)
        db.commit()

    # Reîncarcă din DB într-o sesiune nouă pentru a verifica persistența reală
    with SessionLocal() as db:
        reloaded_user = db.get(User, user_id)
        assert reloaded_user is not None
        after_ids = [f.id for f in reloaded_user.friends]

        assert deleted_friend_id not in after_ids, (
            f"Eșec: Prietenul cu ID {deleted_friend_id} este încă prezent la user #{user_id}."
        )
        assert db.get(User, deleted_friend_id) is not None, (
            f"Eșec: Userul #{deleted_friend_id} a fost șters din tabela users, nu doar din lista de prieteni."
        )

        print(
            f"[TEST DELETE FRIEND] User #{user_id}: prieteni înainte {before_ids} "
            f"-> după {after_ids} (șters ID {deleted_friend_id}) | OK"
        )


def test_delete_sport(user_id: int) -> None:
    """
    Testează ștergerea unui sport din lista userului și persistența modificării în DB:
    1. Se asigură că userul are cel puțin un sport și salvează lista inițială de sporturi.
    2. Șterge primul sport folosind `user.remove_sport(...)` și face `db.commit()`.
    3. Reîncarcă userul într-o sesiune nouă și verifică că sportul nu mai este asociat userului,
       dar sportul rămâne în tabela `sports`.
    """
    with SessionLocal() as db:
        user = db.get(User, user_id)
        if not user:
            raise AssertionError(f"Userul cu id={user_id} nu există.")

        if not user.sports:
            fallback_sport = db.scalar(select(Sport))
            assert fallback_sport is not None, "Nu există niciun sport în DB pentru test."
            user.add_sport(fallback_sport)
            db.commit()

        sport_to_delete = user.sports[0]
        deleted_sport_id = sport_to_delete.id
        deleted_sport_name = sport_to_delete.name
        before_sports = [s.name for s in user.sports]

        # Șterge sportul din relația user_sports și persistă în DB
        user.remove_sport(sport_to_delete)
        db.commit()

    # Reîncarcă din DB într-o sesiune nouă pentru a verifica persistența reală
    with SessionLocal() as db:
        reloaded_user = db.get(User, user_id)
        assert reloaded_user is not None
        after_sports = [s.name for s in reloaded_user.sports]

        assert deleted_sport_name not in after_sports, (
            f"Eșec: Sportul '{deleted_sport_name}' este încă prezent la user #{user_id}."
        )
        assert db.get(Sport, deleted_sport_id) is not None, (
            f"Eșec: Sportul '{deleted_sport_name}' a fost șters din tabela sports, nu doar de la user."
        )

        print(
            f"[TEST DELETE SPORT] User #{user_id}: sporturi înainte {before_sports} "
            f"-> după {after_sports} (șters '{deleted_sport_name}') | OK"
        )


if __name__ == "__main__":
    tested_user_id = populate_friends_and_sports()
    test_delete_friend(tested_user_id)
    test_delete_sport(tested_user_id)