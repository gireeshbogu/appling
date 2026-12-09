"""appling-import: find what an existing iPhone app can teach.

1. Scans the app's Swift code for iPhone features it already has (Apple Pay, Face ID, widgets...).
2. With --history, reads this Mac's Claude Code session history for the project
   (~/.claude/projects/*/*.jsonl, read locally) for what was asked for and which errors came up.
3. With --chats-export, reads a Claude data export (conversations.json) for iPhone-related chats.

Everything found is a candidate, not a skill: it becomes a skill only after a test passes.
Writes $APPLING_HOME/candidates/<app>.json and prints a summary. Standard library only.
"""
import argparse
import datetime
import glob
import json
import os
import re
import sys

# skill name -> (what it is, patterns that show the app has it)
FEATURES = [
    ("apple_pay", "Apple Pay checkout", [r"\bimport PassKit\b", r"PKPaymentRequest", r"PayWithApplePayButton"]),
    ("face_id_lock", "Face ID or Touch ID lock", [r"\bimport LocalAuthentication\b", r"\bLAContext\b"]),
    ("live_activity", "Live Activities and the Dynamic Island", [r"\bimport ActivityKit\b", r"ActivityConfiguration", r"DynamicIsland"]),
    ("home_widgets", "Home Screen and Lock Screen widgets", [r"\bimport WidgetKit\b", r"TimelineProvider"]),
    ("healthkit_workout", "HealthKit", [r"\bimport HealthKit\b", r"HKHealthStore"]),
    ("in_app_purchase", "In-app purchases and subscriptions", [r"\bimport StoreKit\b", r"Product\.products", r"SubscriptionStoreView"]),
    ("sign_in_with_apple", "Sign in with Apple", [r"\bimport AuthenticationServices\b", r"ASAuthorizationAppleIDProvider", r"SignInWithAppleButton"]),
    ("cloudkit_sync", "iCloud sync with CloudKit", [r"\bimport CloudKit\b", r"CKContainer", r"cloudKitDatabase"]),
    ("on_device_ml", "On-device machine learning", [r"\bimport (Vision|CoreML|NaturalLanguage)\b", r"VNImageRequestHandler", r"MLModel"]),
    ("speech_recognition", "Speech recognition", [r"\bimport Speech\b", r"SFSpeechRecognizer"]),
    ("push_notifications", "Notifications", [r"\bimport UserNotifications\b", r"UNUserNotificationCenter", r"registerForRemoteNotifications"]),
    ("siri_shortcuts", "App Intents, Siri and Shortcuts", [r"\bimport AppIntents\b", r":\s*AppIntent\b", r"AppShortcutsProvider"]),
    ("spotlight_search", "Spotlight search", [r"\bimport CoreSpotlight\b", r"CSSearchableItem"]),
    ("photos_picker", "Photo picker", [r"\bimport PhotosUI\b", r"PhotosPicker", r"PHPickerViewController"]),
    ("camera_capture", "Camera", [r"AVCaptureSession", r"UIImagePickerController\.SourceType\.camera"]),
    ("maps_location", "Maps and location", [r"\bimport MapKit\b", r"\bimport CoreLocation\b", r"CLLocationManager"]),
    ("apple_watch_app", "Apple Watch companion", [r"\bimport WatchConnectivity\b", r"WCSession"]),
    ("keychain_secrets", "Keychain storage", [r"SecItemAdd", r"SecItemCopyMatching", r"kSecClass"]),
    ("encryption", "Encryption", [r"\bimport CryptoKit\b", r"AES\.GCM", r"ChaChaPoly"]),
    ("local_storage", "Local data storage", [r"\bimport SwiftData\b", r"@Model\b", r"NSPersistentContainer"]),
    ("haptics", "Haptics", [r"\bimport CoreHaptics\b", r"UIImpactFeedbackGenerator", r"\.sensoryFeedback\("]),
    ("share_sheet", "Share sheet", [r"\bShareLink\b", r"UIActivityViewController"]),
    ("background_audio", "Audio playback", [r"AVAudioSession", r"AVPlayer\b"]),
    ("wallet_passes", "Apple Wallet passes", [r"PKAddPassesViewController", r"PKPassLibrary"]),
]
ERROR_RE = re.compile(r"(error: .{6,200}|\*\* (?:BUILD|TEST) FAILED \*\*|Testing failed:.{0,160}|Thread \d+: Fatal error.{0,160}|XCTAssert\w* failed.{0,160})")
IOS_WORDS = re.compile(r"\b(SwiftUI|Xcode|iPhone|iOS|UIKit|TestFlight|App Store Connect|xcodebuild|Simulator)\b")
SKIP_DIRS = {".git", "Pods", "Carthage", "DerivedData", ".build", "build", "node_modules", ".appling", "SourcePackages"}


