# Projekt 00 — bezpieczeństwo, scope i rollback

## Granice bezpieczeństwa
Nie używaj docker system prune, docker compose down -v ani szerokiego czyszczenia Dockera na my-server — działa tam osobny stack Tracecat/Temporal. Nie używaj git reset --hard, git clean, global stash ani nie nadpisuj konfiguracji ossec.conf pełnym przykładem. Wszystkie pliki konfiguracyjne traktuj jako fragmenty/merge, a przed zmianą rób kopię i porównuj diff.

## Procedura przed zmianą

1. `git status --short` — upewnij się, że nie nadpiszesz cudzych/unrelated zmian.
2. Zapisz aktualny commit SHA i utwórz branch roboczy.
3. Zrób backup tylko plików, które rzeczywiście zmieniasz; na VM wykonaj kopię konfiguracji z timestampem.
4. Przetestuj składnię i analizę konfiguracji przed restartem.
5. Restartuj tylko wymagany komponent i natychmiast sprawdź jego status/logi.
6. Przeprowadź test live na kontrolowanym fixture i sprawdź recovery.

## Rollback

- Przy błędzie zatrzymaj dalsze testy i zachowaj logi.
- Przywróć wyłącznie kopię pliku zmienionego w tym zadaniu; nie przywracaj całego starego `ossec.conf`, jeśli zawiera inne aktualne ustawienia.
- Ponownie wykonaj walidację konfiguracji i status usług.
- W przypadku kwarantanny nie usuwaj payloadu. Przywróć go przez udokumentowaną komendę restore lub pozostaw do ręcznej analizy.
- W Git cofaj wyłącznie własny commit/plik w branchu roboczym; nie używaj `git reset --hard` ani `git clean`.

## Pliki i dane, których nie wolno publikować

Nie commituj API keys, service account keys, haseł, client.keys, private keys, tokenów, niezanonimizowanych danych osobowych ani surowych logów zawierających sekrety.