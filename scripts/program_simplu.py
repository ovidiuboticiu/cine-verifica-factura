"""Cel mai bun program fără AI: regulile din `doar_cod.py`, paza produsului și oprirea la valori lipsă sau schimbate în conversație.

Oprește când găsește o nepotrivire. Aprobă când nu găsește niciuna, fiecare produs facturat apare clar în cerere,
iar cantitatea și prețul lui sunt înțelese fără ambiguitate. Restul, la om. Nu citește răspunsurile corecte.
  python scripts/program_simplu.py --set nou
"""
import argparse, json, sys
from pathlib import Path
import doar_cod as dc, paza_produs as pp

A = Path(__file__).resolve().parent.parent


def decizie(d, registru):
    tip, neclar = dc.verifica(d, registru)
    produs = pp.verifica(d); valori = []
    t = (d / "comanda.txt").read_text(encoding="utf-8")
    if "|" not in t:
        f = dc.citeste_factura(d / "factura.xml"); cmd, _ = dc.comanda_libera(t, f, json.loads((d / "istoric.json").read_text(encoding="utf-8")))
        valori = [f"{c}: {n} neclar" for c, (q, p) in cmd.items() for n, v in (("cantitate", q), ("preț", p)) if v is None]
    return {"id": d.name, "nepotriviri": tip, "produs": produs, "valori": valori, "prudent": "nepotriviri" if tip else "nesigur" if neclar else "in_regula",
            "decizie": "oprit" if tip else "om" if produs or valori else "aprobat"}


def toate(set_):
    reg = json.loads((A / "data" / set_ / "registru_furnizori.json").read_text(encoding="utf-8"))
    return [decizie(d, reg) for d in sorted((A / "data" / set_).glob("A*")) if d.is_dir()]


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(); a.add_argument("--set", default="reglaj"); s = a.parse_args().set
    p = A / "rezultate" / f"program_simplu_{s}.json"; p.write_text(json.dumps(toate(s), ensure_ascii=False, indent=1), encoding="utf-8"); print(p)
