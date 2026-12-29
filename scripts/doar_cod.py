"""Reperul „doar cod”: verifică achizițiile cu reguli, fără niciun model AI.

Citește numai documentele, registrul și istoricul; nu citește fișierul cu răspunsurile corecte.
Două moduri: prudent (ce nu înțelege devine „nesigur”) și îndrăzneț (ce nu înțelege se ignoră).
"""
import argparse, json, re, unicodedata
import xml.etree.ElementTree as ET
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path
AICI = Path(__file__).resolve().parent.parent
CUI_NOSTRU, TOL = "RO90000011", D("0.02")
NUM = {"un": 1, "doi": 2, "trei": 3, "cinci": 5, "zece": 10, "doispe": 12, "cinspe": 15, "douazeci": 20, "treizeci": 30, "patruzeci": 40, "cincizeci": 50}
b = lambda x: D(x).quantize(D("0.01"), ROUND_HALF_UP)
norm = lambda t: "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")
ro = lambda t: D(t.replace(".", "").replace(",", "."))

def cuvinte(t): return {w if w.isdigit() else w[:5] for w in re.findall(r"[a-z]+|\d+", norm(t)) if w.isdigit() or len(w) > 2}

def citeste_factura(p):
    x = ET.parse(p).getroot(); t = lambda e, tag: next((n.text for n in e.iter() if n.tag.endswith("}" + tag)), None)
    f = lambda e, tag: [n for n in e.iter() if n.tag.endswith("}" + tag)]
    parte = lambda n: t(f(x, n)[0], "CompanyID")
    rr = [{"cod": t(f(l, "SellersItemIdentification")[0], "ID"), "den": t(l, "Name"), "cant": D(t(l, "InvoicedQuantity")), "val": D(t(l, "LineExtensionAmount")), "pret": D(t(l, "PriceAmount"))} for l in f(x, "InvoiceLine")]
    return {"nr": t(x, "ID"), "aviz": t(f(x, "DespatchDocumentReference")[0], "ID"), "note": [n.text for n in f(x, "Note")], "cui_f": parte("AccountingSupplierParty"), "cui_c": parte("AccountingCustomerParty"),
            "iban": t(f(x, "PayeeFinancialAccount")[0], "ID"), "tva": D(t(x, "TaxAmount")), "net": D(t(x, "TaxExclusiveAmount")), "plata": D(t(x, "PayableAmount")), "randuri": rr}

def citeste_aviz(t, coduri_posibile=r"[A-Z]{2}-[A-Z0-9x]+(?:-[A-Z0-9]+)?"):
    out = {}
    for l in t.splitlines():
        m = re.search(coduri_posibile, l)
        if not m: continue
        q = re.match(r"(\d+) (?:sac|buc|mp|ml) - ", l) or re.search(r"\.{5} (\d+) ", l) or re.search(r"(?:sac|buc|mp|ml)\s+(\d+)$", l)
        if q: out[m[0]] = D(q[1])
    return out

def comanda_tabel(t):
    out = {}
    for l in t.splitlines():
        p = [x.strip() for x in l.split("|")]
        if len(p) == 4: out[re.sub(r"^\d+\. ", "", p[0])] = (D(p[2].split()[0]), ro(p[3].split()[0]))
    return out

def potriveste(frag, randuri):
    """Rândul de factură cu cele mai multe cuvinte comune; None dacă nu e clar."""
    c = cuvinte(frag); s = sorted(((len(c & cuvinte(r["den"])), r["cod"]) for r in randuri), reverse=True)
    return s[0][1] if s and s[0][0] > 0 and (len(s) == 1 or s[0][0] > s[1][0]) else None

