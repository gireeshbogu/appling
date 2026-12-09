# Appling

A Claude Code plugin that turns building iPhone apps into practice. Each feature is built in the iPhone Simulator against checks you confirm, every try is recorded, and only what passes is kept as a skill that all your apps share.

## Install

```sh
claude plugin marketplace add gireeshbogu/appling
claude plugin install appling@appling
```

You need a Mac with Xcode, Node.js 18 or newer, and an app with a UI test target.

## Quick start

In your Xcode project folder, start `claude` and run:

1. `/appling:setup`: prepare the project
2. `/appling:import`: optional, find what an app you already have can teach
3. `/appling:feature Lock the app with Face ID`: confirm the checks, then it builds and records every try
4. `/appling:save face-id-lock face_id_lock`: keep it as a skill
5. `/appling:evolve face-id-lock` or `/appling:practice`: improve it, or learn something new
6. `/appling:graph`: see what it has learned

The full guide (every command, where files are saved, troubleshooting and limits) is at https://github.com/gireeshbogu/appling
