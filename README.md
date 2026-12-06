<div align="center">

# Persian Native UX Writer

**Write Persian like it belongs in the product.**

Natural Iranian Persian (`fa-IR`) for every application and website.<br>
A context-aware localization and editorial skill for Claude Code.

![Version](https://img.shields.io/badge/version-11.0.0-0d9488?style=flat-square) ![Locale](https://img.shields.io/badge/locale-fa--IR-2563eb?style=flat-square) ![Claude Code](https://img.shields.io/badge/Claude%20Code-Skill-d97757?style=flat-square) ![Dependencies](https://img.shields.io/badge/Python-standard%20library-3776ab?style=flat-square)

[Quick start](#quick-start) · [How it works](#how-it-works) · [Quality tools](#quality-tools) · [Documentation](#documentation) · [فارسی](README.fa.md)

[![GitHub stars](https://img.shields.io/github/stars/30200dotIR/persian-native-ux-writer?style=flat-square)](https://github.com/30200dotIR/persian-native-ux-writer/stargazers) [![Tests](https://github.com/30200dotIR/persian-native-ux-writer/actions/workflows/tests.yml/badge.svg)](https://github.com/30200dotIR/persian-native-ux-writer/actions/workflows/tests.yml)

</div>

<div dir="rtl" align="right">

### فارسی طبیعی، برای محصولی واقعی

این مهارت به کلود کمک می‌کند متن فارسی را با توجه به کاربرد واقعی محصول بنویسد؛ نه اینکه واژه‌ها و جمله‌های انگلیسی را تحت‌اللفظی ترجمه کند. هدف، فارسی روان، امروزی، دقیق و آشنا برای کاربران ایرانی است؛ در هر نوع برنامه، وب‌سایت یا سرویس دیجیتال.

</div>

## Why this skill?

A literal translation can be grammatically correct and still feel wrong in a Persian interface. Persian Native UX Writer treats localization as product writing: it understands the action, context, audience and consequences before choosing words. It works with existing Persian copy, translations from other languages, and entirely new features.

| Intent | Literal or awkward | Natural Persian |
| --- | --- | --- |
| Dismiss a dialog without proceeding | کنار کشیدن | انصراف |
| Cancel an active operation | کنار کشیدن | لغو |
| You’re all set | شما همه تنظیم شده‌اید | همه‌چیز آماده است |
| Your changes have been saved | عملیات ذخیره‌سازی با موفقیت انجام گردید | تغییرات ذخیره شد |
| You have no active subscriptions | شما هیچ اشتراک فعال ندارید | اشتراک فعالی ندارید |
| 3 files selected | ۳ فایل‌ها انتخاب شده‌اند | ۳ فایل انتخاب شده است |

These are contextual illustrations, not global replacement rules.

## What you get

- **Universal localization:** any product, audience, platform or subject matter, including unfamiliar terminology and new features.
- **Native-language editorial workflow:** Persian sentence structure, idiomatic collocations, contemporary vocabulary, appropriate register and consistent tone.
- **Context before vocabulary:** infer the actual interaction, state and consequence before writing; never depend on a fixed word list.
- **Low-overhead by design:** compact activation instructions, selective references, no routine network calls or subagents, and bounded local output.
- **Change-aware review:** identify new, changed and potentially stale translations; prevent outdated review decisions from passing after text changes.
- **Engineering safeguards:** preserve locale keys, placeholders, ARB metadata, ICU branches, markup and application behavior.
- **Local, dependency-free tools:** terminology lookup, linguistic warning scans, locale comparison, corpus analysis and evaluation.
- **Expandable knowledge:** 950 curated terminology entries, optional references, project-approved terminology, and a source-linked, category-independent discovery method for unfamiliar concepts.

## Quick start

### Install globally

```bash
git clone https://github.com/30200dotIR/persian-native-ux-writer.git ~/.claude/skills/persian-native-ux-writer
```

### Install for one project

Run from the project root:

```bash
git clone https://github.com/30200dotIR/persian-native-ux-writer.git .claude/skills/persian-native-ux-writer
```

Back up custom changes before replacing an older installation. Start a new Claude Code session if needed.

### Windows (PowerShell)

```powershell
New-Item -ItemType Directory -Force "$HOME/.claude/skills" | Out-Null
git clone https://github.com/30200dotIR/persian-native-ux-writer.git "$HOME/.claude/skills/persian-native-ux-writer"
```

### Update an existing Git installation

```bash
git -C ~/.claude/skills/persian-native-ux-writer pull --ff-only
```

### Use in Claude Code

```text
/persian-native-ux-writer
```

Example request:

```text
Review all Persian user-facing text in this project. Write natural Iranian
Persian based on the actual interface and behavior. Preserve meaning, keys,
placeholders and functionality. Review each changed string in context.
```

For persistent guidance, merge [CLAUDE.md.snippet](CLAUDE.md.snippet) into your project's existing `CLAUDE.md`. Do not overwrite your project's instructions. Explicit invocation is recommended for important work; automatic selection is not guaranteed.

## How it works

```mermaid
flowchart TD
  A[Understand the product and actual user intent] --> B[Choose the smallest sufficient workflow]
  B --> C[Compose natural Iranian Persian]
  C --> D[Review fluency independently of source wording]
  D --> E[Verify meaning, context and localization integrity]
  E --> F{Review accepted?}
  F -->|No| C
  F -->|Yes| G[Deliver scoped changes and report verified coverage]
```

The skill first understands the product rather than assuming a domain. It then uses project-approved language, relevant references and targeted research only as needed. Its general decision procedure applies even when no existing terminology entry or reference matches.

## Lightweight by design

A compact core prompt handles routine writing. Additional guidance loads only for real ambiguity, technical checks or broader reviews. Research and extra model reviews are conditional, not part of every interaction. No required MCP server, dependency installation, API key or background process.

| Instruction footprint | v10 | v11 |
| --- | ---: | ---: |
| Core `SKILL.md` (UTF-8 bytes) | 9,799 | 5,017 (49% smaller) |
| Optional persistent `CLAUDE.md` snippet (UTF-8 bytes) | 579 | 251 (57% smaller) |

These are measured file sizes, not Claude tokenizer counts or guarantees of cost, latency or accuracy. The full terminology, evidence and evaluation resources remain available without being loaded by default. See [performance guidance](references/performance.md).

## Quality tools

Run from the skill directory using Python 3 (3.10+ recommended). No third-party packages are required.

| Tool | Purpose |
| --- | --- |
| [`lookup.py`](scripts/lookup.py) | Search or batch-query contextual terminology recommendations |
| [`audit.py`](scripts/audit.py) | Flag potentially unnatural wording and typography |
| [`verify_locale.py`](scripts/verify_locale.py) | Compare JSON/ARB structure, tokens and supported ICU patterns |
| [`review_changes.py`](scripts/review_changes.py) | Inventory changed messages, detect stale translations and validate explicit review records |
| [`corpus.py`](scripts/corpus.py) | Analyze authorized product-language collections locally |
| [`evidence.py`](scripts/evidence.py) | Search attributed product-language observations and distinct source coverage |
| [`evaluate.py`](scripts/evaluate.py) | Generate blind language tasks and score reviewer ratings |

```bash
python scripts/lookup.py 'Cancel'
python scripts/evidence.py --query 'concept' --limit 8
python scripts/audit.py /path/to/fa.arb --compact
python scripts/verify_locale.py /path/to/en.arb /path/to/fa.arb --compact
python scripts/review_changes.py /path/to/en.arb /path/to/fa.arb --summary --compact
# For the actual review, export the full manifest when needed:
python scripts/review_changes.py /path/to/en.arb /path/to/fa.arb > review.json
python -m unittest discover -s tests -v
```

For incremental reviews, add `--previous-source` and `--previous-target`. See [change-aware review](references/change-review.md) for fingerprints, reviewer decisions, and the optional review gate. Tools never rewrite project translations. The corpus tool writes a report when requested; no automatic crawling or network access occurs.

## Documentation

| Guide | Purpose |
| --- | --- |
| [SKILL.md](SKILL.md) | Compact core instructions and adaptive workflow |
| [Performance](references/performance.md) | Context budget and reproducible measurements |
| [Reference index](references/reference-index.md) | Load only relevant supporting guidance |
| [Persian editorial guide](references/native-editor-fa.md) | Native sentence-level judgment and fluency |
| [Universal domain discovery](references/universal-domain.md) | Adapt to any unfamiliar product or subject |
| [Engineering](references/engineering.md) | Safe localization implementation |
| [Native release gate](references/native-release-gate.md) | Meaning, fluency and technical acceptance |
| [Change-aware review](references/change-review.md) | Incremental review and approval validation |
| [Research methodology](references/research.md) | Evidence quality and Iranian product-language research |
| [Market evidence](references/market-evidence.md) | Documented source coverage and limitations |
| [Product discovery](references/discovery.md) | Resolve unfamiliar concepts using actual product language |
| [Evidence index](references/evidence-v10.csv) | Short, attributed observations, separate from recommendations |
| [Contributing](CONTRIBUTING.md) | Report unnatural wording or submit evidence |
| [Changelog](CHANGELOG.md) | Version history |
| [Evaluation](references/evaluation.md) | Independent linguistic assessment |

## Quality and transparency

Version 11 retains the previous research, optional guidance, 950 curated terminology entries and 197 authored linguistic evaluation scenarios. The existing evidence index documents 21 additional distinct Cafe Bazaar app descriptions, one cross-store comparison and one first-party website. These are short, traceable observations, not verified in-app labels or market-frequency estimates. The local automated suite validates code behavior, not native-speaker language quality. The terminology resource is neither exhaustive nor a statistically representative corpus. The documented app-store research is limited; the earlier 500-app target has not been achieved.

No claim of zero errors or 100× language accuracy is made. Automated checks and recorded approvals do not establish reviewer independence or linguistic correctness. Important translations should be evaluated in their actual interface, and consequential copy should receive qualified independent review. This project is not affiliated with Anthropic or any app marketplace.

## Help improve Persian product language

Found a phrase that feels translated? [Report a language issue](https://github.com/30200dotIR/persian-native-ux-writer/issues/new/choose) with the actual context and a more natural alternative. See [CONTRIBUTING.md](CONTRIBUTING.md) for the evidence and testing workflow. If the skill helped your project, consider giving it a star. A Persian-language version of this documentation is available in [README.fa.md](README.fa.md).

The repository is public; a software license has not yet been selected by the maintainer.

<div align="center">

**فارسی را برای کاربر بنویسیم، نه برای متن انگلیسی.**

</div>