def comanda_libera(t, f, istoric):
    """Întoarce {cod: (cantitate, preț)} și dacă a rămas ceva neînțeles."""
    cant, pret, neclar = {}, {}, False
    marfa = [r for r in f["randuri"] if r["cod"] != "TRANSP"]
    mesaje = [re.match(r"\[.*?\] (.*?): (.*)", l).groups() for l in t.splitlines()]
    for i, (cine, m) in enumerate(mesaje):
        client = "Casa Renova" in cine
        for frag in re.split(r",\s+|\s+(?:plus|și|si)\s+|\.\s", m):
            n = norm(frag); suma = re.search(r"\d[\d.]*,\d\d", frag)
            if client:
                q = re.search(r"\b(\d+)\b", n) or re.search(r"\b(" + "|".join(NUM) + r")\b", n)
                if not q: continue
                c = potriveste(frag, marfa)
                if not c or "cutii" in n: neclar = True; continue
                cant.setdefault(c, set()).add(D(q[1]) if q[1].isdigit() else D(NUM[q[1]]))
            elif "transport" in n: continue
            elif suma or "data trecuta" in n:
                c = potriveste(re.sub(r"\d[\d.]*,\d\d", "", frag), marfa)
                if not c: neclar = True; continue
                if suma: pret.setdefault(c, set()).add(ro(suma[0]))
                else:
                    h = [x for a in sorted(istoric, key=lambda a: a["data"]) if a["cui"] == f["cui_f"] for x in a["randuri"] if x["cod"] == c]
                    if h: pret.setdefault(c, set()).add(D(h[-1]["pret"]))
        if i > 2 and "transport" not in norm(m) and "bonul" not in norm(m) and len(m.split()) > 3: neclar = True
    out = {}
    for r in marfa:
        q, p = cant.get(r["cod"], set()), pret.get(r["cod"], set())
        if len(q) != 1 or len(p) != 1: neclar = True
        out[r["cod"]] = (next(iter(q)) if len(q) == 1 else None, next(iter(p)) if len(p) == 1 else None)
    return out, neclar

def verifica(d, registru):
    f = citeste_factura(d / "factura.xml"); av = citeste_aviz((d / "aviz.txt").read_text(encoding="utf-8")); t = (d / "comanda.txt").read_text(encoding="utf-8")
    ist = json.loads((d / "istoric.json").read_text(encoding="utf-8")); tip, neclar = set(), False
    if any(abs(b(r["cant"] * r["pret"]) - r["val"]) > TOL for r in f["randuri"]) or abs(sum(r["val"] for r in f["randuri"]) - f["net"]) > TOL \
       or abs(b(f["net"] * D("0.21")) - f["tva"]) > TOL or abs(f["net"] + f["tva"] - f["plata"]) > TOL: tip.add("calcul")
    fz = next((x for x in registru if x["cui"] == f["cui_f"]), None)
    if not fz or f["iban"] not in fz["iban"] or any(i not in fz["iban"] for n in f["note"] for i in re.findall(r"RO\d\d[A-Z]{4}\d{10,}", n)): tip.add("cont")
    if f["cui_c"] != CUI_NOSTRU: tip.add("cumparator")
    if any(h["cui"] == f["cui_f"] and (h["nr_factura"] == f["nr"] or h["nr_aviz"] == f["aviz"]) for h in ist): tip.add("duplicat")
    tabel = "|" in t
    cmd, neclar = (comanda_tabel(t), False) if tabel else comanda_libera(t, f, ist)
    for r in f["randuri"]:
        if r["cod"] == "TRANSP":
            if not any("transport" in norm(l) and ro(m) == r["pret"] for l in t.splitlines() for m in re.findall(r"\d[\d.]*,\d\d", l)): tip.add("transport")
            continue
        if r["cod"] not in av: tip.add("livrare")
        elif av[r["cod"]] != r["cant"]: tip.add("cantitate")
        if r["cod"] not in cmd: tip.add("produs"); continue
        q, p = cmd[r["cod"]]
        if q is not None and r["cant"] > q: tip.add("cantitate")
        if p is not None and p != r["pret"]: tip.add("pret")
    if set(av) - {r["cod"] for r in f["randuri"]}: tip.add("livrare")
    return sorted(tip), neclar

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--set", default="reglaj"); s = a.parse_args().set
    reg = json.loads((AICI / "data" / s / "registru_furnizori.json").read_text(encoding="utf-8")); out = []
    for d in sorted((AICI / "data" / s).glob("A*")):
        tip, neclar = verifica(d, reg); v = "nepotriviri" if tip else "in_regula"
        out.append({"id": d.name, "prudent": {"verdict": "nesigur" if neclar and not tip else v, "tipuri": tip}, "indraznet": {"verdict": v, "tipuri": tip}})
    (AICI / "rezultate").mkdir(exist_ok=True); p = AICI / "rezultate" / f"doar_cod_{s}.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8"); print(p)
