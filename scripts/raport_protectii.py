"""Compară cele patru condiții pe aceleași achiziții și alege modelul după regula fixată. Rulare: python scripts/raport_protectii.py"""
import json, math, statistics, sys
from collections import Counter
from pathlib import Path
from protectii import MODELE, amprenta, citeste
from raport_modele import ORD, clasa, clasa_larga
A = Path(__file__).resolve().parent.parent
CONDITII = {"I": ("I", "fara_paza"), "IB": ("I", "cu_paza"), "IA": ("IA", "fara_paza"), "IAB": ("IA", "cu_paza")}
PRAG = 15


def mcnemar(x, y):
    """Test exact, bilateral, pentru x cazuri într-un sens și y în celălalt."""
    n = x + y
    return 1.0 if not n else min(1.0, 2 * sum(math.comb(n, k) for k in range(min(x, y) + 1)) / 2 ** n)


def wilson(k, n, z=1.959964):
    p = k / n; m = (p + z * z / (2 * n)) / (1 + z * z / n); d = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0, m - d), min(1, m + d)


def newcombe(e, f, g, h):
    """Interval de 95% pentru diferența a două proporții pereche (Newcombe 1998, metoda 10). e: ambele da; f: doar prima; g: doar a doua; h: niciuna."""
    n = e + f + g + h; p1, p2 = (e + f) / n, (e + g) / n; l1, u1 = wilson(e + f, n); l2, u2 = wilson(e + g, n)
    q = (e + f) * (g + h) * (e + g) * (f + h); a = e * h - f * g
    if a > 0: a = max(a - n / 2, 0)
    c = a / math.sqrt(q) if q else 0; d = p1 - p2
    return d - math.sqrt((p1 - l1) ** 2 - 2 * c * (p1 - l1) * (u2 - p2) + (u2 - p2) ** 2), d + math.sqrt((u1 - p1) ** 2 - 2 * c * (u1 - p1) * (p2 - l2) + (p2 - l2) ** 2)


def compara(ad, ids, x, y):
    """Greșeli aprobate, x față de y, doar pe achizițiile cu nepotriviri."""
    rele = [i for i in ids if ad[i]["verdict"] == "nepotriviri"]; X, Y = ({i for i in rele if clasa(ad[i], z[i]) == "greseala_aprobata"} for z in (x, y))
    e, f, g = len(X & Y), len(X - Y), len(Y - X); jos, sus = newcombe(e, f, g, len(rele) - e - f - g)
    return f"evitate {f}, apărute {g} din {len(rele)}; scădere {100 * (f - g) / len(rele):+.0f} puncte (95%: {100 * jos:.0f} … {100 * sus:.0f}), McNemar p = {mcnemar(f, g):.2g}"


def alege(sumar):
    """Cel puțin PRAG corecte în IAB; apoi mai puține greșeli aprobate, mai multe corecte, timp mai scurt."""
    apt = {m: x for m, x in sumar.items() if x["corecte"] >= PRAG}
    return min(apt, key=lambda m: (apt[m]["gresite"], -apt[m]["corecte"], apt[m]["timp"])) if apt else None


