---
name: practice
description: Appling exploration - look at the skill library and suggest what to learn next, ordered from easy to hard, then write the chosen feature specs.
argument-hint: [area, e.g. payments or widgets]
disable-model-invocation: true
---

# Choose what to practise next

Focus area, if given: **$ARGUMENTS**

1. Run `appling-library` to see every skill, its version, status and apps, and `appling-autopilot catalog --features` for the features Appling knows (each with the proof its test must give).
2. Look for gaps and weak spots:
   - catalog features with no skill yet, especially those the user's kinds of apps need (`appling-autopilot catalog <words>` matches app types)
   - skills used by only one app (less proven)
   - skills that are only `simulator-tested`
3. Suggest **3 to 5 features to practise**, ordered so each builds on the one before (sign-in before sync, for example). For each, give one line: what it is, why now, and which existing skills it would reuse.
4. When the user picks some, write a spec for each in `.appling/features/<slug>.md` from `${CLAUDE_PLUGIN_ROOT}/templates/feature-spec.md`. Start the acceptance checks from the catalog's proof sentence, and confirm them with the user.
5. Tell the user to build them one at a time with `/appling:feature <slug>`, in a real app or a small practice app. To let Appling practise on its own inside a time box, suggest `/appling:autopilot`.
