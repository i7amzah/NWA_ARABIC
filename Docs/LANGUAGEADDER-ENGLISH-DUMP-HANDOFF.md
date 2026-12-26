# LanguageAdder English Dump — Handoff

**NWA target:** Steam App ID `945360` / Build ID `26576233`

## What is needed

Provide the unmodified English example-dump JSON produced by LanguageAdder from the target game build. The dump must be a JSON object with:

- `"Base Language": "English"`
- StringNames identifiers as property names.
- Their resolved English UI strings as string values.

Do not rename identifiers, translate values, or merge this file with the NWA catalog. Keep the original file unchanged.

## Version details to include

Alongside the JSON, record:

- The Steam Build ID shown for the tested game installation (must be `26576233` for this project target).
- LanguageAdder version.
- The dump filename and SHA-256 hash, if available.
- Whether the dump was generated from the running game or another source.

A build ID typed into a command is only an assertion; it does not independently prove the dump's origin.

## Inspect the dump

From the repository root, run:

```bash
python Tools/inspect_languageadder_dump.py \
  --inventory path/to/Translation.json \
  --target-build-id 26576233 \
  --output Docs/languageadder-dump-review.json
```

The report compares existing semantic mappings with observed English values. It does not promote mappings automatically. Candidate entries still need UI screen/call-site review, and mismatches must be investigated.

## Generate the partial Arabic data after review

Only after the mapping file has been manually reviewed and its statuses updated with evidence:

```bash
python Tools/build_languageadder_translation.py \
  --inventory path/to/Translation.json \
  --output Localization/generated/LanguageAdder/Translation.reviewed.json
```

The generator rejects candidate mappings and only emits entries marked `verified` that exist in the supplied target inventory.

## Important limits

- Do not treat the partial JSON as an installable mod.
- An English text match is evidence, not proof of the correct screen or meaning.
- This workflow does not implement Arabic language selection, Arabic shaping, bidirectional text, or RTL layout.
- Do not mark a mapping verified without the exact English value and its UI context.
- Do not distribute game files or third-party plugin binaries with the project.

Once the original dump and version details are available, they can be reviewed in the repository without guessing identifiers.
