#!/usr/bin/env python3
"""Inspect the iOS Design System Atoms YAML contract.

Usage:
  python3 scripts/schema_tools.py top-level
  python3 scripts/schema_tools.py skeleton
  python3 scripts/schema_tools.py section "Dynamic Atom Categories"
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "references" / "atoms-yaml-contract.md"
TOP_LEVEL_KEYS = [
    "schema_version",
    "artifact_type",
    "artifact_id",
    "determinism",
    "source_inputs",
    "extraction_bridge",
    "ios_context",
    "atom_taxonomy",
    "static_atoms",
    "dynamic_atoms",
    "state_atoms",
    "accessibility_atoms",
    "implementation",
    "quality_gates",
    "change_log",
]


def read_contract() -> str:
    return CONTRACT.read_text(encoding="utf-8")


def emit_top_level() -> None:
    for key in TOP_LEVEL_KEYS:
        print(key)


def emit_skeleton() -> None:
    for key in TOP_LEVEL_KEYS:
        print(f"{key}:")


def emit_section(title: str) -> int:
    text = read_contract()
    pattern = re.compile(rf"^## {re.escape(title)}\n(?P<body>.*?)(?=^## |\Z)", re.M | re.S)
    match = pattern.search(text)
    if not match:
        print(f"Section not found: {title}", file=sys.stderr)
        return 1
    print(match.group("body").strip())
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("top-level", help="Print required top-level keys in order")
    subparsers.add_parser("skeleton", help="Print a minimal top-level YAML skeleton")
    section_parser = subparsers.add_parser("section", help="Print one markdown section from the contract")
    section_parser.add_argument("title", help="Section title without leading ##")

    args = parser.parse_args()
    if args.command == "top-level":
        emit_top_level()
        return 0
    if args.command == "skeleton":
        emit_skeleton()
        return 0
    if args.command == "section":
        return emit_section(args.title)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
