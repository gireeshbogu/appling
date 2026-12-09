# Contributing to Appling

Thanks for helping. Appling is early, so bug reports from real Macs are the most useful thing right now.

## Report a problem

Open an [issue](https://github.com/gireeshbogu/appling/issues) with:

- what you ran (for example `/appling:feature Lock the app with Face ID`)
- what happened, and what you expected
- your macOS, Xcode and Claude Code versions (`sw_vers`, `xcodebuild -version`, `claude --version`)
- for a failed try, the relevant lines from `.appling/traces/<feature>/try-NNN/errors.txt` and `build.log`

Remove anything private from logs before posting: app names you'd rather not share, paths, keys, tokens or personal data.

Security problems go through [SECURITY.md](SECURITY.md), not public issues.

## Work on the plugin

The plugin lives in `plugins/appling`. Try your changes without installing:

```sh
cd /path/to/an/ios/app
claude --plugin-dir /path/to/appling/plugins/appling
```

Or install it from your local copy of the repo the way users do:

```sh
claude plugin marketplace add /path/to/appling
claude plugin install appling@appling
```

Run `/reload-plugins` in a session after editing.

## Before you open a pull request

1. **Check the scripts:** `bash -n plugins/appling/bin/*` and `python3 -m py_compile plugins/appling/lib/*.py`.
2. **Validate the plugin and marketplace:** `claude plugin validate .` and `claude plugin validate ./plugins/appling`.
3. **Release changes:** if you change what users get, bump `version` in `plugins/appling/.claude-plugin/plugin.json` only (not in `marketplace.json`), then rebuild the download zip from the `plugins` folder:
   ```sh
   cd plugins && rm -f ../download/appling.zip && zip -qr ../download/appling.zip appling -x '*.DS_Store' '*__pycache__*'
   ```
4. **Docs:** update `README.md`, and `site/index.html` if the change is visible on the website.
5. **PR description:** say what you tested and how. Most of Appling can only be fully tested on a Mac with Xcode, so note what you could and couldn't run.

## Ground rules

- **Only tested work becomes a skill.** Never weaken the checks in `appling-promote` or the steps that confirm acceptance checks with the user.
- **Scripts:** keep them working with the bash 3.2 that ships with macOS, and keep Python to the standard library (3.8+).
- **Privacy:** nothing leaves the user's Mac. Reading past sessions or chat exports always needs the user's OK first.
- **Writing:** user-facing text is short, plain English.

By contributing, you agree your contribution is licensed under the [Apache License 2.0](LICENSE).
