# Appling: where things stand

Handoff for a new session, written 9 December 2026 after the first real-Mac test. Read this, then `CLAUDE.md` for the repo rules.

## What Appling is

A Claude Code plugin that makes an AI coding agent better at building iPhone apps with every app you ship.

- **The loop:** the developer describes a feature and confirms its acceptance checks. The agent builds it in the iPhone Simulator with a UI test and records every try (screens, logs, errors, notes). What passes is saved as a **skill** shared by all the developer's apps. `/appling:evolve` tries better versions against the same test, and `/appling:practice` suggests new features to learn.
- **Positioning:** "notes vs proof". Claude and Codex already have memory, so Appling keeps proven skills, not notes: working code, the test that proves it, and the record of every try. It runs on top of Claude Code; it doesn't replace it.
- **Inspiration:** ASPIRE (Advanced Self-Practice and Iterative Refinement), adapted from tasks to iPhone features.
- **Developer's role:** decides what to build, confirms what "done" means, judges how it looks, approves what ships. The agent stops and asks after 5 failed tries.

## Links

- Repo (public, Apache 2.0): https://github.com/gireeshbogu/appling
- Website (Cloudflare Pages, deploys `site/` from `main` on every push): https://appling-bpw.pages.dev
- Preview copy of the website on Claude: artifact slug `bb703814-d241-4742-9915-1c9b799d0fda` (https://claude.ai/artifact/Q9T6LHA6omXP583FAGTHsf). Republish it from `site/index.html` when the page changes.
- Install: `claude plugin marketplace add gireeshbogu/appling`, then `claude plugin install appling@appling`. Update: `claude plugin update appling@appling`.
- Team waitlist: GitHub issue form `.github/ISSUE_TEMPLATE/teams-waitlist.yml`. Sign-ups are public issues labelled `teams-waitlist`.

## Commands (plugin 0.3.0)

| Command | What it does |
|---|---|
| `/appling:new <Name> [about]` | Create a SwiftUI iPhone app with a UI test target, bundle ID, signing team, settings, git repo and approvals, then prove it builds |
| `/appling:setup` | Prepare an existing Xcode project |
| `/appling:import` | Find candidate skills in an existing app and, with OK, its past Claude Code sessions |
| `/appling:feature <sentence>` | Confirm checks, then build with a test, recording every try (up to 5) |
| `/appling:save <feature> <skill>` | Keep a passing feature as a skill, reviewed by the `skill-judge` agent |
| `/appling:evolve`, `/appling:practice`, `/appling:library`, `/appling:graph` | Improve, learn next, search, see the map (`~/.appling/graph.html`) |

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

**Next step:** act as a new user. Create a fresh app with `/appling:new` and check that a new app reuses Wobble's skills.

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
- **Not done:**
  - landing-page demo terminal still shows `/appling:setup`, not `/appling:new`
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
