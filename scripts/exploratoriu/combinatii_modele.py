"""Explorator, după vederea datelor (28 dec. 2026): perechi de modele care se verifică între ele, pe hotărârile existente.
Aprobare numai dacă toate modelele din grup aprobă, niciunul nu își contrazice lista „convenit” și programul fără AI nu vede o nepotrivire.
Oprire dacă toate văd nepotriviri. Restul, la om. Rulare din rădăcina repozitoriului."""
import json
from collections import Counter
from itertools import combinations
M = ["gemma-4-12b-it", "qwen3.5-9b", "qwen3.5-4b", "ministral-3-8b-instruct-2512", "gemma-4-e4b-it", "granite-4.1-8b", "ministral-3-3b-instruct-2512"]
ad = {a["id"]: a for a in json.load(open("data/reglaj_adevar.json", encoding="utf-8"))}; ids = json.load(open("data/reglaj_selectie.json", encoding="utf-8"))
P = {r["id"]: r["prudent"]["verdict"] for r in json.load(open("rezultate/doar_cod_reglaj.json", encoding="utf-8"))}
R = {m: {r["id"]: r for r in map(json.loads, open(f"rezultate/protectii_v2/{m}_IA_reglaj.jsonl", encoding="utf-8"))} for m in M}
def vot(m, i):
    r = R[m][i]; v = (r["cu_paza"] or {}).get("verdict")
    return "contradictie" if v == "in_regula" and r["verificari"] and r["verificari"][-1]["contradictie"] else v
def grup(g, program=True):
    o, gresite = Counter(), []
    for i in ids:
        v = {vot(m, i) for m in g}; bun = ad[i]["verdict"] == "in_regula"
        if v == {"in_regula"} and not (program and P[i] == "nepotriviri"):
            o["aprobat bine" if bun else "aprobat greșit"] += 1
            if not bun: gresite.append(i)
        elif v == {"nepotriviri"}: o["alarmă falsă" if bun else "oprit"] += 1
        else: o["la om, bun" if bun else "la om, greșit"] += 1
    return o, gresite
K = ["aprobat bine", "aprobat greșit", "oprit", "alarmă falsă", "la om, bun", "la om, greșit"]
if __name__ == "__main__":
    print(" | ".join(["grup"] + K + ["aprobate greșit"]))
    for n in (1, 2, 3):
        L = [(g, *grup(g)) for g in combinations(M, n)]
        L.sort(key=lambda x: (x[1]["aprobat greșit"], -x[1]["aprobat bine"], x[1]["la om, bun"] + x[1]["la om, greșit"]))
        for g, o, w in L[:8]: print(" + ".join(x[:14] for x in g), *[o[k] for k in K], w, sep=" | ")
        print()
    print("fără program:")
    for g in (("gemma-4-12b-it",), ("qwen3.5-9b",), ("gemma-4-12b-it", "qwen3.5-9b")):
        o, w = grup(g, False); print(" + ".join(g), *[o[k] for k in K], w, sep=" | ")
