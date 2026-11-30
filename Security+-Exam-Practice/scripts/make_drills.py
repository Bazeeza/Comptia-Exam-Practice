"""Generate the quick acronym drills into data/domain-N.json (Security+ SY0-801).

Drill items carry "drill": true: Practice mode only, never drawn in Exam mode.
The table lives in acronyms.py (ACRONYMS = [(objective, [(acronym, expansion, description)])]).

Run:  python -I Security+-Exam-Practice/scripts/make_drills.py
It replaces every existing drill item (ids S8-x.y-05nn) and keeps all other items.
Deterministic (fixed seed).
"""
import json
import os
import random
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
FIRST_DRILL_NUM = 500
ACRONYMS = runpy.run_path(os.path.join(HERE, "acronyms.py"))["ACRONYMS"]
rng = random.Random(801)


def acronym_items():
    items = []
    counters = {}
    for objective, group in ACRONYMS:
        if len(group) < 4:
            raise SystemExit("group %s has fewer than 4 entries" % objective)
        for acr, full, desc in group:
            others = [g for g in group if g[0] != acr]
            opts = [(acr, full, desc)] + rng.sample(others, 3)
            rng.shuffle(opts)
            options = []
            for i, (a, f, d) in enumerate(opts):
                why = ("Correct. %s stands for %s." % (a, f)) if a == acr else ("%s (%s) %s." % (a, f, d))
                options.append({"id": "abcd"[i], "text": a, "why": why})
            n = counters.get(objective, FIRST_DRILL_NUM)
            counters[objective] = n + 1
            items.append({
                "id": "S8-%s-%04d" % (objective, n), "domain": int(objective[0]), "objective": objective,
                "type": "single", "difficulty": 1, "drill": True,
                "stem": "Quick drill: which acronym matches this description? It %s." % desc.rstrip("."),
                "options": options, "answer": {"correct": ["abcd"[[o[0] for o in opts].index(acr)]]},
                "explanation": "%s stands for %s. It %s." % (acr, full, desc.rstrip(".")),
            })
    return items


def main():
    drills = acronym_items()
    by_domain = {}
    for it in drills:
        by_domain.setdefault(it["domain"], []).append(it)
    for d in range(1, 6):
        path = os.path.join(DATA, "domain-%d.json" % d)
        with open(path, encoding="utf-8") as f:
            bank = json.load(f)
        kept = [it for it in bank["items"] if not it.get("drill")]
        bank["items"] = kept + by_domain.get(d, [])
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(bank, f, ensure_ascii=False, indent=1)
            f.write("\n")
        print("domain-%d.json: %d exam-style items, %d drills" % (d, len(kept), len(by_domain.get(d, []))))
    print("Total drills: %d" % len(drills))


if __name__ == "__main__":
    main()
