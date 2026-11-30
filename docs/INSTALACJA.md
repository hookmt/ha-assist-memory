# Ręczne uruchomienie eksperymentu

**To instrukcja robocza, której nie przeprowadzono w całości na czystym systemie.** Projekt zmienia kod istniejącej integracji i może przerwać działanie Assist. Obecne komunikaty, nazwy działów i instrukcje narzędzi są po polsku. Jeśli nie masz pewności co do któregoś kroku, poproś osobę doświadczoną albo [agenta AI](../AGENT_SETUP.md) o pomoc.

## Zanim zaczniesz

1. Potrzebujesz działającego Home Assistanta oraz integracji DeepSeek Conversation **1.9.0**. Wersję możesz sprawdzić w jej pliku `manifest.json`. Poprawkę porównano z tagiem `1.9.0`, commit `f1b3380724ac00cbb9863322ade91269d534f480`. Nie potwierdzono zgodności z inną wersją.
2. Wykonaj pełną kopię HA i upewnij się, że wiesz, jak ją odtworzyć. Zachowaj też kopię aktualnego katalogu `custom_components/deepseek_conversation` poza aktywną konfiguracją. Dzięki temu będzie można przywrócić oryginalną integrację.
3. Potrzebujesz dostępu do plików `/config`, terminala, Git oraz Pythona 3 z SQLite i rozszerzeniem FTS5. Sprawdź, jakie konto systemowe uruchamia HA i czy może zapisywać w katalogu bazy. Konto użytkownika HA nie musi być kontem SSH ani kontem systemowym.
4. Zdecyduj, gdzie będziesz przechowywać **spójną, oddzielną kopię bazy**. Aktywne wpisy będą wysyłane do dostawcy modelu. Pierwsze testy wykonuj na fikcyjnych danych.

## Przygotuj kopię integracji

1. Pobierz to repozytorium oraz oryginalne repozytorium integracji DeepSeek w wersji `1.9.0` do katalogu roboczego poza żywym `/config`. W poniższych poleceniach `MEMORY_REPO` oznacza ścieżkę do tego projektu, a `UPSTREAM_COPY` do kopii integracji. Zastąp je właściwymi ścieżkami w swoim systemie.
2. Przejdź do katalogu kopii integracji. W terminalu obsługującym poniższą składnię uruchom `git apply --check "$MEMORY_REPO/patches/deepseek-1.9.0.patch"`. Jeśli pojawi się błąd, przerwij. Nie wymuszaj poprawki dla innej wersji.
3. Uruchom `git apply "$MEMORY_REPO/patches/deepseek-1.9.0.patch"`. Następnie skopiuj cztery pliki `.py` z naszego katalogu `modules/` do `custom_components/deepseek_conversation/` w kopii integracji.
4. Przejrzyj zmiany. Pamięć jest dodawana warunkowo dla wybranej przez integrację usługi HA Assist API; konfiguracja na innym systemie wymaga sprawdzenia. To nie jest osobny dodatek HACS.
5. W katalogu tego projektu wykonaj `python tests/test_store.py` oraz `python -m compileall -q modules`. Pierwsze polecenie bada sztuczną bazę, drugie składnię modułów. Żadne nie sprawdza jeszcze działania HA ani modelu.

## Utwórz pustą bazę

Kod szuka obecnie bazy pod stałą ścieżką `/config/memoryhub_alexa_pilot/memoryhub_nowa.sqlite3`. Na hoście HA, z dostępem do tego repozytorium i odpowiedniego Pythona, uruchom:

```sh
python3 tools/init_memory.py /config/memoryhub_alexa_pilot/memoryhub_nowa.sqlite3
```

Skrypt nie nadpisze istniejącego pliku. Jeśli baza już istnieje, zatrzymaj się i ustal, do czego służy. Zapewnij procesowi HA prawa odczytu i zapisu katalogu oraz bazy. Komunikat `integrity_check=ok` potwierdza tylko kontrolę nowej pustej bazy. Nie potwierdza połączenia z HA.

## Wgraj i sprawdź

1. Po zabezpieczeniu oryginalnej integracji i pełnej kopii HA wgraj przygotowany katalog `custom_components/deepseek_conversation` do odpowiadającego mu katalogu w `/config`. Nie kopiuj katalogu `.git`, cudzych baz ani plików z hasłami. Zrestartuj Home Assistant, żeby wczytał nowy kod. Wybierz moment, w którym przerwa w działaniu jest dopuszczalna.
2. Sprawdź w logach HA, czy integracja uruchomiła się bez błędów i czy asystent odpowiada. Jeśli trzeba, skonfiguruj agenta tak, aby korzystał z HA Assist API. Działanie tego kroku wymaga potwierdzenia w Twojej instalacji.
3. W czacie wyraźnie poproś o **zapisanie** fikcyjnej notatki. Następnie poproś o jej odczytanie i zmianę. Sprawdź w szczegółach wywołanie narzędzia, status `saved`, numer rewizji i dział. Samo słowo „zrobione” nie potwierdza zapisu. Głos przetestuj osobno.
4. Jeśli brakuje narzędzi, integracja nie wstaje lub wynik jest inny od oczekiwanego, przerwij test. Nie ponawiaj w ciemno poleceń sterujących rzeczywistymi urządzeniami.

## Kopia i powrót

Adapter ma metodę spójnego backupu SQLite, ale projekt nie tworzy jeszcze automatycznych kopii. Zatrzymaj HA lub użyj sprawdzonej procedury online-backup SQLite, zweryfikuj integralność i skopiuj wynik na inne urządzenie. Kopia samego aktywnego pliku bazy przy włączonym WAL może nie zawierać wszystkich zmian. Odtwarzanie przetestuj na osobnej kopii.

Jeśli chcesz przywrócić poprzedni stan, najpierw zachowaj spójną kopię nowych wpisów. Zatrzymaj HA, odtwórz oryginalny katalog integracji z kopii i uruchom HA. Oryginalna integracja nie będzie korzystać z tej bazy. Nie usuwaj jej ani nie nadpisuj, dopóki nie sprawdzisz wyniku powrotu.
