from contextlib import redirect_stdout
import io
import math

from sqlalchemy import select

from calories_report import (
    friends_total_calories,
    run_report,
    sport_calories,
    suggest_effort_for_deficit,
    user_total_calories,
)
from db.seed import seed
from db.session import SessionLocal
from models.sports import IndoorSport, OutdoorSport, Sport
from models.user import User


def capture_report_output(user_id: int) -> str:
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        run_report(user_id)
    return buffer.getvalue()


def test_calcul_sport_si_totaluri() -> None:
    inot_60 = IndoorSport(name="inot_t", category="Acvatic", time=60, calories=500.0)
    bicicleta_30 = IndoorSport(name="bicicleta_t", category="Cardio", time=30, calories=480.0)
    alergat_10 = OutdoorSport(name="alergat_t", category="Cardio", km=10.0, calories=65.0)
    sport_gol = IndoorSport(name="gol_t", category="Test", time=None, calories=None)
    sport_fara_km = OutdoorSport(name="fara_km_t", category="Test", km=None, calories=50.0)
    sport_generic = Sport(name="generic_t", category="Test", calories=150.0)

    assert math.isclose(sport_calories(inot_60), 500.0, abs_tol=1e-9)
    assert math.isclose(sport_calories(bicicleta_30), 240.0, abs_tol=1e-9)
    assert math.isclose(sport_calories(alergat_10), 650.0, abs_tol=1e-9)
    assert math.isclose(sport_calories(sport_gol), 0.0, abs_tol=1e-9)
    assert math.isclose(sport_calories(sport_fara_km), 0.0, abs_tol=1e-9)
    assert math.isclose(sport_calories(sport_generic), 150.0, abs_tol=1e-9)

    u1 = User(id=1, username="test_u1", password="p1")
    u2 = User(id=2, username="test_u2", password="p2")
    u3 = User(id=3, username="test_u3", password="p3")

    assert math.isclose(user_total_calories(u1), 0.0, abs_tol=1e-9)
    assert math.isclose(friends_total_calories(u1), 0.0, abs_tol=1e-9)

    u1.add_sport(inot_60)
    u1.add_sport(bicicleta_30)
    u1.add_sport(alergat_10)
    assert math.isclose(user_total_calories(u1), 1390.0, abs_tol=1e-9)

    u2.add_sport(inot_60)
    u3.add_sport(alergat_10)
    u1.add_friend(u2)
    u1.add_friend(u3)
    assert math.isclose(friends_total_calories(u1), 1150.0, abs_tol=1e-9)

    print("[TEST 1] Calcul calorii per sport, utilizator si prieteni: REUSIT")


def test_sugestii_deficit() -> None:
    sports: list[Sport] = [
        IndoorSport(name="inot", category="Acvatic", time=60, calories=500.0),
        OutdoorSport(name="alergat", category="Cardio", km=10.0, calories=65.0),
        IndoorSport(name="zero_cal", category="Test", time=60, calories=0.0),
        OutdoorSport(name="none_cal", category="Test", km=5.0, calories=None),
    ]

    assert suggest_effort_for_deficit(0.0, sports) == []
    assert suggest_effort_for_deficit(-150.0, sports) == []

    sugestii_scurte = suggest_effort_for_deficit(250.0, sports)
    assert "Indoor - inot: 30.0 min" in sugestii_scurte
    assert "Outdoor - alergat: 3.85 km" in sugestii_scurte
    assert len(sugestii_scurte) == 2

    sugestii_lungi = suggest_effort_for_deficit(750.0, sports)
    assert "Indoor - inot: 90.0 min (1.50 ore)" in sugestii_lungi
    assert "Outdoor - alergat: 11.54 km" in sugestii_lungi
    assert len(sugestii_lungi) == 2

    print("[TEST 2] Sugestii efort pentru deficit (inclusiv valori zero/negative): REUSIT")


