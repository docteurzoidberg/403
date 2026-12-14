#!/usr/bin/env bash
# Regenerate the WireViz harness diagrams of the 403.
# Sources: electricite/<group>/*.yml (images in electricite/img/).
# Outputs (PNG, SVG, BOM as TSV): vehicule/04-preparation-raid/electricite/schemas/,
# then the site pages of vehicule/04-preparation-raid/electricite/ (build_pages.py).
# Usage: electricite/generate.sh            # all diagrams
#        electricite/generate.sh capot      # only the named diagrams (output names)
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$here/.." && pwd)"
out="$repo/vehicule/04-preparation-raid/electricite/schemas"
venv="$here/.venv"

# source file -> output name
diagrams=(
  "capot/capot.yml:capot"
  "habitacle/habitacle.yml:habitacle"
  "cables/cables.yml:cables"
  "gadgets/habitacle.yml:gadgets-habitacle"
  "gadgets/car_to_roof.yml:gadgets-car-to-roof"
  "gadgets/toit.yml:gadgets-toit"
)

command -v dot >/dev/null || { echo "error: graphviz is missing (sudo apt install graphviz)" >&2; exit 1; }
if [ ! -x "$venv/bin/wireviz" ]; then
  echo "creating $venv"
  python3 -m venv "$venv"
  "$venv/bin/pip" install -q -r "$here/requirements.txt"
fi

mkdir -p "$out"
status=0
for entry in "${diagrams[@]}"; do
  src="${entry%%:*}"; name="${entry##*:}"
  if [ "$#" -gt 0 ] && [[ ! " $* " =~ " $name " ]]; then continue; fi
  if "$venv/bin/wireviz" -f pst -o "$out" -O "$name" "$here/$src" >/dev/null; then
    echo "ok     $name"
  else
    echo "FAILED $name ($src)" >&2; status=1
  fi
done
[ "$status" -eq 0 ] && "$venv/bin/python" "$here/build_pages.py" || status=1
exit $status
