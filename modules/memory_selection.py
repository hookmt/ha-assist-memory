"""Eksperymentalny dobór pamięci dla integracji HA."""
import re
from datetime import datetime

from .alexa_engine import STOP_WORDS, polish_stem

MAX_CONTEXT_CHARS = 8000
QUERY_BATCH_SIZE = 32
MAX_QUERY_TERMS = 256


def select_memory(conn, query, *, localize=lambda dt: dt, limit=MAX_CONTEXT_CHARS):
    """Zwróć pełny blok albo ogólne + wszystkie pasujące, bez cichego ucinania.

    Wywołujący odpowiada za obsługę błędów SQLite i informację o niedostępności.
    Dla spójności wielokrotnych odczytów wywołujący otwiera transakcję odczytu.
    """
    def render(row):
        created = datetime.fromisoformat(row['created_at'].replace('Z', '+00:00'))
        local = localize(created).strftime('%Y-%m-%d %H:%M:%S')
        return f"{row['title']}={row['content']}\nUtworzono w czasie lokalnym HA: {local}"

    rows = conn.execute("SELECT id,title,content,created_at,tags FROM memory_items WHERE project=? AND status=? ORDER BY id", ('ALEXA','aktywny')).fetchall()
    if not rows:
        return {'mode':'empty','body':'Brak aktywnych zasad i informacji.','count':0}
    full = '\n'.join(render(row) for row in rows)
    if len(full) <= limit:
        return {'mode':'full','body':full,'count':len(rows),'included_ids':[row['id'] for row in rows]}

    general = [row for row in rows if 'dzial_ogolne' in (row['tags'] or '').split()]
    general_ids = {row['id'] for row in general}
    general_text = '\n'.join(render(row) for row in general)
    def warning(message, fallback='Nie wszystkie informacje pamięci zmieściły się w limicie. Nie zgaduj; poproś o pomoc.'):
        combined = general_text + ('\n' if general_text else '') + message
        if len(combined) > limit:
            combined = general_text + ('\n' if general_text else '') + fallback
        if len(combined) > limit:
            return 'Zasady ogólne i ostrzeżenie nie mieszczą się w limicie. Nie zgaduj; poproś o pomoc.'
        return combined
    if len(general_text) > limit:
        return {'mode':'general_overflow','body':'Zasady ogólne przekraczają limit pamięci. Nie zgaduj; poproś o pomoc.','count':len(general)}

    words = [w for w in re.findall(r'\w+', str(query).lower()) if w not in STOP_WORDS]
    terms = list(dict.fromkeys(polish_stem(w) for w in words if polish_stem(w)))
    if not terms:
        return {'mode':'no_query','body':warning('Nie można wyszukać pamięci dla tego polecenia. Nie zakładaj, że brak pasujących wpisów.'), 'count':len(general)}
    if len(terms) > MAX_QUERY_TERMS:
        return {'mode':'query_too_long','body':warning('Zapytanie zbyt długie do pełnego wyszukania. Poproś o doprecyzowanie.'), 'count':len(general)}
    matched_ids = set()
    for offset in range(0, len(terms), QUERY_BATCH_SIZE):
        expression = ' OR '.join('"' + t.replace('"', '""') + '"*' for t in terms[offset:offset+QUERY_BATCH_SIZE])
        matches = conn.execute("""SELECT m.id FROM memory_items_fts f JOIN memory_items m ON f.item_id=m.id
            WHERE memory_items_fts MATCH ? AND m.project=? AND m.status=? ORDER BY rank, m.id""", (expression,'ALEXA','aktywny')).fetchall()
        matched_ids.update(r['id'] for r in matches)
    relevant = [row for row in rows if row['id'] in matched_ids and row['id'] not in general_ids]
    selected = general + relevant
    body = '\n'.join(render(row) for row in selected)
    if len(body) > limit:
        titles='\n'.join('- '+row['title'] for row in rows if row['id'] not in general_ids)
        candidate=warning('Wyniki przekraczają limit. Oto pełny spis pozostałych tytułów; w razie potrzeby odczytaj dokładny wpis narzędziem pamiec_odczytaj.\n'+titles)
        included = [row['id'] for row in general] if candidate.startswith(general_text) and general_text else []
        return {'mode':'matches_overflow','body':candidate,'count':len(selected),'included_ids':included}
    remaining=[row for row in rows if row['id'] not in general_ids and row['id'] not in matched_ids]
    if remaining:
        titles='\n'.join('- '+row['title'] for row in remaining)
        hint='Pozostałe wpisy (pełny spis tytułów). Jeśli mogą być potrzebne, odczytaj je narzędziem pamiec_odczytaj:\n'+titles
        candidate=body+('\n' if body else '')+hint
        if len(candidate)<=limit:
            body=candidate
        else:
            note='Spis pozostałych tytułów nie zmieścił się w limicie. Wyszukiwanie może pominąć wpisy; nie zakładaj, że pamięć jest kompletna.'
            if len(body)+1+len(note)<=limit:
                body=body+'\n'+note
            else:
                return {'mode':'index_overflow','body':warning(note),'count':len(selected)}
    elif not relevant:
        body = warning('Wyszukiwanie nie znalazło innych wpisów. Nie jest to dowód ich braku.')
    return {'mode':'selected','body':body,'count':len(selected),'matched_count':len(relevant),'index_count':len(remaining),'included_ids':[row['id'] for row in selected]}
