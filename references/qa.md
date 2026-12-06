# Review gates
1. Meaning: actual action, state, object, numbers, restrictions, legal and safety meaning preserved.
2. Native quality: read Persian alone; reject awkward dictionary equivalents, English syntax, needless formality and unnatural collocations.
3. Terminology: same concept same term, different concepts distinguished; use approved glossary, record genuinely new recurring concepts.
4. UX: concise labels, clear consequence, useful errors, honest status, accessible labels, coherent tone per channel.
5. Orthography: Persian characters, punctuation, half-space, consistent spelling, correct numeral and date/currency formats.
6. Engineering: key parity, placeholders, ICU, tags, escaping, no changes to logic or other locales; run project checks.
7. Visual: RTL, bidi, overflow, phone/desktop, real screen states. Report what cannot be checked.
8. Coverage: inventory screens/files/strings; mark reviewed, changed, blocked, unreviewed. Never report complete coverage without an inventory.
9. Evidence: distinguish independent first-party examples from duplicated store descriptions, user reviews and authored recommendations. No fabricated frequency or native-speaker review.

For feature-sized and broader review, apply [native release gate](native-release-gate.md): Persian-alone naturalness pass, source/behavior meaning pass, and cross-screen/technical pass. No known unresolved critical issue may be called release-ready.
