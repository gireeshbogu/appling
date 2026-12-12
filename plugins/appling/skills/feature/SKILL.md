---
name: feature
description: Appling step 1 - build one app feature in the iPhone Simulator, reusing library skills, with a test, recording every try until the test passes. Full-stack features also get database and server tests against local copies of the backend.
argument-hint: <what the feature should do>
disable-model-invocation: true
---

# Build a feature: try and record

The feature to build: **$ARGUMENTS**

If that's empty, ask the user what the feature should do, in one sentence.
If `.appling/config.env` doesn't exist, run the steps in `/appling:setup` first.

## 1. Write the feature spec

Choose a short slug, e.g. `apple-pay-checkout`, and write `.appling/features/<slug>.md` from `${CLAUDE_PLUGIN_ROOT}/templates/feature-spec.md`. The most important part is the acceptance checks: what a person would see or be able to do when the feature works, each one something a UI test can check. Each check must prove the result, not just that nothing crashed:
- **Bad:** "Tapping Bulge changes the image without crashing." A UI test can't see that the image changed, so it passes even if the button does nothing.
- **Good:** "Tapping Bulge sets the photo's accessibility value to `bulge`; Reset sets it back to `none`." Expose the state the test needs (an accessibility value or identifier, a label, a count) and check it.
- For anything only a person can judge, such as how a visual effect looks, add a check that takes a screenshot with `XCTAttachment` so the user can review it, and say so.

Keep it to one feature. If the request is really several features, split it, tell the user, and build them one at a time, starting with the one the others depend on.

## 2. Confirm the checks with the user

Show the acceptance checks as a short numbered list and ask: **Do these describe "done"?** Offer two answers: "Yes, build it" and "Change the checks" (use the question tool if you have one). Don't write any code until the user confirms. If they change the checks, update the spec and ask again. The checks become the test, and everything saved later is only as good as that test.

## 3. Look in the library

Run `appling-library <2-4 keywords>`. For each skill that fits, read its card with `appling-library --show <skill>` and its code in `appling-library --path <skill>`/code.
- Reuse its code, adapted to this app's names and style.
- Follow its "What went wrong before" notes.
- Note which skills you used in the spec under "Skills used".

If nothing fits, say so; this feature may become a new skill.

## 4. Write the test with the code

- Add a UI test class to the UI test target, e.g. `ApplePayCheckoutUITests`. Each acceptance check becomes a test or an assertion.
- Give every element the test touches an `.accessibilityIdentifier(...)`.
- **Design checks:** after the test reaches the feature's screen and checks what it does, add `try applingAudit(app)` and `applingDesignShots("<screen>") { app in ... }` (see the `design` skill, which also has the checklist from Apple's Human Interface Guidelines to build to). A feature with a screen isn't done until Apple's accessibility audit passes.
- Wait with `waitForExistence(timeout:)`, never `sleep`.
- **System UI that a UI test can't reliably drive**: the Apple Pay sheet, Face ID prompts, camera and real sensors. Put each behind a small protocol and use a fake when the app is launched with a launch argument such as `-appling-uitest`. The test then checks the app's own behaviour around the system UI. Record in the spec that a real-iPhone check is still needed.
- **Permission alerts**: handle them with `addUIInterruptionMonitor`, or pre-grant with `xcrun simctl privacy booted grant <service> <bundle id>` before the try.

## 4b. Backend parts (full-stack features)

Skip this if the feature has no backend part, or `APPLING_STACK` in `.appling/config.env` has no `supabase` or `cloudflare`. If the feature needs a backend the project doesn't have yet, suggest `/appling:stack` first.

Split the acceptance checks into **app checks** (UI test) and **backend checks** (database and server tests), and build the backend first, because the app depends on it.

