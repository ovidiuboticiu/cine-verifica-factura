"""Proba finală: varianta combinată pe cele 120 de achiziții noi, cu Gemma 4 12B și Qwen3.5 9B.

Folosește neschimbat programul din `protectii.py`, numai condiția în care programul caută și calculează (IA),
cu paza lui. Regulile de aprobare se aplică după aceea, în `raport_proba_finala.py`. Nu citește răspunsurile corecte.

Din folderul repo-ului:
  python scripts/proba_finala.py            următorul model (120 de achiziții), apoi se oprește
  python scripts/proba_finala.py --stare    doar arată ce s-a făcut
Dacă se întrerupe, aceeași comandă continuă de unde a rămas. Scriptul nu șterge nimic.
"""
import argparse, json, sys, time, urllib.request
import protectii as p

MODELE = ["gemma-4-12b-it", "qwen3.5-9b"]
AMPRENTA_COD = "8c5b9f5481aa"  # a celor patru scripturi, împreună cu setul de reglaj: aceeași ca la explorare
OUT = p.AICI / "rezultate" / "proba_finala"


def cale(m): return OUT / f"{m}_IA_nou.jsonl"
def cale_prima(m): return OUT / f"{m}_IA_nou_prima.txt"


def cu_jurnal(cerere, fisier):
    """Aceeași cerere, neschimbată; răspunsurile goale, tăiate sau cu gândire se păstrează întregi, ca să se poată afla cauza."""
    def f(cale_, corp=None, **k):
        r = cerere(cale_, corp, **k)
        try:
            c = r["choices"][0]; m = c["message"]; g = ((r.get("usage") or {}).get("completion_tokens_details") or {}).get("reasoning_tokens") or 0
            if g or c.get("finish_reason") == "length" or not (m.get("content") or m.get("tool_calls")): p.adauga(fisier, {"ora": time.strftime("%Y-%m-%d %H:%M:%S"), "raspuns": r})
        except Exception: pass  # noqa: BLE001 - jurnalul nu are voie să oprească rularea
        return r
    return f


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(); a.add_argument("--stare", action="store_true"); a = a.parse_args(argv)
    ids = json.loads((p.AICI / "data" / "nou_selectie.json").read_text(encoding="utf-8"))
    if len(set(ids)) != 120 or len(ids) != 120: print("OPRIT: selecția nu are 120 de achiziții diferite."); return
    if p.amprenta("reglaj") != AMPRENTA_COD: print(f"OPRIT: programul nu mai este cel de la explorare ({p.amprenta('reglaj')}). Trimite captura asta."); return
    am = p.amprenta("nou"); OUT.mkdir(parents=True, exist_ok=True)
    facute = lambda m: {r["id"] for r in p.citeste(cale(m))} & set(ids)
    ramase = [m for m in MODELE if len(facute(m)) < len(ids)]
    if a.stare or not ramase:
        for m in MODELE: print(f"  {m:<20} {len(facute(m))}/{len(ids)}")
        print("Toate rulările sunt gata." if not ramase else f"Mai sunt {len(ramase)} modele."); return
    vechi = {r["amprenta"] for m in MODELE for r in p.citeste(cale(m))} - {am}
    if vechi: print(f"OPRIT: sunt rezultate făcute cu alte fișiere ({', '.join(sorted(vechi))}). Nu le amestec. Trimite captura asta."); return
    with urllib.request.urlopen(p.v0.ADRESA.replace("/v1", "/api/v1") + "/models", timeout=30) as r: info = {m["key"]: m for m in json.loads(r.read().decode("utf-8"))["models"]}
    lipsa = [m for m in ramase if m not in info]
    if lipsa: print("OPRIT: modele care nu sunt instalate: " + ", ".join(lipsa)); return
    (OUT / f"mediu_{time.strftime('%Y%m%d_%H%M%S')}.json").write_text(json.dumps({"amprenta": am, "mesaj_sistem": p.SISTEM, "achizitii": ids, "temperatura": 0.2, "pasi": [p.PASI, p.PASI_REVENIRE], "mediu": p.v0.mediu()}, ensure_ascii=False, indent=1), encoding="utf-8")
    m = ramase[0]; original = p.v0.cerere; p.v0.cerere = cu_jurnal(original, OUT / f"{m}_raspunsuri_neobisnuite.txt")
    try: ruleaza_model(m, ids, am, info, facute, ramase)
    finally: p.v0.cerere = original


def ruleaza_model(m, ids, am, info, facute, ramase):
    gata = facute(m); are = bool((info[m].get("capabilities") or {}).get("reasoning")); la_rand = erori = 0
    print(f"\n=== {m}, proba finală === ({len(gata)} din {len(ids)} deja făcute)", flush=True)
    for i, id_ in enumerate(ids, 1):
        if id_ in gata: continue
        inceput = next((x for x in p.citeste(cale_prima(m)) if x["rez"]["id"] == id_ and x["amprenta"] == am), None)
        try: r = {**p.ruleaza(m, are, p.AICI / "data" / "nou" / id_, "IA", prima=inceput, salveaza=lambda x: p.adauga(cale_prima(m), {**x, "amprenta": am})), "amprenta": am, "set": "nou"}
        except Exception as e:  # noqa: BLE001
            det = e.read().decode("utf-8", "replace")[:300] if hasattr(e, "read") else ""; erori += 1
            print(f"  {id_}: eroare, nu se salvează și se reia data viitoare: {e} {det}", flush=True)
            if erori == 3: print("  OPRIT: trei erori. Trimite captura asta."); return
            continue
        p.adauga(cale(m), r); rev = r["revenire"] or {}
        print(f"  {i:>3}/{len(ids)} {id_}: {r['cu_paza']['verdict'] or '-'}{' (respins o dată)' if rev else ''} | {r['prima']['durata_s'] + rev.get('durata_s', 0):.0f} s", flush=True)
        g = r["prima"]["tokeni_gandire"] + rev.get("tokeni_gandire", 0); la_rand = la_rand + 1 if g else 0
        if g: print(f"       atenție: a apărut gândire ({g} tokeni), deși a fost oprită din cerere; e marcată în fișier", flush=True)
        if la_rand == 3: print("  OPRIT: gândire la trei achiziții la rând. Trimite captura asta."); return
    if len(facute(m)) < len(ids): print("Rularea nu e completă. Aceeași comandă o continuă."); return
    print("\nGata cu acest model. " + (f"Urmează {ramase[1]}, cu aceeași comandă." if len(ramase) > 1 else "Toate rulările sunt făcute."))


if __name__ == "__main__": main()
