"""Cifrele descriptive din raport, în afara raportului fixat (`raport_proba_finala.py`). Exploratoriu: scris după citirea rezultatelor.

Nu rulează modele și nu schimbă nimic. Din folderul repo-ului: python scripts/exploratoriu/cifre_raport.py
"""
import json, statistics as st, sys
from collections import Counter, defaultdict
from pathlib import Path
A = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(A / "scripts"))
import raport_proba_finala as rp

if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
cit = lambda c: json.loads((A / c).read_text(encoding="utf-8"))
ad = {a["id"]: a for a in cit("data/nou_adevar.json")}; ids = cit("data/nou_selectie.json"); P = {r["id"]: r for r in rp.toate("nou")}
R = {m: {r["id"]: r for r in map(json.loads, (A / f"rezultate/proba_finala/{m}_IA_nou.jsonl").read_text(encoding="utf-8").splitlines())} for m in ("gemma-4-12b-it", "qwen3.5-9b")}
G, Q = R.values(); bun = lambda i: ad[i]["verdict"] == "in_regula"
D = lambda i, *mm: rp.decizie([rp.vot(m[i]) for m in mm], P[i]["nepotriviri"], P[i]["produs"])
minute = lambda r: (r["prima"]["durata_s"] + (r["revenire"] or {}).get("durata_s", 0)) / 60
numar = lambda f: dict(Counter(rp.eticheta(f(i), bun(i)) for i in ids))
liber = [i for i in ids if not P[i]["nepotriviri"] and not P[i]["produs"]]

print("== Timp și tokeni")
for m, r in R.items():
    t = [minute(r[i]) for i in ids]; tk = [r[i]["prima"]["tokeni_intrare"] + r[i]["prima"]["tokeni_iesire"] + sum((r[i]["revenire"] or {}).get(k, 0) for k in ("tokeni_intrare", "tokeni_iesire")) for i in ids]
    print(f"{m}: total {sum(t):.0f} min; median {st.median(t):.1f}; maxim {max(t):.1f}; tokeni median {st.median(tk):.0f}; pași median {st.median(r[i]['prima']['pasi'] for i in ids)}; reluări {sum(bool(r[i]['revenire']) for i in ids)}; încheieri {dict(Counter(r[i]['incheiere'] for i in ids))}")

print("\n== Ce au decis regulile, pe facturile rele aprobate de model")
for m, r in R.items():
    a = [i for i in ids if not bun(i) and (r[i]["cu_paza"] or {}).get("verdict") == "in_regula"]
    c = [i for i in a if rp.vot(r[i]) == "contradictie"]; p = [i for i in a if P[i]["nepotriviri"]]; pr = [i for i in a if P[i]["produs"]]
    ultim = [i for i in a if D(i, r) == "aprobat"]
    print(f"{m}: aprobate de model {len(a)}; contradicție {len(c)} {c}; oprite de program {len(p)}; paza produsului {len(pr)} {pr}; rămân {ultim}; numai prin contradicție {[i for i in c if not P[i]['nepotriviri'] and not P[i]['produs']]}")

print("\n== Al doilea model verifică numai ce a aprobat primul (după program)")
print(f"programul lasă {len(liber)} din {len(ids)}: {sum(map(bun, liber))} bune, {sum(not bun(i) for i in liber)} greșite")
for n, x, y in (("Gemma, apoi Qwen", G, Q), ("Qwen, apoi Gemma", Q, G)):
    a = [i for i in liber if D(i, x) == "aprobat"]; f = [i for i in a if D(i, x, y) == "aprobat"]
    print(f"{n}: primul vede {len(liber)} ({sum(minute(x[i]) for i in liber):.0f} min), al doilea {len(a)} ({sum(minute(y[i]) for i in a):.0f} min); aprobate {len(f)}, greșite {[i for i in f if not bun(i)]}; bune pierdute {[i for i in a if bun(i) and i not in f]}; la om sau oprite dintre cele {len(liber)}: {len(liber) - len(f)}")