def read(path, limit=None):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read(limit) if limit else f.read()
    except OSError:
        return ""


def swift_files(root):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.endswith(".xcassets")]
        for name in files:
            if name.endswith(".swift"):
                yield os.path.join(d, name)


def scan_code(root):
    hits = {}
    tests = {}
    n = 0
    for path in swift_files(root):
        n += 1
        text = read(path, 400_000)
        rel = os.path.relpath(path, root)
        is_test = "Tests" in rel.split(os.sep)[0] or rel.split(os.sep)[0].endswith("Tests") or "UITests" in rel
        for skill, _, pats in FEATURES:
            if any(re.search(p, text) for p in pats):
                (tests if is_test else hits).setdefault(skill, []).append(rel)
    # UI tests that mention a feature by name count as existing tests for it
    for path in swift_files(root):
        rel = os.path.relpath(path, root)
        if "UITests" not in rel:
            continue
        low = read(path, 200_000).lower()
        for skill, label, _ in FEATURES:
            words = [w for w in skill.split("_") if len(w) > 3]
            if words and any(w in low for w in words):
                tests.setdefault(skill, [])
                if rel not in tests[skill]:
                    tests[skill].append(rel)
    out = []
    for skill, label, _ in FEATURES:
        if skill in hits:
            out.append({"skill": skill, "what": label, "files": sorted(hits[skill])[:8],
                        "file_count": len(hits[skill]), "tests": sorted(tests.get(skill, []))[:5]})
    return out, n


def strings_in(obj, out, depth=0):
    if depth > 12:
        return
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, dict):
        for v in obj.values():
            strings_in(v, out, depth + 1)
    elif isinstance(obj, list):
        for v in obj:
            strings_in(v, out, depth + 1)


def first_user_text(entry):
    msg = entry.get("message") if isinstance(entry, dict) else None
    if not isinstance(msg, dict) or msg.get("role", entry.get("type")) != "user":
        return ""
    content = msg.get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        for c in content:
            if isinstance(c, dict) and c.get("type") == "text" and isinstance(c.get("text"), str):
                return c["text"]
    return ""


def clean(s, n=180):
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= n else s[: n - 1] + "…"


def scan_history(project, claude_dir):
    """Claude Code keeps one JSONL file per session under ~/.claude/projects/<folder>/."""
    project = os.path.realpath(project)
    sessions, requests, errors, dates = 0, [], {}, []
    for f in glob.glob(os.path.join(claude_dir, "projects", "*", "*.jsonl")):
        cwd_match, first_req, session_errors = False, "", []
        try:
            fh = open(f, encoding="utf-8", errors="replace")
        except OSError:
            continue
        with fh:
            for line in fh:
                try:
                    entry = json.loads(line)
                except ValueError:
                    continue
                cwd = entry.get("cwd") if isinstance(entry, dict) else None
                if isinstance(cwd, str) and (os.path.realpath(cwd) == project or os.path.realpath(cwd).startswith(project + os.sep)):
                    cwd_match = True
                ts = entry.get("timestamp") if isinstance(entry, dict) else None
                if cwd_match and isinstance(ts, str):
                    dates.append(ts[:10])
                if not first_req:
                    t = first_user_text(entry)
                    if t and not t.startswith("<") and not t.startswith("Caveat"):
                        first_req = t
                texts = []
                strings_in(entry.get("toolUseResult", entry.get("message", {})) if isinstance(entry, dict) else entry, texts)
                for t in texts:
                    for m in ERROR_RE.finditer(t):
                        session_errors.append(clean(m.group(1), 200))
        if not cwd_match:
            continue
        sessions += 1
        if first_req:
            requests.append(clean(first_req))
        for e in session_errors:
            if e.startswith("** "):
                continue  # "** TEST FAILED **" says nothing on its own
            key = re.sub(r"/[^ :]+/", "…/", e)
            errors[key] = errors.get(key, 0) + 1
    top_errors = sorted(errors.items(), key=lambda kv: -kv[1])[:20]
    return {"sessions": sessions, "first": min(dates) if dates else "", "last": max(dates) if dates else "",
            "requests": requests[:25], "errors": [{"text": t, "times": c} for t, c in top_errors]}


