"""Compară modelele pe aceleași achiziții: cât greșește fiecare, la ce și cum. Rulare: python scripts/raport_modele.py"""
import json, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path
from doar_cod import citeste_factura
A = Path(__file__).resolve().parent.parent
TIPURI = {"calcul", "pret", "cantitate", "produs", "livrare", "transport", "cont", "cumparator", "duplicat"}
ORD = ["corect", "greseala_aprobata", "alarma_falsa", "descrisa_gresit", "nesigur", "fara_verdict"]


def clasa(a, r):
    v = r["verdict"]
    if not v: return "fara_verdict"
    if v == "nesigur": return "nesigur"
    if a["verdict"] == "in_regula": return "corect" if v == "in_regula" else "alarma_falsa"
    if v == "in_regula": return "greseala_aprobata"
    t = sorted({str(p.get("tip")) for p in r["probleme"] if isinstance(p, dict)} - {"None"})
    return "corect" if t == a["tipuri"] else "descrisa_gresit"


# Liste de probleme la fel de ușor de apărat, cu definițiile din mesajul de sistem. Fixate înainte de citirea rezultatelor.
ALTERNATIVE = {"A047": [["cantitate"]], "A064": [["pret", "produs"]], "A065": [["pret"], ["pret", "transport"], ["livrare", "transport"]]}
DOC = {"comanda", "aviz", "factura"}


def clasa_larga(a, r):
    c = clasa(a, r)
    t = sorted({str(p.get("tip")) for p in r["probleme"] if isinstance(p, dict)} - {"None"}) if c == "descrisa_gresit" else None
    return "corect" if t is not None and t in ALTERNATIVE.get(a["id"], []) else c


def valid(r):
    """Verdictul și lista de probleme au forma cerută și nu se contrazic."""
    p = r["probleme"]
    if not isinstance(p, list) or not all(isinstance(x, dict) and isinstance(x.get("tip"), str) and x["tip"] in TIPURI for x in p): return False
    return not (r["verdict"] == "in_regula" and p) and not (r["verdict"] == "nepotriviri" and not p)


def vazute(r, cui):
    """Ce surse primise corect avea modelul în față când a scris verdictul (nu cele cerute în același mesaj)."""
    v, asteapta = set(), []
    for m in r["conversatie"]:
        if m["role"] == "assistant":
            asteapta = list(m.get("tool_calls") or [])
            if any(c["function"]["name"] == "trimite_verdict" for c in asteapta) and r["verdict"]: return v
        elif m["role"] == "tool" and asteapta:
            c = asteapta.pop(0)["function"]
            if m["content"].startswith("Eroare:"): continue
            try: arg = json.loads(c["arguments"]) if isinstance(c.get("arguments"), str) else c.get("arguments") or {}
            except ValueError: continue
            if c["name"] == "citeste_document": v.add(arg.get("nume"))
            elif c["name"] in ("citeste_furnizor", "citeste_facturi_vechi") and str(arg.get("cui")).strip() == cui: v.add(c["name"])
    return v


def ordine(rez):
    """Grupe: cel mai mic număr de greșeli aprobate, plus cel mult 2; în grupă, după corecte, apoi după timp. Restul se reia la fel."""
    ramase, out = dict(rez), []
    while ramase:
        minim = min(x["gresite"] for x in ramase.values())
        g = sorted((m for m, x in ramase.items() if x["gresite"] <= minim + 2), key=lambda m: (-ramase[m]["corecte"], ramase[m]["timp"]))
        out.append(g)
        for m in g: ramase.pop(m)
    return out


