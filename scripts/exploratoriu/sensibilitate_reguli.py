"""Exploratoriu, după rezultate și după evaluarea independentă: ce s-ar fi schimbat cu două reguli reparate.

1. refuz: „prefer să nu” și „doar celelalte” nu mai înseamnă acord, iar „lăsați”/„scoateți” + produs îl trimite la om.
2. separator: în oferta furnizorului, produsele se despart și la punct și virgulă, nu numai la virgulă.
Formulările au fost alese după vederea greșelilor. Răspunsurile modelelor sunt cele salvate; fișierele proiectului nu se modifică.
  python scripts/exploratoriu/sensibilitate_reguli.py"""
import json, re, sys
from pathlib import Path

A = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(A / "scripts"))
import doar_cod as dc, paza_produs as pp, program_simplu as ps, raport_proba_finala as rp

ids = json.loads((A / "data/nou_selectie.json").read_text(encoding="utf-8"))
verdict = {a["id"]: a["verdict"] for a in json.loads((A / "data/nou_adevar.json").read_text(encoding="utf-8"))}
citeste = lambda f: {z["id"]: z for z in map(json.loads, (A / f"rezultate/proba_finala/{f}_IA_nou.jsonl").read_text(encoding="utf-8").splitlines())}
MODELE = {"Q": citeste("qwen3.5-9b"), "G": citeste("gemma-4-12b-it")}
REFUZ, PRODUSE, RE = pp.REFUZ, pp.produse_neclare, dc.re


class Despartitor:
    """Modulul `re`, dar cu punct și virgulă adăugate la despărțirea ofertei."""
    def __getattr__(self, n): return getattr(re, n)
    def split(self, tipar, *a, **k):
        if tipar.startswith(r",\s+|"): tipar = "[,;]" + tipar[1:]
        return re.split(tipar, *a, **k)


def cu_retrageri(comanda, coduri):
    out = PRODUSE(comanda, coduri)
    if "|" in comanda: return out
    client = [pp.norm(m[1]) for m in (re.match(r"\[.*?\] .*Casa Renova.*?: (.*)", l) for l in comanda.splitlines()) if m]
    retrase = [c for c in coduri if any(re.search(r"\b(lasati|scoateti)\b", m) and c in pp.gaseste(m) for m in client)]
    return out + [f"{c}: retras" for c in retrase]


def numara(refuz, separator):
    pp.REFUZ = ("prefer sa nu|doar celelalte|" if refuz else "") + REFUZ
    pp.produse_neclare = cu_retrageri if refuz else PRODUSE
    dc.re = Despartitor() if separator else RE
    p = {r["id"]: r for r in ps.toate("nou")}
    def n(aprobat): return tuple(sum(aprobat(i) and (verdict[i] == "in_regula") == bun for i in ids) for bun in (True, False))
    r = {"prevăzător": n(lambda i: p[i]["decizie"] == "aprobat"), "îndrăzneț": n(lambda i: not p[i]["nepotriviri"] and not p[i]["produs"])}
    for nume, s in (("Qwen", "Q"), ("Gemma", "G"), ("perechea", "QG")):
        r[nume] = n(lambda i: rp.decizie([rp.vot(MODELE[m][i]) for m in s], p[i]["nepotriviri"], p[i]["produs"]) == "aprobat")
    return r


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    for nume, a, b in (("ca în probă", 0, 0), ("refuzuri și retrageri", 1, 0), ("separator", 0, 1), ("amândouă", 1, 1)):
        print(f"{nume}: " + " | ".join(f"{k} {x}/{y}" for k, (x, y) in numara(a, b).items()))
