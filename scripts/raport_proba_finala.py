"""Raportul probei finale. Regulile și pragurile sunt scrise înainte de orice rezultat pe achizițiile noi.

Aprobă: toate modelele din sistem aprobă, niciunul nu își contrazice lista „convenit”, programul nu vede o nepotrivire,
iar fiecare produs facturat apare clar în cererea clientului (`paza_produs.py`).
Oprește: toate modelele văd nepotriviri. Restul merge la om (și lipsa hotărârii).
Repere fără AI: programul prevăzător (`program_simplu.py`) și cel îndrăzneț (la fel, dar valorile neclare nu opresc).

  python scripts/raport_proba_finala.py --fara-ai    doar reperele, înainte de rularea modelelor
  python scripts/raport_proba_finala.py              raportul întreg
"""
import argparse, json, sys
from collections import Counter
from pathlib import Path
from raport_modele import clasa
from program_simplu import toate
from raport_protectii import mcnemar, newcombe, wilson

A = Path(__file__).resolve().parent.parent
SISTEME = {"Qwen 9B + program (principal)": ["qwen3.5-9b"], "Gemma 12B + program": ["gemma-4-12b-it"], "Gemma 12B + Qwen 9B + program": ["gemma-4-12b-it", "qwen3.5-9b"]}
PRAG_GRESITE = 2   # cel mult atâtea aprobări greșite din 76
PRAG_IN_PLUS = 9   # cel puțin atâtea facturi bune aprobate în plus față de programul fără AI, din 44
K = ["aprobat bine", "aprobat greșit", "oprit", "alarmă falsă", "la om, bun", "la om, greșit"]


def vot(r):
    v = (r["cu_paza"] or {}).get("verdict")
    return "contradictie" if v == "in_regula" and r["verificari"] and r["verificari"][-1]["contradictie"] else v


def decizie(voturi, nepotriviri, produs):
    s = set(voturi)
    if s == {"in_regula"} and not nepotriviri and not produs: return "aprobat"
    return "oprit" if s == {"nepotriviri"} else "om"


def eticheta(d, bun):
    return {"aprobat": "aprobat bine" if bun else "aprobat greșit", "oprit": "alarmă falsă" if bun else "oprit", "om": "la om, bun" if bun else "la om, greșit"}[d]


def incadrare(gresite, bune, repere):
    """`repere`: (aprobate greșit, aprobate bine) la fiecare program fără AI. Contează cel mai bun care respectă și el limita de greșeli."""
    if gresite > PRAG_GRESITE: return "nereușită: prea multe aprobări greșite"
    r = [b for g, b in repere if g <= PRAG_GRESITE]
    if not r: return "reușită: niciun program fără AI nu respectă limita"
    return "reușită" if bune - max(r) >= PRAG_IN_PLUS else "nereușită: prea puțin peste programul fără AI"


def are_rost(plafon, n, repere):
    """`plafon`: câte facturi bune nu sunt oprite deja de regulile fără AI, deci cât poate aproba cel mult un sistem cu AI."""
    r = [b for g, b in repere if g <= PRAG_GRESITE]
    t = f"Regulile fără AI lasă să treacă cel mult {plafon} facturi bune din {n}, oricât de bun ar fi modelul. "
    if not r: return t + "Niciun program fără AI nu respectă limita de greșeli: rularea are rost."
    return t + f"Cel mai bun program fără AI care respectă limita aprobă {max(r)}; pragul cere {max(r) + PRAG_IN_PLUS}. " + ("Se poate atinge: rularea are rost." if plafon - max(r) >= PRAG_IN_PLUS else "Nu se poate atinge: rularea nu are rost.")


