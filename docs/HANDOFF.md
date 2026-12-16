# Appling: where things stand

Handoff for a new session, written 9 December 2026 after the first real-Mac test, updated 11 December 2026 for 0.4.0 (backend and accounts). Read this, then `CLAUDE.md` for the repo rules.

## What Appling is

A Claude Code plugin that makes an AI coding agent better at building iPhone apps with every app you ship.

- **The loop:** the developer describes a feature and confirms its acceptance checks. The agent builds it in the iPhone Simulator with a UI test and records every try (screens, logs, errors, notes). What passes is saved as a **skill** shared by all the developer's apps. `/appling:evolve` tries better versions against the same test, and `/appling:practice` suggests new features to learn.
- **Positioning (16 Dec):** learning, not memory. "Appling makes your AI coding agent learn": it practises, a test decides what works, the developer approves what it keeps, and skills improve over time. "Memory remembers. Appling learns." Don't claim the model itself gets smarter or becomes "intelligent": the skills get better, the model doesn't change. Earlier framing was "notes vs proof". The models are stateless (each session starts from zero); Claude and Codex add memory on top, which brings back notes. Appling keeps proven skills, not notes: working code, the test that proves it, and the record of every try. It runs on top of Claude Code; it doesn't replace it.
- **Inspiration:** NVIDIA's ASPIRE (Agentic Skill Programming through Iterative Robot Exploration): a growing skill library, refined from execution feedback, with evolutionary search. Appling adapts it from robot tasks to iPhone features.
- **Developer's role:** decides what to build, confirms what "done" means, judges how it looks, approves what ships. The agent stops and asks after 5 failed tries.
- **Full stack (0.4.0):** the owner spends most app time on the backend, so Appling now covers the owner's own stack: Xcode, the Apple Developer account, GitHub, Supabase, Cloudflare and Sign in with Google. Backends are proven on local copies first; anything online asks first.

## Links

