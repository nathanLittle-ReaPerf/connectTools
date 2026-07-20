#!/usr/bin/env python3
"""ct_config — shared configuration store for connectTools."""

from __future__ import annotations

import json
import re
from pathlib import Path

_LOG_GROUP_RE = re.compile(r'^[\.\-_/#A-Za-z0-9]+$')

CONFIG_FILE  = Path.home() / ".connecttools" / "config.json"
# Root of the connectTools repo (parent of the toolbox/ directory)
TOOLBOX_ROOT = Path(__file__).parent.parent


def output_dir(tool_name: str) -> Path:
    """Return (and create) the output directory for a tool.

    Converts tool_name to PascalCase folder under TOOLBOX_ROOT.
    e.g. 'contact_logs' → <connectTools>/ContactLogs/
    """
    folder = "".join(w.capitalize() for w in tool_name.replace(".py", "").split("_"))
    d = TOOLBOX_ROOT / folder
    d.mkdir(parents=True, exist_ok=True)
    return d

# Ordered list of (key, display_label) for all configurable fields
FIELDS = [
    ("instance_id", "Instance ID"),
    ("region",      "Region"),
    ("profile",     "AWS Profile"),
    ("account_id",  "Account ID"),
]


def get_log_group(instance_id: str) -> str:
    """Return the saved log group for this instance, or empty string.

    Returns empty string if the stored value contains invalid characters
    (guards against config corruption).
    """
    value = load().get("log_groups", {}).get(instance_id, "")
    return value if _LOG_GROUP_RE.match(value) else ""


def set_log_group(data: dict, instance_id: str, log_group: str) -> None:
    """Write log_group into data dict under log_groups[instance_id] and save."""
    data.setdefault("log_groups", {})[instance_id] = log_group
    save(data)


# ── ARN cache ─────────────────────────────────────────────────────────────────
# Stored under config["arn_cache"][instance_id][kind][name] = arn
# kind is "lambda" or "lex".

def get_arn_entry(instance_id: str, kind: str, name: str) -> str | None:
    """Return a cached ARN for (instance_id, kind, name), or None."""
    return load().get("arn_cache", {}).get(instance_id, {}).get(kind, {}).get(name)


def set_arn_entry(instance_id: str, kind: str, name: str, arn: str) -> None:
    """Persist an ARN mapping for (instance_id, kind, name)."""
    data = load()
    data.setdefault("arn_cache", {}).setdefault(instance_id, {}).setdefault(kind, {})[name] = arn
    save(data)


def get_arn_map(instance_id: str) -> dict:
    """Return the full {kind: {name: arn}} cache for an instance."""
    return load().get("arn_cache", {}).get(instance_id, {})


def load() -> dict:
    if CONFIG_FILE.exists():
        try:
            return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def save(data: dict) -> None:
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
