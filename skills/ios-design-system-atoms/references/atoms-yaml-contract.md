# iOS Atoms YAML Contract

Use this contract exactly when generating iOS design-system atoms. The final artifact must be parser-valid YAML and must preserve the top-level key order below.

## Top-Level Key Order

1. `schema_version`
2. `artifact_type`
3. `artifact_id`
4. `determinism`
5. `source_inputs`
6. `extraction_bridge`
7. `ios_context`
8. `atom_taxonomy`
9. `static_atoms`
10. `dynamic_atoms`
11. `state_atoms`
12. `accessibility_atoms`
13. `implementation`
14. `quality_gates`
15. `change_log`

## Deterministic Metadata

Required shape:

```yaml
schema_version: "1.0.0"
artifact_type: "ios_design_system_atoms"
artifact_id: "ios_atoms_<source_fingerprint>"
determinism:
  source_fingerprint: "<12_lowercase_hex_chars>"
  ordering_rule: "preserve_reference_order_then_contract_order"
  id_rule: "atom.<category>.<role>.<variant>"
  timestamp_policy: "wall_clock_timestamps_are_not_emitted"
  fallback_policy: "derive_from_visual_yaml_then_ios_platform_defaults"
```

Do not emit current timestamps, random IDs, or session-specific values.

## Source And Extraction Bridge

Required shape:

```yaml
source_inputs:
  reference_set_id: "refset_<source_fingerprint>"
  references:
    - source_id: "ref_001"
      source_type: "image"
      stable_label: "ordered_reference_001"
      evidence_role: "primary_visual_reference"
      fingerprint_component: "sha256_or_stable_descriptor"
  source_ordering: "user_supplied_order"
  evidence_limitations:
    - "values_not_directly_visible_are_derived_by_contract_fallbacks"
extraction_bridge:
  visual_design_system_extractor:
    invocation_required: true
    skill_name: "visual-design-system-extractor"
    output_status: "validated_yaml_received"
    output_summary:
      dominant_visual_direction: "concise_evidence_based_direction"
      strongest_evidence_sections:
        - "color_system"
      weakest_evidence_sections:
        - "sound_design"
    mapping_rules:
      - from_section: "color_system"
        to_atom_category: "color"
        rule: "map_primitives_and_semantics_before_state_variants"
```

If a weak section is not visible, keep it in `weakest_evidence_sections` and fill its atom values through the fallback policy.

## iOS Context

Required shape:

```yaml
ios_context:
  platform: "ios"
  minimum_target: "ios_17"
  implementation_surfaces:
    - "swiftui"
    - "uikit"
  device_classes:
    - "iphone_compact"
    - "iphone_regular"
    - "ipad_regular"
  color_schemes:
    - "light"
    - "dark"
  accessibility_contexts:
    - "dynamic_type"
    - "increase_contrast"
    - "reduce_motion"
    - "reduce_transparency"
    - "voiceover"
  interaction_contexts:
    - "touch"
    - "pointer"
    - "keyboard"
```

These values are deterministic platform defaults unless the user specifies a narrower iOS target.

## Atom Taxonomy

Required shape:

```yaml
atom_taxonomy:
  definition: "lowest_level_reusable_ios_design_primitive"
  required_static_categories:
    - "color"
    - "typography"
    - "spacing"
    - "sizing"
    - "layout"
    - "shape"
    - "stroke"
    - "elevation"
    - "material"
    - "opacity"
    - "gradient"
    - "texture"
    - "iconography"
    - "imagery"
    - "motion"
    - "haptics"
    - "sound"
    - "copy"
    - "z_index"
  required_dynamic_categories:
    - "color_scheme_adaptations"
    - "accessibility_adaptations"
    - "interaction_state_adaptations"
    - "device_context_adaptations"
    - "locale_context_adaptations"
    - "motion_context_adaptations"
    - "data_context_adaptations"
    - "system_material_adaptations"
  atom_object_required_keys:
    - "id"
    - "name"
    - "category"
    - "role"
    - "static"
    - "dynamic"
    - "provenance"
    - "implementation"
    - "qa"
```

