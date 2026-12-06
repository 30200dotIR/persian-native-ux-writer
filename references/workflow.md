# Accuracy and latency workflow

## Scope and budget
- Routine: one context read (neighboring component), one internal language check. No network or full repository scan.
- Feature: read relevant files once; group strings by user action, domain and state. Search source key usage in one batch; load only one or two relevant guides. Resolve repeated concepts once. Query termbase only for uncertain terms; a common clear phrase needs no lookup.
- Repository audit: inventory paths first, exclude generated/build/vendor/cache assets unless explicitly in scope. Prioritize checkout, identity, security, destructive actions, errors and high-traffic navigation, then feature batches. Keep a compact ledger of key, context, chosen concept, status and unresolved issue. Do not report unreviewed content as reviewed.
- Research: use permitted public sources only for unclear terminology or requested research. Record exact URLs, content surface, observation and date. Prefer multiple independent products, not duplicate marketplace listings.

## Candidate decision rubric
Meaning and engineering are hard gates: no loss of negation, time, quantity, permissions, money, actor, state, technical tokens or consequences. Among surviving candidates choose the one most familiar to actual Iranian users in this product domain, most direct, most concise without ambiguity, and most consistent. Do not assume a dictionary match is a correct answer. Do not use a model's self-rating as proof of quality.

## Localized UI contracts
Button: actual action. Navigation: recognizable destination. Status: exact state. Error: known problem + useful recovery; no invented cause. Dialog: decision, consequence, safe exit. Empty state: explain absence and next step if helpful. Notification: meaning outside the screen. Marketing: idiomatic benefit without invented claims. Legal and finance: preserve qualifiers; human review for consequential wording.

## Large projects
Run changed-file checks before and after the edit. Preserve preexisting warnings separately from newly introduced warnings. Use the same key-to-screen mapping for follow-up batches; don't reload references or re-research solved terminology. Use native build/lint/test commands only when appropriate and available. For visual QA inspect long Persian labels, mixed script, plural branches, zero/one/many, and numeric placeholders. Never change layout or source locales without authorization.

## Project glossary schema
A small project-owned glossary can use JSON records with concept, context, preferred_fa, alternatives, avoid_in_context, evidence, status (candidate/approved), and approval date. The skill's CSV remains immutable. User corrections are contextual decisions, not universal forbidden words. Do not store secrets or user data in a termbase. See existing project conventions before creating files.
