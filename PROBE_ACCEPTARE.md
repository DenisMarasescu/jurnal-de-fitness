# Proba de Acceptare - Cerința 1

* **Cerință:** Asocierea sporturilor indoor și outdoor unui utilizator (adăugare și eliminare, fără duplicate).

## Scenariu de verificare:
1. **Inițializare:** Se populează baza de date folosind funcția `seed()`.
2. **Asociere:** Se adaugă utilizatorului 2 sporturi indoor și 2 outdoor.
   * **Rezultat așteptat:** Utilizatorul are în listă cele 4 sporturi.
3. **Prevenire duplicate:** Se reîncearcă adăugarea unuia dintre sporturi.
   * **Rezultat așteptat:** Lista rămâne neschimbată (4 sporturi).
4. **Eliminare:** Se apelează `remove_sport` pentru un sport.
   * **Rezultat așteptat:** Sportul este șters, rămânând 3 sporturi.

## Instrucțiuni de rulare:
Înainte de prima rulare, asigurați-vă că structura bazei de date este sincronizată:

```bash
alembic upgrade head

# Proba de Acceptare - Cerința 2

* **Cerință:** Gestionarea listei de prieteni (adăugare și eliminare după ID, fără auto-adăugare și fără duplicate).

## Scenariu de verificare:
1. **Inițializare:** Se populează baza de date folosind funcția `seed()`.
2. **Adăugare după ID:** Se adaugă 3 prieteni unui utilizator după ID și se verifică persistența listei într-o sesiune nouă.
   * **Rezultat așteptat:** Cei 3 prieteni apar în lista utilizatorului.
3. **Prevenire auto-adăugare:** Se încearcă adăugarea propriului ID în lista de prieteni.
   * **Rezultat așteptat:** Operația este respinsă, iar utilizatorul nu apare în propria listă.
4. **Prevenire duplicate:** Se reîncearcă adăugarea unui prieten deja existent.
   * **Rezultat așteptat:** Lista rămâne neschimbată (3 prieteni).
5. **Eliminare după ID:** Se elimină un prieten după ID și se verifică într-o sesiune nouă.
   * **Rezultat așteptat:** Prietenul este eliminat din listă (rămân 2 prieteni), dar rămâne prezent în tabela `users`.

## Rulare:
```bash
python proba_acceptare_cerinta2.py
python test_calories_report.py

