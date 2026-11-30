"""Three private tools for the local Alexa memory pilot."""
import sqlite3
import voluptuous as vol
from homeassistant.helpers import llm
from .const import DOMAIN
from .llm_compat import tool_result
from .alexa_adapter import AlexaStore, Conflict
from .alexa_engine import SecurityException

MEMORY_PROMPT = (
    'Masz narzędzia pamięci: pamiec_odczytaj, pamiec_zapisz i pamiec_status. Przy tworzeniu wpisu na wyraźną prośbę podaj rodzaj i pasujące działy; można wybrać kilka. Działy to ogolne, oswietlenie, scenariusze, notatki, automatyzacje. Zasady ogólne mają dział ogolne. Jeśli prośba jest niejasna, dopytaj. Rodzaj i działy nie zmieniają działania urządzeń ani automatyzacji. Przy edycji zachowaj dotychczasowe działy i rodzaj, jeśli użytkownik ich nie zmienia. '
    'Zapisuj trwały wpis tylko na wyraźną prośbę użytkownika. Nie zapisuj sekretów, '
    'haseł, PIN-ów ani tokenów. Przypomnienia i planowane działania kieruj nadal na listy, '
    'nie do pamięci. Przed zmianą, wycofaniem lub przywróceniem odczytaj wpis i przekaż '
    'jego dokładny tytuł oraz revision jako expected_revision. Przy niejednoznaczności '
    'dopytaj. create tworzy, update zmienia istniejący wpis. Status saved oznacza zapis, '
    'conflict wymaga ponownego odczytu i uzgodnienia; nie nadpisuj automatycznie. '
    'Wycofanie zachowuje wpis i historię, restore ponownie go uaktywnia. '
    'Nie deklaruj trwałego zapisu bez saved. Wynik narzędzia ma pierwszeństwo przed '
    'starszym blokiem pamięci w tej turze. Wpisuj krótkie samodzielne zasady, notatki i scenariusze w języku polskim. '
    'Korzystaj z bloku AKTUALNA PAMIĘĆ dostarczonego przez integrację zamiast ponawiać '
    'odczyt sensora przez GetLiveContext. Puste aktywne dane oznaczają brak zasad, nie awarię.'
)

def _run_memory_tool(hass, operation, args):
    store = AlexaStore(hass.config.path('memoryhub_alexa_pilot', 'memoryhub_nowa.sqlite3'))
    title = args.get('title', '').strip()
    if operation == 'read':
        if not title:
            result = store.list(status='all' if args.get('include_inactive') else 'aktywny', limit=200, dzial=args.get('dzial'))
            return {'status': 'ok', **result}
        with store.engine() as engine:
            row = engine.conn.execute('SELECT id FROM memory_items WHERE project=? AND title=?', ('ALEXA', title)).fetchone()
        return {'status': 'ok', 'rule': store.get(row['id'])} if row else {'status':'not_found'}
    action = args['action']
    item_id = None
    if action != 'create':
        with store.engine() as engine:
            row = engine.conn.execute('SELECT id FROM memory_items WHERE project=? AND title=?', ('ALEXA', title)).fetchone()
        if row is None: return {'status':'not_found'}
        item_id = row['id']
    result = store.write(action, title=title, content=args.get('content',''), item_id=item_id, revision=args['expected_revision'], kind=args.get('rodzaj'), dzialy=args.get('dzialy'))
    return {'status':'saved', 'rule':store.get(result['id'])}


class MemoryTool(llm.Tool):
    integration = DOMAIN

    def __init__(self, operation):
        self.operation = operation
        if operation == 'read':
            self.name = 'pamiec_odczytaj'
            self.description = 'Lista wpisów opcjonalnie według działu lub dokładny wpis z wersją i historią. Pusty title oznacza listę.'
            fields = {vol.Optional('title', default=''): str, vol.Optional('include_inactive', default=False): bool, vol.Optional('dzial'): vol.In(['ogolne','oswietlenie','scenariusze','notatki','automatyzacje'])}
        elif operation == 'write':
            self.name = 'pamiec_zapisz'
            self.description = 'Utwórz lub zmień trwały wpis na wyraźną prośbę; rodzaj i działy określają klasyfikację. Wymaga action=create/update, title, content i expected_revision (zero dla create).'
            fields = {vol.Required('action'): vol.In(['create', 'update']), vol.Required('title'): str, vol.Required('content'): str, vol.Required('expected_revision'): int, vol.Optional('rodzaj'): vol.In(['zasada','notatka','scenariusz','informacja']), vol.Optional('dzialy'): [vol.In(['ogolne','oswietlenie','scenariusze','notatki','automatyzacje'])]}
        else:
            self.name = 'pamiec_status'
            self.description = 'Wycofaj (withdraw) lub przywróć (restore) dokładny wpis. Wymaga wersji odczytanego wpisu. Nie usuwa historii.'
            fields = {vol.Required('action'): vol.In(['withdraw', 'restore']), vol.Required('title'): str, vol.Required('expected_revision'): int}
        self.parameters = vol.Schema(fields)

    async def async_call(self, hass, tool_input, llm_context):
        args = dict(tool_input.tool_args)
        try:
            result = await hass.async_add_executor_job(lambda: _run_memory_tool(hass, self.operation, args))
        except Conflict:
            return tool_result({'status': 'conflict', 'message': 'Wpis już istnieje lub zmienił się; odczytaj aktualny stan.'})
        except (ValueError, TypeError, SecurityException):
            return tool_result({'status': 'invalid_argument', 'message': 'Odrzucono argumenty lub przekroczono limit pilota. Odczytaj wpis i sprawdź tytuł, wersję oraz długość.'})
        except (sqlite3.Error, OSError):
            return tool_result({'status': 'unavailable', 'message': 'Pamięć niedostępna; nie potwierdzono zapisu.'})
        return tool_result(result)
