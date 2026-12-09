# Security

Appling runs scripts on your Mac, reads your projects, and, when you agree, your past Claude Code sessions. Security reports are taken seriously.

## Report a vulnerability

Please don't open a public issue. Report it privately through GitHub: on this repository's **Security** tab, choose **Report a vulnerability**. Include what you found, how to reproduce it, and what it could expose.

You'll get an answer within a week. Once a fix is released, you'll be credited if you'd like.

## What's in scope

- The scripts in `plugins/appling/bin` and `plugins/appling/lib`
- The skills and agent instructions in `plugins/appling/skills` and `plugins/appling/agents`, for example instructions that could make Claude act without the user's consent
- The approval hook, `plugins/appling/hooks/approve.py`, for example a command it approves that it shouldn't
- The graph page template, `plugins/appling/templates/graph.html`
- The website in `site/`

Problems in Claude Code, Xcode, XcodeBuildMCP or other tools Appling uses should go to those projects.

## How Appling handles your data

- Everything is stored on your Mac as plain files: `.appling/` in each project and `~/.appling/`.
- Appling uploads nothing itself. As in any Claude Code session, Claude sees the code and summaries it works with.
- Past Claude Code sessions (`~/.claude/projects`) and Claude data exports are read only after you agree, and only locally.
- Appling's approval hook approves only its own commands and files (see the README's "Approval prompts"). Everything else asks as usual, and `APPLING_NO_AUTO_APPROVE=1` turns it off.
- The graph page loads one library (d3) from cdnjs.cloudflare.com. Nothing else is loaded from the internet.