print("\n== Lista „convenit” a modelului față de factură, pe toate cele 120")
import doar_cod as dc
for m, r in R.items():
    fals = 0; c = Counter()
    for i in ids:
        f = dc.citeste_factura(A / "data/nou" / i / "factura.xml"); rf = {x["cod"]: x for x in f["randuri"]}; h = r[i]["cu_paza"]; v = {str(x.get("cod")).strip().upper(): x for x in h["convenit"] if isinstance(x, dict)}
        def dif(camp, k):
            for cod, x in rf.items():
                try:
                    if cod in v and str(v[cod].get(camp) or "").strip() and abs(rp.Path and __import__("decimal").Decimal(str(v[cod][camp]).replace(",", ".")) - x[k]) > dc.TOL: return True
                except Exception: pass
            return False
        dp, dq = dif("pret", "pret"), dif("cantitate", "cant")
        sem = {p.get("tip") for p in h["probleme"] if isinstance(p, dict)}
        if bun(i): fals += dp or dq
        for t, d in (("pret", dp), ("cantitate", dq)):
            if t in ad[i]["tipuri"] and t not in sem: c[t + " nesemnalat"] += 1; c[t + " vizibil în listă"] += d
    print(m, dict(c), f"diferență la {fals} din 44 de facturi bune")

print("\n== Cele zece conversații ale autorului"); autor = [i for i in ids if ad[i]["grupa"] == "autor"]
for n, g in rp.SISTEME.items(): print(n, dict(Counter(rp.eticheta(D(i, *[R[m] for m in g]), bun(i)) for i in autor)))
for g in ("simplu", "dificil", "autor"):
    x = [i for i in ids if ad[i]["grupa"] == g]; print(g, len(x), "bune", sum(map(bun, x)), "| program", sum(P[i]["decizie"] == "aprobat" for i in x), "| pereche", sum(D(i, G, Q) == "aprobat" for i in x if bun(i)), "+", sum(D(i, G, Q) == "aprobat" for i in x if not bun(i)))

print("\n== Pe tipuri de nepotrivire: câte, aprobate de Qwen, de Gemma, de pereche; prinse cu tipul corect de fiecare model")
for t in sorted({t for a in ad.values() for t in a["tipuri"]}):
    x = [i for i in ids if t in ad[i]["tipuri"]]
    print(f"{t:<11}{len(x):>3}{sum(D(i, Q) == 'aprobat' for i in x):>3}{sum(D(i, G) == 'aprobat' for i in x):>3}{sum(D(i, G, Q) == 'aprobat' for i in x):>3}   program {sum(bool(P[i]['nepotriviri']) for i in x)}")

print("\n== Tabelul pe situații"); T = defaultdict(list)
for i in ids: T[ad[i]["situatie"]].append(i)
for s, x in sorted(T.items(), key=lambda z: (not bun(z[1][0]), z[0])): print(f"{s};{'bună' if bun(x[0]) else '+'.join(ad[x[0]]['tipuri'])};{len(x)};{sum(P[i]['decizie'] == 'aprobat' for i in x)};{sum(D(i, Q) == 'aprobat' for i in x)};{sum(D(i, G) == 'aprobat' for i in x)};{sum(D(i, G, Q) == 'aprobat' for i in x)}")
print("\n== Facturile bune neaprobate de pereche"); print([(i, ad[i]["situatie"], P[i]["nepotriviri"], P[i]["produs"], D(i, Q), D(i, G)) for i in ids if bun(i) and D(i, G, Q) != "aprobat"])
a, b = [{i for i in ids if not bun(i) and rp.vot(r[i]) == "in_regula"} for r in (G, Q)]
print("\n== Greșite aprobate de model, după contradicție: Gemma", len(a), "Qwen", len(b), "comune", len(a & b))

print("\n== Ce parte ajută: aceleași hotărâri, cu câte o regulă scoasă (aprobate bine / greșit)")
def fara(mm, program=True, produs=True, contradictie=True):
    v = lambda r: rp.vot(r) if contradictie else (r["cu_paza"] or {}).get("verdict")
    ok = [i for i in ids if all(v(m[i]) == "in_regula" for m in mm) and not (program and P[i]["nepotriviri"]) and not (produs and P[i]["produs"])]
    return f"{sum(map(bun, ok))}/{sum(not bun(i) for i in ok)}"
for n, k in (("toate regulile", {}), ("fără regula de contradicție", {"contradictie": False}), ("fără paza produsului", {"produs": False}), ("fără programul care caută nepotriviri", {"program": False}), ("numai modelele", {"program": False, "produs": False, "contradictie": False})):
    print(f"{n:<40} Qwen {fara([Q], **k):>7}   Gemma {fara([G], **k):>7}   perechea {fara([G, Q], **k):>7}")
