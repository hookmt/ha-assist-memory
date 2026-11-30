"""Synthetic test only: does not run Home Assistant or a language model."""
import importlib
from contextlib import closing
import sqlite3
import sys
import tempfile
import types
from pathlib import Path

package = types.ModuleType('memory_prototype')
package.__path__ = [str(Path(__file__).resolve().parents[1] / 'modules')]
sys.modules[package.__name__] = package
engine_mod = importlib.import_module('memory_prototype.alexa_engine')
adapter = importlib.import_module('memory_prototype.alexa_adapter')
with tempfile.TemporaryDirectory() as directory:
    db = Path(directory) / 'test.sqlite3'
    engine = engine_mod.MemoryEngine(str(db))
    engine.conn.close()
    store = adapter.AlexaStore(db)
    store.initialize_history()
    first = store.write('create', title='Sample scenario', content='Switch a fictional light', kind='scenariusz', dzialy=['scenariusze', 'oswietlenie'])
    store.write('create', title='Sample note', content='A fictional note', kind='notatka', dzialy=['notatki'])
    assert store.list(dzial='oswietlenie')['total_count'] == 1
    assert store.list(dzial='notatki')['total_count'] == 1
    store.write('update', item_id=first['id'], revision=1, title='Sample scenario', content='Switch another fictional light')
    assert 'dzial_oswietlenie' in store.get(first['id'])['tags']
    try:
        store.write('update', item_id=first['id'], revision=1, title='Sample scenario', content='Stale edit')
    except adapter.Conflict:
        pass
    else:
        raise AssertionError('Stale revision accepted')
    try:
        store.write('create', title='Bad category', content='Sample', dzialy=['unknown'])
    except ValueError:
        pass
    else:
        raise AssertionError('Invalid category accepted')
    assert store.list(limit=1)['has_more']
    assert len(store.get(first['id'])['history']) == 2
    target = Path(directory) / 'backup.sqlite3'
    store.backup(target)
    with closing(sqlite3.connect(target)) as backup:
        assert backup.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'
    assert adapter.AlexaStore(target).get(first['id'])['revision'] == 2
print('PASS: categories, updates, revision conflict, history, paging and SQLite backup')
