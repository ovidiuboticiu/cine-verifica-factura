"""Ce vede modelul singur (I) și nu mai vede când programul îi dă verificările gata făcute (IA), și invers. Exploratoriu, pe cele 30 de achiziții vechi.

Se uită la prima hotărâre, înainte de pază. „Vede” o problemă: hotărârea e „nepotriviri” și are tipul de problemă din răspunsul corect.
La sfârșit: câte probleme de preț și cantitate nesemnalate se văd din lista „convenit” scrisă chiar de model.
"""
import json, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from doar_cod import citeste_factura

A = Path(__file__).resolve().parents[2]; ad = {a["id"]: a for a in json.loads((A / "data/reglaj_adevar.json").read_text(encoding="utf-8"))}
MODELE = ["qwen3.5-9b", "gemma-4-12b-it", "qwen3.5-4b", "gemma-4-e4b-it", "ministral-3-8b-instruct-2512", "granite-4.1-8b", "ministral-3-3b-instruct-2512"]
citeste = lambda m, p: {r["id"]: r["fara_paza"] for r in map(json.loads, filter(str.strip, (A / f"rezultate/protectii_v2/{m}_{p}_reglaj.jsonl").read_text(encoding="utf-8").splitlines()))}
vede = lambda h: {p.get("tip") for p in h["probleme"]} if h["verdict"] == "nepotriviri" else set()


def num(x):
    try: return float(str(x).replace(",", "."))
    except ValueError: return None


def diferente(i, h):
    f = {r["cod"]: r for r in citeste_factura(A / "data/reglaj" / i / "factura.xml")["randuri"]}; d = set()
    for c in h["convenit"]:
        r = f.get(str(c.get("cod")).replace(" ", ""))
        if not r: continue
        q, p = num(c.get("cantitate")), num(c.get("pret"))
        if q is not None and float(r["cant"]) > q + 1e-6: d.add("cantitate")
        if p is not None and abs(float(r["pret"]) - p) > 0.02: d.add("pret")
    return d


def main():
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    S, tip, apr = Counter(), {}, Counter(); cazuri = []
    for m in MODELE:
        a, b = citeste(m, "I"), citeste(m, "IA"); c = Counter()
        for i in a:
            if not a[i]["verdict"]: c["fără hotărâre singur"] += 1; continue
            for t in ad[i]["tipuri"]:
                k = (t in vede(a[i]), t in vede(b[i])); c[k] += 1; tip.setdefault(t, Counter())[k] += 1
                if k == (True, False): cazuri.append((m, i, t))
            if ad[i]["verdict"] != "in_regula":
                x, y = a[i]["verdict"] == "in_regula", b[i]["verdict"] == "in_regula"; apr["scăpate de aprobare"] += x and not y; apr["aprobate abia cu ajutor"] += y and not x
        S += c; print(f"{m:<32} pierdute {c[(True, False)]}, câștigate {c[(False, True)]}, văzute în ambele {c[(True, True)]}, nevăzute {c[(False, False)]}, fără hotărâre singur {c['fără hotărâre singur']}")
    print(f"\nTotal: pierdute {S[(True, False)]}, câștigate {S[(False, True)]}; facturi greșite: {dict(apr)}\nPe tip (pierdute / câștigate):", {t: (c[(True, False)], c[(False, True)]) for t, c in sorted(tip.items())})
    print("Pierdute:", "; ".join(f"{m} {i} {t}" for m, i, t in cazuri))
    print("\nLista „convenit” comparată de program cu factura, hotărârile cu ajutor")
    n = Counter()
    for m in MODELE:
        for i, h in citeste(m, "IA").items():
            d = diferente(i, h)
            for t in ("pret", "cantitate"):
                if t in ad[i]["tipuri"] and t not in vede(h): n[f"{t}: nesemnalată"] += 1; n[f"{t}: nesemnalată, dar vizibilă în lista modelului"] += t in d
            if ad[i]["verdict"] == "in_regula": n["facturi bune"] += 1; n["facturi bune cu diferență falsă"] += bool(d); n["facturi bune aprobate, cu diferență falsă"] += bool(d) and h["verdict"] == "in_regula"
    for k, v in sorted(n.items()): print(f"  {k}: {v}")
    print("  dintre cele pierdute:", [(m, i, t, t in diferente(i, citeste(m, "IA")[i])) for m, i, t in cazuri if t in ("pret", "cantitate")])


if __name__ == "__main__": main()