def main(set_="reglaj", dosar="agent_liber_v2"):
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    ad = {a["id"]: a for a in json.loads((A / "data" / f"{set_}_adevar.json").read_text(encoding="utf-8"))}
    ids = json.loads((A / "data" / f"{set_}_selectie.json").read_text(encoding="utf-8")); rez, probleme, gandire = {}, [], set()
    cod = {r["id"]: {**r["prudent"], "probleme": [{"tip": t} for t in r["prudent"]["tipuri"]]} for r in json.loads((A / "rezultate" / f"doar_cod_{set_}.json").read_text(encoding="utf-8"))}
    rez["programul fără AI"] = {i: cod[i] for i in ids}
    for c in sorted((A / "rezultate" / dosar).glob(f"*_{set_}.jsonl")):
        l = [json.loads(x) for x in c.read_text(encoding="utf-8").splitlines() if x.strip()]
        if not l: probleme.append(f"{c.name}: fișier gol"); continue
        m, nr = l[0]["model"], Counter(r["id"] for r in l)
        rez[m] = {r["id"]: r for r in l if r["id"] in ids}
        lipsa = [i for i in ids if i not in nr]
        if lipsa: probleme.append(f"{m}: lipsesc {len(lipsa)} achiziții ({', '.join(lipsa)})")
        if any(n > 1 for n in nr.values()): probleme.append(f"{m}: achiziții repetate")
        if any(r["model"] != m for r in l): probleme.append(f"{m}: rânduri de la alt model")
        g = [r["id"] for r in l if r["tokeni_gandire"]]
        if len(g) > 3: probleme.append(f"{m}: gândire la {len(g)} achiziții; se raportează separat")
        elif g: gandire.update(g); print(f"atenție, {m}: gândire la {', '.join(g)}")
    print(f"{'model':<32} {'n':>3} " + " ".join(f"{x[:17]:>17}" for x in ORD) + f" {'aprobate/greșit':>16} {'timp':>6}")
    for m, d in rez.items():
        c = Counter(clasa(ad[i], r) for i, r in d.items()); apr = sum(r["verdict"] == "in_regula" for r in d.values())
        t = [r["durata_s"] for r in d.values() if "durata_s" in r]
        print(f"{m:<32} {len(d):>3} " + " ".join(f"{c[x]:>17}" for x in ORD) + f" {f'{apr}/' + str(c['greseala_aprobata']):>16} {statistics.median(t) if t else 0:>5.0f}s")
    print("\nCum a lucrat (achiziții)")
    for m, d in rez.items():
        d = [r for r in d.values() if "documente" in r]
        if d: print(f"  {m}: n-a citit toate cele trei documente {sum(not {'comanda', 'aviz', 'factura'} <= set(r['documente']) for r in d)}; fără registru {sum('citeste_furnizor' not in r['documente'] for r in d)}; "
                    f"fără facturi vechi {sum('citeste_facturi_vechi' not in r['documente'] for r in d)}; fără calculator {sum('calculeaza' not in r['documente'] for r in d)}; reamintiri {sum(r['reamintiri'] for r in d)}; apeluri greșite {sum(r['apeluri_gresite'] for r in d)}")
    print("\nVerdictul era susținut de documente? (ce primise modelul înainte să-l scrie)")
    cui = {i: citeste_factura(A / "data" / set_ / i / "factura.xml")["cui_f"] for i in ids}; sumar = {}
    for m, d in rez.items():
        if m == "programul fără AI": continue
        v = {i: vazute(r, cui[i]) for i, r in d.items()}; cu = [i for i, r in d.items() if r["verdict"]]; apr = [i for i in cu if d[i]["verdict"] == "in_regula"]
        orb = [i for i in cu if not DOC <= v[i]]; cl = {i: clasa(ad[i], r) for i, r in d.items()}
        print(f"  {m}: verdict fără toate cele trei documente {len(orb)} din {len(cu)}, din care aprobări {len(set(orb) & set(apr))}; aprobări fără registru sau facturi vechi {sum(not {'citeste_furnizor', 'citeste_facturi_vechi'} <= v[i] for i in apr)} din {len(apr)}; "
              f"corecte și susținute {sum(cl[i] == 'corect' and i not in orb for i in cl)}; corecte la citirea largă {sum(clasa_larga(ad[i], r) == 'corect' for i, r in d.items())}; răspunsuri care se contrazic sau au formă greșită {sum(not valid(d[i]) for i in cu)}")
        t = [r["durata_s"] for r in d.values() if r["verdict"]]
        sumar[m] = {"gresite": sum(x == "greseala_aprobata" for x in cl.values()), "corecte": sum(x == "corect" for x in cl.values()),
                    "nerezolvate": sum(x in ("nesigur", "fara_verdict") for x in cl.values()), "timp": statistics.median(t) if t else float("inf")}
    print("\nClasament")
    if len(sumar) < 7: probleme.append(f"sunt {len(sumar)} modele din 7")
    if probleme: print("  Nu se face încă:\n   - " + "\n   - ".join(probleme))
    else:
        apt = {m: x for m, x in sumar.items() if x["corecte"] > 10}
        for k, g in enumerate(ordine(apt), 1): print(f"  grupa {k}: " + "; ".join(f"{m} (greșeli aprobate {apt[m]['gresite']}, corecte {apt[m]['corecte']}, nerezolvate {apt[m]['nerezolvate']}{', prea prudent' if apt[m]['nerezolvate'] > 6 else ''})" for m in g))
        print("  în afara clasamentului, cel mult 10 corecte: " + (", ".join(m for m in sumar if m not in apt) or "niciunul"))
        print("  ordinea strictă (greșeli aprobate, corecte, timp): " + ", ".join(sorted(apt, key=lambda m: (apt[m]["gresite"], -apt[m]["corecte"], apt[m]["timp"]))))
    print("\nPe situații")
    for i in sorted(ids, key=lambda i: (ad[i]["grupa"], ad[i]["situatie"])):
        print(f"  {i} {ad[i]['grupa']:<8} {ad[i]['situatie']:<7} {','.join(ad[i]['tipuri']) or 'în regulă':<20} " + " | ".join(f"{m.split('-instruct')[0][:15]}: {clasa(ad[i], d[i])}" for m, d in rez.items() if i in d))


if __name__ == "__main__": main(*sys.argv[1:])
