#!/usr/bin/env python3
"""Scaffold a project-plan document set from the bundled templates.

Writes PLAN.md plus the supporting registers into a target directory, filling in
project metadata and leaving {{TOKENS}} for the agent to complete.

Usage:
    python3 scaffold_plan.py --name "Shift Swap" --owner "Dana" --target-date 2026-02-06
    python3 scaffold_plan.py --out docs/planning --name "API" --token PLATFORM="CLI"
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets" / "plan"
TOKEN = re.compile(r"\{\{([A-Z0-9_]+)\}\}")


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "project"


def git_identity() -> str | None:
    try:
        out = subprocess.run(
            ["git", "config", "user.name"], capture_output=True, text=True, timeout=5
        )
    except (OSError, subprocess.SubprocessError):
        return None
    name = out.stdout.strip()
    return name or None


def parse_token(raw: str) -> tuple[str, str]:
    if "=" not in raw:
        raise argparse.ArgumentTypeError(f"expected KEY=VALUE, got {raw!r}")
    key, value = raw.split("=", 1)
    return key.strip(), value.strip()


def build_values(args: argparse.Namespace) -> dict[str, str]:
    today = dt.date.today()
    name = args.name or Path.cwd().name.replace("-", " ").replace("_", " ").title()
    target = args.target_date or (today + dt.timedelta(days=28)).isoformat()
    values = {
        "PROJECT": name,
        "SLUG": args.slug or slugify(name),
        "OWNER": args.owner or git_identity() or "Project owner",
        "TARGET_V1": target,
        "DATE": today.isoformat(),
        "MODE": args.mode,
    }
    for key, value in args.token:
        values[key] = value
    return values


def render(text: str, values: dict[str, str]) -> tuple[str, list[str]]:
    unknown = sorted({m for m in TOKEN.findall(text) if m not in values})
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text, unknown


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", default="docs/planning", help="target directory (default: docs/planning)")
    parser.add_argument("--name", help="project name (default: current directory name)")
    parser.add_argument("--slug", help="short slug used in metadata")
    parser.add_argument("--owner", help="plan owner (default: git user.name)")
    parser.add_argument("--target-date", help="target v1 date, YYYY-MM-DD (default: today + 28 days)")
    parser.add_argument("--mode", default="interview", choices=["interview", "autopilot", "update"])
    parser.add_argument("--token", action="append", type=parse_token, default=[], metavar="KEY=VALUE",
                        help="extra template token, repeatable")
    parser.add_argument("--force", action="store_true", help="overwrite existing files")
    parser.add_argument("--dry-run", action="store_true", help="report what would be written")
    parser.add_argument("--json", action="store_true", help="machine-readable summary")
    args = parser.parse_args(argv)

    if not ASSETS.is_dir():
        print(f"error: templates not found at {ASSETS}", file=sys.stderr)
        return 1

    values = build_values(args)
    out_dir = Path(args.out)
    created, skipped, remaining = [], [], {}

    for template in sorted(ASSETS.iterdir()):
        if not template.is_file():
            continue
        text, unknown = render(template.read_text(encoding="utf-8"), values)
        if unknown:
            remaining[template.name] = unknown
        destination = out_dir / template.name
        if destination.exists() and not args.force:
            skipped.append(str(destination))
            continue
        if not args.dry_run:
            out_dir.mkdir(parents=True, exist_ok=True)
            destination.write_text(text, encoding="utf-8")
        created.append(str(destination))

    if args.json:
        print(json.dumps({
            "out": str(out_dir),
            "created": created,
            "skipped": skipped,
            "tokens_remaining": remaining,
            "dry_run": args.dry_run,
        }, indent=2))
    else:
        verb = "would create" if args.dry_run else "created"
        for path in created:
            print(f"{verb}: {path}")
        for path in skipped:
            print(f"skipped (exists, use --force): {path}")
        if created:
            outstanding = sum(len(v) for v in remaining.values())
            print(f"\n{len(created)} file(s) {verb}, {outstanding} distinct token(s) left to fill.")
            print("Next: fill PLAN.md and the registers, then run validate_plan.py --strict")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
