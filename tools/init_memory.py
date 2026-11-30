"""Create a new empty prototype database; never replace an existing file."""
import argparse
import importlib
import sys
import types
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('database', help='New SQLite file path')
args = parser.parse_args()
path = Path(args.database).resolve()
path.parent.mkdir(parents=True, exist_ok=True)
try:
    with path.open('xb'):
        pass
except FileExistsError:
    sys.exit('Refusing to overwrite an existing database.')
package = types.ModuleType('memory_prototype')
package.__path__ = [str(Path(__file__).resolve().parents[1] / 'modules')]
sys.modules[package.__name__] = package
try:
    engine = importlib.import_module('memory_prototype.alexa_engine').MemoryEngine(str(path))
    engine.conn.close()
    store = importlib.import_module('memory_prototype.alexa_adapter').AlexaStore(path)
    store.initialize_history()
    with store.engine() as engine:
        result = engine.conn.execute('PRAGMA integrity_check').fetchone()[0]
    if result != 'ok':
        raise RuntimeError('SQLite integrity check failed')
except Exception:
    print('Initialization failed. Inspect the new file before removing or retrying; it was not overwritten.')
    raise
print(f'Empty database created: {path}; integrity_check={result}')
