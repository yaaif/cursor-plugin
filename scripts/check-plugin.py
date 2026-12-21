#!/usr/bin/env python3
"""Inventory checks for the YAAIF Cursor plugin (commands + preview/apply contract)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

CONTRACT = json.loads((Path(__file__).resolve().parents[1] / "plugin-contract.json").read_text(encoding="utf-8"))
PLUGIN_VERSION = CONTRACT["pluginVersions"]["cursor"]
MCP_PACKAGE = CONTRACT.get("launcherPackages", {}).get("cursor", CONTRACT["mcpPackage"])
EXPECTED_SKILLS = tuple(CONTRACT["coreSkills"])
EXPECTED_COMMANDS = tuple(CONTRACT["commands"])

PREVIEW_APPLY_COMMANDS = ("yaaif-scenario", "yaaif-sync-scenario")


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def check_inventory(root: Path) -> list[str]:
    errors: list[str] = []
    plugin_path = root / ".cursor-plugin" / "plugin.json"
    if not plugin_path.is_file():
        return [f"missing {plugin_path}"]
    plugin = _load_json(plugin_path)
    if plugin.get("version") != PLUGIN_VERSION:
        errors.append(f"plugin.json version {plugin.get('version')!r} != {PLUGIN_VERSION}")

    skills_dir = root / "skills"
    for name in EXPECTED_SKILLS:
        skill = skills_dir / name / "SKILL.md"
        if not skill.is_file():
            errors.append(f"missing skill {skill}")

    commands_dir = root / "commands"
    for name in EXPECTED_COMMANDS:
        cmd = commands_dir / f"{name}.md"
        if not cmd.is_file():
            errors.append(f"missing command {cmd}")

    extra_cmds = sorted(
        p.stem for p in commands_dir.glob("*.md") if p.stem not in EXPECTED_COMMANDS
    )
    if extra_cmds:
        errors.append(f"unexpected commands: {extra_cmds}")

    for name in PREVIEW_APPLY_COMMANDS:
        text = (commands_dir / f"{name}.md").read_text(encoding="utf-8")
        if "yaaif_agent_spec_sync_preview" not in text:
            errors.append(f"commands/{name}.md missing yaaif_agent_spec_sync_preview")
        if "yaaif_agent_spec_sync_apply" not in text:
            errors.append(f"commands/{name}.md missing yaaif_agent_spec_sync_apply")
        if "yaaif_agent_spec_sync_to_objects" in text or "yaaif_agent_spec_sync_from_objects" in text:
            errors.append(
                f"commands/{name}.md still names stale sync_to_objects/sync_from_objects"
            )

    mcp = _load_json(root / "mcp.json")
    args = mcp.get("mcpServers", {}).get("yaaif", {}).get("args") or []
    if MCP_PACKAGE not in args:
        errors.append(f"mcp.json does not pin {MCP_PACKAGE}: {args}")
    wrapper = _load_json(root / "packages/cursor-mcp/package.json")
    if wrapper["dependencies"]["@yaaif/platform-mcp"] != MCP_PACKAGE.rsplit("@", 1)[1]:
        errors.append(f"Cursor compatibility launcher must depend on {MCP_PACKAGE}")

    credential_guide = skills_dir / "yaaif-create-mcp" / "references" / "credentials.md"
    if not credential_guide.is_file():
        errors.append("missing MCP credential profile guide")
    else:
        text = credential_guide.read_text(encoding="utf-8")
        for tool in CONTRACT["requiredTools"]["credentials"]:
            if tool not in text:
                errors.append(f"credential guide missing {tool}")
    for skill in skills_dir.glob("*/SKILL.md"):
        text = skill.read_text(encoding="utf-8")
        if "yaaif_agent_spec_sync_to_objects" in text or "yaaif_agent_spec_sync_from_objects" in text:
            errors.append(f"{skill} uses direct sync instead of preview/apply")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        default=str(Path(__file__).resolve().parents[1]),
        help="cursor-plugin root",
    )
    args = parser.parse_args(argv)
    root = Path(args.root).expanduser().resolve()
    errors = check_inventory(root)
    if errors:
        print("check-plugin failed:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print("check-plugin ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
