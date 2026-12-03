# Project 03 / Project 05 — integracja FIM

**Data weryfikacji:** 2026-11-29  
**Zakres:** wykluczenie bezpośrednich plików Project 05 z ogólnej reguły FIM Project 03.

## Zmiana w regule Project 03

Reguła `100030` pozostaje ogólną regułą bazową FIM i nadal dziedziczy po natywnych
regułach Wazuh `550`, `553` i `554`. Dodany warunek pola `file` pomija wyłącznie
bezpośrednie pliki w katalogu:

```text
/opt/wazuh-malware-lab/incoming/<nazwa_pliku>
```

Wzorzec zastosowany w regule:

```regex
^(?!/opt/wazuh-malware-lab/incoming/[^/]+$).+
```

Dzięki temu zdarzenia dotyczące bezpośrednich plików w `incoming` mogą zostać
obsłużone przez dedykowane reguły Project 05 `100051` (CREATE), `100052` (MODIFY)
i `100053` (DELETE), zamiast przez ogólną regułę `100030`.

Wykluczenie nie obejmuje podkatalogów, np. `incoming/nested/file.txt`.
Pozostałe ścieżki Project 03 nie są objęte tym wyjątkiem. Reguły `100031–100037`
nie są modyfikowane przez tę zmianę.

## Potwierdzony test live Project 05

**Agent:** `my-agent`, ID `001`  
**Manager:** `my-server`  
**Plik testowy:**
`/opt/wazuh-malware-lab/incoming/p05-final-validation.txt`

Manager odebrał trzy alerty z oczekiwanego zestawu reguł:

| Operacja | Rule ID | Poziom | `syscheck.event` | Wynik |
|---|---:|---:|---|---|
| CREATE | `100051` | 3 | `added` | PASS |
| MODIFY | `100052` | 3 | `modified` | PASS |
| DELETE | `100053` | 3 | `deleted` | PASS |

Szczegóły widoczne w odebranych alertach:

- CREATE: `2026-11-29T18:07:59`; pusty plik, SHA-256
  `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
- MODIFY: `2026-11-29T18:08:04`; rozmiar `53` bajty, SHA-256 po zmianie
  `17e591416263b50598def2c0a0e6d42e9dfa6cd0a1944d1d67f33187007ab3b3`.
- DELETE: `syscheck.event=deleted`; alert zachował SHA-256 zmodyfikowanego pliku
  `17e591416263b50598def2c0a0e6d42e9dfa6cd0a1944d1d67f33187007ab3b3`.

Wszystkie trzy alerty miały `agent.id=001` i wskazywały tę samą ścieżkę.
Alerty `5402` dotyczące wykonania poleceń `sudo` nie są traktowane jako dowód FIM.

## Granice tego potwierdzenia

Ten test potwierdza live routing zdarzeń Project 05 do reguł `100051–100053`.
Nie jest odbiorem wszystkich scenariuszy Project 03 i nie zamyka jego statusu.
Project 03 nadal wymaga własnego aktualnego rerunu, w tym weryfikacji reguł
`100030–100037`, Who-data, korelacji `100034` oraz osobnych dowodów `100036`
i `100037`.

Po wdrożeniu źródłowej zmiany należy sprawdzić, czy XML w repozytorium i plik
reguł na Managerze są identyczne (np. przez SHA-256), a następnie wykonać
kontrolny test zwykłej zmiany w `/opt/wazuh-fim-lab/watch`, aby potwierdzić,
że `100030` nadal obsługuje pozostały zakres Project 03.
