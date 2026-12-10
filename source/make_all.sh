#!/bin/sh
# Regenerate every variant: models, art, drawings.
set -e
cd "$(dirname "$0")"
for v in variants/*.py; do
  n=$(basename "$v" .py); [ "$n" = "__init__" ] && continue
  echo "== $n"
  WATCH_VARIANT=$n python3 dial_art.py
  WATCH_VARIANT=$n python3 hand_art.py
  WATCH_VARIANT=$n python3 build.py
  WATCH_VARIANT=$n python3 drawings.py
done