- Repo (public, Apache 2.0): https://github.com/gireeshbogu/appling
- Website (Cloudflare Pages, deploys `site/` from `main` on every push): https://appling-bpw.pages.dev
- Preview copy of the website on Claude: artifact slug `bb703814-d241-4742-9915-1c9b799d0fda` (https://claude.ai/artifact/Q9T6LHA6omXP583FAGTHsf). Republish it from `site/index.html` when the page changes.
- Install: `claude plugin marketplace add gireeshbogu/appling`, then `claude plugin install appling@appling`. Update: `claude plugin update appling@appling`.
- Team waitlist: GitHub issue form `.github/ISSUE_TEMPLATE/teams-waitlist.yml`. Sign-ups are public issues labelled `teams-waitlist`.

## Commands (plugin 0.7.2)

| Command | What it does |
|---|---|
| `/appling:new <Name> [about]` | Create a SwiftUI iPhone app with a UI test target, bundle ID, signing team, settings, git repo and approvals, then prove it builds |
| `/appling:setup` | Prepare an existing Xcode project |
| `/appling:import` | Find candidate skills in an existing app and, with OK, its past Claude Code sessions |
| `/appling:feature <sentence>` | Confirm checks, then build with a test, recording every try (up to 5) |
| `/appling:save <feature> <skill>` | Keep a passing feature as a skill, reviewed by the `skill-judge` agent |
| `/appling:evolve`, `/appling:practice`, `/appling:library`, `/appling:graph` | Improve, learn next, search, see the map (`~/.appling/graph.html`) |
| `/appling:recheck [skills]` | Re-run the tests of the skills this app uses (after an Xcode or iOS update) and log the result in each skill's `proof/rechecks.md` |
| `/appling:design [screen]` | Apple's accessibility audit and light/dark/largest-text screenshots for each screen, against a checklist from the Human Interface Guidelines |
| `/appling:stack <parts>` | Add `supabase`, `cloudflare`, `github`, `apple`, `google`: files first, proven locally, then connected online step by step with the user's OK |
| `/appling:deploy [part]` | Check, show what will change, ask, deploy (`supabase db push`, `wrangler deploy`), check online |

Helpers live in `plugins/appling/bin/appling-*`. A plugin hook, `hooks/approve.py`, approves only Appling's own commands and files.

## First real-Mac test (9 Dec 2026)

Setup: the owner's MacBook Pro, macOS 26.6.1, Xcode 26.6, Claude Code 2.1.126 (Sonnet 4.6, API billing). App: **Wobble**, a funhouse-mirror camera, in `~/Desktop/Wobble`.

**Result:** the loop works end to end.
- `setup-check` passed 3 tests in 176s.
- `funhouse-mirror` (Bulge, Twirl, Pinch, Reset with Core Image) passed on try 1 and was saved as `funhouse_mirror`.
- `camera-wobble` (camera with a photo-library fallback) **reused `funhouse_mirror`**, passed on try 1 and was saved as `camera_wobble`. The camera also worked on the owner's iPhone.
- `/appling:graph` opened with real data.

**Problems found, all fixed and pushed:**

| Problem | Fix |
|---|---|
| Xcode's New Project screen: Next was greyed out (Organization Identifier empty), and Testing System "None" meant no UI test target | Docs explained both; 0.3.0's `/appling:new` removes the screens entirely |
| About 15 approval prompts on the first run | 0.2.1 `appling-allow` (one approval), then 0.3.0's approval hook |
| Settings looked for in `~/Desktop/.appling` because Desktop is a git repo and the project root was taken from the git root | 0.2.2: the root is the nearest folder with `.appling/config.env`, otherwise with an Xcode project |
| Three cloned simulators per test run | 0.2.3: `-parallel-testing-enabled NO` |
| Checks like "tapping Bulge works without crashing" (passes even if nothing happens) | 0.2.5: checks must prove the result, e.g. an accessibility value `bulge`, then `none` after Reset, plus `XCTAttachment` screenshots for anything only a person can judge |
| XcodeBuildMCP failed to start at first, and its screenshots needed temp-folder permission | 0.3.0: MCP is optional; `appling-shot --launch` opens the app and saves screens in the project |

## Not yet tested on a real Mac

- `/appling:new` and its Xcode template (`templates/new-app/`, objectVersion 77, file-system-synchronised groups, shared scheme). It was only parsed with a pbxproj parser on Linux.
- The approval hook. It was unit-tested on 30 commands, including injection attempts, but not inside a real Claude Code session.
- `appling-shot --launch`.
- Reading signing teams from the Apple Development certificate (`security` and `openssl`).

**Next step (owner's call, 11 Dec):** skip the new-user test, since the owner is the user. Test 0.4.0 on the Mac: a new app with `/appling:new`, then `/appling:stack supabase cloudflare github apple`, then one full-stack feature saved as a skill.

## Reuse test in Squish, 13 Dec 2026 (0.7.1)

- Library restored from `~/.appling-backup` (46 files, copied file by file through the device bridge because `cp -R` made locked folders); `camera_wobble` v2 finished after the secret scan and a review (try 5 passed, 2 tests, card complete, no design audit yet). Clutter left by the copy attempts was removed.
- `/appling:feature Funhouse mirror ...` in Squish: try 1 built but failed Apple's audit with only "Contrast failed", and `appling-shot --launch` couldn't open the app.
- 0.7.1: `applingAudit` collects every audit issue with the element's id or label (or its frame), saves an `audit-failure` screenshot and fails with one line listing them all (so `errors.txt` keeps it). `appling-shot` now picks the Simulator from `APPLING_DESTINATION` (preferring a booted one), boots it, installs the app from DerivedData if it's missing, and shows simctl's own error. Existing apps get the new `ApplingDesign.swift` when the design skill sees the old one.
- Result: try 5 passed after 4 contrast failures (`.bordered` blue-on-grey, default `.borderedProminent` white-on-blue ~3.8:1; fixed with `.bordered` + `.primary` text + `.tint`). The largest-text screenshot showed button labels breaking letter by letter. 0.7.2 adds both lessons to the design checklist.
- Reuse was **not** tested: the spec was written at 06:37, before the library was restored at 07:13, so it said "Skills used: None". Next: a photo-picker feature in Squish that should reuse `camera_wobble` and `funhouse_mirror`.

## Autopilot removed (0.7.0, 13 Dec 2026)

The owner decided autopilot (0.6.0) was a bad idea: practising from a catalog in fake practice apps makes skills that pass tests but don't carry what makes real apps good (flows, timing, polish), and the review load would grow, not shrink. The real way to learn an app is to use it on an iPhone or watch a recording of it. 0.7.0 removes `/appling:autopilot`, `appling-autopilot`, `lib/autopilot.py`, `templates/catalog/`, the try guard and the hook's practice-app rules (all in git history at 33550eb). Kept: `/appling:recheck`, a small command that re-runs the tests of the skills an app uses after an Xcode or iOS update. "Learn from a recording" (screen-record a flow in an app you admire, turn frames into a feature with checks, compare side by side) was discussed and put aside for now.

## Mac test, 13 Dec 2026 (0.6.0)

- Reinstall needed: `claude plugin update` said "not found" (the uninstall in the new-user test had run; install hadn't). `marketplace add` + `install` worked.
- `/appling:new Squish` worked with no Xcode screens and found the signing team. `setup-check` try 1 failed: Apple's accessibility audit said "Contrast nearly passed" on the template's grey `.secondary` subheadline; Claude fixed it and try 2 passed (2 tests). So the 0.5 design files compile and the audit runs. 0.6.1 fixes the template (primary text, body size) and adds the lesson to the design checklist.
- `~/.appling` was empty and newly created: the old library had been moved to `~/.appling-backup` on 9 Dec, to test as a new user. Both skills were there (`camera_wobble` v2 was never finished: still `.pending`). Restore: `cp -R ~/.appling-backup/library/. ~/.appling/library/`, then `appling-promote --finish camera_wobble`.

## Autopilot (0.6.0, 13 Dec 2026; removed in 0.7.0)

The owner wants the library to grow without building apps ("user should do less work"). Discussed first: a self-evolving *model* isn't possible with Claude (closed weights) and fully hands-off fails without a trusted evaluator (Darwin Gödel Machine, AlphaEvolve, and NVIDIA's ASPIRE all evolve code or skills against tests; ASPIRE's README calls training "skill refinement instead of gradient descent"). Note: ASPIRE stands for Agentic Skill Programming through Iterative Robot Exploration, not "Advanced Self-Practice..." as written above.

How it works:
- `templates/catalog/features.tsv` (67 features: group, simulator yes/partly/device, backend, core, prerequisites, and a fixed **proof** sentence the test must give) and `app-types.tsv` (29 app types with the words people use and their feature bundles).
- `lib/autopilot.py` via `bin/appling-autopilot`: catalog (also matches free words to app types), focus (`~/.appling/autopilot/focus.json`, with a skip list), plan (prerequisites first; score = app types needing it, core, simulator-testable; device-only features skipped; a combine task per chosen app type; every fourth task evolves a weak skill or re-checks one older than 30 days), start/time/next/done/digest (runs in `runs/<stamp>/`), review/skip, status, schedule/unschedule (a launchd plist running `claude -p "<autopilot prompt>" --max-turns N` in `~/.appling/autopilot`).
- The time box is enforced: `appling_autopilot_guard` in `appling-try` and `appling-check` counts tries and refuses when time or tries run out, only inside `~/.appling/autopilot/apps/`.
- The hook approves `appling-autopilot` (not schedule/unschedule), edits under `~/.appling/autopilot/apps/`, and `appling-stack` only when the session's cwd is inside a practice app.
- Skills from autopilot stay `.pending` with `catalog:` and `apps: Practice: ...` until the user keeps them (`appling-promote --finish`) or skips them (moved to `autopilot/skipped/`, never relearned unless `--unskip`).

Tested in the cloud session: catalog integrity, matching, focus and plan, start, the guard (2 tries allowed, the third refused; normal apps never blocked), done, digest, review, skip (and that skips stick), schedule plist (valid, weekends), status, unschedule, hook cases. **Not tested:** a real run on the Mac (the agent following the skill end to end), launchd loading, `claude -p` running the skill headless, the notification.

## Design (0.5.0, 12 Dec 2026)

The owner asked whether Appling uses Apple's design resources (developer.apple.com/design). It didn't, beyond accessibility identifiers for tests. 0.5.0 adds design as proof:
- `templates/new-app/__NAME__UITests/ApplingDesign.swift`: `applingAudit(app)` wraps XCTest's `performAccessibilityAudit(for: .all)` (iOS 17+); `applingDesignShots(name) { goTo }` relaunches with `-appling-appearance light|dark` and `-appling-text largest` and attaches three screenshots (`design-<name>-<look>`).
- `templates/new-app/__NAME__/ApplingDesignOverrides.swift`: `.applingDesignOverrides()` on the root view reads those launch arguments from UserDefaults (preferredColorScheme, dynamicTypeSize accessibility5).
- The template's UI tests gain `testFirstScreenDesign`, so `setup-check` proves both files compile and the first screen passes the audit.
- `skills/design/SKILL.md` (model-invoked and `/appling:design`): the tools, how every feature test uses them, a checklist from the HIG (system controls and Liquid Glass, SF Symbols, text styles, semantic colours, 44 pt, accessibility, states, Icon Composer), and the review flow for existing apps.
- feature, new, setup, method and skill-judge use it; promote copies screenshots from the latest app try (it used the latest try, which could be a backend check) and keeps up to 18.

**Not tested:** the Swift files have not been compiled (no Swift toolchain in the cloud session). First Mac test: `/appling:new` and check `testFirstScreenDesign` passes, then the screenshots in the try's `attachments/`.

## Backend and accounts (0.4.0, 11 Dec 2026)

**How it works:**
- `appling-stack <parts>` writes files from `templates/stack/`: `supabase/` (via `supabase init`) plus `tests/database/appling_safety.test.sql` (every public table has RLS), `server/` (a Worker with `/health`, vitest tests through `@cloudflare/vitest-plugin`, `wrangler.jsonc`), `.github/workflows/appling-{server,database,ios}.yml` (iOS only on manual dispatch: Mac minutes cost more), and `<App>/Backend.swift`. It sets `APPLING_STACK` in `config.env`. `apple` and `google` write nothing; they are guided in the skill.
- `appling-check <feature> server|db|signing|all` records a try of `"kind": "check"` in the same trace folder as `appling-try` tries (`"kind": "ios"`). `history.tsv` has a fifth column with the kind. Logs go through `appling_redact` (hides JWTs, `sb_` keys, database passwords).
- `appling-try --with-backend` starts the local Supabase (and runs `migration up`) and `wrangler dev` on 127.0.0.1:8787, passes `TEST_RUNNER_APPLING_SUPABASE_URL`, `..._ANON_KEY` and `..._WORKER_URL` to the tests, and stops the Worker afterwards. The UI test forwards `APPLING_*` to the app through `launchEnvironment` (in the new-app template).
- `appling-promote` needs the latest try of each kind to pass, with tests run. `appling-promote --finish <skill>` scans the skill for keys, passwords and secret files and removes `.pending` only if clean.
- The hook approves `appling-check` except `signing` (Xcode may create App IDs and profiles) and `--reset` (wipes local data); it never approves `appling-stack`, `appling-promote --finish` or any deploy.
- Skill cards have `kind` (feature or setup), `stack` and `backend` (none, local-tested, deploy-tested). The library, graph and skill-judge know them.
- Order of tools for online steps: a command or file, then a connector, then the browser. There's no Google Cloud connector that makes OAuth clients (checked 11 Dec), and the Gmail, Drive and Calendar connectors can't reach Google Cloud, so Google sign-in setup runs in the user's Chrome (Claude in Chrome, already signed in to Google). 0.4.1 makes Chrome the default for it, at the owner's request.

**Tested in the cloud session (Linux):**
- The Worker template: `npm test` passes 2 tests in the real Workers runtime; `wrangler dev` answers `/health`; a broken route fails the check with clear errors.
- The database tests on Postgres 16 + pgTAP with a stand-in `auth` schema: the safety test catches a table without RLS; the worked example (`templates/stack/supabase/examples/owned_rows*.sql`) passes 5 tests and catches a leaky policy.
- `appling-stack`, `appling-check` (server and db, through a Supabase stand-in), `appling-try --with-backend` (fake xcodebuild: all three addresses arrive, the Worker answers and is stopped), promote's two gates, the secret scan, the graph and library, and 17 hook cases.
- npm 10.9 (with Node 22) fails with "reading 'edgesOut'" on vitest 4; `appling_npm_install` retries with `npx npm@11`, which works.

**Website (11 Dec):** a "Full stack" section (`#stack`, first called "Front to back") with the six parts and their proof, a "With a backend" walkthrough and "What it adds to your app" in the Docs, a Try-it step for `/appling:stack`, and stateless wording in the hero, the Claude-or-Codex section and the FAQ. The demo graph now has 31 skills, with three backend ones (`/app_stack_setup` used by all six apps, `/supabase_auth_data`, `/worker_ai_proxy`), and the food app's order scene shows a database check line. The terminal's library counts follow the graph's growth order. The "Full stack" section (`#stack`) is now a connected diagram: seven parts (app, Supabase, Google, Apple Developer, Worker, AI model, GitHub) with labelled lines; a dot acts out five steps of one real moment with a caption in the middle. It pauses off-screen, shows the steps as a list with reduced motion, and becomes a grid that lights up per step on phones. No company logos (trademarks): original icons. Lines end at the boxes with arrowheads (one-way: signs, tests; two-way: data, sign-in, requests, AI call), and the active line turns dark. The top bar has four links (How it works, Full stack, Docs, FAQ), GitHub, a light/dark button (saved in localStorage as `appling-theme`) and Install; Teams moved to the footer.

**Not yet tested on a real Mac:** the real Supabase stack in Docker (its images were too big to download in the cloud session), `supabase status -o env` key names on the owner's CLI version, `Backend.swift` compiling, Simulator apps reaching 127.0.0.1, the signing check, the GitHub workflows on GitHub, and every online step.

## Ideas discussed, not built

- **Learn from past sessions without visiting old projects:** run import from the new app's folder, read history across apps, and turn repeated errors into "from past sessions, not proven" warnings.
- **List the apps that have Claude Code history**, so the user picks one to import.
- **Paid "Appling for teams"** (an open-core model, like mem0):
  - shared reviewed library
  - cloud Simulators on more iOS versions and devices
  - verified starter skills updated each iOS release
  - reports
  - SSO, audit log and self-hosting
  - billing by verification runs, not seats
  - Rule: never move existing features out of the free plugin.
- **Backend, later:** Google Cloud, AWS and Baseten beyond sign-in; Supabase Edge Functions; a skill that proves a Worker checks Supabase access tokens; cloud test backends as part of the paid team plan.
- **Not done:**
  - no GitHub release or tags (users install from `main`)
  - no custom domain
  - old Google Drive zips (0.1.0–0.2.0) still shared
  - no plugin icon (`claude plugin validate` warns)
  - no other AI tools supported yet (Claude Code only, by the owner's choice)

## How the owner likes to work

- **Writing:** plain, short English with no jargon. Explain new terms with simple analogies, and give step-by-step commands they can paste.
- **Decisions:** often "you decide". Make a sensible call and say what you chose.
- **Honesty:** don't overclaim. Appling's speed-up isn't measured yet, and the Simulator can't really test the camera, Face ID or Apple Pay.
- **During a live Mac test:** answer each approval prompt with the exact option to pick and why. Fix plugin bugs at once, bump the version, push, and tell them the update commands (`/exit`, `claude plugin update appling@appling`, `claude -c`).

## Release checklist

See `CLAUDE.md`:
1. `bash -n` the scripts.
2. `py_compile` the Python files.
3. Run `claude plugin validate` on both manifests.
4. Bump the version in `plugins/appling/.claude-plugin/plugin.json`.
5. Rebuild `download/appling.zip` from `plugins/`.
6. Update `README.md` and `site/index.html` if users will see the change.
7. Push; Cloudflare redeploys the site.
8. Republish the artifact copy.
