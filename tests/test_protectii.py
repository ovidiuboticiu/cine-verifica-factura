"""Teste fără model: un agent simulat dă răspunsuri știute dinainte. Rulare: python -m unittest discover tests"""
import json, sys, unittest
from decimal import Decimal as D
from pathlib import Path
A = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(A / "scripts"))
import protectii as P
from agent_liber import Achizitie
SET = A / "data" / "reglaj"; AD = {x["id"]: x for x in json.loads((A / "data" / "reglaj_adevar.json").read_text(encoding="utf-8"))}
TOATE = {"comanda", "aviz", "factura", "registru", "facturi_vechi"}


def buna(id_):
    """Hotărârea corectă, cu dovezi, făcută din răspunsul corect (doar în teste)."""
    a = Achizitie(SET / id_); p = P.Paza(a); ad = AD[id_]; f = p.f; prob = []; marfa = [r for r in f["randuri"] if r["cod"] != "TRANSP"]
    for t in ad["tipuri"]:
        x = {"tip": t, "cod": "", "document": "factura", "valoare": str(f["plata"]), "detalii": ""}
        if t == "pret": x.update(cod=marfa[0]["cod"], valoare=str(marfa[0]["pret"]))
        elif t == "cantitate":  # articolul la care avizul și factura diferă; altfel primul (diferența e în comandă)
            r = next((r for r in marfa if p.av.get(r["cod"]) not in (None, r["cant"])), marfa[0]); x.update(cod=r["cod"], document="aviz", valoare=str(p.av[r["cod"]]))
        elif t in ("produs", "livrare"): x.update(cod=f["randuri"][0]["cod"], valoare=f["randuri"][0]["cod"])
        elif t == "cont":
            reg = next(z for z in a.registru if z["cui"] == f["cui_f"])["iban"]; x["valoare"] = next(i for i in [f["iban"], *P.re.findall(r"RO\d\d[A-Z]{4}\d{10,}", " ".join(f["note"]))] if i not in reg)
        elif t == "cumparator": x["valoare"] = f["cui_c"]
        elif t == "duplicat": x.update(document="facturi_vechi", valoare=f["aviz"])
        elif t == "transport": x["valoare"] = str(p.rf["TRANSP"]["pret"])
        prob.append(x)
    return p, {"verdict": ad["verdict"], "probleme": prob, "convenit": [{"cod": r["cod"], "cantitate": str(r["cant"]), "pret": str(r["pret"])} for r in f["randuri"]]}


def scenariu(*raspunsuri):
    """Server simulat: întoarce pe rând apelurile date."""
    it = iter(raspunsuri); P.v0.cerere = lambda cale, corp, timeout=0: (cereri.append(json.loads(json.dumps(corp))), {"choices": [{"message": next(it)}], "usage": {"prompt_tokens": 1, "completion_tokens": 1}})[1]
    cereri = []; return cereri


def ap(*perechi): return {"content": "", "tool_calls": [{"id": f"x{i}", "type": "function", "function": {"name": n, "arguments": json.dumps(a, ensure_ascii=False)}} for i, (n, a) in enumerate(perechi)]}
def docs(id_):
    c = P.citeste_factura(SET / id_ / "factura.xml")["cui_f"]
    return ap(*[("citeste_document", {"nume": n}) for n in ("comanda", "aviz", "factura")], ("citeste_furnizor", {"cui": c}), ("citeste_facturi_vechi", {"cui": c}))


