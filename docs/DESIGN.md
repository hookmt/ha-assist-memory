# Design and changes / Architektura i zmiany

## Scope

The prototype stores household memory independently from other MemoryHub instances. SQLite is on the Home Assistant host. It is not a replacement for an existing prompt, a scheduler or a home automation engine. Existing HA permissions and confirmation rules still apply.

## Integration points

The patch is based on upstream DeepSeek Conversation 1.9.0, commit `f1b3380724ac00cbb9863322ade91269d534f480`:

1. `agent_tools.py`: wraps the upstream tool API and conditionally exposes `pamiec_odczytaj`, `pamiec_zapisz` and `pamiec_status`, along with a Polish instruction block.
2. `conversation.py`: enables these tools when the selected HA Assist API contains `assist`. This is a version-specific implementation detail and needs verification against the user's configuration.
3. `chat_session.py`: obtains active `ALEXA` records before Assist and again in tool iterations. It does not write that block to durable conversation history. It selects a bounded block and reports unavailable or overflowing results instead of silently truncating them.
4. `alexa_engine.py`: SQLite schema, FTS5, text validation and a backup API. `alexa_adapter.py`: version-checked transactions and snapshots. `memory_tools.py`: tool schemas and the memory prompt.

The database file is currently fixed to `/config/memoryhub_alexa_pilot/memoryhub_nowa.sqlite3`. Timestamps are converted using the Home Assistant configured local timezone. The stored block goes to the configured model provider. The memory API's short category codes and prompts are Polish. The SQLite database does not authenticate individual speakers.

## Data and operations

`memory_items` stores current entries; `alexa_revisions` and `alexa_events` store revisions and snapshots. An update requires a revision from a prior read, so concurrent changes produce a conflict. Categories are reserved `dzial_*` tags and entry types use `entry_type`. A category filter is available to memory tools. Withdraw preserves history; restore reactivates the entry.

The memory block has an 8,000-character limit. While all entries fit, all are included. Above it, the selector includes entries tagged `dzial_ogolne` and all FTS matches for the last three user messages, then a complete index of remaining titles if space permits. Queries are batched at 32 terms, up to 256 distinct terms. On overflow or missing query it reports the limitation; it does not choose a room. FTS can miss synonyms or match too broadly, and overflow may leave only general rules plus a warning and possibly titles. The model may use `pamiec_odczytaj`, but actual retrieval is not guaranteed. Its list is capped at 200 entries without exposed pagination. A remembered action is descriptive model context, not a Home Assistant automation or a guaranteed execution plan.

## Security and failure boundaries

The heuristic P04 checks and prompt instructions do not reliably detect all credentials, prevent prompt injection or determine who is speaking. A malicious or mistaken memory may influence tool use within existing permissions. No OS-level isolation between agents is provided. Local SQLite must be backed up consistently using its backup API; copying live WAL files independently is not a tested backup procedure. Backup destination, automation and restore need design and end-to-end testing.

## Questions for upstream

- Is there a stable integration extension point for per-turn context and private tools without editing upstream modules?
- How should state, tools and context be exposed to both Assist and AI Task, with appropriate isolation?
- How should the model retrieve relevant entries as the database grows, without hiding global rules?
- How should conflict detection, explicit confirmation, device states and the distinction between remembering and executing be handled?
