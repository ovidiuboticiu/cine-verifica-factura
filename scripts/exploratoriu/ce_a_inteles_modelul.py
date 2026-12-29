"""Exploratoriu, decis după vederea rezultatelor: ce a notat modelul drept „convenit”,
față de înțelegerea reală și față de factură. Prima hotărâre, înainte de verificarea dovezilor.
Fără rulări noi. Rulare: python scripts/exploratoriu/ce_a_inteles_modelul.py"""
import json, re
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path

R = Path(__file__).resolve().parents[2]


def numar(x):
    try:
        return Decimal(str(x).replace(",", ".").strip()).normalize()
    except InvalidOperation:
        return None


def factura(i):
    t = (R / "data/nou" / i / "factura.xml").read_text(encoding="utf-8")
    o = {}
    for l in re.findall(r"<cac:InvoiceLine>.*?</cac:InvoiceLine>", t, re.S):
        c = re.search(r"SellersItemIdentification>\s*<cbc:ID>([^<]*)", l).group(1)
        q = re.search(r"InvoicedQuantity[^>]*>([^<]*)", l).group(1)
        p = re.search(r"PriceAmount[^>]*>([^<]*)", l).group(1)
        o[c] = (numar(q), numar(p))
    return o


def main():
    acord = json.loads((R / "data/nou_acord.json").read_text(encoding="utf-8"))
    ad = {a["id"]: a for a in json.loads((R / "data/nou_adevar.json").read_text(encoding="utf-8"))}
    for nume, f in (("Qwen", "qwen3.5-9b"), ("Gemma", "gemma-4-12b-it")):
        linii = (R / f"rezultate/proba_finala/{f}_IA_nou.jsonl").read_text(encoding="utf-8").splitlines()
        rez = {z["id"]: z for z in map(json.loads, linii)}
        la_fel, altfel, detalii, neconvenite = Counter(), Counter(), [], []
        for i, a in acord.items():
            real = {r["cod"]: (numar(r["cant"]), numar(r["pret"])) for r in a["randuri"]}
            h = rez[i].get("fara_paza") or {}
            lista = {str(r.get("cod", "")).strip().upper(): (numar(r.get("cantitate")), numar(r.get("pret")))
                     for r in h.get("convenit") or []}
            for cod, valori in factura(i).items():
                if cod.upper().startswith("TRANSP"):
                    continue
                if cod not in real:
                    neconvenite.append((i, ad[i]["situatie"], cod in lista, h.get("verdict")))
                    continue
                for k, camp in enumerate(("cantitate", "pret")):
                    notat = lista.get(cod.upper(), (None, None))[k]
                    if real[cod][k] == valori[k]:
                        la_fel["corect" if notat == valori[k] else "greșit"] += 1
                    else:
                        fel = "ca în comandă" if notat == real[cod][k] else "ca în factură" if notat == valori[k] else "altceva"
                        altfel[fel] += 1
                        if fel != "ca în comandă":
                            detalii.append((i, ad[i]["situatie"], camp))
        print(f"\n{nume}\n  factura spune ca discuția: {dict(la_fel)}\n  factura spune altceva: {dict(altfel)}\n  {detalii}")
        print("  produse neconvenite (trecut în listă, hotărârea):", *neconvenite, sep="\n    ")


if __name__ == "__main__":
    main()
