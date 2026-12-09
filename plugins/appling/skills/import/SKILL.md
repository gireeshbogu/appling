---
name: import
description: Start Appling from an app you already have - find the iPhone features its code already has and what went wrong in past sessions, then prove each one with a test before saving it as a skill.
argument-hint: [app folder, default this one]
disable-model-invocation: true
---

# Start from an app you already have

App folder: **$ARGUMENTS** (empty means the current project).

## 1. Ask before reading history

Tell the user what you'll look at, and ask in one question which of these they want:
- **The app's code** (always): which iPhone features it already has.
- **Past Claude Code sessions on this Mac for this folder**: what they asked for and which build and test errors came up. They're read locally from `~/.claude/projects`.
- **A Claude data export**, if they have one: the `conversations.json` file from Claude's data export (Settings > Privacy > Export data). Ask for its path. Chats in the Claude app aren't reachable any other way.

## 2. Scan

Run `appling-import`, adding `--history` and/or `--chats-export <path>` for what the user agreed to. Add `--project <folder>` when it isn't the current one. Results are saved to `~/.appling/candidates/<app>.json`; read that file for the details.

## 3. Show what was found

Give the user a short table: candidate skill, what it is, the main file, and whether a UI test already exists. Then add up to 5 lessons drawn from the history:
- errors seen several times
- what they kept asking for

Phrase each lesson as advice, and mark it "from past sessions, not yet proven".

Be clear that these are **candidates**, not skills. Ask which ones to prove first. Suggest starting with features that already have a UI test, then the most valuable ones.

## 4. Prove each chosen candidate

If `.appling/config.env` is missing, run the `/appling:setup` steps first. Then for each chosen candidate, one at a time:
1. Write a short spec in `.appling/features/<slug>.md` describing what the existing code does, with acceptance checks. Confirm the checks with the user, as `/appling:feature` does.
2. If a UI test exists, run it with `appling-try <slug> --only <Target>/<Class>`. Otherwise write a UI test for the current behaviour, without changing the app's code.
3. If the test reveals a real bug, tell the user and ask before changing app code.
4. When the latest try passes, save it with the `/appling:save` steps. Put relevant lessons from past sessions in "What went wrong before", marked "(from past sessions)".

## 5. Show the result

Run `appling-graph`. Proven skills appear as skills. Candidates not proven yet appear in grey as "found, not proven yet", so the user can see what's left.
