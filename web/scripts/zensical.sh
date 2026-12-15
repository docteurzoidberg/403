#!/usr/bin/env bash
# Zensical trial: build or serve the site with Zensical instead of MkDocs.
# Zensical does not follow symlinked folders (docs/vehicule, docs/raid), so
# docs/ is first copied to .stage/ with every symlink resolved.
#
# Usage: scripts/zensical.sh build | serve [zensical options, e.g. -a localhost:8403]
set -euo pipefail

WEB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$WEB_DIR"

ZENSICAL=".venv-zensical/bin/zensical"
if [[ ! -x "$ZENSICAL" ]]; then
  echo "zensical.sh: missing venv, run:" >&2
  echo "  python3 -m venv .venv-zensical && .venv-zensical/bin/pip install -r requirements-zensical.txt" >&2
  exit 1
fi

stage() {
  rsync -a --copy-links --delete docs/ .stage/
}

case "${1:-build}" in
  build)
    stage
    "$ZENSICAL" build --clean -f zensical.yml "${@:2}"
    ;;
  serve)
    stage
    # Re-stage when a source changes, so the server sees edits made in
    # vehicule/, raid/ or budget.md.
    (
      while sleep 2; do
        if [[ -n "$(find -L docs -newer .stage/.staged -print -quit 2>/dev/null)" ]]; then
          stage
          touch .stage/.staged
        fi
      done
    ) &
    trap 'kill $!' EXIT
    touch .stage/.staged
    "$ZENSICAL" serve -f zensical.yml "${@:2}"
    ;;
  *)
    echo "usage: $0 build | serve" >&2
    exit 2
    ;;
esac
