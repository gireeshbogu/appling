---
name: feature
description: Appling step 1 - build one app feature in the iPhone Simulator, reusing library skills, with a test, recording every try until the test passes.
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
- Wait with `waitForExistence(timeout:)`, never `sleep`.
- **System UI that a UI test can't reliably drive**: the Apple Pay sheet, Face ID prompts, camera and real sensors. Put each behind a small protocol and use a fake when the app is launched with a launch argument such as `-appling-uitest`. The test then checks the app's own behaviour around the system UI. Record in the spec that a real-iPhone check is still needed.
- **Permission alerts**: handle them with `addUIInterruptionMonitor`, or pre-grant with `xcrun simctl privacy booted grant <service> <bundle id>` before the try.

## 5. The try loop

Repeat until the feature's test passes, for **at most 5 tries**:

1. Run `appling-try <slug> --only <UITestTarget>/<TestClass>`. It builds, runs the test, saves the trace in `.appling/traces/<slug>/try-NNN/` and prints the first errors.
2. If it failed, find out why before changing anything:
   - read `errors.txt`, and `build.log` around the first error
   - look at screenshots the test attached in the try's `attachments/` folder
   - if the app crashed or misbehaved, run `appling-log <slug>`
   - when the screen matters, run `appling-shot <slug> <label> --launch` and read the PNG it prints. If the xcodebuild MCP tools are available, you can also tap through the flow and read the accessibility tree with them; save screens with `appling-shot` rather than reading the temporary files those tools write
3. Make **one** focused change.
4. Write in the try's `notes.md`: what failed, what you think the cause was, and what you changed. These notes become the skill's lessons, so be specific (e.g. "Payment sheet never appeared: merchant ID was missing from the entitlements").

If it still fails after 5 tries, stop. Tell the user what you tried, what you think is wrong, and what you need from them.

## 6. Look at it

After the test passes, look at it as a person would. The test's own screenshots are in the try's `attachments/` folder. Save more with `appling-shot <slug> <label> --launch`, such as `appling-shot apple-pay-checkout start-screen --launch`, and read the PNG it prints. If the xcodebuild MCP tools are available, walk the flow with them too. Check layout, spacing, text that doesn't fit, dark mode and Dynamic Type. If something looks wrong, fix it and run `appling-try` again so the passing try matches the final code.

## 7. Report

Tell the user, briefly:
- what the feature does now
- how many tries it took and the main problem solved, from the notes
- which library skills were reused
- any real-iPhone check still needed
- the next step: `/appling:save <slug> <skill-name>` to keep it as a skill, or `/appling:evolve <slug>` to try better versions
