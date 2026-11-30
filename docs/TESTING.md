# Testing / Testy

## Observed in the author's installation

- New local database connected to DeepSeek Conversation 1.9.0. A text test created, changed and withdrew a test entry in one conversation; revisions were inspected independently.
- The author created two room-specific “good night” scenarios. Tool results showed `saved`, type `scenariusz` and the scenario and lighting categories.
- The author reported that the living-room scenario executed correctly, including the delayed action. This is a report about that installation, not an independently reproduced test here.
- The first bedroom scenario stalled on a TV-state condition. The author removed the condition through the assistant; the tool result showed revision 2 and preserved history. Execution of that changed version has not been confirmed.
- A request phrased as a scenario description without an explicit request to save caused immediate execution. Distinguishing save and execute requires explicit wording and further testing.
- Reminders and shopping-list items were reported to continue using their existing destinations.

## Synthetic tests

`python tests/test_store.py` creates a disposable temporary SQLite database and tests create, multiple categories, filtered list, update, retained tags, revision history, stale revision rejection, invalid category rejection, pagination and a consistent SQLite backup and integrity check. It does not launch Home Assistant or call a model. FTS5 must be available in the Python SQLite build.

## Not established

Clean-system installation, English-language behaviour, fully reliable rule application, category-based context selection, automated independent backups, disaster recovery, unavailable database handling on a real HA installation, testing with different TVs/satellites, and compatibility with upstream releases after 1.9.0. The HA web viewer was developed for the author's setup and is not part of this transferable package.
