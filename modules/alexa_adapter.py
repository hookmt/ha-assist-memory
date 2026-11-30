"""Prototyp adaptera H2 dla Alexy. Nie podłączać do produkcji bez testów HA."""
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from .alexa_engine import MemoryEngine

class Conflict(ValueError): pass

DZIALY = ('ogolne', 'oswietlenie', 'scenariusze', 'notatki', 'automatyzacje')
RODZAJE = ('zasada', 'notatka', 'scenariusz', 'informacja')

def validate_dzialy(dzialy):
    if not isinstance(dzialy, list) or any(not isinstance(x, str) or x not in DZIALY for x in dzialy):
        raise ValueError('Nieprawidłowy dział')
    return list(dict.fromkeys(dzialy))


class AlexaStore:
    def __init__(self, path):
        self.path = Path(path)
        if not self.path.is_file(): raise FileNotFoundError('Brak bazy pamięci')

    @contextmanager
    def engine(self):
        e = MemoryEngine(str(self.path))
        try: yield e
        finally: e.conn.close()

    def initialize_history(self):
        with self.engine() as e:
            e.conn.executescript("""
            CREATE TABLE IF NOT EXISTS alexa_revisions(item_id TEXT PRIMARY KEY, revision INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS alexa_events(id INTEGER PRIMARY KEY, item_id TEXT NOT NULL, revision INTEGER NOT NULL, action TEXT NOT NULL, at TEXT NOT NULL, snapshot TEXT NOT NULL, UNIQUE(item_id,revision));
            """)
            e.conn.execute('BEGIN IMMEDIATE')
            try:
                rows=e.conn.execute('SELECT * FROM memory_items WHERE id NOT IN (SELECT item_id FROM alexa_revisions)').fetchall()
                for row in rows:
                    item=dict(row); e.conn.execute('INSERT INTO alexa_revisions VALUES (?,1)',(item['id'],)); e.conn.execute('INSERT INTO alexa_events(item_id,revision,action,at,snapshot) VALUES (?,1,?,?,?)',(item['id'],'initial',datetime.now(timezone.utc).isoformat(),json.dumps(item,ensure_ascii=False)))
                e.conn.commit()
            except: e.conn.rollback(); raise

    def get(self, item_id):
        with self.engine() as e:
            row=e.conn.execute('SELECT m.*,r.revision FROM memory_items m JOIN alexa_revisions r ON r.item_id=m.id WHERE m.id=?',(item_id,)).fetchone()
            if not row: return None
            item=dict(row); item['history']=[dict(x) for x in e.conn.execute('SELECT revision,action,at,snapshot FROM alexa_events WHERE item_id=? ORDER BY revision',(item_id,))]; return item

    def search(self, text, limit=10):
        with self.engine() as e: return e.search_index(text,project='ALEXA',limit=limit)

    def list(self, status='all', limit=50, offset=0, dzial=None):
        if dzial is not None: validate_dzialy([dzial])
        with self.engine() as e:
            if status not in ('all','aktywny','wycofany','zastapiony') or type(limit) is not int or not 1 <= limit <= 200 or type(offset) is not int or offset < 0: raise ValueError('Nieprawidłowe parametry listy')
            where=['project=?']; params=['ALEXA']
            if status != 'all': where.append('status=?'); params.append(status)
            if dzial is not None: where.append("instr(' ' || coalesce(tags,'') || ' ', ?) > 0"); params.append(' dzial_'+dzial+' ')
            clause=' AND '.join(where)
            total=e.conn.execute('SELECT count(*) FROM memory_items WHERE '+clause,params).fetchone()[0]
            rows=e.conn.execute('SELECT id,title,status,entry_type,tags,created_at FROM memory_items WHERE '+clause+' ORDER BY id LIMIT ? OFFSET ?',params+[limit,offset]).fetchall()
            items=[]
            for row in rows:
                item=dict(row); item['dzialy']=[t[6:] for t in (item.pop('tags') or '').split() if t.startswith('dzial_') and t[6:] in DZIALY]; items.append(item)
            more=offset+len(items)<total
            return {'results':items,'total_count':total,'returned_count':len(items),'limit':limit,'offset':offset,'has_more':more,'next_offset':offset+len(items) if more else None}

    def write(self, action, title='', content='', item_id=None, revision=0, kind=None, tags=None, dzialy=None):
        if action not in ('create','update','withdraw','restore'): raise ValueError('Nieprawidłowa operacja')
        if type(revision) is not int or revision < 0: raise ValueError('Nieprawidłowa wersja')
        if kind is not None and kind not in RODZAJE: raise ValueError('Nieprawidłowy rodzaj')
        if dzialy is not None: dzialy=validate_dzialy(dzialy)
        with self.engine() as e:
            c=e.conn; c.execute('BEGIN IMMEDIATE')
            try:
                if action=='create':
                    if revision!=0 or item_id: raise ValueError('Nowy wpis wymaga wersji zero')
                    if not title.strip() or not content.strip(): raise ValueError('Tytuł i treść wymagane')
                    if c.execute('SELECT 1 FROM memory_items WHERE project=? AND title=?',('ALEXA',title.strip())).fetchone(): raise Conflict('Tytuł już istnieje')
                    item_id=e.save_memory(project='ALEXA',title=title,content=content,source_ref='Alexa',tags=(tags or [])+['dzial_'+x for x in (dzialy or [])],author='Alexa',entry_type=kind or 'regula_operacyjna',auto_commit=False)
                    newrev=1
                else:
                    row=c.execute('SELECT m.*,r.revision FROM memory_items m JOIN alexa_revisions r ON r.item_id=m.id WHERE m.id=? AND m.project=?',(item_id,'ALEXA')).fetchone()
                    if row is None: raise KeyError('Brak wpisu')
                    if row['revision']!=revision: raise Conflict('Wpis zmienił się; odczytaj ponownie')
                    if action=='update' and row['status']!='aktywny': raise ValueError('Wpis nieaktywny')
                    if action=='withdraw' and row['status']!='aktywny': raise ValueError('Wpis nie jest aktywny')
                    if action=='restore' and row['status']!='wycofany': raise ValueError('Wpis nie jest wycofany')
                    newrev=revision+1
                    if action=='update':
                        if not title.strip() or not content.strip(): raise ValueError('Tytuł i treść wymagane')
                        if c.execute('SELECT 1 FROM memory_items WHERE project=? AND title=? AND id<>?',('ALEXA',title.strip(),item_id)).fetchone(): raise Conflict('Tytuł już istnieje')
                        current_tags=tags if tags is not None else (row['tags'] or '').split()
                        if dzialy is not None: current_tags=[t for t in current_tags if not t.startswith('dzial_')]+['dzial_'+x for x in dzialy]
                        e.save_memory(project='ALEXA',title=title,content=content,source_ref=row['source_ref'],tags=current_tags,author=row['author'],entry_type=kind or row['entry_type'],item_id=item_id,auto_commit=False)
                    else: c.execute('UPDATE memory_items SET status=? WHERE id=?',('wycofany' if action=='withdraw' else 'aktywny',item_id))
                snapshot=dict(c.execute('SELECT * FROM memory_items WHERE id=?',(item_id,)).fetchone())
                c.execute('INSERT INTO alexa_revisions(item_id,revision) VALUES(?,?) ON CONFLICT(item_id) DO UPDATE SET revision=excluded.revision',(item_id,newrev))
                c.execute('INSERT INTO alexa_events(item_id,revision,action,at,snapshot) VALUES(?,?,?,?,?)',(item_id,newrev,action,datetime.now(timezone.utc).isoformat(),json.dumps(snapshot,ensure_ascii=False)))
                c.commit(); return {'id':item_id,'revision':newrev,'status':snapshot['status']}
            except: c.rollback(); raise

    def backup(self, target):
        with self.engine() as e: return e.backup(str(target))

