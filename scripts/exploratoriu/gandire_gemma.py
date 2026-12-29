"""Unde apare gândirea la Gemma când e oprită din cerere. Numără fiecare răspuns al modelului după ce avea înainte.

După om; după unealtă; după unealtă, cu o respingere a pazei mai devreme în conversație. Nu citește hotărârile și nu cheamă modele.
  python scripts/exploratoriu/gandire_gemma.py [dosarul probei finale] [dosarul cand-modelul-nu-mai-cauta]
"""
import json, sys
from collections import Counter
from math import comb
from pathlib import Path

A = Path(__file__).resolve().parents[2]; R = A / "rezultate"
citeste = lambda p: [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def locuri(conv):
    """(loc, gol) pentru fiecare răspuns al modelului."""
    inainte, respins = "user", False
    for m in conv:
        if m["role"] == "assistant": yield ("după respingere" if inainte == "tool" and respins else "după unealtă" if inainte == "tool" else "după om"), not m.get("tool_calls") and not (m.get("content") or "").strip()
        if m["role"] == "tool" and "nu a fost primită" in m["content"]: respins = True
        inainte = m["role"]


def main(proba, alt):
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    for m in ("gemma-4-12b-it", "gemma-4-e4b-it", "qwen3.5-4b", "qwen3.5-9b"):
        n, gol, caz = Counter(), Counter(), []
        for f in sorted(R.glob(f"agent_liber*/{m}_reglaj.jsonl")) + sorted(R.glob(f"protectii*/{m}_*_reglaj.jsonl")) + [proba / f"{m}_IA_nou.jsonl"]:
            for r in citeste(f):
                for loc, g in locuri(r["conversatie"]): n[loc] += 1; gol[loc] += g
                t = [r["tokeni_gandire"]] if "tokeni_gandire" in r else [r["prima"]["tokeni_gandire"], (r["revenire"] or {}).get("tokeni_gandire", 0)]
                if any(t): caz.append(f"{r['id']} {f.parent.name}: {t}")
        for r in citeste(R / "confirmare" / f"{m}.jsonl"): n["după om"] += 1; caz += [f"confirmare {r['nr']}"] if r["tokeni_gandire"] else []
        for r in citeste(alt / "rezultate" / "instructiune_completa" / f"{m}.jsonl"):
            if not r["apel_impus"]: continue
            n["după om, apel impus"] += 1; n["după unealtă"] += 1
            if any(r["gandire_raportata"]): caz.append(f"apel impus {r['nr']}: {r['gandire_raportata']}")
        print(f"\n{m}\n  răspunsuri: {dict(n)}\n  goale: {({k: v for k, v in gol.items() if v})}\n  cu gândire ({len(caz)}): " + "; ".join(caz))
        if m == "gemma-4-12b-it" and gol["după respingere"]:
            a, b, c = gol["după respingere"], n["după respingere"], n["după unealtă"]; p = sum(comb(b, k) * comb(c, a - k) for k in range(a, min(a, b) + 1)) / comb(b + c, a)
            print(f"  blocaje: {a} din {b} după respingere, 0 din {c} după unealtă fără respingere; test exact Fisher, exploratoriu: p = {p:.2g}")


if __name__ == "__main__": main(Path(sys.argv[1]) if len(sys.argv) > 1 else R / "proba_finala", Path(sys.argv[2]) if len(sys.argv) > 2 else A.parent / "cand-modelul-nu-mai-cauta")
