# iOS Design System Atoms

[![skills.sh](https://skills.sh/b/srinitude/ios-design-system-atoms)](https://skills.sh/s/srinitude/ios-design-system-atoms)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![Validate](https://github.com/srinitude/ios-design-system-atoms/actions/workflows/validate.yml/badge.svg)](https://github.com/srinitude/ios-design-system-atoms/actions/workflows/validate.yml)

A portable Agent Skills package for turning reference images and visual design-system YAML into a deterministic iOS design-system atom contract.

The skill invokes `visual-design-system-extractor` first, then extrapolates static and dynamic iOS atoms for colors, typography, spacing, sizing, layout, shape, stroke, elevation, material, opacity, gradients, textures, iconography, imagery, motion, haptics, sound, copy, z-index, states, and accessibility contexts.

## Install

```bash
npx skills add srinitude/ios-design-system-atoms
```

To preview the skills exposed by this repository:

```bash
npx skills add srinitude/ios-design-system-atoms --list
```

## Use Cases

- Convert app screenshots, moodboards, or visual references into iOS atom YAML.
- Use `visual-design-system-extractor` output as the visual source of truth for iOS tokens.
- Preserve deterministic key order, token IDs, static fields, dynamic adaptations, provenance, implementation notes, and QA checks.
- Reject null, empty, undefined, unknown, missing, and placeholder values before downstream design or engineering use.

## Package Structure

```text
ios-design-system-atoms/
|-- skills/
|   `-- ios-design-system-atoms/
|       |-- agents/
|       |   `-- openai.yaml
|       |-- references/
|       |   |-- agent-skills-compliance.md
|       |   `-- atoms-yaml-contract.md
|       |-- scripts/
|       |   |-- schema_tools.py
|       |   `-- validate-ios-atoms-yaml.py
|       |-- requirements.txt
|       `-- SKILL.md
|-- skills-lock.json
|-- package.json
|-- README.md
|-- LICENSE
`-- NOTICE
```

## Validation

Validate the skill package:

```bash
skills-ref validate "$PWD/skills/ios-design-system-atoms"
```

Validate the bundled scripts:

```bash
python3 -m py_compile skills/ios-design-system-atoms/scripts/schema_tools.py skills/ios-design-system-atoms/scripts/validate-ios-atoms-yaml.py
python3 skills/ios-design-system-atoms/scripts/schema_tools.py --help
uv run --with-requirements skills/ios-design-system-atoms/requirements.txt python skills/ios-design-system-atoms/scripts/validate-ios-atoms-yaml.py --help
```

Validate a generated atom contract:

```bash
python3 skills/ios-design-system-atoms/scripts/validate-ios-atoms-yaml.py path/to/ios-atoms.yaml
```

When `uv` is available, the same validator can be run through the local environment:

```bash
uv run --with-requirements skills/ios-design-system-atoms/requirements.txt python skills/ios-design-system-atoms/scripts/validate-ios-atoms-yaml.py path/to/ios-atoms.yaml
```

The same checks run in GitHub Actions for pushes and pull requests.

## Requirements

- Python 3.9 or newer.
- PyYAML for YAML validation, installed from `skills/ios-design-system-atoms/requirements.txt`, through `uv`, or through an existing Python environment.
- Access to `visual-design-system-extractor` or an equivalent visual design-system YAML extraction step.

## Contributing

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening an issue or pull request.

Please keep changes focused on the portable skill package: update `skills/ios-design-system-atoms/SKILL.md` for runbook behavior, `skills/ios-design-system-atoms/references/` for long-form schema or compliance material, and `skills/ios-design-system-atoms/scripts/` for deterministic validation logic.

## Security

Report security concerns using the guidance in [SECURITY.md](SECURITY.md). Do not include secrets, private screenshots, credentials, proprietary reference material, or unreleased app images in public issues.

## License

Licensed under the [Apache License, Version 2.0](LICENSE).