def scan_export(path):
    """A Claude data export: conversations.json, a list of chats with their messages."""
    try:
        data = json.loads(read(path))
    except ValueError:
        sys.exit("appling: %s is not a JSON file. Use conversations.json from the Claude data export." % path)
    chats = []
    for conv in data if isinstance(data, list) else []:
        if not isinstance(conv, dict):
            continue
        texts = []
        strings_in(conv.get("chat_messages", conv), texts)
        blob = "\n".join(texts)
        if not IOS_WORDS.search(blob):
            continue
        errs = []
        for m in ERROR_RE.finditer(blob):
            errs.append(clean(m.group(1), 160))
        chats.append({"title": clean(str(conv.get("name") or "Untitled chat"), 100),
                      "date": str(conv.get("created_at", ""))[:10], "errors": list(dict.fromkeys(errs))[:5]})
    chats.sort(key=lambda c: c["date"], reverse=True)
    return {"chats": len(chats), "items": chats[:40]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--home", required=True)
    ap.add_argument("--project", required=True)
    ap.add_argument("--app", default="")
    ap.add_argument("--history", action="store_true")
    ap.add_argument("--claude-dir", default=os.path.expanduser("~/.claude"))
    ap.add_argument("--chats-export", default="")
    a = ap.parse_args()

    project = os.path.abspath(a.project)
    app = a.app or os.path.basename(project)
    found, nfiles = scan_code(project)
    lib = os.path.join(a.home, "library")
    have = {os.path.basename(os.path.normpath(d)) for d in glob.glob(os.path.join(lib, "*", ""))}
    for c in found:
        c["in_library"] = c["skill"] in have
    result = {"app": app, "project": project, "scanned": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
              "swift_files": nfiles, "candidates": found}
    if a.history:
        result["history"] = scan_history(project, a.claude_dir)
    if a.chats_export:
        result["chats"] = scan_export(os.path.expanduser(a.chats_export))

    slug = re.sub(r"[^a-z0-9]+", "-", app.lower()).strip("-") or "app"
    out = os.path.join(a.home, "candidates", slug + ".json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print("appling: scanned %d Swift files in %s" % (nfiles, project))
    if not found:
        print("appling: no known iPhone features found in the code")
    for c in found:
        mark = "already a skill, this app can add proof" if c["in_library"] else "candidate"
        test = ("has a UI test: " + c["tests"][0]) if c["tests"] else "no UI test yet"
        print("  %-20s %-40s %d files · %s · %s" % ("/" + c["skill"], c["what"], c["file_count"], test, mark))
    h = result.get("history")
    if h is not None:
        if h["sessions"]:
            print("appling: %d Claude Code sessions on this Mac for this app (%s to %s)" % (h["sessions"], h["first"], h["last"]))
            for e in h["errors"][:8]:
                print("  seen %dx: %s" % (e["times"], e["text"]))
        else:
            print("appling: no Claude Code sessions found for this folder on this Mac")
    if "chats" in result:
        print("appling: %d iPhone-related chats in the export" % result["chats"]["chats"])
    print("appling: candidates saved to %s" % out)
    print("appling: nothing is a skill yet. Each candidate needs a passing test first.")


if __name__ == "__main__":
    main()
