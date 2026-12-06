# Lightweight execution

## Context policy

Claude Code discovers skills from their descriptions and loads full instructions on demand. See the [official Claude Code context guidance](https://code.claude.com/docs/en/how-claude-code-works). Keep the activation prompt short. Avoid including the full glossary, examples or research files in persistent project instructions.

| Task | Additional work beyond core |
| --- | --- |
| Routine wording with sufficient context | None required |
| Related feature | Relevant source and nearby strings; targeted references or lookup only when needed |
| Resource edit | One structural comparison per changed pair, or change-review manifest which includes it |
| Broad audit | Inventory, targeted batches and actual review; keep the full manifest local |
| Unfamiliar concepts | Targeted local lookup and evidence; external research only if useful |
| High-risk or explicit release review | Independent review when warranted and available |

Do not load the same guidance again just to repeat a completed decision. Use one query batch and retain only necessary results. Do not limit a required quality check merely to save tokens. If warning results are capped, inspect the omitted count and review affected files in smaller batches. No external API or dependency is required for local scripts.

## Measured instruction footprint

Baseline: v10 commit `db2c9034e332bd624c80bc969c77002372ac856a`.

| File | v10 UTF-8 bytes | v11 UTF-8 bytes |
| --- | ---: | ---: |
| SKILL.md | 9799 | 5017 |
| CLAUDE.md.snippet | 579 | 251 |

Reproduce from the repository root:

```bash
git show db2c9034e332bd624c80bc969c77002372ac856a:SKILL.md | wc -c
wc -c SKILL.md CLAUDE.md.snippet
python -m unittest discover -s tests -v
```

Byte counts are exact for the authored files, not model token counts. The new tests enforce a 5,200-byte core ceiling, 300-byte optional snippet ceiling, link validity, normalized batch reuse, and bounded review-summary behavior. These guards help prevent accidental context growth.

The new review summary avoids serializing individual copy and technical metadata into model context; it still reads resources and computes structural checks locally. A summary is not a completed review. Use the full manifest or relevant batch for review and exact failures. Batch lookup memoizes equivalent queries within a single process only; no persistent cache, model calls, or network access.

For a real cost/accuracy comparison, run the same fixed tasks with v10 and v11 on the same Claude version, settings, project snapshot and permission configuration. Measure input/output tokens, wall-clock time, tool calls and independent Persian reviewer decisions. Separate quick tasks from full audits. Do not infer overall cost or linguistic quality from the byte reduction. No Claude-side benchmark has been run for v11.
