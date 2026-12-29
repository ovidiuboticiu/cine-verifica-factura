"""Verifică răspunsurile corecte ale setului nou pe fișierele finale, cu cititoare scrise separat.

Nu folosește nimic din generator, din programul fără AI sau din protecții. Înțelegerea finală vine din nou_acord.json;
la comenzile în tabel e citită și din comandă. La conversații se verifică aici doar că numerele apar în text;
sensul lor îl verifică un cititor care nu vede răspunsurile (note/citire_conversatii_nou.md).
Rulare: python scripts/verifica_set_nou.py [--in folder]
"""
import argparse, json, re
from collections import Counter
from decimal import Decimal as D
from pathlib import Path

ap = argparse.ArgumentParser(); ap.add_argument("--in", dest="unde", default=str(Path(__file__).resolve().parent.parent / "data")); A = Path(ap.parse_args().unde)
j = lambda p: json.loads(p.read_text(encoding="utf-8"))
adevar, acord, reg = j(A / "nou_adevar.json"), j(A / "nou_acord.json"), {f["cui"]: f["iban"] for f in j(A / "nou" / "registru_furnizori.json")}
un = lambda x, tag: re.search(rf"<cbc:{tag}[^>]*>([^<]*)<", x)[1]
bani = lambda t: D(t.replace(".", "").replace(",", "."))
aproape = lambda a, b: abs(a - b) <= D("0.02")
derivate, gresite = [], []
for a in adevar:
    d = A / "nou" / a["id"]; x, av, c = (d / "factura.xml").read_text(encoding="utf-8"), (d / "aviz.txt").read_text(encoding="utf-8"), (d / "comanda.txt").read_text(encoding="utf-8")
    cap, *linii = x.split("<cac:InvoiceLine>"); t = set(); f = {}
    for l in linii:
        cod = re.search(r"SellersItemIdentification><cbc:ID>([^<]+)", l)[1]; q, p, v = D(un(l, "InvoicedQuantity")), D(un(l, "PriceAmount")), D(un(l, "LineExtensionAmount")); f[cod] = (q, p, v)
        if not aproape(q * p, v): t.add("calcul")
    net, tva, plata = (D(un(cap, k)) for k in ("TaxExclusiveAmount", "TaxAmount", "PayableAmount"))
    if not (aproape(sum(v for *_, v in f.values()), net) and aproape(net * D("0.21"), tva) and aproape(net + tva, plata)): t.add("calcul")
    livrat = {}
    for l in av.splitlines():
        m = re.search(r"\b([A-Z]{2}-[A-Za-z0-9-]+)", l)
        if m:
            rest = l.replace(m[1], " "); q = re.search(r"^\s*(\d+) (?:sac|buc|mp|ml) -", rest) or re.search(r"\.\.\. (\d+) (?:sac|buc|mp|ml)$", rest) or re.search(r"(?:sac|buc|mp|ml)\s+(\d+)$", rest); livrat[m[1]] = D(q[1])
    bun = {r["cod"]: (D(str(r["cant"])), D(r["pret"])) for r in acord[a["id"]]["randuri"]}; tr = acord[a["id"]]["transport"]
    if a["grupa"] == "simplu":
        tabel = {m[1]: (D(m[2]), bani(m[3])) for m in re.finditer(r"^\d+\. (\S+) \| [^|]+ \| (\d+) \w+ \| ([\d.,]+) lei", c, re.M)}
        if tabel != bun: gresite.append((a["id"], "comanda nu coincide cu înțelegerea"))
    else:
        nr = {bani(n) for n in re.findall(r"\d+(?:\.\d{3})*(?:,\d+)?", c)} | ({D(8)} if "opt " in c else set())
        for k, (q, p) in bun.items():
            for n in (q, p):
                if n not in nr and not (k.startswith("DI-") and n / 100 in nr): derivate.append((a["id"], a["situatie"], k, str(n)))
        if tr and D(tr) not in nr: derivate.append((a["id"], a["situatie"], "transport", tr))
    for k, (q, p, _) in f.items():
        if k == "TRANSP":
            if tr is None or D(tr) != p: t.add("transport")
        elif k not in bun: t.add("produs")
        else:
            if p != bun[k][1]: t.add("pret")
            if k not in livrat: t.add("livrare")
            elif q != livrat[k] or q > bun[k][0]: t.add("cantitate")
    if set(livrat) - set(f): t.add("livrare")
    cui = re.findall(r"<cbc:CompanyID>([^<]+)", cap); conturi = re.findall(r"RO\d{2}CBVR\d{16}", cap)
    if not conturi or set(conturi) - set(reg[cui[0]]): t.add("cont")
    if cui[1] != "RO90000011": t.add("cumparator")
    ids = re.findall(r"<cbc:ID>([^<]+)", cap)
    if any(h["cui"] == cui[0] and (h["nr_factura"] == ids[0] or h["nr_aviz"] == ids[1]) for h in j(d / "istoric.json")): t.add("duplicat")
    if sorted(t) != a["tipuri"] or (a["verdict"] == "in_regula") != (not t): gresite.append((a["id"], a["tipuri"], sorted(t)))
print(f"{len(adevar)} achiziții: " + ", ".join(f"{k} {v}" for k, v in Counter(a["verdict"] for a in adevar).items()))
print("Răspunsuri care nu se confirmă:", gresite or "niciunul")
print("Valori care nu apar ca atare în conversație (se calculează sau se iau din facturile vechi):"); [print("  ", *x) for x in derivate]
raise SystemExit(bool(gresite))
