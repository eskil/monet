#!/usr/bin/env python3
"""Validate the Codex package without third-party dependencies."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOST_BLOCK = "**Host compatibility.**"


def load_json(relative: str) -> dict:
    path = ROOT / relative
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"{relative}: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{relative}: root must be an object")
    return value


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def main() -> int:
    try:
        codex = load_json(".codex-plugin/plugin.json")
        claude = load_json(".claude-plugin/plugin.json")
        marketplace = load_json(".agents/plugins/marketplace.json")
        hooks = load_json("hooks/codex-hooks.json")

        require(codex.get("name") == "monet", ".codex-plugin/plugin.json: name must be monet")
        require(codex.get("version") == claude.get("version"), "Claude and Codex versions differ")
        require(codex.get("skills") == "./skills/", "Codex manifest must use the shared skills directory")
        require(codex.get("hooks") == "./hooks/codex-hooks.json", "Codex hook path is wrong")
        require((ROOT / codex["hooks"][2:]).is_file(), "Codex hook file does not exist")
        require("SessionStart" in hooks.get("hooks", {}), "Codex relay must use SessionStart")

        plugins = marketplace.get("plugins")
        require(isinstance(plugins, list) and len(plugins) == 1, "marketplace must list one plugin")
        require(plugins[0].get("name") == "monet", "marketplace plugin name must be monet")
        require(plugins[0].get("source") == {"source": "local", "path": "./"},
                "marketplace must point to the repository root")

        skill_dirs = sorted(path.parent for path in (ROOT / "skills").glob("*/SKILL.md"))
        names = {path.name for path in skill_dirs}
        require("monet-router" in names, "monet-router skill is missing")
        require((ROOT / "skills/monet-router/reference/host-compat.md").is_file(),
                "monet-router host compatibility reference is missing")
        for skill_dir in skill_dirs:
            text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
            if skill_dir.name != "monet-router":
                require(HOST_BLOCK in text, f"skills/{skill_dir.name}/SKILL.md: host block is missing")

        router = (ROOT / "skills/monet-router/SKILL.md").read_text(encoding="utf-8")
        for name in sorted(names - {"monet-router"}):
            require(f"`{name}`" in router, f"monet-router does not route {name}")

        for name in ("gang", "source", "web-operator"):
            require((ROOT / f"skills/{name}/reference/codex.md").is_file(),
                    f"skills/{name}/reference/codex.md is missing")
        for name in ("source", "think"):
            metadata = (ROOT / f"skills/{name}/agents/openai.yaml").read_text(encoding="utf-8")
            require("allow_implicit_invocation: false" in metadata,
                    f"skills/{name}/agents/openai.yaml must be explicit-only")
    except (KeyError, OSError, UnicodeError, ValueError) as exc:
        print(f"FAIL codex {exc}")
        return 1
    print("ok codex")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
