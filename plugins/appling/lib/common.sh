# Shared helpers for the appling-* commands. Works with the bash 3.2 that ships with macOS.
APPLING_HOME="${APPLING_HOME:-$HOME/.appling}"
APPLING_LIB="$APPLING_HOME/library"
APPLING_PLUGIN_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

appling_die() { echo "appling: $*" >&2; exit 1; }

# The project root is the nearest folder, from here upwards, that has an .appling/config.env;
# otherwise the nearest with an Xcode project or workspace; otherwise the current folder.
# (Not the git root: a git repository can hold many apps, or sit above them, such as a home folder.)
appling_project_root() {
  d="$(pwd -P)"
  while [ -n "$d" ] && [ "$d" != "/" ]; do
    [ -f "$d/.appling/config.env" ] && { echo "$d"; return; }
    d="$(dirname "$d")"
  done
  d="$(pwd -P)"
  while [ -n "$d" ] && [ "$d" != "/" ]; do
    for f in "$d"/*.xcworkspace "$d"/*.xcodeproj; do
      case "$f" in */project.xcworkspace) continue ;; esac
      [ -e "$f" ] && { echo "$d"; return; }
    done
    d="$(dirname "$d")"
  done
  pwd -P
}
# APPLING_DIR can be set to keep traces in another project, e.g. the main checkout while testing a git worktree.
APPLING_DIR="${APPLING_DIR:-$(appling_project_root)/.appling}"

appling_load_config() {
  if [ -f "$APPLING_DIR/config.env" ]; then
    # shellcheck disable=SC1090,SC1091
    . "$APPLING_DIR/config.env"
  fi
}

# "Apple Pay checkout!" -> "apple-pay-checkout"
appling_slug() {
  printf '%s' "$1" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-+//; s/-+$//'
}

# "Apple Pay" or "/apple-pay" -> "apple_pay"
appling_skill_name() {
  printf '%s' "$1" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/_/g; s/^_+//; s/_+$//'
}

appling_latest_try() {
  ls -d "$APPLING_DIR/traces/$1"/try-* 2>/dev/null | sort | tail -n 1
}

appling_json_escape() {
  printf '%s' "$1" | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g' | tr -d '\n'
}

# Reads one "key: value" line from a SKILL.md frontmatter block.
appling_card_field() {
  awk -v k="$2" 'NR==1 && $0!="---"{exit} NR>1 && $0=="---"{exit} NR>1 { i=index($0,":"); if (i>0 && substr($0,1,i-1)==k) { v=substr($0,i+1); sub(/^[ \t]+/,"",v); gsub(/^"|"$/,"",v); print v; exit } }' "$1" 2>/dev/null
}

# --- Backend (0.4.0) ---------------------------------------------------------------

# The Supabase command line tool: the installed one, otherwise through npx.
appling_supabase() {
  if command -v supabase >/dev/null 2>&1; then supabase "$@"
  else npx --yes supabase "$@"; fi
}

# npm install in a folder. The npm that ships with Node 22 can fail with "reading 'edgesOut'"
# on some packages; a newer npm installs them fine, so retry with it.
appling_npm_install() {
  (cd "$1" && npm install --no-audit --no-fund) && return 0
  echo "appling: npm install failed; trying again with a newer npm"
  (cd "$1" && npx --yes npm@11 install --no-audit --no-fund)
}

# Hides keys and passwords in logs before they are saved in a trace.
appling_redact() {
  sed -E \
    -e 's/eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]*/[key hidden]/g' \
    -e 's/sb_(secret|publishable)_[A-Za-z0-9_-]+/[key hidden]/g' \
    -e 's#(postgres(ql)?://[^:/@ ]+:)[^@ ]+@#\1[hidden]@#g' \
    -e 's/((SECRET|SERVICE_ROLE|ANON|PUBLISHABLE|JWT)_?[A-Z_]*[=:][ "]*)[^" ]{12,}/\1[hidden]/g'
}

# Lowercase name with hyphens, for Worker and repo names: "FunCam" -> "fun-cam".
appling_kebab() {
  printf '%s' "$1" | sed -E 's/([a-z0-9])([A-Z])/\1-\2/g' | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-+//; s/-+$//'
}

# Is this word in the project's APPLING_STACK? (appling_load_config first)
appling_in_stack() {
  case " ${APPLING_STACK:-} " in *" $1 "*) return 0 ;; esac
  return 1
}

# The kind of a try: "ios" (appling-try) or "check" (appling-check).
appling_try_kind() {
  k="$(sed -n 's/.*"kind": *"\([a-z]*\)".*/\1/p' "$1/result.json" 2>/dev/null | head -n 1)"
  echo "${k:-ios}"
}

# The latest try of one kind for a feature, or nothing.
appling_latest_try_of() {
  found=""
  while IFS= read -r t; do
    [ -n "$t" ] && [ "$(appling_try_kind "$t")" = "$2" ] && found="$t"
  done <<EOF
$(ls -d "$APPLING_DIR/traces/$1"/try-* 2>/dev/null | sort)
EOF
  echo "$found"
}

# --- Autopilot (0.6.0) ---------------------------------------------------------------
# Inside a practice app during an autopilot run: count this try, or stop when the time box
# or the try limit is used up. Elsewhere it does nothing.
appling_autopilot_guard() {
  case "$1/" in
    "$APPLING_HOME/autopilot/apps/"*) ;;
    *) return 0 ;;
  esac
  [ -f "$APPLING_HOME/autopilot/active-run.json" ] || return 0
  APPLING_HOME="$APPLING_HOME" python3 "$APPLING_PLUGIN_ROOT/lib/autopilot.py" guard || exit 3
}
