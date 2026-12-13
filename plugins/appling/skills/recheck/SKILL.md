---
name: recheck
description: Run the tests of the skills this app uses again, for example after updating Xcode or iOS, and record in each skill whether it still passes.
argument-hint: [skill names, or empty for every skill this app uses]
disable-model-invocation: true
---

# Re-check skills

Skills to re-check: **$ARGUMENTS** (empty means every library skill this app uses).

Use this after updating Xcode or the iOS Simulator, or before reusing an old skill in a new app. It changes no code.

1. **Find the skills.** Run `appling-library`. Without arguments, take the skills whose `apps` include this app (`APPLING_APP_LABEL` in `.appling/config.env`). For each skill, its test class is the file name in the skill's `tests/` folder (for example `FunhouseMirrorUITests`). Check the class exists in this app's UI test target; if it doesn't, the app doesn't use that skill's test, so say so and skip it.
2. **Run each test** as a recorded try: `appling-try recheck-<skill> --only <UITestTarget>/<TestClass>`. Add `--with-backend` for skills whose card lists `supabase` or `cloudflare` in `stack`, and run `appling-check recheck-<skill> db` and/or `server` for their backend tests.
3. **Record the result in the skill**, in `~/.appling/library/<skill>/proof/rechecks.md` (create it if needed), one line per re-check:
   `- <date>: <passed|failed> in <app>, <xcodebuild -version first line>, <simulator from APPLING_DESTINATION>`
4. **Report** in a short table: skill, passed or failed, and for failures the first error in one plain line. Failures after an update usually mean an API changed or a screen moved.
5. **For a failure, don't change the skill.** Offer to fix it with `/appling:feature`, so the fix is tested, then saved as the skill's next version with `/appling:save`.