def test_raport_pe_seturi_db() -> None:
    seed()

    test_usernames = ["_test_report_u1", "_test_report_u2", "_test_report_u3"]

    with SessionLocal() as db:
        existing = list(db.scalars(select(User).where(User.username.in_(test_usernames))))
        for u in existing:
            u.friends.clear()
            u.sports.clear()
            db.delete(u)
        db.commit()

    created_ids: list[int] = []
    try:
        with SessionLocal() as db:
            inot = db.scalar(select(IndoorSport).where(IndoorSport.name == "inot"))
            alergat = db.scalar(select(OutdoorSport).where(OutdoorSport.name == "alergat"))
            assert inot is not None and alergat is not None

            u1 = User(username=test_usernames[0], password="p1")
            u2 = User(username=test_usernames[1], password="p2")
            u3 = User(username=test_usernames[2], password="p3")

            u2.add_sport(inot)
            u2.add_sport(alergat)
            u3.add_sport(inot)

            db.add_all([u1, u2, u3])
            db.flush()

            u2.add_friend(u3)
            u3.add_friend(u2)
            db.commit()

            created_ids = [u1.id, u2.id, u3.id]
            max_id = db.scalar(select(User.id).order_by(User.id.desc()))
            inexistent_id = (max_id or 0) + 1000

        out_inexistent = capture_report_output(inexistent_id)
        assert "nu a fost găsit" in out_inexistent

        out_gol = capture_report_output(created_ids[0])
        assert "Total calorii proprii: 0.00 kcal" in out_gol
        assert "Nu ai niciun prieten în listă." in out_gol

        out_lider = capture_report_output(created_ids[1])
        assert "Total calorii proprii: 1150.00 kcal" in out_lider
        assert "Niciun prieten nu a ars mai multe calorii decât tine." in out_lider

        out_depasit = capture_report_output(created_ids[2])
        assert "Total calorii proprii: 500.00 kcal" in out_depasit
        assert "Număr de prieteni cu mai multe calorii decât tine: 1" in out_depasit
        assert "+650.00 kcal" in out_depasit
        assert "Indoor - inot: 78.0 min (1.30 ore)" in out_depasit
        assert "Outdoor - alergat: 10.00 km" in out_depasit

        print("[TEST 3] Raport calorii pe seturi diferite de date din DB: REUSIT")
    finally:
        with SessionLocal() as db:
            to_delete = list(db.scalars(select(User).where(User.username.in_(test_usernames))))
            for u in to_delete:
                u.friends.clear()
                u.sports.clear()
                db.delete(u)
            db.commit()


def semnaleaza_erori_raport() -> list[str]:
    erori: list[str] = []

    indoor_timp_negativ = IndoorSport(name="err_timp", category="Test", time=-30, calories=500.0)
    cal_timp_negativ = sport_calories(indoor_timp_negativ)
    if cal_timp_negativ < 0:
        erori.append(
            f"sport_calories accepta durata negativa (time=-30 -> {cal_timp_negativ:.2f} kcal)."
        )

    outdoor_km_negativ = OutdoorSport(name="err_km", category="Test", km=-5.0, calories=65.0)
    cal_km_negativ = sport_calories(outdoor_km_negativ)
    if cal_km_negativ < 0:
        erori.append(
            f"sport_calories accepta distanta negativa (km=-5.0 -> {cal_km_negativ:.2f} kcal)."
        )

    calorii_negative = IndoorSport(name="err_cal", category="Test", time=60, calories=-400.0)
    cal_neg = sport_calories(calorii_negative)
    if cal_neg < 0:
        erori.append(
            f"sport_calories accepta calorii de referinta negative (calories=-400.0 -> {cal_neg:.2f} kcal)."
        )

    print(f"[VERIFICARE ERORI] Total erori semnalate in calories_report.py: {len(erori)}")
    for idx, err in enumerate(erori, start=1):
        print(f"  {idx}. [EROARE SEMNALATA] {err}")

    return erori


def run_all_tests() -> None:
    print("=== START TESTARE RAPORT CALORII ===")
    test_calcul_sport_si_totaluri()
    test_sugestii_deficit()
    test_raport_pe_seturi_db()
    semnaleaza_erori_raport()
    print("=== FINAL TESTARE RAPORT CALORII ===")


if __name__ == "__main__":
    run_all_tests()