# StringNames Call-Site Evidence Capture

This template defines the evidence needed before promoting a candidate mapping into the LanguageAdder export.

## Why this exists

The enum inventory proves that an identifier exists in the inspected package. A LanguageAdder English dump can establish the text associated with that identifier. Neither fact alone proves that the identifier is used on the intended screen or that the NWA semantic key is the correct translation target.

## Capture process

1. Use LanguageAdder's English example-dump function in the exact target game build.
2. Record the visible game version, Steam Build ID, depot manifest when available, LanguageAdder version, dump filename, and SHA-256.
3. For each candidate, record the exact dumped English value.
4. Identify the screen and UI context where the label appears.
5. Record reproducible call-site evidence: declaring type, method, and source/decompilation line, or a runtime observation that directly associates the identifier with the visible label.
6. Review placeholders and semantic meaning.
7. Only after all evidence is complete should a maintainer manually change the mapping status.

## Status definitions

- `verified`: identifier presence and semantic pairing were reviewed against available metadata. This status alone does **not** mean source text or call-site use is verified.
- `candidate`: plausible identifier, not approved for export.
- `unverified`: no identifier approved.
- Call-site evidence is a separate release gate and is not implied by any current mapping status.

## Template

Use [STRINGNAMES-CALLSITE-EVIDENCE-TEMPLATE.json](../Localization/mappings/callsite-evidence.template.json) for a structured record. Do not fill missing evidence with guesses.

## Current export limitation

The existing 26-entry partial LanguageAdder export is provisional. It is generated from mappings marked `verified`, but exact target-build English text and UI call-site evidence have not yet been attached to those entries. Do not describe the export as fully audited or runtime-ready.

The 35 candidates and 25 unmapped semantic IDs remain excluded.
