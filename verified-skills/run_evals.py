#!/usr/bin/env python3
"""Verified Skills eval scorer v1 — deterministic, local, no network.
Scores authored reference vs baseline outputs per case in cases.json.
Arabic Text Fixer cases execute the real fix_text() on broken input.
Usage: python3 run_evals.py [--json]
"""
import importlib.util, json, re, sys
from pathlib import Path

HERE = Path(__file__).parent
IDIOMS = ["piece of cake", "break the ice", "in a nutshell", "at the end of the day"]

def load_fixer():
    p = Path.home() / "workspace/arabic-text-fixer/arabic_text_fixer_v1.py"
    spec = importlib.util.spec_from_file_location("fixer", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m

def check(c, out, fixer):
    t = c["type"]
    if t == "contains": return c["value"] in out
    if t == "not_contains": return c["value"] not in out
    if t == "contains_any": return any(v in out for v in c["value"])
    if t == "regex": return re.search(c["value"], out) is not None
    if t == "single_digit_system":
        return not (re.search(r"[0-9]", out) and re.search(r"[٠-٩]", out))
    if t == "max_sentence_words":
        sents = [s for s in re.split(r"[.!?؟\n]+", out) if s.strip()]
        return all(len(s.split()) <= c["value"] for s in sents)
    if t == "no_idioms": return not any(i in out.lower() for i in IDIOMS)
    if t == "fixer_contains":
        r = fixer.fix_text(c["broken"])
        text = r[0] if isinstance(r, (tuple, list)) else str(r)
        if isinstance(r, dict): text = r.get("text", str(r))
        return c["expected"] in text
    raise ValueError(t)

def score(cases, field, fixer):
    rows = []
    for case in cases:
        out = case.get(field, "")
        results = [check(c, out, fixer) for c in case["checks"]]
        rows.append({"id": case["id"], "skill": case["skill"],
                     "passed": sum(results), "total": len(results),
                     "ok": all(results)})
    return rows

def main():
    data = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    cases = data["cases"]; fixer = load_fixer()
    ref = score(cases, "reference", fixer)
    base = score([c for c in cases if "baseline" in c], "baseline", fixer)
    skills = sorted({c["skill"] for c in cases})
    table = []
    for s in skills:
        r = [x for x in ref if x["skill"] == s]
        b = [x for x in base if x["skill"] == s]
        table.append({"skill": s,
                      "reference_cases": f"{sum(x['ok'] for x in r)}/{len(r)}",
                      "baseline_cases": f"{sum(x['ok'] for x in b)}/{len(b)}" if b else "n/a (real execution)"})
    result = {"version": data["version"], "cases": len(cases),
              "reference": ref, "baseline": base, "table": table}
    (HERE / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print("| Skill | Reference (skill-following) | Baseline (typical failure) |")
    print("|---|---|---|")
    for t in table:
        print(f"| {t['skill']} | {t['reference_cases']} | {t['baseline_cases']} |")
    fails = [x["id"] for x in ref if not x["ok"]]
    print("Reference failures:", fails or "none")
    if "--json" in sys.argv: print(json.dumps(result, ensure_ascii=False))

if __name__ == "__main__":
    main()