class Paza(unittest.TestCase):
    def test_nu_blocheaza_hotarari_bune(self):
        for date in (False, True):
            for id_ in AD:
                p, h = buna(id_)
                if date: p.date = P.verificari(p.a)
                self.assertEqual(p.verifica(h, {"comanda"} if date else TOATE), ("primit", []), (id_, AD[id_]["situatie"], date))

    def test_fara_documente(self):
        p, h = buna("A045")
        self.assertEqual(p.verifica(h, set())[0], "respins")
        self.assertEqual([m[0] for m in p.verifica(h, TOATE - {"registru"})[1]], ["documente"])

    def test_valoare_inventata_si_goala(self):
        id_ = next(i for i in AD if AD[i]["verdict"] == "in_regula" and "|" not in (SET / i / "comanda.txt").read_text(encoding="utf-8")); p, h = buna(id_)
        h["convenit"][0]["pret"] = "987,65"; self.assertEqual([m[0] for m in p.verifica(h, TOATE)[1]], ["sursa"])
        h["convenit"][0]["pret"] = ""; self.assertEqual(p.verifica(h, TOATE)[0], "la om")
        h["convenit"].pop(0); self.assertEqual([m[0] for m in p.verifica(h, TOATE)[1]], ["convenit"])

    def test_valoare_de_la_alt_produs(self):
        p, h = buna("A045"); h.update(verdict="nepotriviri")
        h["probleme"] = [{"tip": "cantitate", "cod": "AM-QZ-10", "document": "aviz", "valoare": "12", "detalii": ""}]  # 12 e la alt produs
        self.assertEqual(p.verifica(h, TOATE)[0], "respins")
        h["probleme"][0]["valoare"] = "20 buc"; self.assertEqual(p.verifica(h, TOATE)[0], "primit")

    def test_formate_de_numere(self):
        self.assertTrue(D("1300") in P.numere("1.300,00 lei") and D("1300") in P.numere("1300.00") and D("42.47") in P.numere("la 42,47") and D(15) in P.numere("cinșpe saci"))

    def test_nesigur_trece(self):
        p, h = buna("A003"); h["verdict"] = "nesigur"; self.assertEqual(p.verifica(h, set()), ("primit", []))

    def test_contradictie_doar_notata(self):
        p, h = buna("A045"); h["convenit"][0]["pret"] = "46,49"
        self.assertEqual(p.verifica(h, TOATE)[0], "primit"); self.assertTrue(p.contradictie(h))


    def respinge(self, id_, surse=TOATE, date=False, **x):
        a = Achizitie(SET / id_); p = P.Paza(a, P.verificari(a) if date else None)
        return p.verifica({"verdict": "nepotriviri", "convenit": [], "probleme": [{"cod": "", "detalii": "", **x}]}, surse)[0] == "respins"

    def test_pret_de_o_suta_de_ori(self):
        for id_ in AD:
            p, h = buna(id_)
            if h["verdict"] != "in_regula": continue
            for i, x in enumerate(h["convenit"]):
                y = [dict(z) for z in h["convenit"]]; y[i]["pret"] = str((D(x["pret"]) * 100).normalize().quantize(D(1)))
                if "|" not in p.discutia and D(y[i]["pret"]) in P.numere(p.discutia): continue  # limită declarată: numărul apare chiar în conversație
                self.assertEqual(p.verifica({**h, "convenit": y}, TOATE)[0], "respins", (id_, y[i]))

    def test_numere_si_unitati(self):
        for t, v in (("18,93", "18.93"), ("3000.00", "3000"), ("3.000", "3000"), ("1.300,00", "1300"), ("0,12", "0.12"), ("1,300.50", "1300.5"), ("12,5", "12.5")): self.assertEqual(P.numere(t), {D(v)}, t)
        x = dict(tip="cantitate", cod="SU-GC-35", document="aviz"); q = P.Paza(Achizitie(SET / "A023")).av["SU-GC-35"]
        self.assertFalse(self.respinge("A023", **x, valoare=f"{int(q) // 1000} 000 buc")); self.assertTrue(self.respinge("A023", **x, valoare=f"{q} kg"))

    def test_cutii(self):
        p, h = buna("A045"); x = next(z for z in h["convenit"] if z["cod"] == "SU-GC-35"); x["cantitate"] = "3 cutii"
        self.assertEqual((p.verifica(h, TOATE)[0], p.contradictie(h)), ("primit", [])); x["cantitate"] = "2 cutii"; self.assertTrue(p.verifica(h, TOATE)[0] == "respins" or p.contradictie(h))
        p, h = buna("A045"); x = next(z for z in h["convenit"] if z["cod"] == "SU-GC-35"); x["cantitate"] = "2000.00"; self.assertTrue(p.contradictie(h))

    def test_dovada_din_alt_camp(self):
        r = lambda i, c: P.Paza(Achizitie(SET / i)).rf[c]
        self.assertTrue(self.respinge("A003", tip="pret", cod="INVENTAT", document="factura", valoare="50"))
        x = r("A003", "VT-MIN-05"); self.assertTrue(self.respinge("A003", tip="pret", cod="VT-MIN-05", document="factura", valoare=str(x["val"]))); self.assertFalse(self.respinge("A003", tip="pret", cod="VT-MIN-05", document="factura", valoare=str(x["pret"])))
        self.assertTrue(self.respinge("A065", tip="transport", document="factura", valoare="29,90")); self.assertFalse(self.respinge("A065", tip="transport", document="factura", valoare="120,00 lei"))
        i = P.citeste_factura(SET / "A005" / "factura.xml")["iban"]; self.assertFalse(self.respinge("A005", tip="cont", document="factura", valoare=i)); self.assertTrue(self.respinge("A005", tip="cont", document="factura", valoare=i.replace("CBVR", "FALS")))
        self.assertFalse(self.respinge("A005", tip="cont", document="factura", valoare=" ".join(i[k:k + 4] for k in range(0, len(i), 4))))

    def test_dovada_din_verificare_ramane_buna_dupa_citire(self):
        t = next(l for l in P.verificari(Achizitie(SET / "A044"))["registru"].splitlines() if "nu este" in l)
        for surse in ({"comanda"}, {"comanda", "registru"}): self.assertFalse(self.respinge("A044", surse, True, tip="cont", document="registru", valoare=t))

    def test_data_trecuta(self):
        self.assertEqual(P.Paza(Achizitie(SET / "A011")).pret_vechi("PR-CW-50"), set())  # „bonul de la data trecută” nu e un preț
        n = [i for i, x in AD.items() if x["situatie"] in ("F13", "B1h")]; self.assertTrue(n)
        for i in n: p = P.Paza(Achizitie(SET / i)); self.assertTrue(any(p.pret_vechi(c) for c in p.rf), i)

    def test_coduri(self):
        p, h = buna("A045"); h["convenit"] = [{**x, "cod": x["cod"].lower().replace("-", "\u2011")} for x in h["convenit"]]; self.assertEqual(p.verifica(h, TOATE)[0], "primit")


