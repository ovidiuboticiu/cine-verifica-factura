import contextlib, io, json, re, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import paza_produs as pp, proba_finala as pf, protectii as p, raport_proba_finala as r


class Proba(unittest.TestCase):
    def ruleaza(self, out, functie, argv=()):
        raspuns = mock.MagicMock(); raspuns.__enter__.return_value.read.return_value = json.dumps({"models": [{"key": m} for m in pf.MODELE]}).encode()
        s = io.StringIO()
        with mock.patch.object(pf, "OUT", Path(out)), mock.patch.object(p, "ruleaza", functie), mock.patch.object(p.v0, "mediu", lambda: {}), mock.patch("urllib.request.urlopen", return_value=raspuns), contextlib.redirect_stdout(s): pf.main(list(argv))
        return s.getvalue()

    def test_ordinea_reluarea_si_conditia(self):
        apeluri = []
        def fals(m, are, folder, pornire, prima=None, salveaza=None):
            apeluri.append((m, folder.name, pornire))
            if len(apeluri) == 5: raise ValueError("cădere simulată")
            return {"model": m, "id": folder.name, "cu_paza": {"verdict": "in_regula"}, "verificari": [], "revenire": None, "prima": {"durata_s": 1, "tokeni_gandire": 0}}
        with tempfile.TemporaryDirectory() as d:
            self.assertIn("nu e completă", self.ruleaza(d, fals)); self.assertEqual({a[0] for a in apeluri}, {"gemma-4-12b-it"}); self.assertEqual({a[2] for a in apeluri}, {"IA"})
            self.assertIn("Urmează qwen3.5-9b", self.ruleaza(d, fals)); self.assertEqual(len(apeluri), 121)
            self.assertIn("Toate rulările sunt făcute", self.ruleaza(d, fals)); self.assertEqual(len(apeluri), 241)
            self.assertIn("120/120", self.ruleaza(d, fals)); self.assertEqual(len(apeluri), 241)

    def test_se_opreste_daca_programul_s_a_schimbat(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(p, "amprenta", lambda s="reglaj": "alta"): self.assertIn("OPRIT", self.ruleaza(d, None))


    def test_jurnalul_nu_schimba_raspunsul(self):
        gol = {"choices": [{"finish_reason": "length", "message": {"content": ""}}]}; bun = {"choices": [{"finish_reason": "stop", "message": {"content": "da"}}]}
        with tempfile.TemporaryDirectory() as d:
            c = Path(d) / "j.txt"
            for r_ in (gol, bun, {"altceva": 1}): self.assertIs(pf.cu_jurnal(lambda *a, **k: r_, c)("/x", {}, timeout=1), r_)
            self.assertEqual(len(p.citeste(c)), 1)


class Reguli(unittest.TestCase):
    def test_decizia(self):
        for v, nep, prod, asteptat in [(["in_regula"], [], [], "aprobat"), (["in_regula"], ["pret"], [], "om"), (["in_regula"], [], ["x"], "om"), (["contradictie"], [], [], "om"), (["nepotriviri"], [], [], "oprit"),
                                       (["in_regula", "nepotriviri"], [], [], "om"), (["in_regula", "in_regula"], [], [], "aprobat"), (["nepotriviri", "nesigur"], ["pret"], [], "om"), ([None], [], [], "om"), (["nesigur"], [], [], "om")]:
            self.assertEqual(r.decizie(v, nep, prod), asteptat, (v, nep, prod))

    def test_pragurile(self):
        self.assertEqual(r.incadrare(2, 30, [(0, 21), (4, 40)]), "reușită"); self.assertTrue(r.incadrare(3, 44, [(0, 5)]).startswith("nereușită"))
        self.assertTrue(r.incadrare(0, 29, [(0, 21)]).startswith("nereușită")); self.assertTrue(r.incadrare(0, 30, [(0, 21), (2, 25)]).startswith("nereușită")); self.assertTrue(r.incadrare(1, 10, [(3, 40), (5, 9)]).startswith("reușită"))

    def test_are_rost(self):
        self.assertIn("are rost", r.are_rost(31, 44, [(0, 20)])); self.assertIn("nu are rost", r.are_rost(28, 44, [(0, 20)])); self.assertIn("are rost", r.are_rost(28, 44, [(3, 20)]))


class Produs(unittest.TestCase):
    def test_lista_cunoaste_toate_produsele(self):
        """Fiecare cod facturat e în listă, iar fiecare denumire din listă duce la produsul ei și la niciun altul din setul nou."""
        nou = {x["cod"] for d in (r.A / "data" / "nou").glob("A*") for x in pp.citeste_factura(d / "factura.xml")["randuri"]} - {"TRANSP"}
        randuri = [[x.strip() for x in l.strip().strip("|").split("|")] for l in (r.A / "note" / "lista_produse.md").read_text(encoding="utf-8").splitlines() if re.match(r"\| [A-Z]{2}-", l)]
        self.assertEqual(nou - {x[0] for x in randuri}, set()); self.assertEqual(nou - set(pp.LISTA), set()); coduri = {x[0] for x in randuri}
        for cod, den, ciorna, autor, _ in randuri:
            for t in [den, *ciorna.split(", "), *([] if autor == "–" else [autor])]:
                for f in (t, f"10 bucăți {t} și 20 de saci"): self.assertEqual(pp.gaseste(pp.norm(f)) & coduri, set() if t == "sac de ciment" else {cod}, f)

    def test_cantitatea_nu_e_masura(self):
        for t, cod, bun in [("OSB de 18, 12 bucăți", "OS-12-25", 0), ("OSB de 18 12 bucăți", "OS-12-25", 0), ("12 plăci OSB de 18", "OS-18-25", 1), ("adeziv de gresie și chit gri", "GS-GRI-66", 0), ("20 mp de gresie gri", "GS-GRI-66", 1), ("dibluri de polistiren de 10", "DI-10-50", 0),
                            ("fir roșu, albastru și galben-verde de 2,5", "FY-25-AL", 1), ("chit gri", "CE-33-GR", 0), ("ciment, 40 de saci", "CI-42-40", 0), ("colțar de aluminiu", "CT-INT-ST", 0), ("țeavă de 20", "TE-PX-20", 0), ("folie de parchet", "PS-8-STJ", 0), ("becurile alea reci", "BE-REC-12", 1)]:
            self.assertEqual(not pp.produse_neclare(self.C.format(t), [cod]), bool(bun), (t, cod))
        self.assertEqual(pp.produse_neclare(self.C.format("BCA de 10"), ["BC-24-60"]), ["BC-24-60: clientul a cerut BC-10-60"])

    C = "[01.01.2026, 08:00] Mihai (Casa Renova): vreau {}\n[01.01.2026, 08:05] Furnizor SRL: Bună ziua! Avem.\n"
    def test_perechile(self):
        for t, cod, bun in [("10 saci glet de încărcare", "GL-INC-20", 1), ("10 saci glet de încărcare", "GL-FIN-20", 0), ("cinci amorsă la bidon de 10", "AM-PER-10", 1), ("cinci amorsă cu cuarț", "AM-PER-10", 0), ("30 vată bazaltică de 5", "VT-MIN-05", 1), ("30 vată bazaltică de 5", "VT-MIN-10", 0),
                            ("100 de metri cablu de prize, trei pe doi jumate", "CB-3x25", 1), ("100 de metri cablu de prize, trei pe doi jumate", "CB-3x15", 0), ("ceva", "SP-PU-750", 0)]:
            self.assertEqual(not pp.produse_neclare(self.C.format(t), [cod]), bool(bun), (t, cod))

    def test_inlocuirea(self):
        o = self.C.format("30 vată bazaltică de 5") + "[01.01.2026, 08:10] Furnizor SRL: Nu mai avem vata de 5 pe stoc. Vă pot da vata de 10. E bine?\n[01.01.2026, 08:15] Mihai (Casa Renova): {}\n"
        for raspuns, bun in [("da, e bine și de 10", 1), ("nu, mulțumesc, îl iau din altă parte", 0), ("nu e bine", 0), ("mă mai gândesc", 0)]: self.assertEqual(not pp.produse_neclare(o.format(raspuns), ["VT-MIN-10"]), bool(bun), raspuns)


if __name__ == "__main__": unittest.main()
