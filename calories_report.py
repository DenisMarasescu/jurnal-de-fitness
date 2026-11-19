from sqlalchemy import select

from db.session import SessionLocal
from models.sports import IndoorSport, OutdoorSport, Sport
from models.user import User


def sport_calories(sport: Sport) -> float:
    base_cal = sport.calories or 0.0

    if isinstance(sport, IndoorSport):
        minutes = sport.time or 0.0
        return base_cal * (minutes / 60.0)

    if isinstance(sport, OutdoorSport):
        distance_km = sport.km or 0.0
        return base_cal * distance_km

    return base_cal


def user_total_calories(user: User) -> float:
    return sum(sport_calories(sport) for sport in user.sports)


def friends_total_calories(user: User) -> float:
    return sum(user_total_calories(friend) for friend in user.friends)


def suggest_effort_for_deficit(deficit: float, sports: list[Sport]) -> list[str]:
    suggestions: list[str] = []
    if deficit <= 0:
        return suggestions

    for sport in sports:
        cal = sport.calories or 0.0
        if cal <= 0:
            continue

        if isinstance(sport, IndoorSport):
            minutes_needed = (deficit / cal) * 60.0
            if minutes_needed > 60:
                hours_needed = minutes_needed / 60.0
                suggestions.append(
                    f"Indoor - {sport.name}: {minutes_needed:.1f} min ({hours_needed:.2f} ore)"
                )
            else:
                suggestions.append(f"Indoor - {sport.name}: {minutes_needed:.1f} min")
        elif isinstance(sport, OutdoorSport):
            km_needed = deficit / cal
            suggestions.append(f"Outdoor - {sport.name}: {km_needed:.2f} km")

    return suggestions


def run_report(user_id: int) -> None:
    with SessionLocal() as db:
        me = db.get(User, user_id)
        if not me:
            print(f"Userul cu id={user_id} nu a fost găsit.")
            return

        all_sports = list(db.scalars(select(Sport).order_by(Sport.id)))

        my_calories = user_total_calories(me)
        my_friends_calories = friends_total_calories(me)

        print(f"=== Raport calorii pentru user #{me.id} ({me.username}) ===")
        print(f"Total calorii proprii: {my_calories:.2f} kcal")
        print(
            f"Suma caloriilor tuturor prietenilor ({len(me.friends)} prieteni): "
            f"{my_friends_calories:.2f} kcal\n"
        )

        if not me.friends:
            print("Nu ai niciun prieten în listă.\n")
            return

        print("Calorii per prieten:")
        friends_above_me: list[tuple[User, float, float]] = []

        for friend in me.friends:
            friend_cal = user_total_calories(friend)
            print(f"  - {friend.username} (ID {friend.id}): {friend_cal:.2f} kcal")
            if friend_cal > my_calories:
                friends_above_me.append((friend, friend_cal, friend_cal - my_calories))

        print(f"\nNumăr de prieteni cu mai multe calorii decât tine: {len(friends_above_me)}")

        if not friends_above_me:
            print("Niciun prieten nu a ars mai multe calorii decât tine.\n")
            return

        print("\nCum ajungi la același număr de calorii ca prietenii care te depășesc:")
        for friend, friend_cal, deficit in friends_above_me:
            print(
                f"\n- {friend.username} (ID {friend.id}): {friend_cal:.2f} kcal "
                f"(ai nevoie de +{deficit:.2f} kcal în plus)"
            )
            print("  Poți practica oricare dintre variantele:")
            for line in suggest_effort_for_deficit(deficit, all_sports):
                print(f"    * {line}")
        print()


if __name__ == "__main__":
    run_report(1)