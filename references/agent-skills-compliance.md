# Agent Skills Compliance Reference

Source refresh date: 2026-05-17.

Use this reference only when editing, reviewing, packaging, or validating this skill. Do not load it during ordinary iOS atom generation runs.

## Source Inventory

- Agent Skills URL map: https://agentskills.io/
- Canonical documentation index: https://agentskills.io/llms.txt
- Format specification: https://agentskills.io/specification
- Creator best practices: https://agentskills.io/skill-creation/best-practices
- Description optimization: https://agentskills.io/skill-creation/optimizing-descriptions
- Output evaluation: https://agentskills.io/skill-creation/evaluating-skills
- Script guidance: https://agentskills.io/skill-creation/using-scripts

## Compliance Rules For This Package

- The skill directory must contain `SKILL.md` exactly, with YAML frontmatter followed by Markdown.
- The frontmatter `name` must be `ios-design-system-atoms` and must match the parent directory.
- The frontmatter `description` must stay under 1024 characters and must include both when to use the skill and what it produces.
- Use `compatibility` only for real runtime requirements. This skill uses it because deterministic validation depends on Python 3.9+ and PyYAML through `requirements.txt`, `uv`, or an installed environment.
- Keep support-file paths relative to the skill root: `references/atoms-yaml-contract.md`, `scripts/schema_tools.py`, and `scripts/validate-ios-atoms-yaml.py`.
- Keep `SKILL.md` under 500 lines and roughly under 5000 tokens. Move schema detail and compliance research into `references/`.
- Additional files are allowed when they directly support the skill. The `agents/openai.yaml` file is client metadata and must stay aligned with the skill's frontmatter.

## Portable Best Practices Adopted

- Use progressive disclosure: frontmatter for triggering, `SKILL.md` for the runbook, `references/` for long schemas, and `scripts/` for deterministic mechanics.
- Start from real use cases: reference-image analysis, visual design-system extraction, iOS atom extrapolation, valid YAML output, dynamic adaptation coverage, and implementation-ready token contracts.
- Be prescriptive where the task is fragile. YAML validity, key order, duplicate-key rejection, required sections, atom object shape, and banned placeholder values are enforced by scripts rather than prose alone.
- Prefer defaults over menus. The default path is reference input, visual extraction, atom extrapolation, validator run, repair, and final raw YAML.
- Use procedures instead of generic quality claims. The skill states the exact sequence, files, commands, and validation gate.
- Keep the skill composable and platform-aware. The main instructions depend on the visual extractor output but do not assume one host client except where local validation tools are explicitly required.
- Validate with concrete evidence before claiming success. Package validation should include frontmatter checks, script compile checks, metadata parse checks, and positive and negative YAML fixtures.

## Determinism Checklist

- Every generated atom artifact preserves the contract's top-level order and nested key requirements.
- Every required static atom category is present and has at least one token.
- Every required dynamic atom category is present and has at least one variant.
- Every atom has `static`, `dynamic`, `provenance`, `implementation`, and `qa`.
- Every generated artifact rejects `null`, empty values, `undefined`, `unknown`, `missing`, `todo`, `tbd`, `n/a`, and placeholders.
- `visual-design-system-extractor` is invoked before atom extrapolation unless a validated extractor YAML artifact is already supplied.
- Weak evidence becomes concrete low-confidence deterministic fallback values with provenance, not omitted fields.
