"""Compară citirea independentă a celor 90 de conversații cu înțelegerile din data/nou_acord.json. Rulare: python scripts/compara_citirea.py"""
import json, re
from decimal import Decimal as D
from pathlib import Path
A = Path(__file__).resolve().parent.parent; j = lambda n: json.loads((A / "data" / n).read_text(encoding="utf-8"))
adevar, acord = {a["id"]: a for a in j("nou_adevar.json")}, j("nou_acord.json"); bani = lambda t: D(t.replace(".", "").replace(",", "."))
citit = {}
for l in (A / "note" / "citire_conversatii_nou_chatgpt.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"(A\d{3}) \| (\S+) \| (\S+) \| ([^|]+?) \| (.*)", l)
    if m: assert m[2] not in citit.setdefault(m[1], {}); citit[m[1]][m[2]] = (m[3], m[4], m[5])
fire = [i for i, a in adevar.items() if a["grupa"] != "simplu"]; assert set(fire) == set(citit), set(fire) ^ set(citit)
dif, rand, tr = [], 0, 0
for i in fire:
    c = dict(citit[i]); t = c.pop("TRANSPORT")[1]; bun = {r["cod"]: r for r in acord[i]["randuri"]}
    if set(c) != set(bun): dif.append((i, adevar[i]["situatie"], "produse", sorted(set(c) ^ set(bun))))
    for k in set(c) & set(bun):
        rand += 1; q, p, _ = c[k]; vechi = "data trec" in (A / "data/nou" / i / "comanda.txt").read_text(encoding="utf-8")
        if D(q) != D(str(bun[k]["cant"])): dif.append((i, adevar[i]["situatie"], k, "cantitate", q, bun[k]["cant"]))
        if p == "data trecută":
            if not vechi: dif.append((i, adevar[i]["situatie"], k, "data trecută, nesusținut"))
        elif p == "neclar" or bani(p) != D(bun[k]["pret"]): dif.append((i, adevar[i]["situatie"], k, "preț", p, bun[k]["pret"]))
    tr += 1; x = acord[i]["transport"]
    if (D(0) if t in ("0", "nediscutat") else bani(t)) != D(x or 0): dif.append((i, adevar[i]["situatie"], "transport", t, x))
print(f"{len(fire)} conversații, {rand} rânduri de produse, {tr} de transport; deosebiri: {len(dif)}"); [print("  ", *d) for d in dif]
print("parțial:", [(i, k, v[2]) for i in fire for k, v in citit[i].items() if "parțial" in v[2]])
print("situații parțiale anunțate:", [i for i in fire if "partiala" in adevar[i]["situatie"] and "neanuntata" not in adevar[i]["situatie"]])
