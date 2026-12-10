#!/bin/sh
# Regenerate every variant: models, art, drawings. Round and rectangular styles use their own scripts.
set -e
cd "$(dirname "$0")"
for v in variants/*.py; do
  n=$(basename "$v" .py); [ "$n" = "__init__" ] && continue
  echo "== $n"
  style=$(WATCH_VARIANT=$n python3 -c "import params; print(getattr(params, 'STYLE', 'round'))")
  if [ "$style" = "rect" ]; then
    WATCH_VARIANT=$n python3 rect_art.py
    WATCH_VARIANT=$n python3 build_rect.py
    WATCH_VARIANT=$n python3 drawings_rect.py
  else
    WATCH_VARIANT=$n python3 dial_art.py
    WATCH_VARIANT=$n python3 hand_art.py
    WATCH_VARIANT=$n python3 build.py
    WATCH_VARIANT=$n python3 drawings.py
  fi
  # illustrative movement model for the site, if the variant names one
  mv=$(WATCH_VARIANT=$n python3 -c "import params; print(getattr(params, 'MOVEMENT_MODEL', ''))")
  vid=$(WATCH_VARIANT=$n python3 -c "import params; print(params.VARIANT_ID)")
  [ -n "$mv" ] && python3 movement_model.py "$mv" "out/$vid/movement.glb"
done
