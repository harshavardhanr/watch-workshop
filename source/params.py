"""Loads the active watch variant. Select with WATCH_VARIANT=<module name in variants/>."""
import os, importlib
VARIANT = os.environ.get("WATCH_VARIANT", "field38_9039")
_m = importlib.import_module(f"variants.{VARIANT}")
globals().update({k: v for k, v in vars(_m).items() if not k.startswith("_")})
