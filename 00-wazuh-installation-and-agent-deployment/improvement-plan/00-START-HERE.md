# Zasady pracy z paczką

Ta paczka jest **planem aktualizacji**, a nie gotową konfiguracją do ślepego nadpisania. Zawiera mapę zmian, kolejność, testy, kryteria odbioru i granice bezpieczeństwa. Nie nadpisuje istniejących README, XML, ossec.conf ani skryptów.

## Bezpieczny sposób użycia
1. Rozpakuj ZIP do katalogu głównego lokalnego checkoutu repozytorium. Pliki trafią do nowego katalogu `improvement-plan/` wewnątrz odpowiedniego projektu.
2. Przed modyfikacją sprawdź `git status --short` i wykonaj osobny branch, np. `improve-project-NN`.
3. Pracuj wyłącznie w zakresie danego projektu. Nie kopiuj fragmentu `ossec.conf` jako kompletnego pliku.
4. Najpierw wykonaj testy baseline, potem zmiany, następnie ponów testy. Zapisuj realne wyniki, timestamp, TEST_ID i exit code.
5. Nie ustawiaj statusu COMPLETE/DONE, dopóki wszystkie kryteria z `04-ACCEPTANCE-CHECKLIST.md` nie są spełnione.

## Struktura
- `01-CHANGE-PLAN.md` — kolejność i priorytety.
- `02-FILE-BY-FILE.md` — konkretne pliki i wymagane zmiany.
- `03-TEST-PLAN.md` — testy i dowody.
- `04-ACCEPTANCE-CHECKLIST.md` — warunki ukończenia.
- `05-SAFETY-AND-ROLLBACK.md` — zakazy i procedura bezpiecznego wycofania.

**Ważne:** wynik `wazuh-logtest` potwierdza dopasowanie reguły. Nie dowodzi live ingestion, wykonania Active Response, stanu firewalla ani przywrócenia usługi. Te elementy wymagają osobnych testów live.