## Static Atom Categories

`static_atoms` must contain every required static category. Each category must use this shape:

```yaml
static_atoms:
  color:
    summary: "what_this_category_controls"
    tokens:
      - id: "atom.color.surface.primary"
        name: "surface_primary"
        category: "color"
        role: "primary_surface"
        static:
          value: "#F7F7F2"
          unit: "hex"
          ios_api: "Color"
          usage:
            - "primary_screen_background"
          constraints:
            - "must_pass_text_contrast_with_atom.color.text.primary"
        dynamic:
          color_scheme:
            light: "#F7F7F2"
            dark: "#11120F"
            high_contrast_light: "#FFFFFF"
            high_contrast_dark: "#000000"
          accessibility:
            dynamic_type: "maintain_color_value"
            increase_contrast: "use_high_contrast_variant"
            reduce_transparency: "maintain_opaque_surface"
            voiceover: "announce_associated_control_label"
          interaction_state:
            enabled: "base_value"
            pressed: "darken_by_6_percent"
            focused: "add_focus_ring_token"
            disabled: "apply_disabled_opacity_token"
            selected: "use_selected_surface_variant"
            loading: "maintain_layout_stability"
          device_context:
            iphone_compact: "base_value"
            iphone_regular: "base_value"
            ipad_regular: "base_value"
          locale_context:
            left_to_right: "base_value"
            right_to_left: "base_value"
          motion_context:
            standard_motion: "animate_color_change_with_fast_duration"
            reduce_motion: "crossfade_without_spatial_motion"
          data_context:
            empty: "base_value"
            populated: "base_value"
            error: "pair_with_error_semantic_token"
        provenance:
          source: "visual_yaml_color_system"
          visual_evidence:
            - "observed_primary_surface_in_ref_001"
          confidence: "high"
          decision_rule: "direct_visual_match"
        implementation:
          swiftui: "Color(\"surfacePrimary\")"
          uikit: "UIColor(named: \"surfacePrimary\")"
          token_name: "surfacePrimary"
          handoff_notes:
            - "store_in_asset_catalog_color_set"
        qa:
          assertions:
            - "contrast_ratio_is_checked_against_primary_text"
          failure_mode: "fallback_to_system_background"
```

Use the same atom object shape for every category. Category-specific values should change, but required nested keys must stay present.

## Required Static Category Intent

- `color`: primitive, semantic, content, feedback, state, overlay, and data colors.
- `typography`: iOS text styles, custom family mappings, weights, line heights, tracking, and Dynamic Type behavior.
- `spacing`: scalar rhythm tokens and component gap tokens.
- `sizing`: touch targets, icon sizes, control heights, content max widths, and media ratios.
- `layout`: safe areas, margins, columns, stack rules, and viewport adaptation primitives.
- `shape`: corner radius, continuous corner curve, capsule, circle, and clipping primitives.
- `stroke`: divider, border, focus ring, selected ring, and error ring primitives.
- `elevation`: shadow color, blur, y-offset, spread, and layer usage primitives.
- `material`: iOS material, blur, vibrancy, translucency, and backdrop primitives.
- `opacity`: disabled, pressed, overlay, scrim, shimmer, and emphasis primitives.
- `gradient`: brand, feedback, overlay, and highlight gradient primitives.
- `texture`: grain, noise, pattern, or flat-surface fallback primitives.
- `iconography`: SF Symbol style, custom glyph style, stroke weight, fill behavior, and badge primitives.
- `imagery`: photo, illustration, avatar, thumbnail, mask, and content treatment primitives.
- `motion`: duration, curve, spring, transition, and symbol effect primitives.
- `haptics`: selection, impact, notification, warning, and success primitives.
- `sound`: confirmation, warning, error, ambient, and silent-mode primitives.
- `copy`: label tone, microcopy casing, numeric format, date format, and empty-state phrase primitives.
- `z_index`: base, raised, overlay, modal, toast, tooltip, and system-interruption layer primitives.

