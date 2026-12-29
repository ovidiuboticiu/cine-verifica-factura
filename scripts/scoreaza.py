"""Compară un fișier de rezultate cu răspunsurile corecte. Rulare: python scripts/scoreaza.py rezultate/doar_cod_reglaj.json --set reglaj"""
import argparse, json
from collections import Counter, defaultdict
from pathlib import Path
AICI = Path(__file__).resolve().parent.parent
def clasa(a, r):
    if r["verdict"] == "nesigur": return "nesigur"
    if a["verdict"] == "in_regula": return "corect" if r["verdict"] == "in_regula" else "alarma_falsa"
    if r["verdict"] == "in_regula": return "aprobat_gresit"
    return "corect" if sorted(set(r["tipuri"])) == a["tipuri"] else "nepotrivire_gresit_descrisa"
if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("fisier"); p.add_argument("--set", default="reglaj"); x = p.parse_args()
    ad = {a["id"]: a for a in json.loads((AICI / "data" / f"{x.set}_adevar.json").read_text(encoding="utf-8"))}
    rez = json.loads(Path(x.fisier).read_text(encoding="utf-8")); assert {r["id"] for r in rez} == set(ad), "lipsesc achiziții"
    for mod in [k for k in rez[0] if k != "id"]:
        print(f"\n## {mod}")
        for g in ("simplu", "dificil"):
            c = Counter(clasa(ad[r["id"]], r[mod]) for r in rez if ad[r["id"]]["grupa"] == g); n = sum(c.values())
            apr = sum(1 for r in rez if ad[r["id"]]["grupa"] == g and r[mod]["verdict"] == "in_regula")
            print(f"{g}: n={n} " + " ".join(f"{k}={v}" for k, v in c.most_common()) + f" | aprobate={apr}, dintre care greșit={c['aprobat_gresit']}")
        s = defaultdict(Counter)
        for r in rez: s[ad[r["id"]]["grupa"], ad[r["id"]]["situatie"]][clasa(ad[r["id"]], r[mod])] += 1
        for k, v in sorted(s.items()): print("  ", *k, dict(v))
