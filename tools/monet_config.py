#!/usr/bin/env python3
"""Read and validate Monet's Codex-local configuration."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

MAX_CONFIG_BYTES = 64 * 1024
MAX_PREFIX_LENGTH = 128
MAX_PATH_LENGTH = 4096
PREFIX = re.compile(r"^[A-Za-z0-9._/-]*$")
ALLOWED_KEYS = {"branch_prefix", "data_dir"}


class ConfigError(ValueError):
    pass


def config_path() -> Path:
    return Path.home() / ".config" / "monet" / "config.json"


def _validate_prefix(value: object) -> str:
    if not isinstance(value, str):
        raise ConfigError("branch_prefix must be a string")
    if len(value) > MAX_PREFIX_LENGTH:
        raise ConfigError(f"branch_prefix must be at most {MAX_PREFIX_LENGTH} characters")
    if not PREFIX.fullmatch(value):
        raise ConfigError("branch_prefix contains characters that are unsafe in a Git ref")
    if value.startswith(("-", "/")) or value.endswith("."):
        raise ConfigError("branch_prefix has an unsafe leading or trailing character")
    if ".." in value or "//" in value or "@{" in value:
        raise ConfigError("branch_prefix contains an unsafe Git ref sequence")
    return value


def _validate_data_dir(value: object) -> str:
    if not isinstance(value, str) or not value:
        raise ConfigError("data_dir must be a non-empty string")
    if len(value) > MAX_PATH_LENGTH or "\x00" in value or "\n" in value or "\r" in value:
        raise ConfigError("data_dir is too long or contains an invalid character")
    expanded = Path(value).expanduser()
    if not expanded.is_absolute():
        raise ConfigError("data_dir must be an absolute path or start with ~")
    return str(expanded.resolve(strict=False))


def load(path: Path | None = None) -> dict[str, str]:
    path = path or config_path()
    defaults = {
        "branch_prefix": "",
        "data_dir": str((Path.home() / ".config" / "monet").resolve(strict=False)),
    }
    try:
        size = path.stat().st_size
    except FileNotFoundError:
        return defaults
    except OSError as exc:
        raise ConfigError(f"cannot inspect {path}: {exc}") from exc
    if size > MAX_CONFIG_BYTES:
        raise ConfigError(f"{path} exceeds {MAX_CONFIG_BYTES} bytes")
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ConfigError(f"cannot read valid JSON from {path}: {exc}") from exc
    if not isinstance(raw, dict):
        raise ConfigError("configuration must be a JSON object")
    unknown = sorted(set(raw) - ALLOWED_KEYS)
    if unknown:
        raise ConfigError(f"unknown configuration key: {unknown[0]}")
    return {
        "branch_prefix": _validate_prefix(raw.get("branch_prefix", defaults["branch_prefix"])),
        "data_dir": _validate_data_dir(raw.get("data_dir", defaults["data_dir"])),
    }


def main() -> int:
    try:
        print(json.dumps(load(), sort_keys=True))
    except ConfigError as exc:
        print(f"monet config: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
