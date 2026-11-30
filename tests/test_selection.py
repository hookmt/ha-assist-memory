import sys
import json
import subprocess
import tempfile
import types
from pathlib import Path

here=Path(__file__).resolve().parents[1] / 'modules'
pkg=types.ModuleType('alexa_test');pkg.__path__=[str(here)];sys.modules[pkg.__name__]=pkg
from alexa_test.alexa_engine import MemoryEngine
from alexa_test.memory_selection import select_memory

with tempfile.TemporaryDirectory() as folder:
    db=Path(folder)/'synthetic.db'; e=MemoryEngine(str(db))
    try:
        def add(title,content,tags=None):
            return e.save_memory(project='ALEXA',title=title,content=content,source_ref='test',tags=tags or [],author='test',entry_type='zasada')
        add('Zasada ogólna lokalizacji','Ustal źródło polecenia.', ['dzial_ogolne'])
        first=add('Dobranoc salon','Gdy dobranoc, wyłącz światło salonu.')
        second=add('Dobranoc sypialnia','Gdy dobranoc, wyłącz światło sypialni.')
        initial=select_memory(e.conn,'dobranoc')
        assert initial['mode']=='full' and 'Dobranoc salon' in initial['body'] and 'Dobranoc sypialnia' in initial['body']
        prefix_length=sum(len(row['title'])+len(row['content']) for row in e.conn.execute("SELECT title,content FROM memory_items"))
        for i in range(40):add(f'Próba {i}',('Wpis testowy dotyczący fikcyjnego tematu. ' * 11)+str(i))
        expanded_length=sum(len(row['title'])+len(row['content']) for row in e.conn.execute("SELECT title,content FROM memory_items"))
        assert expanded_length > 16000
        a=select_memory(e.conn,'dobranoc')
        assert a['mode']=='selected' and a['matched_count']==2 and len(a['body'])<=8000
        assert all(x in a['body'] for x in ('Zasada ogólna lokalizacji','Dobranoc salon','Dobranoc sypialnia'))
        no_query=select_memory(e.conn,'w i na')
        assert no_query['mode']=='no_query' and 'Nie można wyszukać' in no_query['body']
        batch=select_memory(e.conn,' '.join('wyraz'+str(i) for i in range(40))+' dobranoc')
        assert batch['matched_count']==2
        too_long=select_memory(e.conn,' '.join('wyraz'+str(i) for i in range(300)))
        assert too_long['mode']=='query_too_long'
        e.conn.execute("UPDATE memory_items SET status='wycofany' WHERE id=?",(second,));e.conn.commit()
        b=select_memory(e.conn,'dobranoc')
        assert b['matched_count']==1 and 'Dobranoc sypialnia' not in b['body']
        c=select_memory(e.conn,'nieistniejącesłowo')
        assert c['mode']=='selected' and 'pełny spis tytułów' in c['body'] and 'Dobranoc salon' in c['body']
        synonym=select_memory(e.conn,'zgaś lampę')
        assert synonym['matched_count']==0 and 'Dobranoc salon' in synonym['body'], 'Synonim nie pasuje do FTS, ale tytuł musi być w spisie'
        for i in range(30):add(f'Dobranoc przypadek {i}',('Treść fikcyjna dodatkowego wyniku. ' * 12)+str(i))
        d=select_memory(e.conn,'dobranoc')
        assert d['mode']=='matches_overflow' and 'przekraczają limit' in d['body'] and 'Zasada ogólna lokalizacji' in d['body']
        assert len(d['body'])<=8000
        # Długi spis wyników nie może usunąć ogólnych zasad ani wskazywać
        # ich jako załączonych, jeśli w paczce pozostało samo ostrzeżenie.
        for i in range(90):add('Dobranoc '+str(i)+'X'*90, 'Fikcyjna treść. '*35)
        overflow=select_memory(e.conn,'dobranoc')
        assert overflow['mode']=='matches_overflow'
        assert 'Zasada ogólna lokalizacji' in overflow['body']
        assert 'Nie wszystkie informacje pamięci' in overflow['body']
        assert len(overflow['body'])<=8000
        for i in range(20):add(f'Ogólna {i}','Zasada ogólna. '*50,['dzial_ogolne'])
        g=select_memory(e.conn,'dobranoc')
        assert g['mode']=='general_overflow' and 'Zasady ogólne przekraczają' in g['body']
        print('PASS: mała baza, >2x limit, oba scenariusze, ogólne, status, brak wyniku i nadmiar wyników')
        print('OGRANICZENIE: synonim „zgaś lampę” nie trafia w FTS; tytuł jest dostępny w spisie.')
    finally:e.conn.close()