## Dynamic Atom Categories

`dynamic_atoms` must contain every required dynamic category. Each dynamic category must use this shape:

```yaml
dynamic_atoms:
  color_scheme_adaptations:
    rule_id: "dynamic.color_scheme"
    affected_atom_categories:
      - "color"
      - "material"
    default_behavior: "derive_dark_values_from_visual_contrast_and_ios_semantic_roles"
    variants:
      - variant_id: "light"
        condition: "system_color_scheme_is_light"
        atom_adjustments:
          - "use_light_values_from_each_atom_dynamic_color_scheme"
        qa_assertions:
          - "primary_text_contrast_is_at_least_wcag_aa"
      - variant_id: "dark"
        condition: "system_color_scheme_is_dark"
        atom_adjustments:
          - "use_dark_values_from_each_atom_dynamic_color_scheme"
        qa_assertions:
          - "surface_hierarchy_remains_distinguishable"
    implementation_notes:
      - "prefer_asset_catalog_named_colors_for_color_scheme_resolution"
```

## State And Accessibility Atoms

`state_atoms` must include reusable atoms for at least:

- `enabled`
- `pressed`
- `focused`
- `disabled`
- `selected`
- `loading`
- `empty`
- `error`
- `success`

`accessibility_atoms` must include reusable atoms for at least:

- `dynamic_type`
- `increase_contrast`
- `reduce_motion`
- `reduce_transparency`
- `voiceover`
- `switch_control`

Use the standard atom object shape for each state and accessibility token.

## Implementation

Required shape:

```yaml
implementation:
  token_naming:
    swiftui_asset_prefix: "DS"
    swift_identifier_style: "lower_camel_case"
    yaml_identifier_style: "lower_snake_case"
  export_targets:
    - target: "swiftui"
      format: "swift_source"
      naming_rule: "DesignSystemAtoms.<category>.<token>"
    - target: "uikit"
      format: "swift_source"
      naming_rule: "DSAtoms.<category>.<token>"
  file_plan:
    - path: "DesignSystemAtoms.swift"
      purpose: "static_and_dynamic_atom_accessors"
  dependency_order:
    - "color"
    - "typography"
    - "spacing"
```

## Quality Gates

Required shape:

```yaml
quality_gates:
  validation_checks:
    - "yaml_parses_without_markdown_fences"
    - "top_level_key_order_matches_contract"
    - "no_null_empty_unknown_undefined_missing_or_placeholder_values"
    - "every_required_static_category_has_tokens"
    - "every_required_dynamic_category_has_variants"
    - "every_atom_has_static_dynamic_provenance_implementation_and_qa"
  completeness_claim: "all_required_ios_atom_categories_are_populated"
  residual_risks:
    - "weak_visual_evidence_sections_use_low_confidence_deterministic_fallbacks"
```

## Change Log

Required shape:

```yaml
change_log:
  entries:
    - change_id: "change.initial_contract"
      description: "initial_atom_inventory_generated_from_reference_set"
      source_fingerprint: "<12_lowercase_hex_chars>"
      deterministic: true
```

## Value Rules

- Never use `null`, `~`, empty strings, empty lists, empty mappings, `undefined`, `unknown`, `missing`, `todo`, `tbd`, `n/a`, or placeholders.
- Do not omit a required key.
- Use lowercase snake_case for YAML keys and token names.
- Use confidence values only from `low`, `medium`, or `high`.
- Quote hex colors and strings containing `: `, `%`, leading zeroes, or punctuation that YAML may misread.
- Lists must contain at least one concrete string or mapping.
- Mappings must contain at least one required concrete key-value pair.
- Weak evidence must become a concrete deterministic fallback with `confidence: low`, not a placeholder.