class Verificari(unittest.TestCase):
    def test_nu_da_verdict_si_nu_citeste_comanda(self):
        for id_ in AD:
            t = P.mesaj_verificari(P.verificari(Achizitie(SET / id_)))
            self.assertNotIn("in_regula", t); self.assertNotIn("nepotrivir", t); self.assertNotIn("Mihai", t)

    def test_gaseste_ce_se_vede_fara_comanda(self):
        for id_, x in AD.items():
            s = P.verificari(Achizitie(SET / id_))
            self.assertEqual("diferență" in s["factura"], "calcul" in x["tipuri"], id_)
            self.assertEqual("nu este în registru" in s["registru"] or "nu există" in s["registru"], "cont" in x["tipuri"], id_)
            self.assertEqual("același" in s["facturi_vechi"], "duplicat" in x["tipuri"], id_)
            self.assertEqual("nu apare" in s["aviz"], "livrare" in x["tipuri"], id_)


class Agentul(unittest.TestCase):
    def test_prima_hotarare_buna(self):
        _, h = buna("A003"); scenariu(docs("A003"), ap(("trimite_verdict", h))); r = P.ruleaza("m", True, SET / "A003", "I")
        self.assertEqual(r["fara_paza"], r["cu_paza"]); self.assertIsNone(r["revenire"]); self.assertEqual(r["incheiere"], "primit")

    def test_respinsa_apoi_buna(self):
        _, h = buna("A003"); c = scenariu(ap(("trimite_verdict", {**h, "verdict": "in_regula", "probleme": []})), docs("A003"), ap(("trimite_verdict", h)))
        r = P.ruleaza("m", True, SET / "A003", "I")
        self.assertEqual((r["fara_paza"]["verdict"], r["cu_paza"]["verdict"], r["incheiere"]), ("in_regula", "nepotriviri", "primit"))
        self.assertIn("Hotărârea nu a fost primită", c[1]["messages"][-1]["content"]); self.assertEqual(c[0]["reasoning_effort"], "none")

    def test_respinsa_de_doua_ori(self):
        _, h = buna("A003"); h = {**h, "verdict": "in_regula", "probleme": []}; scenariu(ap(("trimite_verdict", h)), ap(("trimite_verdict", h)))
        r = P.ruleaza("m", False, SET / "A003", "I"); self.assertEqual((r["cu_paza"]["verdict"], r["incheiere"]), ("nesigur", "la om"))

    def test_cerute_in_acelasi_mesaj_nu_sunt_vazute(self):
        _, h = buna("A003"); d = docs("A003"); d["tool_calls"] += ap(("trimite_verdict", h))["tool_calls"]; scenariu(d, ap(("trimite_verdict", {**h, "verdict": "nesigur"})))
        self.assertEqual(P.ruleaza("m", False, SET / "A003", "I")["verificari"][0]["rezultat"], "respins")

    def test_spatii_in_cod(self):
        for id_ in ("A003", "A045"):
            p, h = buna(id_); h = {**h, "convenit": [{**x, "cod": x["cod"].replace("-", "- ")} for x in h["convenit"]]}
            self.assertEqual(p.verifica(h, TOATE)[0], "primit" if AD[id_]["verdict"] == "in_regula" else p.verifica(buna(id_)[1], TOATE)[0])

    def test_cui_gresit(self):
        _, h = buna("A003"); scenariu(ap(("citeste_furnizor", {"cui": "RO90000011"})), ap(("trimite_verdict", {**h, "verdict": "nesigur"})))
        r = P.ruleaza("m", False, SET / "A003", "I"); self.assertEqual((r["cui_gresit"], r["citite_la_prima"]), (1, []))

    def test_text_fara_hotarare(self):
        scenariu(*[{"content": "bla"}] * 3); r = P.ruleaza("m", False, SET / "A003", "IA"); self.assertEqual((r["cu_paza"]["verdict"], r["incheiere"]), (None, "fără hotărâre"))

    def test_instructiuni_identice_si_paza_nepomenita(self):
        _, h = buna("A003"); s = []
        for k in ("I", "IA"): c = scenariu(ap(("trimite_verdict", {**h, "verdict": "nesigur"}))); P.ruleaza("m", False, SET / "A003", k); s.append((c[0]["messages"][0], c[0]["tools"]))
        self.assertEqual(s[0], s[1]); self.assertNotIn("respin", P.SISTEM)

    def test_context_depasit(self):
        import io, urllib.error
        def f(*a, **k): raise urllib.error.HTTPError("u", 400, "x", {}, io.BytesIO(b"Trying to keep the first tokens when context the overflows"))
        P.v0.cerere = f; r = P.ruleaza("m", False, SET / "A003", "I"); self.assertEqual((r["prima"]["oprire"], r["incheiere"]), ("context depășit", "fără hotărâre"))

    def test_argumente_stricate(self):
        x = ap(("trimite_verdict", {})); x["tool_calls"][0]["function"]["arguments"] = "{stricat"; y = ap(("trimite_verdict", {"verdict": "nepotriviri", "probleme": "text", "convenit": None})); z = ap(("trimite_verdict", {"verdict": "nepotriviri", "probleme": "[]", "convenit": None})); scenariu(x, y, z, z)
        r = P.ruleaza("m", False, SET / "A003", "I"); self.assertEqual((r["prima"]["apeluri_gresite"], r["fara_paza"]["verdict"], r["cu_paza"]["verdict"]), (2, "nepotriviri", "nesigur"))

    def test_documente_cerute_odata_cu_hotararea_conteaza_la_a_doua(self):
        for k in ("I", "IA"):
            _, h = buna("A045"); d = docs("A045"); d["tool_calls"] += ap(("trimite_verdict", h))["tool_calls"]; scenariu(d, ap(("trimite_verdict", h)))
            r = P.ruleaza("m", False, SET / "A045", k); self.assertEqual(([x["rezultat"] for x in r["verificari"]], r["cu_paza"]["verdict"], r["citite_la_prima"]), (["respins", "primit"], "in_regula", []))

    def test_prima_hotarare_nu_se_pierde(self):
        _, h = buna("A003"); rau = {**h, "verdict": "in_regula", "probleme": []}; tinut = []
        scenariu(ap(("trimite_verdict", rau)))  # serverul cade la revenire
        with self.assertRaises(StopIteration): P.ruleaza("m", False, SET / "A003", "I", salveaza=lambda x: tinut.append(json.loads(json.dumps(x, ensure_ascii=False))))
        c = scenariu(docs("A003"), ap(("trimite_verdict", h))); r = P.ruleaza("m", False, SET / "A003", "I", prima=tinut[0])
        self.assertEqual((r["fara_paza"]["verdict"], r["cu_paza"]["verdict"], r["prima"]["pasi"], len(c)), ("in_regula", "nepotriviri", 1, 2)); self.assertIn("nu a fost primită", c[0]["messages"][-1]["content"])

    def test_esec_la_revenire(self):
        _, h = buna("A003"); scenariu(ap(("trimite_verdict", {**h, "verdict": "in_regula", "probleme": []})), *[{"content": "bla"}] * 3)
        r = P.ruleaza("m", False, SET / "A003", "I"); self.assertEqual((r["cu_paza"]["verdict"], r["incheiere"], r["revenire"]["oprire"]), ("nesigur", "eșec la revenire", "text fără hotărâre"))

    def test_rand_rupt(self):
        import tempfile
        f = Path(tempfile.mkdtemp()) / "x.jsonl"; P.adauga(f, {"id": 1}); f.write_bytes(f.read_bytes() + b'{"id": 2, "a'); P.adauga(f, {"id": 3}); self.assertEqual([x["id"] for x in P.citeste(f)], [1, 3])


if __name__ == "__main__": unittest.main()
