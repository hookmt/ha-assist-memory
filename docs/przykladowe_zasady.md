# Przykładowe zasady ogólne

Zasady ogólne opisują sposób postępowania asystenta w różnych sytuacjach. Mogą pomóc mu zastosować właściwy scenariusz, ale pozostają instrukcjami dla modelu, a nie gwarantowanym mechanizmem kontroli. Dostosuj je do swojego domu i sprawdź w praktyce.

Projekt **nie dodaje tych zasad automatycznie**. Jeśli chcesz je wykorzystać, zapisz każdą osobno, na przykład mówiąc „Zapisz w pamięci zasadę ogólną” i dyktując treść. Sprawdź potem, jak asystent ją zapisał. Samo podyktowanie treści bez polecenia zapisu może zostać potraktowane jako polecenie do wykonania.

## 1. Pomieszczenie źródłowe i docelowe

> Przy każdym poleceniu ustal osobno pomieszczenie źródłowe, czyli pomieszczenie satelity, który przyjął polecenie, oraz pomieszczenie docelowe. Jawnie wskazane pomieszczenie jest celem. Jeśli go nie podano, celem jest pomieszczenie źródłowe. Nie ustalaj bieżącej lokalizacji na podstawie wcześniejszych wiadomości ani treści zapisanej zasady. Przed zastosowaniem zasady pamięci sprawdź jej warunki lokalizacji. Jeśli nie można potwierdzić wymaganego warunku, dopytaj.

**Po co:** to samo „włącz światło” albo „dobranoc” może oznaczać inne działanie w salonie i sypialni. Polecenie „włącz światło w kuchni” wskazuje z kolei cel wprost. Pomieszczenie satelity to źródło polecenia, a nie pewność, gdzie fizycznie znajduje się osoba mówiąca.

**Co sprawdzono:** w instalacji autora zasada pomogła rozróżnić polecenia i scenariusze zależne od pomieszczenia. Nie potwierdza to wszystkich kombinacji satelitów, sformułowań i stanów urządzeń. Sprawdź osobno pomieszczenie źródłowe, cel wskazany wprost, nową rozmowę i sytuację, gdy źródło nie jest znane.

## 2. Daty względne w zapisach pamięci

> Przy zapisywaniu zdarzenia zamieniaj względne określenia czasu na konkretną datę według lokalnego czasu Home Assistant. Jeśli określenie jest niejednoznaczne, zapytaj przed zapisem. Przy odczycie starszego wpisu wylicz datę względem jego utworzenia, nie daty bieżącej ani ostatniej modyfikacji. Jeśli brak wiarygodnej daty odniesienia, nie zgaduj. Rozróżniaj datę zdarzenia, utworzenia wpisu i ostatniej zmiany.

**Po co:** słowo „wczoraj” zapisane w notatce nie powinno zmieniać znaczenia każdego dnia. Na przykład, jeśli 10 maja zapisano „wczoraj wymieniłem filtr”, chodzi o 9 maja, a nie o dzień przed późniejszym pytaniem.

**Ograniczenie:** ta zasada jest eksperymentalna. W testach model powtarzał „przedwczoraj”, mimo że potrafił podać datę utworzenia i w innej rozmowie poprawnie ją wyliczyć. Najpewniejsza praktyka na teraz to **podać konkretną datę już podczas zapisu**. Nie zakładaj, że model zawsze przeliczy ją poprawnie lub że czas utworzenia wpisu jest właściwą podstawą dla każdego zdarzenia.

## Zanim dodasz kolejne zasady

- Zapisuj zasadę jako osobny wpis z rodzajem „zasada” i działem „ogólne”, jeśli ma zastosowanie w całym domu.
- Nie traktuj zasad z pamięci jako sposobu nadawania uprawnień lub zastępowania zabezpieczeń Home Assistant.
- Sprawdź, czy nowa zasada nie przeczy istniejącym, a przy zmianie poproś o modyfikację zamiast tworzenia duplikatu.
- Przykłady nie zawierają nazw Twoich urządzeń. Konkretne scenariusze i powiązania z nimi ustal w swojej instalacji.
