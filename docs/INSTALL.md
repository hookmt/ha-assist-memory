# Manual experiment / Ręczne uruchomienie eksperymentu

**This is a development procedure, not a verified installer.** It has not been completed end-to-end on a clean Home Assistant installation. It changes the code of an existing integration and can interrupt Assist. The code, model prompts and category names are currently Polish. If any prerequisite or instruction is unclear, stop and ask someone experienced or use [AI assistance](../AGENT_SETUP.md).

## Prerequisites

1. A Home Assistant installation with DeepSeek Conversation **1.9.0** already configured and working. Confirm the installed version in its `manifest.json`. The patch was checked against upstream tag 1.9.0, commit `f1b3380724ac00cbb9863322ade91269d534f480`, but not installed on a clean system.
2. A recent full, restorable HA backup and a way to restore the original `custom_components/deepseek_conversation` directory. Save the currently installed integration outside its live directory before replacing files. Keep the backup in a separate location.
3. Access to a terminal with Git and Python 3 with SQLite FTS5, a local working directory, and access to the HA `/config` directory. Determine which OS user runs HA and ensure it can read and write the new database directory. A Home Assistant web login is not automatically an operating-system or SSH login.
4. Understand that active memory is sent to the model provider. Use fictional sample facts for initial tests. No secrets, private databases or device-specific settings are included here.

## Prepare and validate a patched copy

1. Download this repository and the upstream DeepSeek Conversation repository at tag `1.9.0` to a working directory that is not the live HA directory. These examples use shell variables `MEMORY_REPO` and `UPSTREAM_COPY` for those directories; replace them with actual paths for your system.
2. From the upstream copy, run `git apply --check "$MEMORY_REPO/patches/deepseek-1.9.0.patch"`. If this fails, stop. Do not force the patch onto a different version.
3. Run `git apply "$MEMORY_REPO/patches/deepseek-1.9.0.patch"`. Copy the three `.py` files in `modules/` into `custom_components/deepseek_conversation/` in the working copy. Do not copy any actual database or credentials.
4. Review the resulting changes. This prototype exposes memory tools only when the integration's selected HA API includes `assist`; exact configuration compatibility is not yet proven. It is not an independent HACS integration and uses the upstream integration's domain.
5. Run `python tests/test_store.py` from this repository. A pass checks only the synthetic adapter test. Run `python -m compileall -q modules` for syntax. Neither verifies your HA or provider.

## Create a fresh database

The current code expects exactly `/config/memoryhub_alexa_pilot/memoryhub_nowa.sqlite3`. On the HA host, using an appropriate Python interpreter and access to this repository, run:

```sh
python3 tools/init_memory.py /config/memoryhub_alexa_pilot/memoryhub_nowa.sqlite3
```

The script refuses to overwrite an existing database. If the file already exists, stop and identify it. Do not replace an existing memory. Ensure the HA process has the required directory and file permissions. The displayed SQLite integrity result checks the empty database, not your HA connection. The path is not yet configurable through the UI.

## Install and check

1. With the original integration and HA backup protected, copy the reviewed patched working copy of `custom_components/deepseek_conversation` to the corresponding directory under HA `/config`. Follow your normal backup and deployment procedure. Do not copy `.git`, local secrets or unrelated files. Restart Home Assistant so Python reloads the integration. This is an operational change: choose a time when an interruption is acceptable.
2. Check HA logs for startup errors and verify DeepSeek Conversation and Assist still respond. Configure the relevant agent to use the HA Assist API if it does not already. The tools are added conditionally as described in the design; this step needs testing on the target system.
3. In a text conversation, ask explicitly to **save** a harmless fictional note, not merely state it. Ask to read it, then change it and read it again. Verify tool output reports `saved`, with a changed revision and category. Test voice separately. Never infer success from a conversational “done” alone.
4. If a tool is missing, HA fails to load, or a result is unexpected, stop. Do not repeatedly issue commands to live devices. See `docs/TESTING.md` and use the backup/rollback below.

## Backup and rollback

The prototype exposes a SQLite backup method on `AlexaStore`; it does not yet schedule backups. Stop HA or use a tested SQLite online-backup procedure to make a consistent copy, verify integrity and copy it to another device. Copying only a live database file while WAL is active may omit data. Test restoration on a separate copy before relying on it. An automated, independent backup is future work.

To roll back, preserve a consistent copy of any new memory entries first. Stop HA, restore the saved original integration directory, and start HA. The old integration will not use the memory database; keep it until you have verified recovery. Do not delete or overwrite an existing database as part of rollback.

## Wskazówki po polsku

Powyższa procedura opisuje ręczny eksperyment i nie została jeszcze sprawdzona od początku do końca na osobnym systemie. Najpierw przygotuj odtwarzalną kopię HA i oryginalnej integracji. Poprawka dotyczy wyłącznie wersji 1.9.0, a baza ma obecnie sztywną ścieżkę. Użyj pustej bazy, sprawdź prawo zapisu procesu HA, po wgraniu zrestartuj HA i przetestuj fikcyjny wpis w czacie. Treść aktywnej pamięci jest przekazywana dostawcy modelu. W razie problemu zachowaj kopię bazy i przywróć oryginalny katalog integracji. Pomocnika AI możesz poprosić o przeprowadzenie kroków za pomocą [gotowego polecenia](../AGENT_SETUP.md).
