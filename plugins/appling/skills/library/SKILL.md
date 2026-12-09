---
name: library
description: Show or search the Appling skill library that all your apps share.
argument-hint: [search words, or a skill name]
disable-model-invocation: true
---

# Show the skill library

Search for: **$ARGUMENTS**

- With no words, run `appling-library` and show the list as a short table: skill, version, status, apps, what it does.
- With words, run `appling-library <words>`. If exactly one skill matches, or the words are a skill's name, also show its card with `appling-library --show <skill>`, summarised: what it does, how to add it, lessons, and what still needs a real-iPhone check.
- If the library is empty, say so and suggest `/appling:feature` followed by `/appling:save`.

The library lives in `~/.appling/library` (or `$APPLING_HOME/library`). Each skill is a folder with `SKILL.md`, `code/`, `tests/`, `proof/` and older `versions/`.
