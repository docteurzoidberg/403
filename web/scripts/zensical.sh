#!/usr/bin/env bash
# Zensical trial: build or serve the site with Zensical instead of MkDocs.
# Zensical does not follow symlinked folders (docs/vehicule, docs/raid), so
# docs/ is first copied to .stage/ with every symlink resolved, and
# overrides/ to .stage-overrides/.
#
# extra.css is not listed in zensical.yml: the staged templates load it.
# The home page (hero) always loads extra.css. The other pages load:
#   DOC_CSS=full    (default) extra.css, as with MkDocs
#   DOC_CSS=palette zensical/extra-modern.css and .js: the site colors and
#                   fonts on the modern layout, with its own finishing touches
#   DOC_CSS=none    nothing, the bare Zensical theme
#
# Usage: [DOC_CSS=full|palette|none] scripts/zensical.sh build | serve
#        [zensical options, e.g. -a localhost:8403]
set -euo pipefail

WEB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$WEB_DIR"

ZENSICAL=".venv-zensical/bin/zensical"
if [[ ! -x "$ZENSICAL" ]]; then
  echo "zensical.sh: missing venv, run:" >&2
  echo "  python3 -m venv .venv-zensical && .venv-zensical/bin/pip install -r requirements-zensical.txt" >&2
  exit 1
fi

DOC_CSS="${DOC_CSS:-full}"
case "$DOC_CSS" in
  full | palette | none) ;;
  *) echo "zensical.sh: DOC_CSS must be full, palette or none" >&2; exit 2 ;;
esac

# Append a styles block loading the given stylesheet to a template in the
# overrides build folder.
add_css() {
  local template="$1" css="$2"
  cat >> ".stage-overrides.tmp/$template" <<EOF

{% block styles %}
  {{ super() }}
  <link rel="stylesheet" href="{{ '$css' | url }}">
{% endblock %}
EOF
}

# Append a scripts block loading the given script to a template in the
# overrides build folder.
add_js() {
  local template="$1" js="$2"
  cat >> ".stage-overrides.tmp/$template" <<EOF

{% block scripts %}
  {{ super() }}
  <script src="{{ '$js' | url }}"></script>
{% endblock %}
EOF
}

# Only files whose content changed are rewritten (rsync --checksum): touching
# the templates makes the Zensical server restart, and fail to bind its port.
stage() {
  rsync -a --copy-links --delete --exclude .staged --exclude 'assets/extra-modern.*' docs/ .stage/
  rsync -a --checksum zensical/extra-modern.css zensical/extra-modern.js .stage/assets/
  rm -rf .stage-overrides.tmp
  cp -r overrides .stage-overrides.tmp
  case "$DOC_CSS" in
    full) add_css main.html assets/extra.css ;;
    palette)
      add_css main.html assets/extra-modern.css
      add_js main.html assets/extra-modern.js
      add_css home.html assets/extra.css
      ;;
    none) add_css home.html assets/extra.css ;;
  esac
  rsync -r --checksum --delete .stage-overrides.tmp/ .stage-overrides/
  rm -rf .stage-overrides.tmp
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
    # vehicule/, raid/, budget.md, overrides/ or zensical/.
    (
      while sleep 2; do
        if [[ -n "$(find -L docs overrides zensical -newer .stage/.staged -print -quit 2>/dev/null)" ]]; then
          stage
        fi
      done
    ) &
    trap 'kill $!' EXIT
    # Zensical restarts itself when the config or a template changes, and
    # then fails to bind its port: start it again once the port is free.
    until "$ZENSICAL" serve -f zensical.yml "${@:2}"; do
      echo "zensical.sh: server stopped, restarting" >&2
      sleep 2
    done
    ;;
  *)
    echo "usage: [DOC_CSS=full|palette|none] $0 build | serve [zensical options]" >&2
    exit 2
    ;;
esac
