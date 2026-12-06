# Persian Native UX Writer

**Native Iranian Persian (fa-IR) localization and UX writing for Claude Code.**

Designed for developers building Persian applications and multilingual websites. The skill prioritizes natural Iranian product language, contextual meaning, consistent terminology, and safe localization of production code.

> Repository setup is in progress. The complete v8 source package must be added before installing from this repository.

## Features

- Modern, friendly Iranian Persian rather than literal machine translation.
- Context-sensitive wording for sports and football, fitness, productivity, tools, commerce, finance, SaaS, AI, and general product interfaces.
- 950 curated terminology recommendations.
- Persian-language editorial guidance and complete screen-flow examples.
- Adaptive workflows for quick writing, feature localization, full audits, and research.
- Read-only Python utilities for terminology lookup, copy audits, locale integrity checks, corpus analysis, and evaluation.
- Flutter ARB, JSON, placeholders, and nested ICU message safeguards.
- 197 authored linguistic evaluation scenarios and 54 local automated regression tests.

## Installation

Once the complete source has been added, clone the repository into your personal Claude Code skills directory:

```bash
git clone https://github.com/30200dotIR/persian-native-ux-writer.git ~/.claude/skills/persian-native-ux-writer
```

For a single project, clone into its `.claude/skills/persian-native-ux-writer` directory instead. Invoke in Claude Code:

```text
/persian-native-ux-writer
```

## Quality and research

The skill distinguishes observed Iranian product language from curated recommendations. Its termbase is not an exhaustive dictionary or a statistically validated corpus. Local automated tests do not establish Claude's linguistic accuracy; independent Iranian-language review is recommended for important releases. No zero-error or 100× language-accuracy guarantee is claimed.

The full v8 distribution contains 36 files, including its original documentation, references, scripts, and tests. The original package README will provide detailed usage instructions when the complete source is added.
