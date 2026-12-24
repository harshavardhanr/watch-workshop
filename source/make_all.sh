#!/bin/sh
# Regenerate every variant: models, art, drawings. Round, rectangular and cushion styles use their own scripts.
set -e
cd "$(dirname "$0")"
for v in variants/*.py; do
  n=$(basename "$v" .py); [ "$n" = "__init__" ] && continue
  echo "== $n"
  style=$(WATCH_VARIANT=$n python3 -c "import params; print(getattr(params, 'STYLE', 'round'))")
  if [ "$style" = "cushion" ]; then
    WATCH_VARIANT=$n python3 cushion_art.py
    WATCH_VARIANT=$n python3 build_cushion.py
    WATCH_VARIANT=$n python3 drawings_cushion.py
    [ "$(WATCH_VARIANT=$n python3 -c "import params; print(getattr(params, 'ORDER_DRAWING', False))")" = "True" ] && WATCH_VARIANT=$n python3 drawings_order.py || true
  elif [ "$style" = "rect" ]; then
    WATCH_VARIANT=$n python3 rect_art.py
    WATCH_VARIANT=$n python3 build_rect.py
    WATCH_VARIANT=$n python3 drawings_rect.py
  else
    WATCH_VARIANT=$n python3 dial_art.py
    WATCH_VARIANT=$n python3 hand_art.py
    WATCH_VARIANT=$n python3 build.py
    WATCH_VARIANT=$n python3 drawings.py
  fi
done
