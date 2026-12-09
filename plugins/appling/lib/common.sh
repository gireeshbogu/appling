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
