# Appling

**Every app you ship teaches the next one.**

Website: https://appling-bpw.pages.dev

AI coding agents can remember your notes, but not what they've proven. Each new app still rebuilds the same features, rediscovers the same bugs and reuses old code with no proof it works. Appling is a Claude Code plugin that turns building iPhone apps into practice, so every app you ship makes your agent better at the next one.

- **You describe it.** Say what a feature should do in one sentence. Appling turns it into acceptance checks, and you confirm what "done" means.
- **1. Try and record.** Your agent builds the feature in the iPhone Simulator with a test, records every try (the code, the screens, the logs) and keeps fixing until the test passes.
- **2. Save what works.** What passed becomes a skill: its code, its test, the proof and the lessons from the failed tries. Every app you build shares one library.
- **3. Explore.** The agent tries better versions of a skill against the same test and keeps the winner, and suggests new features to learn.

Version 0.2 is an early release for testing. Every part has been tested against stand-ins for Xcode and the Simulator; please [open an issue](https://github.com/gireeshbogu/appling/issues) with anything that breaks on your Mac.

---

## Contents

- [What you need](#what-you-need)
- [Install](#install)
- [First run](#first-run)
- [Start from an app you already have](#start-from-an-app-you-already-have)
- [Build, save and improve a feature](#build-save-and-improve-a-feature)
- [See what it learned](#see-what-it-learned)
- [All commands](#all-commands)
- [Where things are saved](#where-things-are-saved)
- [Updating](#updating)
- [Troubleshooting](#troubleshooting)
- [Limits](#limits)
- [Privacy](#privacy)

## What you need

- A Mac with **Xcode** and at least one iOS Simulator
- **Claude Code**, signed in with your Claude account. You don't need an API key.
- **Node.js 18 or newer** (`brew install node`). It runs [XcodeBuildMCP](https://github.com/getsentry/XcodeBuildMCP), which lets Claude build, run, screenshot and tap your app in the Simulator.
- An Xcode project with a **UI test target** (see [First run](#first-run))

## Install

In Terminal:

```sh
claude plugin marketplace add gireeshbogu/appling
claude plugin install appling@appling
```

Or, inside a Claude Code session, run `/plugin marketplace add gireeshbogu/appling` and then `/plugin install appling@appling`. If an install inside a session fails and you have no GitHub SSH key, start Claude Code with `CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1`.

Check that it loaded: type `/appling:` in a session and the commands appear. Run `/mcp` and look for `plugin:appling:xcodebuild`.

**Without the marketplace:** download [`appling.zip`](https://github.com/gireeshbogu/appling/raw/main/download/appling.zip), unzip it, and either run `claude --plugin-dir ~/Downloads/appling` from your project folder (one session), or move the folder to `~/.claude/skills/appling` (every session).

## First run

1. **Add a UI test target, once per app.** Appling proves every feature with a UI test, and it doesn't edit Xcode project files to add targets itself.
   - **New app:** in File > New > Project > iOS > App, set **Testing System** to "XCTest for Unit and UI Tests". Xcode won't let you continue until **Organization Identifier** is filled in: you don't look this up, you choose it. Use a reverse-domain name such as `com.yourname` (it only has to be unique if you publish to the App Store).
   - **Existing app:** choose File > New > Target > UI Testing Bundle, with your app as the target to test.
2. **Open your project folder in Terminal and start Claude Code** with `claude`.
3. **Run `/appling:setup`.** Claude:
   - checks Xcode, the Simulator and Node
   - finds your scheme and a simulator
   - writes `.appling/config.env`
   - runs one test try to prove the loop works

   If something is missing, it tells you the one-line fix. It also adds `.appling/traces/` to `.gitignore`.

## Start from an app you already have

```text
/appling:import
```

Most people already have an app. Appling can start from it instead of from zero:

- **It reads your app.** It scans the Swift code for about 25 iPhone features the app already has, such as Apple Pay, Face ID, widgets, Live Activities, HealthKit and CloudKit. It notes which ones already have a UI test.
- **It reads your past sessions, if you agree.** Claude asks first. It reads your Claude Code history for this folder on this Mac (`~/.claude/projects`) to find what you asked for and which errors kept coming back.
- **It can read your Claude chats too.** Export your data from Claude (Settings > Privacy > Export data) and give Claude the path to `conversations.json`.
- **It proves before it keeps.** Everything found is a **candidate**. Pick the ones to prove. For each, Claude confirms the acceptance checks with you, then runs the existing UI test or writes one for the current behaviour. Only when the test passes is it saved as a skill. Lessons from past sessions go into the skill, marked "(from past sessions)".

## Build, save and improve a feature

**Describe it, then try and record**

```text
/appling:feature Lock the app with Face ID
```

1. Claude writes a short spec with acceptance checks, such as "the app opens locked" and "a matching face unlocks it". It asks you to confirm them before writing any code.
2. It looks in your library for skills to reuse, and follows their lessons.
3. It writes the UI test with the code. System screens that UI tests can't drive (the Apple Pay sheet, Face ID, the camera) are faked behind a launch argument and listed for a real-iPhone check.
4. It runs up to **5 tries**. Each try is recorded in `.appling/traces/<feature>/try-NNN/`, and Claude writes down what failed and what it changed. If it's still failing after 5 tries, it stops and asks you.
5. When the test passes, it walks through the app in the Simulator and screenshots the key screens.

**Save what works**

```text
/appling:save face-id-lock face_id_lock
```

The feature becomes a skill in `~/.appling/library/face_id_lock/`, holding:
- the code (with this app's names swapped for placeholders)
- the test
- the proof (every try, the screenshots)
- the lessons from failed tries
- what still needs a real-iPhone check

An independent reviewer agent checks the skill before it's final. A skill is saved only if the latest try passed and tests actually ran. If the skill already exists, the old version is kept in `versions/`.

**Explore**

```text
/appling:evolve face-id-lock
/appling:practice
```

- `evolve` writes 2–3 genuinely different versions in git worktrees, runs the same test on each and compares them. It keeps the winner, and asks before merging into your branch.
- `practice` looks at your library and suggests what to learn next, from easy to hard.

## See what it learned

```text
/appling:graph
```

This opens `~/.appling/graph.html` in your browser, a map of your own work:
- your apps as hubs, with their skills around them (skills shared by more apps are bigger)
- every try as a dot: green passed, red failed
- features you started but haven't saved, drawn dashed
- features found by `/appling:import` but not proven yet, in grey

Click a skill to see its versions, apps, tries, lessons and folder.

## All commands

| Command | What it does |
|---|---|
| `/appling:setup` | Prepare a project: check the Mac, find the scheme and simulator, run one test try |
| `/appling:import [folder]` | Find candidate skills in an existing app and, with your OK, its past sessions |
| `/appling:feature <sentence>` | Confirm checks, then build the feature with a test, recording every try |
| `/appling:save <feature> [skill]` | Keep a passing feature as a skill, reviewed by an independent agent |
| `/appling:evolve <feature> [n]` | Try 2–3 other versions against the same test and keep the best |
| `/appling:practice [area]` | Suggest what to learn next and write the specs |
| `/appling:library [words]` | Search and read your skills |
| `/appling:graph` | Open the map of everything learned |

Claude runs these helper commands for you; you can run them yourself too. Each one prints its usage with `--help`.

| Helper | What it does |
|---|---|
| `appling-doctor` | Check Xcode, Simulator, Node and the project config |
| `appling-try <feature> [--only Target/Class] [--variant v2]` | One recorded try: build, test, save the trace |
| `appling-shot <feature> [label]` | Save a Simulator screenshot into the latest try |
| `appling-log <feature> [minutes]` | Save the app's recent log and new crash reports |
| `appling-promote <feature> <skill>` | Start a skill from a passing feature (refuses failed or test-less tries) |
| `appling-library [words]` | List or search skills; `--show <skill>` prints one card |
| `appling-import [--history] [--chats-export file]` | Find candidates in an existing app |
| `appling-graph [--no-open]` | Write and open the graph |

## Where things are saved

```text
your-app/.appling/
  config.env                 scheme, simulator, app name
  features/<slug>.md         spec and acceptance checks for each feature
  traces/<slug>/
    history.tsv              one line per try: passed or failed, time
    try-001/                 command.txt, code.diff, build.log, errors.txt,
                             result.json, test-summary.json, Result.xcresult,
                             attachments/, screens/, app-log.txt, notes.md

~/.appling/
  library/<skill>/           SKILL.md, code/, tests/, proof/, versions/
  candidates/<app>.json      what /appling:import found
  graph.html                 the latest graph
```

Set `APPLING_HOME` to keep the library somewhere else, such as a synced folder or its own git repository.

## Fewer approval prompts

Claude Code asks before each new command, and Appling runs many. `/appling:setup` offers to allow Appling's own commands (`appling-*`, `xcodebuild`, `xcrun simctl`, `xcrun xcresulttool`, its Xcode tools, reading its templates and library, and writing skills into the library) for the project in one step. It runs `appling-allow`, which adds the rules to the project's `.claude/settings.local.json`. Remove them from that file at any time.

## Updating

```sh
claude plugin update appling@appling
```

Or turn on auto-update for the `appling` marketplace under **Marketplaces** in `/plugin`.

## Troubleshooting

| Problem | Fix |
|---|---|
| `/appling:` commands don't appear | Run `/reload-plugins`, or check `claude plugin list` shows `appling@appling` as enabled |
| `/mcp` shows the xcodebuild server failing | Check `node -v` is 18 or newer |
| A try fails before any test runs | Open `.appling/traces/<feature>/try-NNN/build.log`. Signing settings and a missing simulator are the usual causes; `appling-doctor` checks the basics |
| `no tests ran` | Check the `--only` name matches your UI test target and class |
| `Permission denied` running a helper | Run `chmod +x` on the plugin's `bin/*` (only needed after a manual zip install) |
| `/appling:import` finds no sessions | It only reads Claude Code sessions started in that folder on this Mac |

## Limits

- **The Simulator can't prove everything.** The real Apple Pay sheet, Face ID, the camera, Back Tap and health sensors are faked in UI tests. Skills that rely on them stay `simulator-tested` until you check them on a real iPhone and set `status: device-tested`.
- **UI test targets:** add one in Xcode once per app; Appling won't add targets itself.
- **Versions run one at a time:** `/appling:evolve` runs its versions one after another, not in parallel.
- **Suggestions, not search:** choosing what to practise is a suggestion from Claude, not an automatic search.
- **History format:** reading past sessions depends on Claude Code's local history format. If that changes, the import reports no sessions rather than wrong data.

## Privacy

Appling keeps everything on your Mac as plain files and uploads nothing itself. Past sessions and chat exports are read locally, and only when you agree. As with any Claude Code session, Claude sees the code and summaries it works with.

## Landing page

The landing page is `site/index.html`, a single self-contained file. It's deployed on Cloudflare Pages at https://appling-bpw.pages.dev, which rebuilds on every push to `main` (no build command, output directory `site`).

## For teams (planned)

The plugin stays free and open source. A paid service for teams is planned for the parts that need a server: one shared, reviewed skill library, cloud Simulators that check skills on more iOS versions and devices, verified starter skills, reports, and company controls such as single sign-on and audit logs. Nothing is built yet. If your team would use it, [join the waitlist](https://github.com/gireeshbogu/appling/issues/new?template=teams-waitlist.yml).

## License

Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE). The license lets anyone use, change and share the code, including commercially; it doesn't grant use of the Appling name or logo.
