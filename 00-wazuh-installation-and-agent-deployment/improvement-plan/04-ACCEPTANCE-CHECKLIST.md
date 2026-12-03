# Projekt 00 — acceptance checklist

Status można zmienić na COMPLETE/DONE dopiero po spełnieniu wszystkich punktów:

- [ ] README, STATUS i raport opisują ten sam zakres, datę i stan.
- [ ] Jest jedna aktualna topologia i macierz portów.
- [ ] Checker baseline jest read-only, ma niezerowy kod wyjścia przy FAIL i nie wyświetla sekretów.
- [ ] Wersje, usługi, Agent 001 i sieć zostały potwierdzone świeżym wynikiem.
- [ ] FIM ma świeży test end-to-end albo pozostaje jawnie oznaczony jako historyczny / niezweryfikowany.
- [ ] Procedura upgrade i rollback jest opisana, ale nie wykonuje działań destrukcyjnych automatycznie.
- [ ] Root README zostaje zaktualizowany dopiero po uzgodnieniu statusów 00–04.

## Decyzja o statusie

- `IN PROGRESS` — pozostaje choć jeden wymagany test, dowód albo przegląd.
- `VALIDATED` — scenariusz działa, ale pozostają zadania dokumentacyjne lub publikacyjne.
- `COMPLETE` — wszystkie wymagane kryteria spełnione i opisane w raporcie.

Nie używaj statusu „Completed” tylko dlatego, że istnieje README, konfiguracja lub screenshot.