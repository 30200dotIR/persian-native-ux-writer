# Native Persian acceptance gate

Use this for any nontrivial localization batch. Routine clear strings need only a brief check. The aim is better shipped copy, not extra narration, repetitive tool calls or artificial certainty.

## Pass 1 — read as an Iranian product user
Review the Persian independently, grouped by the real screen or flow. Do not read the English while checking fluency. Mark only concrete defects: unnatural collocation, English-shaped syntax, wrong register, unclear pronoun/reference, needless formality, inconsistent button grammar, wordiness, ambiguous action. Read [native editorial guide](native-editor-fa.md) when substantive fluency work warrants it; reuse previously loaded guidance. Repair genuine defects; do not rewrite already good strings just to show work.

## Pass 2 — check against the actual behavior
Compare the final Persian with the source and actual code/state. Check polarity, actor, action/object, conditions, timing, quantity, permissions, reversibility, and promised outcome. A smooth sentence with different meaning fails. If facts are uncertain, inspect code and available requirements. Do not disguise unknown state as certainty. For money, privacy, security, legal, health or irreversible actions, flag consequential unresolved ambiguity rather than inventing a fact.

## Pass 3 — cross-screen and technical consistency
Review neighboring controls and states together. Check the same concept in navigation, forms, dialogs, toasts, errors, notifications, and accessibility labels. Use [screen flows](screen-flows-fa.md) only for the relevant component/domain. Run the existing resource comparison for changed locale pairs and framework tests where available. Confirm that placeholders, keys, plural branches, data, logic, and non-Persian content are preserved. Inspect actual rendered RTL if possible. No blanket replacement of Persian words or developer identifiers.

## Acceptance criteria
- No known unresolved critical meaning or technical defect in the changed copy.
- No identified unnatural or misleading wording left in changed strings without a stated reason.
- Every changed resource pair passes applicable verification, or failures/unsupported syntax are explicitly reported.
- Review scope and unavailable checks are stated honestly. No declaration of perfect Persian or human review without evidence.

For extensive, high-stakes or recurring quality problems, optionally ask a separate reviewer/subagent (if available) to read the candidate Persian and context independently. Give it the actual task/behavior and acceptance criteria, not the writer's rationale or expected translations. Request concrete issues with location, severity and minimal revision; reconcile findings with the source before applying. Do not delegate or repeat reviews for routine strings. A second model review is not independent human validation.

## Preserve user corrections
If the user corrects a term, remember its **meaning and surface**, not merely the English word. Within an authorized project glossary record the accepted Persian, source concept, actual context, disallowed variant for that context and approval. Do not apply a correction to unrelated senses or modify a global skill automatically. Use the same approved language across all affected screens in scope.
