---
name: save
description: Appling step 2 - save a feature whose latest try passed as a reusable skill in the shared library, with its code, test, proof and lessons.
argument-hint: <feature> [skill-name]
disable-model-invocation: true
---

# Save a feature as a skill

Arguments: **$ARGUMENTS**. The first word is the feature slug (a folder in `.appling/traces/`). The optional second word is the skill name, in snake_case, e.g. `apple_pay`.

If no feature is given, list the folders in `.appling/traces/` with their last result from `history.tsv`, and ask which one to save.

## 1. Choose the skill name

A skill is a building block other apps can reuse, so name it after the capability, not this app: `apple_pay`, not `noodle_checkout`. Run `appling-library <keywords>` first. If a skill for the same capability exists, save to that name: Appling keeps the old version and makes this the next one. Then note what this version does better or differently.

## 2. Promote

Run `appling-promote <feature> <skill-name>`. It checks that the latest try passed and ran tests (for a full-stack feature, the latest app try and the latest backend check must both have passed), creates or versions the skill folder, and copies the proof: the results, the test summary, the backend check logs (keys hidden), screenshots and every try's notes in `proof/tries.md`.

If it refuses, don't work around it. Tell the user why and suggest `/appling:feature` to get the test passing.

## 3. Fill the skill folder

In the folder it printed:
- **`code/`**: the feature's Swift files, generalised. Replace app-specific names, colours and copy with clear placeholders. Remove secrets, API keys, team IDs and personal data. Keep the code working.
- **`tests/`**: the UI test (and any unit tests), generalised the same way.
- **Backend parts**, if the feature has them, mirroring the project's layout so they can be copied straight in:
  - `supabase/migrations/` and `supabase/tests/database/`: the feature's migrations and pgTAP tests. Give migrations a placeholder timestamp (`00000000000000_<what>.sql`); the next app renames them with its own.
  - `server/src/` and `server/test/`: the Worker routes and their tests.
  - Never copy `.dev.vars`, `.env` files, `.p8` keys, project refs, account IDs or URLs of real projects.
- **A setup skill** (`stack-setup`, or any feature that set up accounts rather than app code): put the steps in the card under "How to add it to an app", each with the tool used (command, connector or browser) and what the user had to do themselves. Its proof is the setup checks (`appling-check`), and its lessons come from the try notes and the "Setup log" in `.appling/features/stack-setup.md`.
- **`SKILL.md`**: write it from `${CLAUDE_PLUGIN_ROOT}/templates/skill-card.md`. Set `version` to the number in the folder's `.pending` file. Set `kind` (`feature` or `setup`) and `stack` (for example `ios, supabase, cloudflare`). Fill "What went wrong before" by distilling `proof/tries.md` into short, reusable lessons ("Add the merchant ID to the entitlements before testing the sheet"), not a diary. Under "Still to check on a real iPhone", list what the Simulator couldn't prove.
- If the skill already existed, keep its `apps` list and add this app, and keep any earlier lessons that still apply.

## 4. Independent check

Ask the `appling:skill-judge` agent to review the skill folder. Fix each problem it reports. Then run `appling-promote --finish <skill-name>`: it refuses if any file still holds something that looks like a key or password, and otherwise marks the skill finished. Don't work around a refusal: replace the secret with a placeholder.

## 5. Report

Tell the user, briefly: the skill name and version, which apps use it now, the lessons saved, and that their next app will find it with `appling-library`.
