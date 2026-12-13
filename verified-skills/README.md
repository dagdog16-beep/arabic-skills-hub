# Verified Skills — Eval Suite v1

Deterministic local tests for Arabic Skills Hub skills. No network, no model calls.

Run: `python3 run_evals.py` → writes `results.json`, prints table.

## What is measured (honest scope)
- **arabic-guard / dialect-bridge / everymind-plain**: authored reference outputs (following the SKILL.md hard rules) vs authored baseline outputs (typical failures: MSA upgrade, Egyptian word in Derja reply, idioms, fancy words, mixed digit systems, missing dir=rtl). This proves the scorer discriminates and the rules are checkable. It is **not** a live model benchmark — next step is running the same cases against a real model with/without the skill.
- **arabic-text-fixer**: real execution of `fix_text()` from `~/workspace/arabic-text-fixer/arabic_text_fixer_v1.py` on broken inputs.

## Measured results (2026-12-13)
| Skill | Reference | Baseline |
|---|---|---|
| arabic-guard | 8/8 | 0/8 |
| dialect-bridge | 8/8 | 0/8 |
| everymind-plain | 8/8 | 0/8 |
| arabic-text-fixer (real) | 8/8 | n/a |

## Finding — caught and fixed (2026-12-13)
v1 eval caught a real gap: short plain reversed lines (e.g. «ةيبرعلا ةغللا»,
«مكيلع مالسلا») were not auto-detected (4/8). Fix: morphology scoring
(impossible word-initial ة/ى, reversed article لا ending, pronoun-suffix
flips) + broader everyday lexicon + digit runs kept intact (500 stays 500).
Result: **8/8**, fixer suite 25/25 exact, 30/30 clean↔reversed pairs.
Remaining honest limit: a short reversed line with no common word and no
morphological tell can still pass undetected — `reverse=force` covers it.

## Files
- `cases.json` — 32 cases (8 per skill) with checks
- `run_evals.py` — scorer
- `results.json` — last run
