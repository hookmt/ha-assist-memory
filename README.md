# Memory for Home Assistant Assist (experimental)

### Help your voice assistant remember how you use your home

You talk to your Home Assistant voice assistant and agree what should happen when you say “good night”. Later, you want to change that routine or create another one for a different room.

This project helps the assistant **save rules, information and scenarios for later**. You can ask it to recall, change, withdraw or restore an entry, so you do not have to explain everything again each time.

### What can you use it for?

- **Room-specific scenarios.** Save separate “good night” scenarios for the living room and bedroom. The assistant can use the appropriate entry if it correctly recognizes the context and available devices.
- **Household rules and notes.** Keep information and agreements that may be useful in future conversations.
- **Change your mind.** Ask the assistant to update or withdraw an entry when your needs change. The database keeps a revision history.

In the author's home, saving and editing scenarios was tested. The author confirms that the “good night” scenario works in several rooms, and that asking to play on WiiM first switches on the Denon receiver. This is **an early prototype**, not a ready-made add-on or a guarantee of correct behavior in another installation. It requires adaptation and testing. Reminders stay in the existing reminder system, not in this memory.

The database is local, but active memory information is sent to the configured model provider during a conversation. The assistant may misunderstand or misapply an entry, so important rules and actions need checking.

An early prototype of persistent, editable memory for a Home Assistant voice assistant using the community [DeepSeek Conversation integration](https://github.com/leofleischmann/Homeassistant-Deepseek-Integration). It is intended for discussion and testing with the upstream maintainer. This is not an upstream feature, a HACS package, or a production-ready installer.

**[Polska wersja](README.pl.md) · [Design and integration changes](docs/DESIGN.md) · [Test and known limitations](docs/TESTING.md) · [Manual experiment](docs/INSTALL.md) · [AI-assisted setup](AGENT_SETUP.md)**

## Why

Assist can respond and control devices but its conversation history is not durable personal memory. This prototype keeps household preferences, facts and reusable scenarios in a separate SQLite database on the Home Assistant host. A person can ask the assistant to create, read, update, withdraw or restore entries in ordinary conversation. Reminders remain in the existing reminder system rather than being stored as memories.

## How it works

- A local SQLite/FTS5 database stores the latest entry, its status, creation time, type and multiple category tags, plus revision history. An adapter checks revisions to reject conflicting edits.
- The custom code reads active entries before each Assist turn and refreshes the block between tool iterations. The three memory tools can list/read, create/update and withdraw/restore entries.
- A patch modifies upstream `agent_tools.py`, `conversation.py` and `chat_session.py`. Additional modules implement the store and the tools. This experiment targets **DeepSeek Conversation 1.9.0**, upstream tag `1.9.0`, commit `f1b3380724ac00cbb9863322ade91269d534f480`.
- Memory is local, but the active context is sent to the configured model provider. It is not a local-only AI solution. A model can misinterpret or incorrectly apply a rule.
- Entries can be `zasada` (rule), `notatka` (note), `scenariusz` (scenario) or `informacja` (information). The initial categories and tool descriptions are in Polish. The `ogolne` category marks general entries to include in the context when the size limit is exceeded; other categories organise entries.

## Status and risks

In the author's home, voice-created room-specific scenarios were stored, edited and indexed. The author confirms that “good night” works in several rooms and that a request to play on WiiM first switches on the Denon receiver. Synthetic tests cover the adapter, categories, revision conflicts and history. This is not proof of compatibility with another installation.

The memory block has an 8,000-character limit. When all entries do not fit, the experimental selector includes general rules and FTS matches to the last three user messages, plus an index of other titles if it fits. If matches or the index overflow, it reports the limitation. FTS may miss synonyms and broad queries can overflow; retrieval and correct use by the model are not guaranteed. Memory is passed as model instructions, so stored content can influence actions within the assistant's existing permissions. The basic secret checks are heuristic, not an access-control boundary. Database backup, restoration, device availability, memory conflicts and model behaviour need further testing. Updating DeepSeek Conversation can overwrite the patch.

**No production installation or automatic update is provided.** The manual document explains the experimental steps, assumptions, backup and rollback; the exact end-to-end procedure has not been verified on a clean system. The assistant-facing tools and prompts are currently Polish and system-specific assumptions remain. Review the code before use.

## Example general rules

[Read the example rules](docs/example_general_rules.md) for room context and relative dates. They are opt-in examples; the date rule is experimental.

## Repository contents

- `patches/deepseek-1.9.0.patch`: modifications to upstream integration files.
- `modules/`: four additional Python modules, including the experimental selector.
- `tests/`: standalone synthetic database test.
- `docs/`: architecture, testing results and an experimental manual procedure.

The project is not affiliated with the upstream integration or Home Assistant. Modified upstream portions retain Leo Fleischmann's MIT notice in [UPSTREAM_LICENSE](UPSTREAM_LICENSE); original project contributions are under [LICENSE](LICENSE).
