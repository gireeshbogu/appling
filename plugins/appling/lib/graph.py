"""Build ~/.appling/graph.html: an interactive picture of what Appling has learned.

Reads every skill card in the library (and its proof of every try), plus the current
project's traces for features that are not saved as skills yet. Python 3.8+, standard
library only, so it runs with the python3 that comes with Xcode's command line tools.
"""
import argparse
import datetime
import glob
import json
import os
import re
import sys


def frontmatter(text):
    out = {}
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return out
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" in line:
            key, _, value = line.partition(":")
            out[key.strip()] = value.strip().strip('"').strip("'")
    return out


def section_bullets(text, title):
    """Bullet lines under '## <title>' until the next '## ' heading."""
    items, inside = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line[3:].strip().lower().startswith(title.lower())
            continue
        if inside:
            m = re.match(r"\s*[-*]\s+(.*\S)", line)
            if m and m.group(1) not in ("...", "…"):
                items.append(m.group(1))
    return items


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def tries_from_file(path):
    found = []
    for line in read(path).splitlines():
        m = re.match(r"##\s+try-\d+\S*:\s*(PASSED|FAILED)", line)
        if m:
            found.append(m.group(1) == "PASSED")
    return found


def load_skills(lib):
    skills, saved_features = [], set()
    for d in sorted(glob.glob(os.path.join(lib, "*", ""))):
        card = os.path.join(d, "SKILL.md")
        if not os.path.isfile(card):
            continue
        text = read(card)
        fm = frontmatter(text)
        name = fm.get("name") or os.path.basename(os.path.normpath(d))
        apps = [a.strip() for a in fm.get("apps", "").split(",") if a.strip()]
        proof_files = glob.glob(os.path.join(d, "**", "proof", "tries.md"), recursive=True)
        proof_files.sort(key=lambda p: (0 if os.sep + "versions" + os.sep in p else 1, p))
        tries = []
        for p in proof_files:
            tries.extend(tries_from_file(p))
        for readme in glob.glob(os.path.join(d, "**", "proof", "README.md"), recursive=True):
            m = re.search(r"^- Feature:\s*(\S+)", read(readme), re.M)
            if m:
                saved_features.add(m.group(1))
        versions = len(glob.glob(os.path.join(d, "versions", "v*", "")))
        skills.append({
            "name": name.lstrip("/"),
            "desc": fm.get("description", ""),
            "version": fm.get("version", "1"),
            "older": versions,
            "status": fm.get("status", "simulator-tested"),
            "kind": fm.get("kind", "feature"),
            "stack": [x.strip() for x in fm.get("stack", "ios").split(",") if x.strip()],
            "backend": fm.get("backend", "none"),
            "area": fm.get("area", ""),
            "apps": apps,
            "updated": fm.get("updated", ""),
            "tries": tries,
            "lessons": section_bullets(text, "What went wrong before"),
            "path": os.path.normpath(d),
        })
    return skills, saved_features


def config_value(env_text, key):
    m = re.search(r"^\s*%s\s*=\s*\"?([^\"\n#]*)" % re.escape(key), env_text, re.M)
    return m.group(1).strip() if m else ""


def load_pending(project, app_label, saved):
    pending = []
    traces = os.path.join(project, ".appling", "traces")
    if not os.path.isdir(traces):
        return pending, app_label
    if not app_label:
        env = read(os.path.join(project, ".appling", "config.env"))
        app_label = config_value(env, "APPLING_APP_LABEL") or config_value(env, "APPLING_APP_NAME")
    app_label = app_label or os.path.basename(os.path.normpath(project))
    for d in sorted(glob.glob(os.path.join(traces, "*", ""))):
        feature = os.path.basename(os.path.normpath(d))
        if feature in saved or feature == "setup-check":
            continue
        tries = []
        for line in read(os.path.join(d, "history.tsv")).splitlines():
            cols = line.split("\t")
            if len(cols) >= 3:
                tries.append(cols[2].strip() == "PASSED")
        if tries:
            pending.append({"feature": feature, "app": app_label, "tries": tries,
                            "last": "passed" if tries[-1] else "failed", "path": os.path.normpath(d)})
    return pending, app_label


def load_candidates(home, skills):
    """Features found by appling-import that are not proven yet."""
    have = {s["name"]: s for s in skills}
    cands, uses = [], []
    for f in sorted(glob.glob(os.path.join(home, "candidates", "*.json"))):
        try:
            data = json.loads(read(f))
        except ValueError:
            continue
        app = data.get("app") or os.path.splitext(os.path.basename(f))[0]
        for c in data.get("candidates", []):
            name = c.get("skill", "")
            if not name:
                continue
            if name in have:
                if app not in have[name]["apps"]:
                    uses.append({"skill": name, "app": app})
                continue
            cands.append({"skill": name, "what": c.get("what", ""), "app": app, "files": c.get("files", [])[:5],
                          "tests": c.get("tests", [])[:3], "project": data.get("project", "")})
    return cands, uses


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--home", default=os.environ.get("APPLING_HOME", os.path.expanduser("~/.appling")))
    ap.add_argument("--template", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--project", default="")
    ap.add_argument("--app", default="")
    args = ap.parse_args()

    lib = os.path.join(args.home, "library")
    skills, saved = load_skills(lib)
    pending, app_label = load_pending(args.project, args.app, saved) if args.project else ([], "")
    candidates, uses = load_candidates(args.home, skills)
    data = {
        "generated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "library": lib,
        "skills": skills,
        "pending": pending,
        "candidates": candidates,
        "uses": uses,
        "currentApp": app_label,
    }
    html = read(args.template)
    if "/*APPLING_DATA*/" not in html:
        sys.exit("appling: graph template is missing its data slot")
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(html.replace("/*APPLING_DATA*/", payload, 1))

    apps = sorted({a for s in skills for a in s["apps"]} | {p["app"] for p in pending} | {c["app"] for c in candidates})
    tries = sum(len(s["tries"]) for s in skills)
    passed = sum(sum(1 for t in s["tries"] if t) for s in skills)
    shared = sorted((s for s in skills if len(s["apps"]) > 1), key=lambda s: -len(s["apps"]))
    sim_only = [s["name"] for s in skills if "ios" in s["stack"] and s["status"] != "device-tested"]
    local_only = [s["name"] for s in skills if s["backend"] == "local-tested"]
    print("appling: graph written to %s" % args.out)
    print("appling: %d skills, %d apps, %d tries (%d passed), %d not saved yet"
          % (len(skills), len(apps), tries, passed, len(pending)))
    if shared:
        print("appling: most shared: " + ", ".join("/%s (%d apps)" % (s["name"], len(s["apps"])) for s in shared[:5]))
    if sim_only:
        print("appling: still need a real-iPhone check: " + ", ".join("/" + n for n in sim_only[:8])
              + (" and %d more" % (len(sim_only) - 8) if len(sim_only) > 8 else ""))
    if local_only:
        print("appling: backend still to check online: " + ", ".join("/" + n for n in local_only[:8]))
    if candidates:
        print("appling: %d found in your apps but not proven yet: %s" % (len(candidates), ", ".join("/" + c["skill"] for c in candidates[:8])))
    for p in pending:
        print("appling: not saved yet: %s (%d tries, last %s)" % (p["feature"], len(p["tries"]), p["last"]))


if __name__ == "__main__":
    main()