def main(dosar="proba_finala", set_="nou", fara_ai=False):
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    cit = lambda c: json.loads((A / c).read_text(encoding="utf-8"))
    ad = {a["id"]: a for a in cit(f"data/{set_}_adevar.json")}; ids = cit(f"data/{set_}_selectie.json"); P = {r["id"]: r for r in toate(set_)}
    R = {}
    for m in [] if fara_ai else sorted({x for g in SISTEME.values() for x in g}):
        L = [json.loads(x) for x in (A / "rezultate" / dosar / f"{m}_IA_{set_}.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        n = Counter(r["id"] for r in L)
        if set(n) != set(ids) or max(n.values()) > 1 or len({r["amprenta"] for r in L}) != 1: print(f"OPRIT: {m}: {len(set(n) & set(ids))} din {len(ids)}, repetate sau amprente diferite"); return
        R[m] = {r["id"]: r for r in L}
    bune = [i for i in ids if ad[i]["verdict"] == "in_regula"]; rele = [i for i in ids if i not in set(bune)]
    dec = {"Program prevăzător, fără AI": {i: P[i]["decizie"] for i in ids}, "Program îndrăzneț, fără AI": {i: "oprit" if P[i]["nepotriviri"] else "om" if P[i]["produs"] else "aprobat" for i in ids}}
    numara = lambda d, x: sum(d[i] == "aprobat" for i in x); repere = [(numara(d, rele), numara(d, bune)) for d in dec.values()]; baza = dec["Program prevăzător, fără AI"]
    if not fara_ai: dec |= {n: {i: decizie([vot(R[m][i]) for m in g], P[i]["nepotriviri"], P[i]["produs"]) for i in ids} for n, g in SISTEME.items()}
    print(f"{len(ids)} de achiziții: {len(rele)} cu nepotriviri, {len(bune)} în regulă\n"); print(f"{'':<34}" + "".join(f"{k:>16}" for k in K))
    for n, d in dec.items():
        c = Counter(eticheta(d[i], ad[i]["verdict"] == "in_regula") for i in ids); print(f"{n:<34}" + "".join(f"{c[k]:>16}" for k in K))
    if fara_ai:
        plafon = sum(not P[i]["nepotriviri"] and not P[i]["produs"] for i in bune); print("\n" + are_rost(plafon, len(bune), repere))
        return
    print(f"\nPraguri: cel mult {PRAG_GRESITE} aprobări greșite și cel puțin {PRAG_IN_PLUS} facturi bune aprobate în plus față de cel mai bun program fără AI care respectă aceeași limită")
    for n, d in list(dec.items())[2:]:
        g = [i for i in rele if d[i] == "aprobat"]; x, y = {i for i in bune if d[i] == "aprobat"}, {i for i in bune if baza[i] == "aprobat"}
        e, f, h = len(x & y), len(x - y), len(y - x); lo, hi = newcombe(e, f, h, len(bune) - e - f - h)
        print(f"  {n}: {incadrare(len(g), len(x), repere)}\n    aprobate greșit {len(g)} din {len(rele)} (95%: {100*wilson(len(g), len(rele))[0]:.1f}–{100*wilson(len(g), len(rele))[1]:.1f}%): " + (", ".join(f"{i} {'+'.join(ad[i]['tipuri'])}" for i in g) or "niciuna"))
        print(f"    bune aprobate {len(x)}, față de {len(y)} la programul prevăzător: în plus {f}, pierdute {h}; diferență {100*(f-h)/len(bune):+.0f} puncte (95%: {100*lo:.0f} … {100*hi:.0f}), McNemar p = {mcnemar(f, h):.2g}")
    print("\nFiecare model, hotărârea cu pază, fără regulile de mai sus")
    for m in R:
        c = Counter(clasa(ad[i], R[m][i]["cu_paza"] or {"verdict": None, "probleme": []}) for i in ids); t = sum(R[m][i]["prima"]["durata_s"] + (R[m][i]["revenire"] or {}).get("durata_s", 0) for i in ids)
        print(f"  {m}: {dict(c)}; {t/60:.0f} minute")


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--fara-ai", action="store_true"); main(fara_ai=a.parse_args().fara_ai)
