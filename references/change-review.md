# Change-aware localization review

`review_changes.py` prepares a deterministic, read-only review manifest for a JSON/ARB source and Persian target. Use full mode for an initial review, incremental mode after a trusted reviewed baseline. It checks recorded judgments, not linguistic truth or reviewer identity.

## Commands

For large resources, start with a bounded scope report:

```bash
python scripts/review_changes.py en.arb fa.arb --summary --compact
```

The summary counts required reviews, reasons (including possible staleness), removed keys and structural issues. It deliberately omits individual message text and is **not** an approval or a passed gate. Inspect the full manifest in relevant batches before approval; use the same baseline arguments for every mode. `--compact` also works for full, fluency and ratings outputs. The manifest includes structural comparison; avoid redundant verification of the same unchanged resources.

Run from the skill directory:

```bash
python scripts/review_changes.py en.arb fa.arb > review.json
python scripts/review_changes.py en.arb fa.arb --previous-source old-en.arb --previous-target old-fa.arb > review.json
python scripts/review_changes.py en.arb fa.arb --fluency-only > fluency.json
python scripts/review_changes.py en.arb fa.arb --ratings ratings.json --minimum-review-kind human
```

Use the same baseline arguments for preparation, fluency view and assessment. The manifest identifies new, changed, missing and potentially stale strings; a changed source with unchanged target needs review, even if both strings pass structural checks. Metadata changes also require review. Removed keys are reported separately and must be checked against actual product behavior.

Review Persian fluency without the English text first, using actual UI context where available. Then compare meaning, UX intent and technical invariants against the source. Fix defects, regenerate the manifest and re-review changed fingerprints. Never invent passing review records or label a model review as human.

`ratings.json` is an array of records with the exact `id` and `fingerprint` from the current manifest, nonempty `reviewer`, `review_kind` (`self`, `model`, `human`), four boolean decisions (`meaning`, `naturalness`, `ux`, `technical`), and a nonempty `note` for every rejection. The minimum review kind is a declared label, not authentication or proof of independence. A gate passes only with all required records, matching fingerprints, sufficient declared review kind, no rejection and no structural issue. Exit 0 means gate passed (or manifest produced), 1 means gate failed, 2 means invalid input. Do not treat an unchanged incremental manifest as evidence that its baseline was reviewed.

The ledger is limited to messages represented in these resource pairs; hard-coded text, runtime behavior, rendered layout, deleted keys, other formats and actual linguistic quality require separate checks. Framework parsing and real UI checks remain authoritative.
