#!/usr/bin/env bash
# Build or serve the site with Zensical.
#
# Zensical does not follow symlinked folders (docs/vehicule, docs/raid,
# docs/budget.md), so docs/ is first copied to .stage/ with every symlink
# resolved; zensical.yml builds from .stage/.
#
# Usage: scripts/site.sh build                  -> build/
#        scripts/site.sh serve [-a host:port]   -> preview, rebuilt on edits
set -euo pipefail

WEB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$WEB_DIR"

ZENSICAL="${ZENSICAL:-.venv/bin/zensical}"
if [[ ! -x "$ZENSICAL" ]] && command -v zensical > /dev/null; then
  ZENSICAL="$(command -v zensical)"
fi
if [[ ! -x "$ZENSICAL" ]]; then
  echo "site.sh: Zensical not found, create the venv:" >&2
  echo "  cd web && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt" >&2
  exit 1
fi

stage() {
  rsync -a --copy-links --delete --exclude .staged docs/ .stage/
  touch .stage/.staged
}

case "${1:-build}" in
  build)
    stage
    "$ZENSICAL" build --clean -f zensical.yml "${@:2}"
    ;;
  serve)
    stage
    # Copy again when a source changes, so the server sees edits made in
    # vehicule/, raid/ or budget.md.
    (
      while sleep 2; do
        if [[ -n "$(find -L docs -newer .stage/.staged -print -quit 2>/dev/null)" ]]; then
          stage
        fi
      done
    ) &
    trap 'kill $!' EXIT
    # Zensical restarts itself when the config or a template changes, and
    # then fails to bind its port: start it again once the port is free.
    until "$ZENSICAL" serve -f zensical.yml "${@:2}"; do
      echo "site.sh: server stopped, restarting" >&2
      sleep 2
    done
    ;;
  *)
    echo "usage: $0 build | serve [zensical options]" >&2
    exit 2
    ;;
esac
