#!/usr/bin/env python3
"""Appling's approval hook (PreToolUse).

Approves only Appling's own work, so a user isn't asked a dozen times on the first run:
  - Appling's helper commands (appling-*), optionally with APPLING_DIR=... in front and 2>&1 after,
    except:
      appling-import --history / --chats-export, which read past chats
      appling-stack, which adds files to the user's project
      appling-check ... signing, which may create App IDs and profiles in the Apple account
      appling-check ... --reset, which deletes the local database's data
      appling-promote --finish, which publishes a skill to the library
    These always ask. Deploys (wrangler deploy, supabase db push, gh repo create ...) are never
    approved here either.
  - read-only Xcode queries: xcodebuild -list / -showBuildSettings / -version,
    xcrun simctl list, xcrun xcresulttool get, optionally piped into grep, head, tail or wc
  - reading Appling's own files (the plugin folder and ~/.appling)
  - writing skills into the library (~/.appling/library)
  - writing code in autopilot's own practice apps (~/.appling/autopilot/apps), never the user's apps
  - appling-autopilot, except schedule and unschedule, which always ask
Anything else gets no answer from this hook, so Claude Code asks as usual.
Set APPLING_NO_AUTO_APPROVE=1 to turn it off.
"""
import json
import os
import re
import shlex
import sys

APPLING_CMDS = {"appling-doctor", "appling-try", "appling-shot", "appling-log", "appling-library",
                "appling-promote", "appling-graph", "appling-import", "appling-allow", "appling-new",
                "appling-check", "appling-autopilot"}
PIPE_OK = {"grep", "head", "tail", "wc"}
UNSAFE = re.compile(r"[;&`<>\n\r]|\$\(|\|\|")
PRACTICE = False  # set by bash_ok(..., practice=True), only inside autopilot's practice apps
PLUGIN_ROOT = os.environ.get("CLAUDE_PLUGIN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def approve(reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "allow",
        "permissionDecisionReason": "Appling: " + reason}}))
    sys.exit(0)


def first_segment_ok(words):
    words = list(words)
    if words and words[0].startswith("APPLING_DIR="):
        words = words[1:]
    if not words:
        return False
    cmd = words[0]
    if "/" in cmd:
        # Only Appling's own copy, not any file that happens to share the name.
        if os.path.dirname(os.path.realpath(cmd)) != os.path.realpath(os.path.join(PLUGIN_ROOT, "bin")):
            return False
        cmd = os.path.basename(cmd)
    if cmd == "appling-import" and any(w.startswith(("--history", "--chats-export")) for w in words):
        return False  # reading past sessions or a chat export always asks the user
    if cmd == "appling-check" and any(w in ("signing", "--reset") for w in words[1:]):
        return False  # changes the Apple account, or deletes local data: always asks
    if cmd == "appling-autopilot" and len(words) > 1 and words[1] in ("schedule", "unschedule"):
        return False  # changes when things run on the Mac: always asks
    if cmd == "appling-promote" and "--finish" in words[1:]:
        return False  # the person sees the skill go into the library
    if cmd in APPLING_CMDS:
        return True
    if cmd == "appling-stack" and PRACTICE:
        return True  # adding backend files to Appling's own practice app, never the user's
    if cmd == "xcodebuild" and len(words) > 1 and words[1] in ("-list", "-showBuildSettings", "-version"):
        return True
    if cmd == "xcrun" and words[1:3] == ["simctl", "list"]:
        return True
    if cmd == "xcrun" and words[1:3] == ["xcresulttool", "get"]:
        return True
    return False


def in_practice_app(cwd, home):
    return under(cwd, [os.path.join(home, "autopilot", "apps")])


def bash_ok(command, practice=False):
    """practice=True: also allow adding backend files with appling-stack, only inside autopilot's practice apps."""
    global PRACTICE
    PRACTICE = practice
    c = command.strip()
    c = re.sub(r"\s+2>&1\s*$", "", c)
    c = re.sub(r"\s+2>/dev/null", "", c)
    if UNSAFE.search(c):
        return False
    # Split into piped commands, respecting quotes (a grep pattern may hold a "|").
    try:
        lex = shlex.shlex(c, posix=True, punctuation_chars="|")
        lex.whitespace_split = True
        tokens = list(lex)
    except ValueError:
        return False
    parts, cur = [], []
    for tok in tokens:
        if tok == "|":
            parts.append(cur)
            cur = []
        elif "|" in tok and set(tok) == {"|"}:
            return False
        else:
            cur.append(tok)
    parts.append(cur)
    if not first_segment_ok(parts[0]):
        return False
    for w in parts[1:]:
        if not w or w[0] not in PIPE_OK:
            return False
    return True


def under(path, roots):
    if not path:
        return False
    real = os.path.realpath(os.path.expanduser(path))
    for r in roots:
        r = os.path.realpath(os.path.expanduser(r))
        if real == r or real.startswith(r + os.sep):
            return True
    return False


def main():
    if os.environ.get("APPLING_NO_AUTO_APPROVE"):
        return
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return
    tool = data.get("tool_name", "")
    inp = data.get("tool_input") or {}
    plugin_root = PLUGIN_ROOT
    home = os.environ.get("APPLING_HOME") or "~/.appling"
    if tool == "Bash":
        cmd = inp.get("command", "")
        if bash_ok(cmd):
            approve("its own command")
        elif in_practice_app(data.get("cwd"), home) and bash_ok(cmd, practice=True):
            approve("its own command, in an autopilot practice app")
    elif tool in ("Read", "Glob", "Grep"):
        path = inp.get("file_path") or inp.get("path")
        if under(path, [plugin_root, home]):
            approve("reading its own files")
    elif tool in ("Edit", "Write", "MultiEdit"):
        if under(inp.get("file_path"), [os.path.join(home, "library"), os.path.join(home, "autopilot", "apps")]):
            approve("writing to your skill library")


if __name__ == "__main__":
    main()
