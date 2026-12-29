"""Alege 30 de achiziții: câte una din fiecare din cele 25 de situații dificile și cinci simple. Ordinea e amestecată, fixă."""
import json, random, sys
from pathlib import Path
A = Path(__file__).resolve().parent.parent / "data"; s = sys.argv[1] if len(sys.argv) > 1 else "reglaj"
ad = json.loads((A / f"{s}_adevar.json").read_text(encoding="utf-8")); luate, ids = set(), []
for a in ad:
    k = (a["grupa"], a["situatie"])
    if k not in luate and (a["grupa"] == "dificil" or a["situatie"] in ("ok", "A1", "B1", "C1", "D1")): luate.add(k); ids.append(a["id"])
random.Random(7).shuffle(ids); (A / f"{s}_selectie.json").write_text(json.dumps(ids), encoding="utf-8"); print(len(ids), ids)
