# Project 03 — Active Response

**Status:** IN PROGRESS  
**Last verified:** 2026-12-19  
**Manager / Agent:** Wazuh 4.14.10-1 / Agent `001` (`my-agent`)

## 1. Cel

Po utworzeniu ściśle określonego pliku testowego FIM ma wygenerować alert `100038`. Dopiero ten alert będzie uruchamiał dedykowany adapter Active Response, który zweryfikuje plik i przekaże go do istniejącego narzędzia kwarantanny.

Zwykłe pliki, modyfikacje i usunięcia nie mogą uruchamiać tej reakcji.

## 2. Stan potwierdzony

| Element | Wynik |
|---|---|
| Reguły P03 `100030–100037` | Zachowane |
| Nowa reguła `100038` | Wdrożona, level 12, parent `554` |
| Manager `analysisd -t` | PASS |
| Restart Managera | PASS |
| Alert z Agenta `001` | PASS |
| Whodata / Auditd | Aktywne; `lost 0`, `backlog 0` w wykonanym odczycie |
| Trigger Active Response dla `100038` | Jeszcze nie skonfigurowany |
| Nowy adapter | Jeszcze nie napisany |

Aktywny plik Managera:

`/var/ossec/etc/rules/03_fim_system_tampering_rules.xml`

SHA256:

`8b1fd65aad242b949943bb57e4fd476c017ee4f73104ccee4db2ff62c7577d7c`

### Potwierdzone zdarzenia

| Zdarzenie | Oczekiwana / otrzymana reguła | Wynik |
|---|---:|---|
| Utworzenie poprawnego canary `live-20261219-002` | `100038` | PASS |
| Utworzenie canary testowego | `100038` | PASS |
| Modyfikacja canary | `100030` | PASS |
| Usunięcie canary | `100030` | PASS |
| Utworzenie zwykłego pliku | `100030` | PASS |
| Usunięcie zwykłego pliku | `100030` | PASS |

Canary `live-20261219-001` powstał przed restartem Managera i dostał `100030`. Canary `live-20261219-002` powstał po restarcie i dostał `100038`. Oba pliki pozostawiono jako evidence; nie usuwać ich w ramach kolejnych testów.

## 3. Zasada detekcji

Reguła `100038` dopasowuje wyłącznie:

- zdarzenie dodania pliku (`if_sid 554`),
- bezpośrednio w `/opt/wazuh-fim-lab/watch/`,
- nazwę `p03-ar-canary-<id>.txt`.

Reguły ogólne `100030–100037` pozostają bez zmian. Test `wazuh-logtest -l syscheck` z tekstem `File ... added` nie jest prawidłowym testem dekodowania FIM; potwierdzenie wykonujemy przez rzeczywiste zdarzenia Agenta i alerty Managera.

## 4. Automatyczna reakcja — plan

Dedykowany adapter:

`/var/ossec/active-response/bin/p03-auto-quarantine-canary.py`

Komenda Wazuh:

`p03-auto-quarantine-canary`

Trigger ma być ograniczony wyłącznie do reguły `100038`, Agenta `001` i lokalnego wykonania na Agencie. Istniejące triggery P01, P02, P04 i P05 pozostają nietknięte.

Adapter przed kwarantanną ma sprawdzić:

1. Poprawny JSON i protokół Wazuh 4.x.
2. Komendę `add`, ID reguły `100038` i Agent ID `001`.
3. ID alertu oraz zdarzenie `added`.
4. Dokładną ścieżkę i nazwę canary.
5. Zwykły plik bez symlinka i hardlinka.
6. Marker `P03_AUTO_QUARANTINE_CANARY`.
7. Zgodność SHA256 z alertem i aktualną zawartością.
8. Brak ponownego wykonania tego samego alertu.

Dane z alertu nie mogą być wykonywane jako polecenia powłoki. Wywołanie narzędzia ma używać argumentów przekazanych jako tablica, bez `shell=True`.

Docelowy adapter: właściciel `root:wazuh`, tryb `0750`.

## 5. Istniejące narzędzia — ważne

Narzędzie kwarantanny na Agencie:

`/usr/local/sbin/wazuh-project03-quarantine`

