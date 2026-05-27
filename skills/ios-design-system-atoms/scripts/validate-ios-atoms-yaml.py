#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = [
#   "PyYAML>=6.0,<7"
# ]
# ///
"""Validate an iOS design-system atom YAML artifact.

Usage:
  python3 scripts/validate-ios-atoms-yaml.py path/to/atoms.yaml
  uv run scripts/validate-ios-atoms-yaml.py path/to/atoms.yaml --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Iterable

try:
    import yaml
except ImportError:  # pragma: no cover - environment dependent
    print(
        "Error: PyYAML is required. Try: uv run scripts/validate-ios-atoms-yaml.py <file>",
        file=sys.stderr,
    )
    sys.exit(2)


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

STATIC_CATEGORIES = [
    "color",
    "typography",
    "spacing",
    "sizing",
    "layout",
    "shape",
    "stroke",
    "elevation",
    "material",
    "opacity",
    "gradient",
    "texture",
    "iconography",
    "imagery",
    "motion",
    "haptics",
    "sound",
    "copy",
    "z_index",
]

DYNAMIC_CATEGORIES = [
    "color_scheme_adaptations",
    "accessibility_adaptations",
    "interaction_state_adaptations",
    "device_context_adaptations",
    "locale_context_adaptations",
    "motion_context_adaptations",
    "data_context_adaptations",
    "system_material_adaptations",
]

ATOM_REQUIRED_KEYS = [
    "id",
    "name",
    "category",
    "role",
    "static",
    "dynamic",
    "provenance",
    "implementation",
    "qa",
]

STATIC_REQUIRED_KEYS = ["value", "unit", "ios_api", "usage", "constraints"]
DYNAMIC_REQUIRED_KEYS = [
    "color_scheme",
    "accessibility",
    "interaction_state",
    "device_context",
    "locale_context",
    "motion_context",
    "data_context",
]
PROVENANCE_REQUIRED_KEYS = ["source", "visual_evidence", "confidence", "decision_rule"]
IMPLEMENTATION_REQUIRED_KEYS = ["swiftui", "uikit", "token_name", "handoff_notes"]
QA_REQUIRED_KEYS = ["assertions", "failure_mode"]

STATE_ATOM_KEYS = [
    "enabled",
    "pressed",
    "focused",
    "disabled",
    "selected",
    "loading",
    "empty",
    "error",
    "success",
]

ACCESSIBILITY_ATOM_KEYS = [
    "dynamic_type",
    "increase_contrast",
    "reduce_motion",
    "reduce_transparency",
    "voiceover",
    "switch_control",
]

CONFIDENCE_VALUES = {"low", "medium", "high"}
BANNED_STRINGS = {
    "",
    "null",
    "none",
    "undefined",
    "unknown",
    "missing",
    "todo",
    "tbd",
    "n/a",
    "na",
    "not_applicable",
    "not applicable",
    "not-available",
    "placeholder",
}
FINGERPRINT_RE = re.compile(r"^[0-9a-f]{12}$")


class UniqueKeyLoader(yaml.SafeLoader):
    """YAML loader that rejects duplicate keys."""


def construct_mapping(loader: UniqueKeyLoader, node: yaml.nodes.MappingNode, deep: bool = False) -> dict[Any, Any]:
    mapping: dict[Any, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in mapping:
            raise yaml.constructor.ConstructorError(
                "while constructing a mapping",
                node.start_mark,
                f"found duplicate key {key!r}",
                key_node.start_mark,
            )
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
    construct_mapping,
)


def dotted(path: Iterable[Any]) -> str:
    rendered = "$"
    for part in path:
        if isinstance(part, int):
            rendered += f"[{part}]"
        else:
            rendered += f".{part}"
    return rendered


def require_mapping(value: Any, path: list[Any], errors: list[str]) -> bool:
    if not isinstance(value, dict):
        errors.append(f"{dotted(path)} must be a mapping")
        return False
    return True


def require_keys(mapping: dict[str, Any], keys: list[str], path: list[Any], errors: list[str], exact: bool = False) -> None:
    actual = list(mapping.keys())
    missing = [key for key in keys if key not in mapping]
    if missing:
        errors.append(f"{dotted(path)} missing required keys: {', '.join(missing)}")
    if exact and actual != keys:
        errors.append(f"{dotted(path)} key order mismatch: expected {keys}, got {actual}")


def walk_no_placeholders(value: Any, path: list[Any], errors: list[str]) -> None:
    if value is None:
        errors.append(f"{dotted(path)} must not be null")
        return
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in BANNED_STRINGS:
            errors.append(f"{dotted(path)} has banned placeholder value {value!r}")
        if value.strip() != value:
            errors.append(f"{dotted(path)} has leading or trailing whitespace")
        return
    if isinstance(value, list):
        if not value:
            errors.append(f"{dotted(path)} must not be an empty list")
        for index, item in enumerate(value):
            walk_no_placeholders(item, [*path, index], errors)
        return
    if isinstance(value, dict):
        if not value:
            errors.append(f"{dotted(path)} must not be an empty mapping")
        for key, item in value.items():
            if not isinstance(key, str):
                errors.append(f"{dotted(path)} contains non-string key {key!r}")
            elif not key or key.strip().lower() in BANNED_STRINGS:
                errors.append(f"{dotted(path)} contains banned key {key!r}")
            walk_no_placeholders(item, [*path, key], errors)


def validate_atom(atom: Any, path: list[Any], expected_category: str, errors: list[str]) -> None:
    if not require_mapping(atom, path, errors):
        return
    require_keys(atom, ATOM_REQUIRED_KEYS, path, errors)
    if atom.get("category") != expected_category:
        errors.append(f"{dotted(path)} category must be {expected_category!r}")
    atom_id = atom.get("id")
    if isinstance(atom_id, str) and not atom_id.startswith(f"atom.{expected_category}."):
        errors.append(f"{dotted([*path, 'id'])} must start with 'atom.{expected_category}.'")

    static = atom.get("static")
    if require_mapping(static, [*path, "static"], errors):
        require_keys(static, STATIC_REQUIRED_KEYS, [*path, "static"], errors)

    dynamic = atom.get("dynamic")
    if require_mapping(dynamic, [*path, "dynamic"], errors):
        require_keys(dynamic, DYNAMIC_REQUIRED_KEYS, [*path, "dynamic"], errors)

    provenance = atom.get("provenance")
    if require_mapping(provenance, [*path, "provenance"], errors):
        require_keys(provenance, PROVENANCE_REQUIRED_KEYS, [*path, "provenance"], errors)
        confidence = provenance.get("confidence")
        if confidence not in CONFIDENCE_VALUES:
            errors.append(f"{dotted([*path, 'provenance', 'confidence'])} must be one of {sorted(CONFIDENCE_VALUES)}")

    implementation = atom.get("implementation")
    if require_mapping(implementation, [*path, "implementation"], errors):
        require_keys(implementation, IMPLEMENTATION_REQUIRED_KEYS, [*path, "implementation"], errors)

    qa = atom.get("qa")
    if require_mapping(qa, [*path, "qa"], errors):
        require_keys(qa, QA_REQUIRED_KEYS, [*path, "qa"], errors)


def validate_static_atoms(root: dict[str, Any], errors: list[str]) -> None:
    static_atoms = root.get("static_atoms")
    if not require_mapping(static_atoms, ["static_atoms"], errors):
        return
    require_keys(static_atoms, STATIC_CATEGORIES, ["static_atoms"], errors)
    for category in STATIC_CATEGORIES:
        section = static_atoms.get(category)
        path = ["static_atoms", category]
        if not require_mapping(section, path, errors):
            continue
        require_keys(section, ["summary", "tokens"], path, errors)
        tokens = section.get("tokens")
        if not isinstance(tokens, list):
            errors.append(f"{dotted([*path, 'tokens'])} must be a list")
            continue
        if not tokens:
            errors.append(f"{dotted([*path, 'tokens'])} must not be empty")
            continue
        for index, atom in enumerate(tokens):
            validate_atom(atom, [*path, "tokens", index], category, errors)


def validate_dynamic_atoms(root: dict[str, Any], errors: list[str]) -> None:
    dynamic_atoms = root.get("dynamic_atoms")
    if not require_mapping(dynamic_atoms, ["dynamic_atoms"], errors):
        return
    require_keys(dynamic_atoms, DYNAMIC_CATEGORIES, ["dynamic_atoms"], errors)
    for category in DYNAMIC_CATEGORIES:
        section = dynamic_atoms.get(category)
        path = ["dynamic_atoms", category]
        if not require_mapping(section, path, errors):
            continue
        require_keys(
            section,
            ["rule_id", "affected_atom_categories", "default_behavior", "variants", "implementation_notes"],
            path,
            errors,
        )
        variants = section.get("variants")
        if not isinstance(variants, list) or not variants:
            errors.append(f"{dotted([*path, 'variants'])} must be a non-empty list")
            continue
        for index, variant in enumerate(variants):
            if not require_mapping(variant, [*path, "variants", index], errors):
                continue
            require_keys(
                variant,
                ["variant_id", "condition", "atom_adjustments", "qa_assertions"],
                [*path, "variants", index],
                errors,
            )


def validate_named_atom_map(root: dict[str, Any], key: str, required_keys: list[str], errors: list[str]) -> None:
    section = root.get(key)
    if not require_mapping(section, [key], errors):
        return
    require_keys(section, required_keys, [key], errors)
    expected_category = "state" if key == "state_atoms" else "accessibility"
    for atom_key in required_keys:
        validate_atom(section.get(atom_key), [key, atom_key], expected_category, errors)


def validate_metadata(root: dict[str, Any], errors: list[str]) -> None:
    if root.get("schema_version") != "1.0.0":
        errors.append("$.schema_version must be '1.0.0'")
    if root.get("artifact_type") != "ios_design_system_atoms":
        errors.append("$.artifact_type must be 'ios_design_system_atoms'")

    determinism = root.get("determinism")
    if require_mapping(determinism, ["determinism"], errors):
        require_keys(
            determinism,
            ["source_fingerprint", "ordering_rule", "id_rule", "timestamp_policy", "fallback_policy"],
            ["determinism"],
            errors,
        )
        fingerprint = determinism.get("source_fingerprint")
        if not isinstance(fingerprint, str) or not FINGERPRINT_RE.match(fingerprint):
            errors.append("$.determinism.source_fingerprint must be 12 lowercase hex characters")
        expected_artifact_id = f"ios_atoms_{fingerprint}" if isinstance(fingerprint, str) else None
        if root.get("artifact_id") != expected_artifact_id:
            errors.append("$.artifact_id must be ios_atoms_<source_fingerprint>")


def validate(data: bytes) -> list[str]:
    text = data.decode("utf-8")
    errors: list[str] = []
    if "\t" in text:
        errors.append("YAML must use spaces only; tabs found")
    if text.lstrip().startswith("```") or text.rstrip().endswith("```"):
        errors.append("YAML must not be wrapped in markdown fences")

    try:
        root = yaml.load(text, Loader=UniqueKeyLoader)
    except yaml.YAMLError as exc:
        return [f"YAML parse error: {exc}"]

    if not isinstance(root, dict):
        return ["YAML root must be a mapping"]

    require_keys(root, TOP_LEVEL_KEYS, [], errors, exact=True)
    walk_no_placeholders(root, [], errors)
    validate_metadata(root, errors)
    validate_static_atoms(root, errors)
    validate_dynamic_atoms(root, errors)
    validate_named_atom_map(root, "state_atoms", STATE_ATOM_KEYS, errors)
    validate_named_atom_map(root, "accessibility_atoms", ACCESSIBILITY_ATOM_KEYS, errors)
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("yaml_file", type=Path)
    parser.add_argument("--json", action="store_true", help="Emit machine-readable validation output")
    args = parser.parse_args()

    errors = validate(args.yaml_file.read_bytes())
    if args.json:
        print(json.dumps({"ok": not errors, "errors": errors}, indent=2))
    elif errors:
        print("Validation failed:")
        for error in errors:
            print(f"- {error}")
    else:
        print("Validation passed")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
