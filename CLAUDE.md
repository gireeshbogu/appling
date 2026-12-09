# Appling repository

This repo is a Claude Code plugin marketplace with one plugin, Appling. It also holds the landing page.

**Start here:** `docs/HANDOFF.md` says where the project stands, what was tested on a real Mac, what's still untested, and how the owner likes to work.

## Layout

- `.claude-plugin/marketplace.json`: the marketplace. Don't put a `version` here; it comes from the plugin's own manifest.
- `plugins/appling/`: the plugin
  - `.claude-plugin/plugin.json`: name and version
  - `.mcp.json`: the XcodeBuildMCP server
  - `skills/<name>/SKILL.md`: one per `/appling:<name>` command; `method` is the model-invoked overview
  - `agents/skill-judge.md`: the independent skill reviewer
  - `bin/appling-*`: helper commands, on PATH while the plugin is enabled
  - `lib/common.sh`: shared by every helper
  - `lib/graph.py` and `lib/importer.py`: used by `appling-graph` and `appling-import`
  - `hooks/`: `hooks.json` and `approve.py`, which approves only Appling's own commands and files. Keep it narrow: anything that changes the user's code, reads past chats or runs other commands must still ask.
  - `templates/`: the skill card, feature spec and graph page; `templates/new-app/` is the Xcode project `appling-new` copies (`__NAME__`, `__BUNDLE__`, `__TEAM__` are filled in)
- `download/appling.zip`: the plugin zipped for manual installs. Rebuild it on every release.
- `docs/HANDOFF.md`: current status and next steps; update it when something important changes
- `site/index.html`: the landing page, one self-contained file. Cloudflare Pages deploys it from `main`.

## Rules

- **Only tested work becomes a skill.** Keep the gates: acceptance checks confirmed by the user, `appling-promote` refusing failed or test-less tries, and the skill-judge review.
- **Scripts:** must run on macOS's bash 3.2. No associative arrays and no `mapfile`; expand empty arrays as `${arr[@]+"${arr[@]}"}`. Python is standard library only, 3.8+.
- **Privacy:** never read `~/.claude` history or a chat export without the user's OK, and never upload anything.
- **Writing:** user-facing text is short, plain English, without jargon.

## Checks before committing

```sh
bash -n plugins/appling/bin/*
python3 -m py_compile plugins/appling/lib/*.py plugins/appling/hooks/*.py
claude plugin validate .
claude plugin validate ./plugins/appling
```

For a release, bump `version` in `plugins/appling/.claude-plugin/plugin.json`, rebuild `download/appling.zip` from the `plugins` folder, and update `README.md` and `site/index.html` if users will see the change.