Jest to skrypt Bash z komendami `quarantine` i `restore`. Jego obecny interfejs kwarantanny przyjmuje ścieżkę pliku. Przed podłączeniem adaptera trzeba uzgodnić i przetestować przekazanie oczekiwanego SHA256 oraz ochronę przed zmianą pliku między weryfikacją i przeniesieniem.

Stary wrapper:

`/var/ossec/active-response/bin/project03-quarantine`

To starsza implementacja z innym prefiksem pliku. Zachować bez zmian. Nie podłączać go do nowego triggera i nie uruchamiać.

## 6. Kolejne kroki

1. Przejrzeć pełny skrypt kwarantanny i jego testy regresyjne.
2. Uzgodnić bezpieczny interfejs: oczekiwany SHA256, kontrola tożsamości pliku, atomowe przeniesienie, blokada i zachowanie payloadu przy błędzie.
3. Napisać nowy adapter na Fedorze i testy jednostkowe.
4. Zaliczyć testy wejścia JSON, błędnych danych, ścieżek, linków, hashy i replay.
5. Zaliczyć testy kwarantanny i odtwarzania na osobnych fixture.
6. Wdrożyć adapter na Agenta.
7. Dodać trigger tylko dla `100038` po przeglądzie diff konfiguracji.
8. Przeprowadzić jeden kontrolowany test live: alert → adapter → kwarantanna → weryfikacja manifestu i SHA256 → restore → weryfikacja pliku i metadanych.
9. Sprawdzić, że zwykłe FIM i istniejące odpowiedzi nie zostały zmienione.

**Nie zakładać automatycznego `delete` ani automatycznego restore.** Aktualny plan zakłada stateless `add` bez timeoutu. Sposób przywracania ma być jawnie zaprojektowany i przetestowany; nie dokumentować automatycznego odzyskania, dopóki nie będzie potwierdzone w działającym teście.

## 7. Kryterium zakończenia

P03 Active Response można uznać za zakończony dopiero po potwierdzeniu rzeczywistego wywołania adaptera, kwarantanny, manifestu, zgodności SHA256, odtworzenia pliku, metadanych oraz regresji istniejących reguł i odpowiedzi. Sam alert `100038` nie oznacza ukończenia Active Response.


## Execution checkpoint — 2026-12-19

| Component | Status |
|---|---|
| Rule 100038 deployment | PASS |
| Live FIM positive test | PASS |
| Live FIM negative tests R01-R05 | PASS |
| Adapter unit tests A01-A24 | PASS, executed twice |
| Utility SHA256 integration test | PENDING |
| Utility concurrency test | PENDING |
| Adapter real invocation | PENDING |
| Active Response trigger | NOT ENABLED |
| End-to-end restore | PENDING |

The A01-A24 results are unit-test evidence only.
They do not establish that Wazuh execd has invoked the adapter.

The modified quarantine utility and adapter are currently
local candidates. Agent deployment is not yet confirmed.


## Manual adapter execution — 2026-12-19

- Utility installed: root:root, mode 0750.
- Adapter installed: root:wazuh, mode 0750.
- Legacy wrapper preserved.
- Synthetic Wazuh 4.x JSON supplied directly to the adapter.
- Adapter returned exit code 0.
- Original canary was absent after invocation.

This proves direct adapter execution only. It does not prove
that wazuh-execd invoked the adapter.

Adapter audit verification:
- alert ID: p03-manual-adapter-manual-20261219-001
- execution_result: accepted
- execution_result: quarantine_succeeded
- quarantine item: item.7WuGfp9S
- payload SHA256 verified
- manifest version 2 verified
- evidence directory: /var/tmp/P03-adapter-manual-20261219-001

The original source was removed after direct adapter execution.
Restore completed successfully.

Verified after restore:
- original SHA256;
- device and inode;
- UID/GID and permissions;
- file size and mtime;
- ACL and extended attributes;
- quarantine and restore audit records.

Evidence is stored in:
tests/active-response/evidence/adapter-manual-20261219/

Direct invocation does not prove execution through wazuh-execd.

The 100038 Active Response trigger remains unconfigured
until the real wazuh-execd invocation test is prepared.
