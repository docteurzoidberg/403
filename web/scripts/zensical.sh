#!/usr/bin/env bash
# Zensical trial: build or serve the site with Zensical instead of MkDocs.
# Zensical does not follow symlinked folders (docs/vehicule, docs/raid), so
# docs/ is first copied to .stage/ with every symlink resolved, and
# overrides/ to .stage-overrides/.
#
# extra.css is not listed in zensical.yml: the staged templates load it.
#   DOC_CSS=on  (default) every page loads extra.css, as with MkDocs
#   DOC_CSS=off only the home page (hero) loads it, the other pages keep
#               the bare Zensical theme
#
# Usage: [DOC_CSS=on|off] scripts/zensical.sh build | serve [zensical options,
#        e.g. -a localhost:8403]
set -euo pipefail

WEB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$WEB_DIR"

ZENSICAL=".venv-zensical/bin/zensical"
if [[ ! -x "$ZENSICAL" ]]; then
  echo "zensical.sh: missing venv, run:" >&2
  echo "  python3 -m venv .venv-zensical && .venv-zensical/bin/pip install -r requirements-zensical.txt" >&2
  exit 1
fi

DOC_CSS="${DOC_CSS:-on}"
case "$DOC_CSS" in
  on) CSS_TEMPLATE="main.html" ;;
  off) CSS_TEMPLATE="home.html" ;;
  *) echo "zensical.sh: DOC_CSS must be on or off" >&2; exit 2 ;;
esac

stage() {
  rsync -a --copy-links --delete --exclude .staged docs/ .stage/
  rsync -a --delete overrides/ .stage-overrides/
  cat >> ".stage-overrides/$CSS_TEMPLATE" <<'EOF'

{% block styles %}
  {{ super() }}
  <link rel="stylesheet" href="{{ 'assets/extra.css' | url }}">
{% endblock %}
EOF
  touch .stage/.staged
}

case "${1:-build}" in
  build)
    stage
    "$ZENSICAL" build --clean -f zensical.yml "${@:2}"
    ;;
  serve)
    stage
    # Re-stage when a source changes, so the server sees edits made in
    # vehicule/, raid/, budget.md or overrides/.
    (
      while sleep 2; do
        if [[ -n "$(find -L docs overrides -newer .stage/.staged -print -quit 2>/dev/null)" ]]; then
          stage
        fi
      done
    ) &
    trap 'kill $!' EXIT
    "$ZENSICAL" serve -f zensical.yml "${@:2}"
    ;;
  *)
    echo "usage: [DOC_CSS=on|off] $0 build | serve [zensical options]" >&2
    exit 2
    ;;
esac
