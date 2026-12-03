# Pamięć dla asystenta Home Assistant (projekt eksperymentalny)

### Twój asystent głosowy może zapamiętać, jak lubisz korzystać z domu

Rozmawiasz ze swoim asystentem Home Assistanta i ustalacie, co ma się wydarzyć, kiedy powiesz „dobranoc”. Chcesz później zmienić ten scenariusz albo stworzyć inny dla drugiego pomieszczenia.

Ten projekt pomaga asystentowi **zapisywać zasady, informacje i scenariusze na później**. Możesz o nie zapytać, poprosić o zmianę, wycofanie lub przywrócenie. Dzięki temu nie musisz za każdym razem tłumaczyć wszystkiego od początku.

### Do czego może się przydać?

- **Scenariusze dla pomieszczeń.** Poproś o zapisanie osobnych wersji „dobranoc” dla salonu i sypialni. Asystent może później wykorzystać właściwy zapis, jeśli poprawnie rozpozna kontekst i dostępne urządzenia.
- **Domowe zasady i wskazówki.** Zachowaj informacje i ustalenia, które mogą się przydać w kolejnych rozmowach.
- **Zmiana zdania.** Jeśli potrzeby się zmienią, poproś o aktualizację albo wycofanie wpisu. Baza zachowuje historię zmian.

W domu autora sprawdzono zapis i edycję scenariuszy. Autor potwierdza, że „dobranoc” działa w kilku pomieszczeniach, a polecenie odtwarzania na WiiM najpierw włącza amplituner Denon. To **wczesny prototyp**, nie gotowy dodatek ani gwarancja prawidłowego działania w innej instalacji. Wymaga dostosowania i testów. Przypomnienia pozostają w dotychczasowym systemie, a nie w pamięci.

Baza jest lokalna, ale aktywne informacje z pamięci są przekazywane skonfigurowanemu dostawcy modelu podczas rozmowy. Asystent może błędnie zrozumieć lub zastosować zapis, dlatego ważne zasady i działania trzeba sprawdzać.

To wczesny prototyp trwałej pamięci dla asystenta głosowego Home Assistant, korzystającego z niezależnej [integracji DeepSeek Conversation](https://github.com/leofleischmann/Homeassistant-Deepseek-Integration). Repozytorium przygotowano do rozmowy i testów z autorem integracji. Nie jest to jej oficjalna funkcja, gotowy dodatek HACS ani uniwersalny instalator.

## Po co powstał

Asystent potrafi rozmawiać i obsługiwać dom, ale jego kontekst rozmowy jest ograniczony. Prototyp zapisuje w lokalnej bazie SQLite zasady, notatki i scenariusze. Użytkownik może poprosić o ich zapisanie, odczytanie, zmianę, wycofanie lub przywrócenie. Przypomnienia i zaplanowane działania pozostają w dotychczasowym systemie przypomnień.

Przykładowo można zapisać osobne scenariusze „dobranoc” dla dwóch pomieszczeń. W domu autora scenariusz działa w kilku pomieszczeniach; nie jest to gwarancja, że model dobrze rozpozna każdy warunek lub urządzenie w innym domu.

## Co zmieniono w DeepSeek Conversation

Poprawka dotyczy wersji **1.9.0**, tagu `1.9.0` i commitu `f1b3380724ac00cbb9863322ade91269d534f480`. Zmienia `agent_tools.py`, `conversation.py` i `chat_session.py`, aby udostępnić narzędzia pamięci i podawać aktualne aktywne wpisy przed turą Assist oraz pomiędzy wywołaniami narzędzi. Cztery dodatkowe moduły obsługują bazę, historię zmian, narzędzia rozmowy i eksperymentalny dobór wpisów. Zadania AI Task nie otrzymują tego bloku pamięci.

Wpisy mają typ, na przykład zasadę, notatkę lub scenariusz, oraz mogą należeć do wielu działów. Są to znaczniki, a nie osobne bazy. Powyżej limitu dział ogólne wskazuje zasady stale uwzględniane w paczce, jeśli się mieszczą. Istnieje też widok w Home Assistant dla instalacji autora, lecz nie został przygotowany jako uniwersalny element tego repozytorium.

## Co sprawdzono i czego jeszcze nie

W instalacji autora Alexa zapisała scenariusze dla różnych pomieszczeń, przypisała je do działów i zmieniła jeden z zachowaniem historii. Autor potwierdza, że „dobranoc” działa w kilku pomieszczeniach, a polecenie odtwarzania na WiiM najpierw włącza amplituner Denon. Syntetycznie sprawdzono obsługę bazy, działów, historii i konfliktów wersji. Nie przeprowadzono pełnej instalacji na czystym, niezależnym systemie ani rzeczywistego odtwarzania produkcyjnej bazy.

Baza znajduje się na HAOS, ale jej aktywne wpisy trafiają do dostawcy modelu podczas rozmowy. Proste filtry nie zapewniają pełnej ochrony sekretów ani rozpoznawania osoby mówiącej. Model może błędnie zastosować zasadę. Blok pamięci ma limit 8000 znaków. Gdy cała pamięć się nie mieści, selektor próbuje przekazać zasady ogólne, wszystkie wyniki wyszukiwania po słowach z trzech ostatnich wypowiedzi oraz spis pozostałych tytułów, jeśli jest miejsce. Synonimy mogą nie pasować, a zbyt wiele trafień może przekroczyć limit. Odczyt i zastosowanie właściwego wpisu przez model nie są gwarantowane. Aktualizacja integracji DeepSeek może nadpisać poprawkę.

## Przykładowe zasady ogólne

[Zasady dotyczące pomieszczeń i dat](docs/przykladowe_zasady.md) można świadomie dopasować i zapisać w pamięci. Zasada dat pozostaje eksperymentalna.

## Dokumenty

- [Architektura i dokładny opis modyfikacji](docs/DESIGN.md)
- [Testy, wyniki i ograniczenia](docs/TESTING.md)
- [Ręczne uruchomienie eksperymentu](docs/INSTALACJA.md)
- [Pomoc agenta AI w instalacji](AGENT_SETUP.md)
- [Wersja angielska](README.md)

Projekt nie jest oficjalnie powiązany z twórcą integracji ani Home Assistant. Zmodyfikowane fragmenty integracji pozostają objęte informacją o prawach autora i licencją [UPSTREAM_LICENSE](UPSTREAM_LICENSE), a nasz wkład licencją [LICENSE](LICENSE).
