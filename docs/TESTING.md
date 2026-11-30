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

Clean-system installation, English-language behaviour, fully reliable rule application, automated independent backups, disaster recovery, unavailable database handling on a real HA installation, testing with different TVs/satellites, and compatibility with upstream releases after 1.9.0. The HA web viewer was developed for the author's setup and is not part of this transferable package.

## Experimental context selection above 8,000 characters

Synthetic tests cover boundary sizes, general rules, all matching scenarios, withdrawn records, oversized result sets and missing/synonymous search terms. The author expanded a live database beyond twice the limit using copies of existing prompt sections. Direct selector checks for radio and a TV channel produced `matches_overflow`, so the complete matching content was not present in the block. The assistant answered read-only questions correctly, but the same information was also in its prompt and no tool trace established the source. The author reports that music and channel changes worked, and a living-room scenario worked on a second attempt. These observations do not establish end-to-end reliability or an independent clean installation.

The selector and adapter tests run with `python tests/test_selection.py` and `python tests/test_store.py`. They use synthetic disposable databases, not live HA or the model.
