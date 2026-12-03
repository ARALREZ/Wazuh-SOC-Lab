# Projekt 00 — mapa zmian plik po pliku

Statusy priorytetów: **P0** — błąd/spójność/krytyczne bezpieczeństwo; **P1** — wymagane do solidnego odbioru; **P2** — poprawa jakości po stabilizacji.

## `README.md` — P0
Zachowaj zakres baseline i topologię. Dodaj sekcję „Acceptance criteria” z wersjami, usługami, enrollment, siecią i telemetry smoke test. Rozdziel baseline SSH od custom detection i FIM testów projektów 01/03.

## `STATUS.md` — P0
Utrzymaj jedną datę aktualizacji. Dodaj tabelę PASS / HISTORICAL / NOT TESTED. FIM z 10.11.2026 oznacz jako historyczny; stan procesu z 21.11 nie jest testem operacji plikowej.

## `reports/test-results.md` — P0
Zapisuj dokładne komendy, host, UTC/local timestamps, oczekiwane i zaobserwowane wartości. Dodaj osobne sekcje dla baseline SSH i świeżego FIM. Nie utożsamiaj kilku rekordów journal z kilkoma próbami logowania.

## `docs/00-overview-and-topology.md` — P1
Dodaj diagram Mermaid lub ASCII z interfejsami, adresami i przepływami Manager↔Agent oraz Kali→Agent. Oznacz adresy obserwowane przez VM i adres hosta Fedora.

## `docs/05-version-pinning-and-upgrade-policy.md` — P1
Rozróżnij pinning i upgrade. Opisz backup/snapshot, odblokowanie pakietów wyłącznie w oknie serwisowym, zgodność komponentów, walidację oraz ponowne włączenie ochrony pakietów.

## `docs/08-network-exposure-and-hardening.md (NOWY)` — P1
Dodaj macierz portów, zakresy źródłowe, bind address, wymagania TLS/certyfikatów, kontrolę dostępu do API oraz zakaz publicznego wystawiania Indexera.

## `docs/09-upgrade-and-rollback-runbook.md (NOWY)` — P1
Dodaj krok po kroku procedurę upgrade/rollback bez wykonywania jej automatycznie. Uwzględnij snapshot VM i ochronę istniejącego stacka Tracecat/Temporal.

## `scripts/verify-wazuh-versions.sh` — P1
Sprawdź quoting, obsługę brakujących pakietów i kody wyjścia. Nie wypisuj sekretów. Uruchamiaj w trybie read-only.

## `scripts/verify-baseline.sh (NOWY)` — P1
Read-only checker z parametrem roli manager|agent. Nie restartuje usług, nie zmienia firewall, nie odblokowuje pakietów i nie odczytuje client.keys.

## `tests/baseline/README.md (NOWY)` — P1
Opisz uruchomienie checkerów, wymagania, kryteria PASS/FAIL i ograniczenia. Oddziel testy lokalne od testów wymagających obu hostów.

## `evidence/README.md` — P1
Dodaj rejestr evidence z datą, hostem, scenariuszem, plikiem, SHA256 i informacją o anonimizacji.

## `../README.md — root repo` — P2 / na końcu
Dopiero po zakończeniu 00–04: dodaj moduł 00, napraw stare drzewo repo i statusy modułów. To zmiana współdzielona, nie wykonuj jej przed aktualizacją projektów 01–04.

## Reguła zarządzania zmianami
Nie nadpisuj całego `/var/ossec/etc/ossec.conf` przykładowym fragmentem. Konfigurację Managera i Agenta scalaj z istniejącym plikiem po backupie i przeglądzie diff. Nie usuwaj innych projektów ani konfiguracji Tracecat/Temporal.
