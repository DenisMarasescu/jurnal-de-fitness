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