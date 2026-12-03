# Projekt 00 — plan testów i evidence

## Testy wymagane

- [ ] P00-01: wersje manager/indexer/dashboard identyczne; Filebeat raportowany osobno; Agent zgodny z uzgodnioną wersją baseline.
- [ ] P00-02: wazuh-manager, wazuh-indexer, wazuh-dashboard, filebeat i wazuh-agent aktywne i enabled.
- [ ] P00-03: Agent 001 Active; Agent→Manager TCP/1514 działa.
- [ ] P00-04: porty 443/1514/1515/55000 mają oczekiwany bind; 9200/9300 wyłącznie loopback.
- [ ] P00-05: package holds i wyłączone źródło Wazuh są wykrywane bez ich modyfikacji.
- [ ] P00-06: pojedynczy kontrolowany nieudany SSH login z Kali dociera przez journal do Manager alerts.json; jeden login może wygenerować kilka odrębnych rekordów.
- [ ] P00-07: świeże create/modify/delete w dedykowanym katalogu FIM powoduje oczekiwane alerty; zachowaj dokładne eventy i nie zmieniaj źródłowego alerts.json.
- [ ] P00-08: negatywny test checkerów: brak pakietu, nieaktywny service, zły port lub rozłączony Agent skutkuje FAIL i nie wprowadza zmian.

## Minimalny format raportu testu

Dla każdego uruchomienia zachowaj:

- `TEST_ID` unikalny dla runu;
- datę i czas w UTC oraz strefę lokalną, jeśli potrzebna;
- host i rolę (Manager / Agent / Kali / Fedora);
- wersję Wazuh i hash testowanego pliku reguł/skryptu;
- oczekiwany wynik, rzeczywisty wynik, PASS/FAIL i exit code;
- surowy log lub zanonimizowany wyciąg, SHA256 oraz link w evidence register;
- ograniczenia: syntetyczny logtest czy test live.

## Rozdzielaj dowody

- **Rule validation:** `wazuh-logtest` / XML parsing / `wazuh-analysisd -t`.
- **Integration:** rzeczywisty event z hosta dociera do Managera.
- **Active Response:** rzeczywisty skrypt uruchomił się na właściwym hoście.
- **Enforcement:** firewall/account/file/container rzeczywiście zmienił stan.
- **Recovery:** przywrócenie potwierdzone nowym testem.

Nie zastępuj jednego rodzaju dowodu innym.