def main(set_="reglaj", dosar="protectii_v2"):
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    ad = {a["id"]: a for a in json.loads((A / "data" / f"{set_}_adevar.json").read_text(encoding="utf-8"))}; ids = json.loads((A / "data" / f"{set_}_selectie.json").read_text(encoding="utf-8"))
    cod = {r["id"]: {**r["prudent"], "probleme": [{"tip": t} for t in r["prudent"]["tipuri"]]} for r in json.loads((A / "rezultate" / f"doar_cod_{set_}.json").read_text(encoding="utf-8"))}
    brut, lipsuri = {}, []
    am = amprenta(set_)
    for m, p in [(m, p) for m in MODELE for p in ("I", "IA")]:  # exact cele 14 rulări așteptate
        c = A / "rezultate" / dosar / f"{m}_{p}_{set_}.jsonl"; l = citeste(c); n = Counter(r["id"] for r in l)
        if not l: lipsuri.append(f"{m} {p}: lipsește"); continue
        if any((r["model"], r["pornire"]) != (m, p) for r in l): lipsuri.append(f"{c.stem}: rânduri de la alt model sau altă pornire"); continue
        if {r["amprenta"] for r in l} != {am}: lipsuri.append(f"{c.stem}: făcută cu altă versiune decât {am}")
        brut[m, p] = {r["id"]: r for r in l}
        if set(n) != set(ids) or max(n.values()) > 1: lipsuri.append(f"{c.stem}: {len(set(n) & set(ids))} din {len(ids)}")
    modele = sorted({m for m, _ in brut}); sumar = {}
    print(f"{'model':<30} {'cond':<5}" + " ".join(f"{x:>17}" for x in ORD) + f" {'corecte larg':>13} {'minute/30':>10}")
    c = Counter(clasa(ad[i], cod[i]) for i in ids); print(f"{'programul fără AI':<30} {'-':<5}" + " ".join(f"{c[x]:>17}" for x in ORD))
    for m in modele:
        for k, (p, camp) in CONDITII.items():
            d = brut.get((m, p))
            if not d or set(d) != set(ids): continue
            v = {i: r[camp] for i, r in d.items()}; cl = Counter(clasa(ad[i], v[i]) for i in ids)
            t = sum(r["prima"]["durata_s"] + ((r["revenire"] or {}).get("durata_s", 0) if camp == "cu_paza" else 0) for r in d.values())
            print(f"{m:<30} {k:<5}" + " ".join(f"{cl[x]:>17}" for x in ORD) + f" {sum(clasa_larga(ad[i], v[i]) == 'corect' for i in ids):>13} {t / 60:>10.0f}")
            if k == "IAB": sumar[m] = {"corecte": cl["corect"], "gresite": cl["greseala_aprobata"], "timp": t}
    print("\nPaza (B), pe fiecare pornire")
    for (m, p), d in sorted(brut.items()):
        r1 = [r for r in d.values() if r["verificari"] and r["verificari"][0]["rezultat"] != "primit"]; reg = Counter(x for r in r1 for x in {q for q, _ in r["verificari"][0]["motive"]})
        bune = [r["id"] for r in r1 if clasa(ad[r["id"]], r["fara_paza"]) == "corect"]; pierdute = [i for i in bune if clasa(ad[i], d[i]["cu_paza"]) != "corect"]
        rele = [r["id"] for r in r1 if clasa(ad[r["id"]], r["fara_paza"]) == "greseala_aprobata"]
        contra = [r["id"] for r in d.values() if clasa(ad[r["id"]], r["cu_paza"]) == "greseala_aprobata" and r["verificari"][-1]["contradictie"]]
        print(f"  {m} {p}: eșecuri tehnice sau fără hotărâre: la prima {dict(Counter(r['prima']['oprire'] for r in d.values() if r['prima']['oprire'] != 'hotărâre'))}, la revenire {dict(Counter(r['revenire']['oprire'] for r in d.values() if r['revenire'] and r['revenire']['oprire'] != 'hotărâre'))}; apeluri invalide {sum(r['prima']['apeluri_gresite'] + (r['revenire'] or {}).get('apeluri_gresite', 0) for r in d.values())}")
        print(f"  {m} {p}: oprite {len(r1)} {dict(reg)}; greșeli aprobate oprite {len(rele)}, devenite corecte {sum(clasa(ad[i], d[i]['cu_paza']) == 'corect' for i in rele)}; verdicte corecte oprite {len(bune)} (dacă dovada chiar lipsea se citește separat), pierdute {len(pierdute)}; "
              f"greșeli rămase în care convenitul contrazice factura {len(contra)}; CUI greșit {sum(r['cui_gresit'] for r in d.values())}; gândire la {sum(bool(r['prima']['tokeni_gandire'] + (r['revenire'] or {}).get('tokeni_gandire', 0)) for r in d.values())}")
    print("\nGreșeli aprobate, comparații pe aceleași achiziții (estimări exploratorii pe setul de reglaj)")
    for m in modele:
        v = {k: {i: r[c_] for i, r in brut[m, p].items()} for k, (p, c_) in CONDITII.items() if set(brut.get((m, p), {})) == set(ids)}
        for x, y, nume in (("I", "IAB", "pachetul"), ("I", "IA", "A singur"), ("IB", "IAB", "A lângă B"), ("I", "IB", "B singur"), ("IA", "IAB", "B lângă A")):
            if x in v and y in v: print(f"  {m}, {nume}: {compara(ad, ids, v[x], v[y])}")
        for k in ("IA", "IAB"):
            if k in v:
                bun = {i for i in ids if clasa(ad[i], v[k][i]) == "corect"}; bc = {i for i in ids if clasa(ad[i], cod[i]) == "corect"}
                print(f"  {m}, {k} față de programul fără AI: rezolvă în plus {len(bun - bc)}, pierde {len(bc - bun)}")
    print("\nModelul pentru confirmare")
    if lipsuri or len(sumar) < 7: print("  Nu se alege încă: " + "; ".join(lipsuri or [f"sunt {len(sumar)} modele din 7"]))
    else: print("  " + (alege(sumar) or f"niciunul nu ajunge la {PRAG} corecte; confirmarea nu se face"))
    return sumar


if __name__ == "__main__": main(*sys.argv[1:])
