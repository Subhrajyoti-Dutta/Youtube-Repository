"""Shared helpers for this video's math scripts (no Manim here)."""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def save(name, obj):
    DATA.mkdir(exist_ok=True)
    (DATA / f"{name}.json").write_text(json.dumps(obj, indent=1))
    print(f"wrote data/{name}.json")
