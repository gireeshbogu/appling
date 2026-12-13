#!/usr/bin/env python3
"""Appling autopilot: practise on its own, inside a time box, then leave a short digest.

Used by bin/appling-autopilot. Standard library only, Python 3.8+.

Files, all under $APPLING_HOME/autopilot (default ~/.appling/autopilot):
  focus.json        what the user is interested in (app types, extra features, their words)
  config.json       minutes per run, tries per run
  plan.json         the ranked queue of practice tasks
  active-run.json   the run in progress: deadline, tries used, its folder
  runs/<stamp>/     log.tsv and digest.md for each run
  apps/<App>/       practice apps (made with appling-new)
  skipped/          skills the user chose not to keep
"""
import datetime as dt
import json
import os
import plistlib
import re
import shutil
import sys
import time

PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(PLUGIN, "templates", "catalog")
HOME = os.path.expanduser(os.environ.get("APPLING_HOME") or "~/.appling")
AP = os.path.join(HOME, "autopilot")
LIB = os.path.join(HOME, "library")
DEFAULTS = {"minutes": 60, "max_tries": 30}
SIM_SCORE = {"yes": 2, "partly": 0, "device": -100}


# ---------- catalog ----------

def _rows(name, cols):
    out = []
    with open(os.path.join(CATALOG, name), encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("#") or not line.strip():
                continue
            parts = line.rstrip("\n").split("\t")
            out.append(dict(zip(cols, parts)))
    return out


def features():
    rows = _rows("features.tsv", ["id", "group", "name", "simulator", "backend", "core", "needs", "proof"])
    for r in rows:
        r["needs"] = [] if r["needs"] == "-" else r["needs"].split()
    return {r["id"]: r for r in rows}


def app_types():
    rows = _rows("app-types.tsv", ["id", "group", "name", "words", "features"])
    for r in rows:
        r["features"] = r["features"].split()
        r["words"] = r["words"].split()
    return {r["id"]: r for r in rows}


# ---------- state ----------

def _load(name, default):
    try:
        with open(os.path.join(AP, name), encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


def _save(name, data):
    os.makedirs(AP, exist_ok=True)
    tmp = os.path.join(AP, name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)
    os.replace(tmp, os.path.join(AP, name))


def config():
    c = dict(DEFAULTS)
    c.update(_load("config.json", {}))
    return c


def library_skills():
    """Skill name -> {catalog id, pending, tries, failed, date}."""
    out = {}
    if not os.path.isdir(LIB):
        return out
    for name in sorted(os.listdir(LIB)):
        card = os.path.join(LIB, name, "SKILL.md")
        if not os.path.isfile(card):
            continue
        text = open(card, encoding="utf-8", errors="replace").read()
        m = re.search(r"^catalog:\s*(\S+)", text, re.M)
        tries = failed = 0
        tpath = os.path.join(LIB, name, "proof", "tries.md")
        if os.path.isfile(tpath):
            t = open(tpath, encoding="utf-8", errors="replace").read()
            tries = len(re.findall(r"^#+ *try-\d+", t, re.M | re.I)) or t.count("try-")
            failed = len(re.findall(r"FAILED", t))
        d = re.search(r"Passing try: \S+ on (\d{4}-\d{2}-\d{2})",
                      open(os.path.join(LIB, name, "proof", "README.md"), encoding="utf-8", errors="replace").read()
                      ) if os.path.isfile(os.path.join(LIB, name, "proof", "README.md")) else None
        out[name] = {"catalog": m.group(1) if m else name.replace("_", "-"),
                     "pending": os.path.exists(os.path.join(LIB, name, ".pending")),
                     "tries": tries, "failed": failed, "date": d.group(1) if d else ""}
    return out


def known_features(skills):
    return {s["catalog"] for s in skills.values() if not s["pending"]}


# ---------- commands ----------

def cmd_catalog(args):
    F, T = features(), app_types()
    words = " ".join(a for a in args if not a.startswith("--")).lower()
    if "--features" in args:
        group = None
        for f in sorted(F.values(), key=lambda r: (r["group"], r["name"])):
            if group != f["group"]:
                group = f["group"]
                print("\n" + group)
            tag = {"yes": "", "partly": "  (system UI faked in tests)", "device": "  (needs a real iPhone)"}[f["simulator"]]
            print("  %-22s %s%s" % (f["id"], f["name"], tag))
        return 0
    if words:
        tokens = re.findall(r"[a-z]+", words)
        scored = []
        for t in T.values():
            hay = set(t["words"]) | set(re.findall(r"[a-z]+", t["name"].lower()))
            score = sum(1 for w in tokens if w in hay or any(h.startswith(w) for h in hay if len(w) > 3))
            if score:
                scored.append((score, t))
        scored.sort(key=lambda x: -x[0])
        if not scored:
            print("No app type matches those words. See them all with: appling-autopilot catalog")
            return 0
        print("App types that match:")
        for score, t in scored[:6]:
            print("  %-15s %s: %s" % (t["id"], t["name"], ", ".join(F[f]["name"] for f in t["features"][:6]) + ", ..."))
        return 0
    group = None
    for t in sorted(T.values(), key=lambda r: (r["group"], r["name"])):
        if group != t["group"]:
            group = t["group"]
            print("\n" + group)
        print("  %-15s %s (%d features)" % (t["id"], t["name"], len(t["features"])))
    print("\nFeatures: appling-autopilot catalog --features. Match words: appling-autopilot catalog running meditation")
    return 0


def _opt(args, name, default=None):
    if name in args:
        i = args.index(name)
        if i + 1 < len(args):
            return args[i + 1]
    return default


def cmd_focus(args):
    F, T = features(), app_types()
    focus = _load("focus.json", {"types": [], "features": [], "words": ""})
    if "--clear" in args:
        focus = {"types": [], "features": [], "words": "", "skip": focus.get("skip", [])}
    for f in [x for x in re.split(r"[,\s]+", _opt(args, "--unskip", "") or "") if x]:
        focus["skip"] = [x for x in focus.get("skip", []) if x != f]
    types = [x for x in re.split(r"[,\s]+", _opt(args, "--types", "") or "") if x]
    feats = [x for x in re.split(r"[,\s]+", _opt(args, "--features", "") or "") if x]
    bad = [x for x in types if x not in T] + [x for x in feats if x not in F]
    if bad:
        print("appling: not in the catalog: " + ", ".join(bad) + ". See: appling-autopilot catalog")
        return 2
    if "--add" in args:
        focus["types"] = list(dict.fromkeys(focus["types"] + types))
        focus["features"] = list(dict.fromkeys(focus["features"] + feats))
    else:
        if types or "--types" in args:
            focus["types"] = types
        if feats or "--features" in args:
            focus["features"] = feats
    words = _opt(args, "--words")
    if words is not None:
        focus["words"] = words
    focus["updated"] = dt.datetime.now().isoformat(timespec="minutes")
    _save("focus.json", focus)
    for k, v in (("--minutes", "minutes"), ("--max-tries", "max_tries")):
        val = _opt(args, k)
        if val:
            c = _load("config.json", {})
            c[v] = int(val)
            _save("config.json", c)
    print("Focus saved: " + (", ".join(T[t]["name"] for t in focus["types"]) or "the basics every app needs")
          + ("; also " + ", ".join(F[f]["name"] for f in focus["features"]) if focus["features"] else ""))
    return cmd_plan([])


def build_plan():
    F, T = features(), app_types()
    focus = _load("focus.json", {"types": [], "features": [], "words": ""})
    skills = library_skills()
    known = known_features(skills)
    pending_ids = {s["catalog"] for s in skills.values() if s["pending"]}
    chosen = focus["types"]
    wanted = set(focus["features"])
    for t in chosen:
        wanted |= set(T[t]["features"])
    if not chosen and not focus["features"]:
        wanted |= {f for f, r in F.items() if r["core"] == "yes"}
    # Learning order: prerequisites first, then by score.
    def score(fid):
        r = F[fid]
        return (3 * sum(1 for t in chosen if fid in T[t]["features"]) + (2 if r["core"] == "yes" else 0)
                + (3 if fid in focus["features"] else 0) + SIM_SCORE[r["simulator"]])
    need = set()
    def add(fid):
        if fid in need or fid in known:
            return
        need.add(fid)
        for n in F[fid]["needs"]:
            add(n)
    skip = set(focus.get("skip", []))
    wanted -= skip
    for f in wanted:
        add(f)
    need -= skip
    device = sorted(f for f in need if F[f]["simulator"] == "device")
    need -= set(device)
    ordered, placed = [], set(known)
    while need - placed:
        ready = [f for f in need - placed if all(n in placed or n in device for n in F[f]["needs"])]
        if not ready:  # a loop or a device-only prerequisite: take the best remaining
            ready = list(need - placed)
        best = max(ready, key=lambda f: (score(f), f))
        ordered.append(best)
        placed.add(best)
    tasks = []
    for fid in ordered:
        if fid in pending_ids:
            continue
        home = next((t for t in chosen if fid in T[t]["features"]), None)
        if home is None:
            home = next((t["id"] for t in T.values() if fid in t["features"]), "habit-tracker")
        tasks.append({"id": "learn-" + fid, "kind": "learn", "feature": fid, "app_type": home,
                      "title": "Learn " + F[fid]["name"], "status": "todo"})
    # Combine: once per chosen app type, after its features.
    combined = []
    for t in chosen:
        last = max([i for i, x in enumerate(tasks) if x["feature"] in T[t]["features"]], default=-1)
        combined.append((last, {"id": "combine-" + t, "kind": "combine", "app_type": t,
                                "title": "Combine the %s practice app's features and run all its tests" % T[t]["name"],
                                "status": "todo"}))
    for last, task in sorted(combined, key=lambda x: -x[0]):
        tasks.insert(last + 1, task)
    # Improve: the skills that took the most tries; re-check: the oldest proofs.
    weak = sorted((s for s in skills.items() if not s[1]["pending"] and s[1]["tries"] > 1),
                  key=lambda s: (-s[1]["failed"], -s[1]["tries"]))[:3]
    old = sorted((s for s in skills.items() if not s[1]["pending"] and s[1]["date"]),
                 key=lambda s: s[1]["date"])[:3]
    extra = [{"id": "evolve-" + n, "kind": "evolve", "skill": n, "title": "Try a better version of /" + n,
              "status": "todo"} for n, _ in weak]
    cutoff = (dt.date.today() - dt.timedelta(days=30)).isoformat()
    extra += [{"id": "recheck-" + n, "kind": "recheck", "skill": n, "title": "Re-check /%s still passes" % n,
               "status": "todo"} for n, s in old if s["date"] < cutoff]
    # Every fourth task improves or re-checks something already known.
    out, k = [], 0
    for i, t in enumerate(tasks):
        out.append(t)
        if (i + 1) % 3 == 0 and k < len(extra):
            out.append(extra[k])
            k += 1
    out += extra[k:]
    # Keep progress from the previous plan.
    old_plan = {t["id"]: t for t in _load("plan.json", {}).get("tasks", [])}
    for t in out:
        if t["id"] in old_plan and old_plan[t["id"]]["status"] in ("parked", "done"):
            t["status"] = old_plan[t["id"]]["status"]
            t["note"] = old_plan[t["id"]].get("note", "")
    return {"made": dt.datetime.now().isoformat(timespec="minutes"), "tasks": out, "device_only": device,
            "known": sorted(known & wanted), "wanted": sorted(wanted)}


def cmd_plan(args):
    F, T = features(), app_types()
    plan = build_plan()
    _save("plan.json", plan)
    focus = _load("focus.json", {"types": [], "features": []})
    todo = [t for t in plan["tasks"] if t["status"] == "todo"]
    learn = [t for t in plan["tasks"] if t["kind"] == "learn"]
    print("Focus: " + (", ".join(T[t]["name"] for t in focus["types"]) or "the basics every app needs"))
    print("Features they need: %d. Already in your library: %d. To learn: %d."
          % (len(plan["wanted"]), len(plan["known"]), len(learn)))
    print("Practice apps: " + (", ".join(T[t]["name"] for t in focus["types"]) or "one per feature's most common app type"))
    print("Next up:")
    for i, t in enumerate(todo[: int(_opt(args, "--show", "8"))], 1):
        extra = ""
        if t["kind"] == "learn":
            extra = " (in the %s practice app)" % T[t["app_type"]]["name"]
        print("  %d. %s%s" % (i, t["title"], extra))
    if plan["device_only"]:
        print("Needs your iPhone, so autopilot skips: " + ", ".join(F[f]["name"] for f in plan["device_only"]))
    parked = [t for t in plan["tasks"] if t["status"] == "parked"]
    if parked:
        print("Parked (got stuck; see the last digest): " + ", ".join(t["title"] for t in parked))
    return 0


def _active():
    return _load("active-run.json", None)


def cmd_start(args):
    c = config()
    minutes = int(_opt(args, "--minutes", c["minutes"]))
    max_tries = int(_opt(args, "--max-tries", c["max_tries"]))
    run = _active()
    if run and time.time() < run["deadline"]:
        print("appling: a run is already going, with %d minutes left. Finish it with: appling-autopilot digest"
              % ((run["deadline"] - time.time()) // 60))
        return 1
    if not os.path.exists(os.path.join(AP, "plan.json")):
        cmd_plan([])
    stamp = dt.datetime.now().strftime("%Y-%m-%d-%H%M")
    rdir = os.path.join(AP, "runs", stamp)
    os.makedirs(rdir, exist_ok=True)
    run = {"started": time.time(), "deadline": time.time() + minutes * 60, "minutes": minutes,
           "max_tries": max_tries, "tries": 0, "dir": rdir}
    _save("active-run.json", run)
    with open(os.path.join(rdir, "log.tsv"), "w", encoding="utf-8") as fh:
        fh.write("time\ttask\tresult\tskill\tnote\n")
    end = dt.datetime.fromtimestamp(run["deadline"]).strftime("%H:%M")
    print("Autopilot run started: %d minutes (until %s), at most %d tries. Practice apps: %s"
          % (minutes, end, max_tries, os.path.join(AP, "apps")))
    return cmd_next([])


def _left(run):
    return max(0, int(run["deadline"] - time.time()))


def cmd_time(args):
    run = _active()
    if not run:
        print("No autopilot run is going.")
        return 1
    secs = _left(run)
    if secs <= 0 or run["tries"] >= run["max_tries"]:
        why = "time" if secs <= 0 else "tries (%d)" % run["max_tries"]
        print("Time's up: this run used all its %s. Stop now: park unfinished work and run appling-autopilot digest." % why)
        return 1
    print("%d minutes left, %d of %d tries used." % (secs // 60, run["tries"], run["max_tries"]))
    if secs < 10 * 60:
        print("Less than 10 minutes: don't start a new feature; finish or park the current one.")
    return 0


def cmd_guard(args):
    """Called by appling-try and appling-check inside practice apps: counts the try, or refuses it."""
    run = _active()
    if not run:
        return 0
    if _left(run) <= 0 or run["tries"] >= run["max_tries"]:
        print("appling: autopilot's time box is used up, so no more tries in this run. "
              "Park unfinished work with appling-autopilot done <task> parked, then run appling-autopilot digest.")
        return 1
    run["tries"] += 1
    _save("active-run.json", run)
    return 0


def cmd_next(args):
    F, T = features(), app_types()
    plan = _load("plan.json", {"tasks": []})
    todo = [t for t in plan["tasks"] if t["status"] == "todo"]
    if not todo:
        print("Nothing left in the plan. Widen the focus with /appling:autopilot focus, or review what was learned.")
        return 0
    t = todo[0]
    print("Next task: %s  [%s]" % (t["title"], t["id"]))
    if t["kind"] == "learn":
        f = F[t["feature"]]
        app = practice_app_name(t["app_type"])
        print("Practice app: %s (%s)" % (app, os.path.join(AP, "apps", app)))
        print("Feature slug: %s. Save it as skill: %s (add catalog: %s to its card)."
              % (f["id"], f["id"].replace("-", "_"), f["id"]))
        print("Proof the test must give (from the catalog, don't weaken it): " + f["proof"])
        print("Plus Apple's accessibility audit and design screenshots for every new screen.")
        if f["backend"] == "yes":
            print("Needs the local backend: /appling:stack supabase cloudflare in the practice app, and appling-try --with-backend.")
        if f["simulator"] == "partly":
            print("System UI is faked under -appling-uitest; the skill says what to check on a real iPhone.")
    elif t["kind"] == "combine":
        app = practice_app_name(t["app_type"])
        feats = [F[x]["name"] for x in T[t["app_type"]]["features"]]
        print("Practice app: %s. Bring in its learned skills (%s) and run every test together." % (app, ", ".join(feats)))
    else:
        print("Skill: /%s" % t["skill"])
    if _active():
        cmd_time([])
    return 0


def practice_app_name(type_id):
    return "Practice" + "".join(w[:1].upper() + w[1:] for w in type_id.split("-"))


def cmd_app(args):
    T = app_types()
    if not args or args[0] not in T:
        print("usage: appling-autopilot app <app-type id>   (see appling-autopilot catalog)")
        return 2
    name = practice_app_name(args[0])
    path = os.path.join(AP, "apps", name)
    print(name)
    print(path)
    print("exists" if os.path.isdir(path) else "new")
    return 0


def cmd_done(args):
    if len(args) < 2 or args[1] not in ("passed", "failed", "parked", "skipped"):
        print("usage: appling-autopilot done <task id> passed|failed|parked|skipped [--skill name] [--note text] [--question text]")
        return 2
    task, result = args[0], args[1]
    plan = _load("plan.json", {"tasks": []})
    found = False
    for t in plan["tasks"]:
        if t["id"] == task:
            t["status"] = "done" if result in ("passed", "skipped") else ("parked" if result == "parked" else "todo")
            t["note"] = _opt(args, "--note", "") or ""
            found = True
    if not found:
        print("appling: no task %s in the plan" % task)
        return 2
    _save("plan.json", plan)
    run = _active()
    if run:
        q = _opt(args, "--question", "")
        note = (_opt(args, "--note", "") or "") + ((" QUESTION: " + q) if q else "")
        with open(os.path.join(run["dir"], "log.tsv"), "a", encoding="utf-8") as fh:
            fh.write("\t".join([dt.datetime.now().strftime("%H:%M"), task, result,
                                _opt(args, "--skill", "") or "", note.replace("\t", " ").replace("\n", " ")]) + "\n")
    print("Recorded: %s %s" % (task, result))
    return 0


def cmd_digest(args):
    run = _active()
    runs = sorted(os.listdir(os.path.join(AP, "runs"))) if os.path.isdir(os.path.join(AP, "runs")) else []
    if not run and not runs:
        print("No runs yet.")
        return 1
    rdir = run["dir"] if run else os.path.join(AP, "runs", runs[-1])
    rows = []
    log = os.path.join(rdir, "log.tsv")
    if os.path.isfile(log):
        with open(log, encoding="utf-8") as fh:
            next(fh, None)
            rows = [l.rstrip("\n").split("\t") for l in fh if l.strip()]
    plan = _load("plan.json", {"tasks": []})
    titles = {t["id"]: t["title"] for t in plan["tasks"]}
    new = [r for r in rows if r[2] == "passed" and r[3] and r[1].startswith(("learn-", "combine-"))]
    better = [r for r in rows if r[2] == "passed" and r[1].startswith(("evolve-", "recheck-"))]
    stuck = [r for r in rows if r[2] in ("parked", "failed")]
    questions = [r for r in rows if "QUESTION:" in (r[4] if len(r) > 4 else "")]
    used = int((min(time.time(), run["deadline"]) - run["started"]) // 60) if run else None
    lines = ["# Autopilot run, %s" % os.path.basename(rdir), ""]
    if run:
        lines.append("Ran %d of %d minutes, %d of %d tries." % (used, run["minutes"], run["tries"], run["max_tries"]))
        lines.append("")
    lines.append("## To decide (about %d minutes)" % max(1, 2 * len(new) + len(questions)))
    if new:
        lines.append("New skills waiting for your OK. Look at each one's screenshots, then keep or skip it with /appling:autopilot review:")
        lines += ["- /%s: %s%s" % (r[3], titles.get(r[1], r[1]), (" (" + r[4] + ")") if len(r) > 4 and r[4] and "QUESTION:" not in r[4] else "") for r in new]
    for r in questions:
        lines.append("- Question: " + r[4].split("QUESTION:", 1)[1].strip() + " (" + titles.get(r[1], r[1]) + ")")
    if not new and not questions:
        lines.append("Nothing to decide this time.")
    lines += ["", "## Done on its own"]
    lines += ["- %s" % titles.get(r[1], r[1]) for r in better] or ["- No improvements or re-checks this run."]
    lines += ["", "## Parked"]
    lines += ["- %s: %s" % (titles.get(r[1], r[1]), ((r[4] if len(r) > 4 else "").split(" QUESTION:")[0].strip()) or r[2]) for r in stuck] or ["- Nothing."]
    todo = [t["title"] for t in plan["tasks"] if t["status"] == "todo"][:3]
    lines += ["", "## Next run", ""] + ["- " + t for t in todo] if todo else ["", "## Next run", "", "- The plan is finished: widen the focus."]
    path = os.path.join(rdir, "digest.md")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    if run:
        os.remove(os.path.join(AP, "active-run.json"))
    print("\n".join(lines))
    print("\nSaved: " + path)
    return 0


def cmd_review(args):
    skills = library_skills()
    pending = [n for n, s in skills.items() if s["pending"]]
    if not pending:
        print("No skills are waiting for your OK.")
        return 0
    print("Waiting for your OK (keep: appling-promote --finish <skill>; skip: appling-autopilot skip <skill>):")
    for n in pending:
        shots = os.path.join(LIB, n, "proof", "screens")
        k = len([f for f in os.listdir(shots) if f.endswith(".png")]) if os.path.isdir(shots) else 0
        print("  /%s  (%d screenshots in %s)" % (n, k, shots))
    return 0


def cmd_skip(args):
    if not args:
        print("usage: appling-autopilot skip <skill>")
        return 2
    name = re.sub(r"[^A-Za-z0-9_-]", "", args[0].lstrip("/"))
    src = os.path.join(LIB, name)
    if not os.path.isfile(os.path.join(src, ".pending")):
        print("appling: %s isn't a skill waiting for review; finished skills are never moved by autopilot." % name)
        return 2
    card = open(os.path.join(src, "SKILL.md"), encoding="utf-8", errors="replace").read() if os.path.isfile(os.path.join(src, "SKILL.md")) else ""
    m = re.search(r"^catalog:\s*(\S+)", card, re.M)
    focus = _load("focus.json", {"types": [], "features": [], "words": ""})
    focus["skip"] = sorted(set(focus.get("skip", [])) | {m.group(1) if m else name.replace("_", "-")})
    _save("focus.json", focus)
    dst = os.path.join(AP, "skipped", name + "-" + dt.datetime.now().strftime("%Y%m%d%H%M"))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.move(src, dst)
    plan = _load("plan.json", {"tasks": []})
    for t in plan["tasks"]:
        if t.get("feature", "").replace("-", "_") == name or t.get("skill") == name:
            t["status"] = "done"
            t["note"] = "skipped by you"
    _save("plan.json", plan)
    print("Skipped /%s: moved to %s. Autopilot won't learn it again unless you ask." % (name, dst))
    return 0


def cmd_status(args):
    run = _active()
    focus = _load("focus.json", None)
    c = config()
    if focus is None:
        print("Autopilot isn't set up yet. Run /appling:autopilot to choose a focus.")
        return 0
    T = app_types()
    print("Focus: " + (", ".join(T[t]["name"] for t in focus["types"]) or "the basics every app needs"))
    print("Each run: %d minutes, at most %d tries." % (c["minutes"], c["max_tries"]))
    plist = os.path.expanduser("~/Library/LaunchAgents/com.appling.autopilot.plist")
    if os.path.isfile(plist):
        with open(plist, "rb") as fh:
            p = plistlib.load(fh)
        when = p.get("StartCalendarInterval")
        when = when if isinstance(when, list) else [when]
        days = "weekends" if len(when) == 2 else "every day"
        print("Scheduled: %s at %02d:%02d" % (days, when[0]["Hour"], when[0]["Minute"]))
    else:
        print("Not scheduled: runs only when you start it.")
    if run:
        cmd_time([])
    plan = _load("plan.json", {"tasks": []})
    done = sum(1 for t in plan["tasks"] if t["status"] == "done")
    print("Plan: %d of %d tasks done." % (done, len(plan["tasks"])))
    return cmd_review([])


def cmd_schedule(args):
    at = _opt(args, "--at", "02:00")
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", at or "")
    if not m or int(m.group(1)) > 23 or int(m.group(2)) > 59:
        print("usage: appling-autopilot schedule --at HH:MM [--weekends] [--minutes N]")
        return 2
    hour, minute = int(m.group(1)), int(m.group(2))
    minutes = int(_opt(args, "--minutes", config()["minutes"]))
    claude = shutil.which("claude")
    if not claude:
        print("appling: can't find the claude command on PATH.")
        return 1
    when = [{"Hour": hour, "Minute": minute}]
    if "--weekends" in args:
        when = [{"Weekday": 6, "Hour": hour, "Minute": minute}, {"Weekday": 0, "Hour": hour, "Minute": minute}]
    prompt = ("Use the appling autopilot skill: run it for %d minutes on its own, following its run steps, "
              "then write the digest. Nobody is watching, so don't ask questions: park anything that needs a person." % minutes)
    path_env = ":".join(dict.fromkeys([os.path.dirname(claude), "/opt/homebrew/bin", "/usr/local/bin", "/usr/bin", "/bin",
                                       "/usr/sbin", "/sbin"]))
    os.makedirs(os.path.join(AP, "runs"), exist_ok=True)
    plist = {
        "Label": "com.appling.autopilot",
        "ProgramArguments": [claude, "-p", prompt, "--max-turns", str(max(50, minutes * 6))],
        "WorkingDirectory": AP,
        "StartCalendarInterval": when if len(when) > 1 else when[0],
        "EnvironmentVariables": {"PATH": path_env, "APPLING_HOME": HOME},
        "StandardOutPath": os.path.join(AP, "runs", "scheduled.log"),
        "StandardErrorPath": os.path.join(AP, "runs", "scheduled.log"),
    }
    agents = os.path.expanduser("~/Library/LaunchAgents")
    os.makedirs(agents, exist_ok=True)
    dest = os.path.join(agents, "com.appling.autopilot.plist")
    with open(dest, "wb") as fh:
        plistlib.dump(plist, fh)
    c = _load("config.json", {})
    c["minutes"] = minutes
    _save("config.json", c)
    print(dest)
    print("Scheduled %s at %02d:%02d for %d minutes. If the Mac is asleep then, it runs when it wakes."
          % ("on weekends" if "--weekends" in args else "every day", hour, minute, minutes))
    return 0


def cmd_unschedule(args):
    dest = os.path.expanduser("~/Library/LaunchAgents/com.appling.autopilot.plist")
    if os.path.isfile(dest):
        os.remove(dest)
        print("Schedule removed. Autopilot now runs only when you start it.")
    else:
        print("Autopilot wasn't scheduled.")
    return 0


COMMANDS = {"catalog": cmd_catalog, "focus": cmd_focus, "plan": cmd_plan, "start": cmd_start, "time": cmd_time,
            "guard": cmd_guard, "next": cmd_next, "app": cmd_app, "done": cmd_done, "digest": cmd_digest,
            "review": cmd_review, "skip": cmd_skip, "status": cmd_status, "schedule": cmd_schedule,
            "unschedule": cmd_unschedule}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print(__doc__.split("\n\n")[0])
        print("Commands: " + ", ".join(COMMANDS))
        sys.exit(2)
    sys.exit(COMMANDS[sys.argv[1]](sys.argv[2:]) or 0)
