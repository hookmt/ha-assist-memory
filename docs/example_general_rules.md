# Example general rules

General rules describe how the assistant should behave in multiple situations. They can help it select an appropriate scenario, but they are instructions to a model, not an enforceable control mechanism. Adapt and test them in your own home. The current tools and memory prompts are Polish; the translations below explain the ideas and English-language behaviour has not been tested.

These examples are **not installed automatically**. Explicitly ask the assistant to save each rule and inspect what it stored. Dictating a description without asking to save it can be interpreted as an instruction to act immediately.

## 1. Source and target rooms

> For each request, establish the source room, meaning the room of the satellite that received it, and the target room separately. An explicitly named room is the target. If no target is named, use the source room. Do not infer the current location from earlier messages or from a stored rule. Check the location conditions of a memory before applying it. If a required condition cannot be confirmed, ask.

This helps distinguish the same “turn on the light” or “good night” request in different rooms. The satellite's room identifies the source of the request; it does not establish the speaker's physical location with certainty. An explicitly named room such as a kitchen can be the target even when the request comes from another room.

In the author's installation, a Polish version helped distinguish room-dependent commands and scenarios. This does not establish correct behaviour for every phrasing, device or satellite. Test explicit and implicit targets, new conversations and unknown sources.

## 2. Relative dates in memories

> When saving an event, convert relative time expressions into a calendar date using Home Assistant's local time. If the expression is ambiguous, ask before saving. When reading an older entry, calculate relative dates against the entry's creation time, not the current date or last edit. If there is no reliable reference time, do not guess. Distinguish the event date, the creation time and the last modification time.

For example, “I changed the filter yesterday” recorded on May 10 refers to May 9, not the day before a later question. The creation time is not always a reliable anchor, so ask when context is insufficient.

**Experimental:** in tests, the model sometimes repeated “the day before yesterday” even when it could report the entry's creation time and correctly calculate a date in another conversation. For now, provide an explicit calendar date when saving important events and do not assume the model will always calculate correctly.

## Adding rules

Save a household-wide rule as a separate entry with type `zasada` and category `ogolne`; check for contradictions with existing entries and update rather than duplicate where appropriate. Memory rules cannot grant new Home Assistant permissions or replace safeguards. These examples contain no household-specific entity names.
