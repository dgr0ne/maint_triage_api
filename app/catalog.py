import json
from pathlib import Path
from typing import Any

CATALOG_PATH = Path(__file__).resolve().parent.parent / "data" / "spares_catalog.json"


def get_asset_context(asset_id: str) -> dict[str, Any] | None:
    if not CATALOG_PATH.exists():
        return None
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    return catalog.get(asset_id.strip().upper())