- **Database (Supabase).** Each change is a new file in `supabase/migrations/` named `<YYYYMMDDHHMMSS>_<what>.sql`; never edit a migration that's already online. Every new table gets row level security and policies in the same migration. Write a pgTAP test in `supabase/tests/database/<feature>.test.sql` that proves who can see and change what: at least that a second person can't read or change the first person's rows, and that someone who isn't signed in sees nothing. Start from the worked example in `${CLAUDE_PLUGIN_ROOT}/templates/stack/supabase/examples/` (`owned_rows.sql` and `owned_rows.test.sql`).
- **Server (Cloudflare Worker).** Add the route to `server/src/index.ts` and a test to `server/test/`. Secret keys are read from `env` and never written in code: locally they go in `server/.dev.vars` (not in git). Routes that act for a person check their Supabase access token. Test the error cases too (no token, wrong input).
- **The app.** Talk to the backend through `Backend.swift` (`Backend.supabaseURL`, `Backend.server(...)`). In the UI test, hand Appling's settings to the app and skip cleanly when there's no local backend (for example on GitHub's machines):
  ```swift
  try XCTSkipIf(ProcessInfo.processInfo.environment["APPLING_SUPABASE_URL"] == nil && ProcessInfo.processInfo.environment["APPLING_WORKER_URL"] == nil, "needs the local backend: run with appling-try --with-backend")
  app.launchEnvironment.merge(ProcessInfo.processInfo.environment.filter { $0.key.hasPrefix("APPLING_") }) { _, new in new }
  ```
  Make each test's data unique (for example a fresh email per run), so tests don't depend on each other or on old rows.

Everything here runs against local copies on this Mac. Never deploy during `/appling:feature`; that's `/appling:deploy`, which asks.

## 5. The try loop

Repeat until the feature's test passes, for **at most 5 tries**:

1. Run `appling-try <slug> --only <UITestTarget>/<TestClass>`. It builds, runs the test, saves the trace in `.appling/traces/<slug>/try-NNN/` and prints the first errors.
   For a full-stack feature, first get the backend passing with `appling-check <slug> db` and/or `appling-check <slug> server` (same trace folder, up to 5 tries), then run the UI test with `appling-try <slug> --only <UITestTarget>/<TestClass> --with-backend`, which starts the local backend and hands its addresses to the test. To save the feature, the latest try of each kind must pass.
2. If it failed, find out why before changing anything:
   - read `errors.txt`, and `build.log` around the first error
   - look at screenshots the test attached in the try's `attachments/` folder
   - if the app crashed or misbehaved, run `appling-log <slug>`
   - when the screen matters, run `appling-shot <slug> <label> --launch` and read the PNG it prints. If the xcodebuild MCP tools are available, you can also tap through the flow and read the accessibility tree with them; save screens with `appling-shot` rather than reading the temporary files those tools write
3. Make **one** focused change.
4. Write in the try's `notes.md`: what failed, what you think the cause was, and what you changed. These notes become the skill's lessons, so be specific (e.g. "Payment sheet never appeared: merchant ID was missing from the entitlements").

If it still fails after 5 tries, stop. Tell the user what you tried, what you think is wrong, and what you need from them.

## 6. Look at it

After the test passes, look at it as a person would. The test's own screenshots are in the try's `attachments/` folder. Save more with `appling-shot <slug> <label> --launch`, such as `appling-shot apple-pay-checkout start-screen --launch`, and read the PNG it prints. If the xcodebuild MCP tools are available, walk the flow with them too. The design screenshots show the screen in light mode, dark mode and the largest text size: check each against the `design` skill's checklist (system controls, SF Symbols, text styles, semantic colours, 44-point targets, empty and error states). If something looks wrong, fix it and run `appling-try` again so the passing try matches the final code. Then ask the user to look: only they can say it looks right.

## 7. Report

Tell the user, briefly:
- what the feature does now
- how many tries it took and the main problem solved, from the notes
- which library skills were reused
- any real-iPhone check still needed
- for a full-stack feature: the migrations and routes added, and that nothing is online until `/appling:deploy`
- the next step: `/appling:save <slug> <skill-name>` to keep it as a skill, or `/appling:evolve <slug>` to try better versions
