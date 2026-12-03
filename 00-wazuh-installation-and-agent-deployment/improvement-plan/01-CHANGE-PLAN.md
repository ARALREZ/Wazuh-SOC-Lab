# Projekt 00 — Wazuh Installation and Agent Deployment

**Docelowy poziom po poprawkach:** 9,5/10
**Stan wyjściowy oceniony:** repozytorium `main`, snapshot 21.11.2026

## Cel
Zamienić projekt 00 w wiarygodny, odtwarzalny i bezpieczny baseline całego laboratorium. Projekt ma odpowiadać za instalację, topologię, wersje, enrollment, stan usług, sieć i podstawową telemetrię — nie za testowanie reguł z projektów 01–04.

## Ustalenia z aktualnego repozytorium

- Na 21.11.2026 dokumentacja opisuje Manager, Indexer, Dashboard i Agent w wersji 4.14.10-1 oraz Filebeat 7.10.2-2; jest to dobry, konkretny punkt odniesienia.
- STATUS.md poprawnie rozdziela baseline SSH ingestion od detekcji projektu 01 oraz od historycznego testu FIM z 10.11.2026.
- FIM był ostatnio sprawdzany jako działający proces Syscheck/Whodata, ale nie wykonano nowego testu create/modify/delete w ramach zamknięcia projektu 00. Nie należy opisywać tego jako świeżego testu end-to-end.
- Główny README repozytorium pomija projekt 00 w tabeli modułów, a drzewo katalogów nadal zawiera starą nazwę projektu 03. Aktualizację wspólnego README należy wykonać dopiero po zakończeniu projektów 00–04.
- W repozytorium są instrukcje instalacji oraz skrypty weryfikujące wersje i package holds, ale warto dodać spójny, bezpieczny test preflight całego baseline.

## Kolejność prac

### 1. P0 — ustalenie zakresu i źródła prawdy
Potwierdź topologię i role hostów z aktualnego środowiska. Zachowaj rozróżnienie Fedora 172.16.62.231 (adres hosta) i 192.168.122.1 (adres widziany z sieci VM w określonych testach). Nie wpisuj haseł, kluczy, tokenów ani zawartości client.keys.

### 2. P0 — uzgodnienie dokumentacji
Ujednolić README.md, STATUS.md i reports/test-results.md. Status projektu może pozostać COMPLETE — BASELINE DEPLOYMENT VALIDATED, ale musi jasno wymieniać zakres i ograniczenia. Nie przenoś statusu COMPLETE na projekty 01–04.

### 3. P1 — test baseline
Dodać read-only preflight test dla Managera i Agenta: wersje, aktywność usług, enrollment Agent 001, TCP/1514, oczekiwane porty, loopback dla 9200/9300, package holds, aktywne źródło APT oraz istnienie konfiguracji logów/FIM. Test nie może restartować usług ani modyfikować konfiguracji.

### 4. P1 — sieć i hardening
Dodać macierz portów: port, komponent, host, interfejs/bind, dozwolone źródła, uzasadnienie. Udokumentować ograniczenie Dashboard/API/enrollment do sieci laboratoryjnej i potwierdzić, że Indexer 9200/9300 nie jest wystawiony na interfejs VM.

### 5. P1 — aktualizacje i rollback
Dodać procedurę zaplanowanej aktualizacji. Package holds są zabezpieczeniem przed przypadkową aktualizacją, a nie strategią aktualizacji. Procedura ma zawierać kopię konfiguracji, snapshot VM, kontrolę zgodności wersji, kolejność zgodną z aktualną dokumentacją Wazuh, test usług i plan rollback.

### 6. P2 — świeży test FIM
Wykonać kontrolowany test create/modify/delete na dedykowanym katalogu laboratoryjnym. Zachować surowy, zanonimizowany alert Managera i potwierdzenie agenta. Dashboard opisz jako zweryfikowany tylko wtedy, gdy rzeczywiście go sprawdzisz.

### 7. P2 — wspólny README repozytorium
Po zakończeniu 00–04 popraw root README: dodaj 00 do tabeli, popraw strukturę katalogów, wyrównaj statusy i nie deklaruj COMPLETE bez kryteriów odbioru.

## Zasada końcowa
Nie poprawiaj statusów ani nie wpisuj PASS przed wykonaniem odpowiadających im testów. Zmiany powinny być małe, odwracalne i udokumentowane.
