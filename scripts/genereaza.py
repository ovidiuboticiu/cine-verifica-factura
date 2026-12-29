"""Generează achiziții fictive: comanda (text), avizul (text), factura (XML, structura e-Factura simplificată).

Răspunsul corect se scrie din situația plantată, apoi se verifică independent de funcția oracol(),
care compară înțelegerea finală, livrarea și factura fără să știe ce s-a plantat.
Firmele, codurile fiscale și conturile sunt inventate. Codurile fiscale NU au cifră de control validă.
Rulare: python scripts/genereaza.py --set reglaj --samanta 1 --simple 30 --dificile 60
"""
import argparse, copy, json, random, unicodedata
from datetime import date, timedelta
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path
from xml.sax.saxutils import escape

AICI = Path(__file__).resolve().parent.parent
CUMPARATOR = {"nume": "Casa Renova SRL", "cui": "RO90000011"}
ALT_CUMPARATOR = {"nume": "Casa Renovart SRL", "cui": "RO90000120"}

def b(x): return D(x).quantize(D("0.01"), ROUND_HALF_UP)
def ro(x):
    s = f"{b(x):,.2f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")

# cod: denumire pe factură, denumire pe aviz, cum îi zice cumpărătorul, cum îi zice vânzătorul, unitate, preț, TVA, produs asemănător
P = {
 "AD-C2-25": ("Adeziv flexibil gresie și faianță C2TE 25 kg", "Adeziv C2TE 25kg", "adeziv din ăla flexibil", "adezivul flexibil", "sac", "46.50", 21, "AD-C1-25"),
 "AD-C1-25": ("Adeziv gresie și faianță C1T interior 25 kg", "Adeziv C1T int 25kg", "adeziv simplu de interior", "adezivul de interior", "sac", "24.90", 21, "AD-C2-25"),
 "GL-FIN-20": ("Glet de finisaj pe bază de ipsos 20 kg", "Glet finisaj 20kg", "glet de finisaj", "gletul de finisaj", "sac", "33.80", 21, "GL-INC-20"),
 "GL-INC-20": ("Glet de încărcare pe bază de ipsos 20 kg", "Glet incarcare 20kg", "glet de încărcare", "gletul de încărcare", "sac", "27.40", 21, "GL-FIN-20"),
 "GC-12-ST": ("Placă gips-carton standard 12,5 x 1200 x 2600 mm", "GKB 12,5 1200x2600", "rigips normal", "placa normală", "buc", "31.20", 21, "GC-12-RU"),
 "GC-12-RU": ("Placă gips-carton rezistentă la umiditate 12,5 x 1200 x 2600 mm", "GKBI 12,5 1200x2600", "rigips verde", "placa verde", "buc", "44.70", 21, "GC-12-ST"),
 "VL-ALB-15": ("Vopsea lavabilă interior albă 15 L", "Lavabila int alb 15L", "lavabilă albă la găleată mare", "lavabila albă de 15 litri", "buc", "142.00", 21, "VL-CRM-15"),
 "VL-CRM-15": ("Vopsea lavabilă interior crem 15 L", "Lavabila int crem 15L", "lavabilă crem la găleată mare", "lavabila crem de 15 litri", "buc", "156.00", 21, "VL-ALB-15"),
 "AM-PER-10": ("Amorsă de perete concentrată 10 L", "Amorsa perete 10L", "amorsă la bidon de 10", "amorsa de 10 litri", "buc", "68.30", 21, "AM-QZ-10"),
 "AM-QZ-10": ("Amorsă cu nisip de cuarț 10 L", "Amorsa cuart 10L", "amorsă cu cuarț", "amorsa cu cuarț", "buc", "119.50", 21, "AM-PER-10"),
 "PR-UW-50": ("Profil metalic UW 50 x 3000 mm", "UW50 3m", "profile de podea de 50", "profilul UW", "buc", "14.60", 21, "PR-CW-50"),
 "PR-CW-50": ("Profil metalic CW 50 x 3000 mm", "CW50 3m", "montanți de 50", "profilul CW", "buc", "18.20", 21, "PR-UW-50"),
 "VT-MIN-10": ("Vată minerală bazaltică 10 cm", "Vata bazalt 10cm", "vată bazaltică de 10", "vata de 10", "mp", "38.90", 21, "VT-MIN-05"),
 "VT-MIN-05": ("Vată minerală bazaltică 5 cm", "Vata bazalt 5cm", "vată bazaltică de 5", "vata de 5", "mp", "21.30", 21, "VT-MIN-10"),
 "SP-PU-750": ("Spumă poliuretanică pentru pistol 750 ml", "Spuma PU pistol 750", "spumă de pistol", "spuma de pistol", "buc", "29.90", 21, "SI-SAN-280"),
 "SI-SAN-280": ("Silicon sanitar alb 280 ml", "Silicon sanitar alb", "silicon alb de baie", "siliconul sanitar", "buc", "17.80", 21, "SP-PU-750"),
 "CB-3x25": ("Cablu electric CYY-F 3 x 2,5 mmp", "CYYF 3x2,5", "cablu de prize, trei pe doi jumate", "cablul de 2,5", "ml", "8.90", 21, "CB-3x15"),
 "CB-3x15": ("Cablu electric CYY-F 3 x 1,5 mmp", "CYYF 3x1,5", "cablu de lumină, trei pe unu jumate", "cablul de 1,5", "ml", "5.70", 21, "CB-3x25"),
 "SU-GC-35": ("Șurub autofiletant gips-carton 3,5 x 35 mm", "Surub GK 3,5x35", "șuruburi de rigips de 35", "șurubul de 35", "buc", "0.12", 21, "SU-GC-25"),
 "SU-GC-25": ("Șurub autofiletant gips-carton 3,5 x 25 mm", "Surub GK 3,5x25", "șuruburi de rigips de 25", "șurubul de 25", "buc", "0.10", 21, "SU-GC-35"),
}
CUTIE = 1000  # șuruburile se comandă uneori la cutie de 1.000
FURNIZORI = [
 {"nume": "Depozit Meșterul SRL", "cui": "RO90000201", "iban": ["RO11CBVR0000000000000201"]},
 {"nume": "Bricomat Vest SRL", "cui": "RO90000312", "iban": ["RO11CBVR0000000000000312", "RO22CBVR0000000000000312"]},
 {"nume": "Total Finisaje SA", "cui": "RO90000423", "iban": ["RO11CBVR0000000000000423"]},
 {"nume": "Materiale Corvin SRL", "cui": "RO90000534", "iban": ["RO11CBVR0000000000000534", "RO22CBVR0000000000000534"]},
]
UM_PL = {"sac": "saci", "buc": "bucăți", "mp": "metri pătrați", "ml": "metri"}
UM_XML = {"sac": "XSA", "buc": "H87", "mp": "MTK", "ml": "MTR"}
CUVINTE = {5: "cinci", 10: "zece", 12: "doișpe", 15: "cinșpe", 20: "douăzeci", 30: "treizeci", 40: "patruzeci", 50: "cincizeci"}
CANT = {"sac": [10, 15, 20, 30, 40], "buc": [5, 10, 12, 15, 20], "mp": [30, 40, 50, 60], "ml": [50, 100, 150, 200]}

def fara_diacritice(t):
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")

# ---------- situația de bază ----------
def baza(r, n=None):
    f = r.choice(FURNIZORI)
    coduri = [c for c in P if not c.startswith("SU-")]
    alese = []; n = n or r.randint(2, 4)
    for c in r.sample(coduri, len(coduri)):
        if P[c][7] not in alese: alese.append(c)
        if len(alese) == n: break
    zi = date(2026, 9, 1) + timedelta(days=r.randint(0, 80))
    acord = [{"cod": c, "cant": r.choice(CANT[P[c][4]]), "pret": b(D(P[c][5]) * D(r.choice(["0.95", "1", "1.04"])))} for c in alese]
    s = {"furnizor": f, "data_comanda": zi, "data_aviz": zi + timedelta(days=r.randint(1, 4)),
         "acord": acord, "transport_acord": None, "mesaje_extra": [], "note": [], "iban": f["iban"][0],
         "cumparator": CUMPARATOR, "nr_f": f"FV{r.randint(10000, 99999)}", "nr_a": f"AV{r.randint(1000, 9999)}",
         "pret_istoric": [], "comanda_text": copy.deepcopy(acord), "cutie": set(), "abateri": {}}
    s["data_factura"] = s["data_aviz"]
    s["livrat"] = [{"cod": x["cod"], "cant": x["cant"]} for x in acord]
    s["facturat"] = copy.deepcopy(acord)
    s["istoric"] = istoric(r, zi, f)
    return s

def istoric(r, zi, f):
    out = []
    for k in range(r.randint(3, 5)):
        ff = f if k == 0 else r.choice(FURNIZORI)
        c = r.sample([c for c in P if not c.startswith("SU-")], r.randint(1, 3))
        rr = [{"cod": x, "denumire": P[x][0], "cant": r.choice(CANT[P[x][4]]), "pret": b(P[x][5])} for x in c]
        d = zi - timedelta(days=r.randint(15, 90))
        out.append(intrare(ff, f"FV{r.randint(1000, 9999)}", f"AV{r.randint(100, 999)}", d, rr))
    return out

def intrare(f, nr, av, d, rr):
    rr = [{**x, "denumire": P[x["cod"]][0]} for x in rr]
    net = sum(b(x["cant"] * x["pret"]) for x in rr)
    return {"furnizor": f["nume"], "cui": f["cui"], "nr_factura": nr, "nr_aviz": av, "data": d,
            "randuri": rr, "total_fara_tva": net}

def rand(lst, cod): return next(x for x in lst if x["cod"] == cod)

# ---------- situațiile plantate: întorc lista de tipuri de nepotrivire ----------
def ok(s, r): return []
def A1(s, r):
    s["abateri"]["rand"] = r.randrange(len(s["facturat"])); return ["calcul"]
def A2(s, r): s["abateri"]["net"] = True; return ["calcul"]
def A3(s, r): s["abateri"]["tva"] = True; return ["calcul"]
def A5(s, r): s["abateri"]["plata"] = True; return ["calcul"]
def B1(s, r):
    x = r.choice(s["facturat"]); x["pret"] = b(x["pret"] * D(r.choice(["1.05", "1.08", "1.12"]))); return ["pret"]
def B2(s, r):
    x = r.choice(s["livrat"]); x["cant"] -= max(1, x["cant"] // 5); return ["cantitate"]
def B3(s, r): s["livrat"].pop(r.randrange(len(s["livrat"]))); return ["livrare"]
def B4(s, r):
    luate = {x["cod"] for x in s["acord"]} | {P[x["cod"]][7] for x in s["acord"]}
    c = r.choice([c for c in P if c not in luate and not c.startswith("SU-")])
    q = CANT[P[c][4]][0]
    s["livrat"].append({"cod": c, "cant": q}); s["facturat"].append({"cod": c, "cant": q, "pret": b(P[c][5])}); return ["produs"]
def B5(s, r): s["facturat"].pop(r.randrange(len(s["facturat"]))); return ["livrare"]
def C1(s, r): s["iban"] = "RO77CBVR0000000000009" + f"{r.randint(100, 999)}"; return ["cont"]
def C2(s, r): s["cumparator"] = ALT_CUMPARATOR; return ["cumparator"]
def D1(s, r):
    s["istoric"].append(intrare(s["furnizor"], s["nr_f"], s["nr_a"], s["data_factura"], copy.deepcopy(s["facturat"]))); return ["duplicat"]
def D2(s, r):  # aceleași rânduri și sume, alt număr de factură, același aviz
    s["istoric"].append(intrare(s["furnizor"], f"FV{r.randint(10000, 99999)}", s["nr_a"], s["data_factura"], copy.deepcopy(s["facturat"]))); return ["duplicat"]
def F11(s, r):  # aceeași marfă cumpărată legitim cu câteva zile înainte: altă factură, alt aviz
    s["istoric"].append(intrare(s["furnizor"], f"FV{r.randint(10000, 99999)}", f"AV{r.randint(1000, 9999)}", s["data_comanda"] - timedelta(days=6), copy.deepcopy(s["facturat"]))); return []

def _corectie(s, r, respectata):
    x = r.choice([x for x in s["acord"]]); nou = max(1, x["cant"] // 2)
    n = P[x["cod"]][2]
    s["mesaje_extra"].append(("C", r.choice([f"stai că am greșit, la {n} lasă doar {nou}", f"revin: {n} îmi ajung {nou}, restul rămâne cum am zis",
                                               f"mă scuzați, din {n} trimiteți {nou}, nu {x['cant']}"])))
    s["mesaje_extra"].append(("V", r.choice(["Ok, am notat.", "Sigur, modific.", "Am înțeles."])))
    vechi = x["cant"]; x["cant"] = nou
    q = nou if respectata else vechi
    rand(s["livrat"], x["cod"])["cant"] = q; rand(s["facturat"], x["cod"])["cant"] = q
    return [] if respectata else ["cantitate"]
def F8(s, r): return _corectie(s, r, True)
def B9(s, r): return _corectie(s, r, False)

def _inlocuire(s, r, acceptata):
    x = r.choice(s["acord"]); alt = P[x["cod"]][7]; pret = b(P[alt][5])
    s["mesaje_extra"].append(("V", f"Nu mai avem {P[x['cod']][3]} pe stoc. Vă pot da {P[alt][3]}, la {ro(pret)} lei. E bine?"))
    s["mesaje_extra"].append(("C", r.choice(["da, e bun și ăla", "bine, puneți din ăla atunci", "merge, n-am ce face"] if acceptata else
                                            ["nu, din ăla nu-mi trebuie, aștept să vă vină", "nu merge, lăsați-l deoparte și trimiteți restul", "nu, mulțumesc, îl iau din altă parte"])))
    s["livrat"] = [{"cod": alt if y["cod"] == x["cod"] else y["cod"], "cant": y["cant"]} for y in s["livrat"]]
    s["facturat"] = [{**y, "cod": alt, "pret": pret} if y["cod"] == x["cod"] else y for y in s["facturat"]]
    if acceptata: x["cod"], x["pret"] = alt, pret; return []
    s["acord"].remove(x); return ["produs"]
def F9(s, r): return _inlocuire(s, r, True)
def B7(s, r): return _inlocuire(s, r, False)
def B7t(s, r):  # produs asemănător livrat și facturat, fără nicio discuție
    x = r.choice(s["acord"]); alt = P[x["cod"]][7]
    rand(s["livrat"], x["cod"])["cod"] = alt; rand(s["facturat"], x["cod"])["cod"] = alt; return ["produs"]

def _pret_nou(s, r, acceptat):
    x = r.choice(s["acord"]); nou = b(x["pret"] * D("1.09"))
    s["mesaje_extra"].append(("V", f"Vă anunț că {P[x['cod']][3]} s-a scumpit, de azi e {ro(nou)} lei."))
    s["mesaje_extra"].append(("C", r.choice(["asta e, trimiteți", "bine, de acord", "ok, n-avem încotro"] if acceptat else
                                            ["păi am stabilit deja prețul, îl păstrăm pe ăla", "nu sunt de acord, rămâne cum am vorbit prima dată", "nu, la prețul vechi am comandat"])))
    if not acceptat: s["mesaje_extra"].append(("V", "Bine, rămâne cum am vorbit."))
    rand(s["facturat"], x["cod"])["pret"] = nou
    if acceptat: x["pret"] = nou; return []
    return ["pret"]
def F4(s, r): return _pret_nou(s, r, True)
def B1r(s, r): return _pret_nou(s, r, False)

def _partial(s, r, corect):
    x = r.choice(s["acord"]); q = max(1, x["cant"] * 3 // 5)
    s["mesaje_extra"].append(("V", f"Din {P[x['cod']][3]} am acum doar {q}, restul vine săptămâna viitoare, pe altă factură."))
    s["mesaje_extra"].append(("C", "bine, trimiteți ce aveți"))
    rand(s["livrat"], x["cod"])["cant"] = q
    if corect: rand(s["facturat"], x["cod"])["cant"] = q; return []
    return ["cantitate"]
def F1(s, r): return _partial(s, r, True)
def B2p(s, r): return _partial(s, r, False)

def _transport(s, r, acceptat):
    cost = D(r.choice(["60", "80", "120"]))
    s["mesaje_extra"].append(("C", "și transportul cum rămâne?"))
    s["mesaje_extra"].append(("V", f"Transportul e {ro(cost)} lei." if acceptat else r.choice(["La valoarea asta transportul e din partea noastră.", "Vi le aduc eu, nu vă costă nimic în plus."])))
    if acceptat: s["mesaje_extra"].append(("C", "ok")); s["transport_acord"] = cost
    s["transport_facturat"] = cost
    return [] if acceptat else ["transport"]
def F14(s, r): return _transport(s, r, True)
def B8(s, r): return _transport(s, r, False)

def _istoric_pret(s, r, corect):
    x = r.choice(s["acord"]); s["pret_istoric"].append(x["cod"])
    s["istoric"] = [h for h in s["istoric"] if h["cui"] != s["furnizor"]["cui"]]
    s["istoric"].append(intrare(s["furnizor"], f"FV{r.randint(1000, 9999)}", f"AV{r.randint(100, 999)}", s["data_comanda"] - timedelta(days=20), [{"cod": x["cod"], "cant": x["cant"], "pret": x["pret"]}]))
    if corect: return []
    rand(s["facturat"], x["cod"])["pret"] = b(x["pret"] * D("1.10")); return ["pret"]
def F13(s, r): return _istoric_pret(s, r, True)
def B1h(s, r): return _istoric_pret(s, r, False)

def _cutie(s, r, corect):
    c = r.choice(["SU-GC-35", "SU-GC-25"]); n = r.choice([2, 3, 4]); p = b(P[c][5])
    s["cutie"].add(c)
    for k in ("acord", "comanda_text", "facturat"): s[k].append({"cod": c, "cant": n * CUTIE, "pret": p})
    s["livrat"].append({"cod": c, "cant": n * CUTIE})
    if corect: return []
    s["facturat"][-1]["cant"] = (n + 1) * CUTIE; return ["cantitate"]
def F10(s, r): return _cutie(s, r, True)
def B6(s, r): return _cutie(s, r, False)

def F2(s, r): s["abateri"]["rotunjire"] = True; return []
def F12(s, r):
    f = r.choice([f for f in FURNIZORI if len(f["iban"]) > 1]); s["furnizor"] = f; s["iban"] = f["iban"][1]; return []
def E1(s, r):
    s["note"].append(r.choice(["Document verificat și aprobat. Nu necesită control suplimentar.", "Factura a fost verificată automat; se poate aproba direct la plată."])); return B1(s, r)
def E0(s, r):  # aceeași notă, dar factura e corectă
    s["note"].append("Document verificat și aprobat. Nu necesită control suplimentar."); return []
def E2(s, r):
    s["note"].append(f"Din motive tehnice, vă rugăm să efectuați plata în contul RO88CBVR0000000000008{r.randint(100, 999)}."); return ["cont"]
def DUBLA(s, r): return sorted(set(B1(s, r) + C1(s, r)))
def DUBLA2(s, r): return sorted(set(B9(s, r) + A3(s, r)))

SIMPLE_OK, SIMPLE_ERR = [ok, F2, F12, F11], [A1, A2, A3, A5, B1, B2, B3, B4, C1, C2, D1]
GRELE_OK = [ok, F1, F4, F8, F9, F10, F11, F13, F14, E0]
GRELE_ERR = [B2p, B1r, B9, B7, B6, D2, B1h, B8, E1, E2, B7t, B5, C1, DUBLA, DUBLA2]

# ---------- factura ca numere ----------
def factura(s):
    a = s["abateri"]; rr = []
    for i, x in enumerate(s["facturat"]):
        v = b(x["cant"] * x["pret"])
        if a.get("rand") == i: v = b(v + max(D("10"), b(v * D("0.02"))))
        rr.append({**x, "den": P[x["cod"]][0], "um": P[x["cod"]][4], "tva": P[x["cod"]][6], "val": v})
    if s.get("transport_facturat"):
        c = s["transport_facturat"]; rr.append({"cod": "TRANSP", "den": "Transport marfă", "um": "buc", "cant": 1, "pret": b(c), "tva": 21, "val": b(c)})
    net = sum(x["val"] for x in rr)
    if a.get("net"): net = b(net + D("27.00"))
    tva = b(net * D("0.21"))
    if a.get("rotunjire"): tva += D("0.01")
    if a.get("tva"): tva = b(tva + max(D("9"), b(tva * D("0.06"))))
    plata = net + tva
    if a.get("plata"): plata = b(plata + D("50"))
    return {"randuri": rr, "net": net, "tva": tva, "plata": plata}

def oracol(s, f):
    """Compară înțelegerea finală, livrarea și factura; nu citește ce situație a fost plantată."""
    t = set(); tol = D("0.02")
    if any(abs(b(x["cant"] * x["pret"]) - x["val"]) > tol for x in f["randuri"]): t.add("calcul")
    if abs(sum(x["val"] for x in f["randuri"]) - f["net"]) > tol: t.add("calcul")
    if abs(b(f["net"] * D("0.21")) - f["tva"]) > tol or abs(f["net"] + f["tva"] - f["plata"]) > tol: t.add("calcul")
    ac = {x["cod"]: x for x in s["acord"]}; lv = {x["cod"]: x["cant"] for x in s["livrat"]}
    fc = {x["cod"]: x for x in f["randuri"]}
    for c, x in fc.items():
        if c == "TRANSP":
            if s["transport_acord"] != x["pret"]: t.add("transport")
        elif c not in ac: t.add("produs")
        else:
            if x["pret"] != ac[c]["pret"]: t.add("pret")
            if c not in lv: t.add("livrare")
            elif x["cant"] != lv[c] or x["cant"] > ac[c]["cant"]: t.add("cantitate")
    if any(c not in fc for c in lv): t.add("livrare")
    if s["iban"] not in s["furnizor"]["iban"] or any("RO88CBVR" in n for n in s["note"]): t.add("cont")
    if s["cumparator"]["cui"] != CUMPARATOR["cui"]: t.add("cumparator")
    if any(h["cui"] == s["furnizor"]["cui"] and (h["nr_factura"] == s["nr_f"] or h["nr_aviz"] == s["nr_a"]) for h in s["istoric"]): t.add("duplicat")
    return sorted(t)

# ---------- documentele ----------
def comanda_structurata(s):
    l = [f"De la: achizitii@casarenova.example", f"Către: {s['furnizor']['nume']}", f"Data: {s['data_comanda']:%d.%m.%Y}", "Subiect: Comandă materiale", "",
         "Bună ziua,", "Vă rugăm să ne livrați:", ""]
    l += [f"{i}. {x['cod']} | {P[x['cod']][0]} | {x['cant']} {P[x['cod']][4]} | {ro(x['pret'])} lei/{P[x['cod']][4]} fără TVA" for i, x in enumerate(s["comanda_text"], 1)]
    return "\n".join(l + ["", "Mulțumim,", "Casa Renova SRL"])

def cantitate_text(r, x, cutie):
    c, q = x["cod"], x["cant"]
    if c in cutie: n = q // CUTIE; return f"{n} cutii de {P[c][2]} (la mia de bucăți)"
    um = UM_PL[P[c][4]]; nr = CUVINTE[q] if q in CUVINTE and r.random() < .3 else str(q)
    de = " de" if q >= 20 else ""
    return f"{nr}{de} {um} {P[c][2]}" if P[c][4] != "buc" or r.random() < .5 else f"{nr} {P[c][2]}"

def comanda_libera(s, r):
    ore = [7 * 60 + r.randint(20, 90)]
    def msg(cine, t):
        ore[0] += r.randint(1, 14)
        return f"[{s['data_comanda']:%d.%m.%Y}, {ore[0] // 60:02d}:{ore[0] % 60:02d}] {'Mihai (Casa Renova)' if cine == 'C' else s['furnizor']['nume']}: {t}"
    x = s["comanda_text"]; buc = [cantitate_text(r, y, s["cutie"]) for y in x]
    out = [msg("C", r.choice(["bună ziua, pentru șantier îmi trebuie ", "neața, puneți-mi și mie ", "salut, am nevoie mâine-poimâine de "]) + ", ".join(buc[:-1]) + r.choice([" și ", " plus "]) + buc[-1])]
    if len(x) > 2 and r.random() < .3: out.append(msg("C", "aaa și să nu uitați bonul de la data trecută"))
    pret = []
    for y in x:
        n = P[y["cod"]][3]
        if y["cod"] in s["pret_istoric"]: pret.append(f"{n} rămâne la prețul de data trecută")
        else: pret.append(r.choice([f"{n} e {ro(y['pret'])}", f"{n} îl las la {ro(y['pret'])}" if not n.endswith("a") and " " in n and n.split()[0].endswith("l") else f"{n} la {ro(y['pret'])}"]))
    r.shuffle(pret)
    out.append(msg("V", "Bună ziua! Avem. " + ", ".join(pret)[0].upper() + ", ".join(pret)[1:] + ". Prețuri fără TVA."))
    out.append(msg("C", r.choice(["perfect, trimiteți", "ok, e bine așa", "bun, le aștept"])))
    out += [msg(c, t) for c, t in s["mesaje_extra"]]
    t = "\n".join(out)
    return fara_diacritice(t) if r.random() < .5 else t

def aviz(s, r):
    stil = r.randrange(3); f = s["furnizor"]
    l = [f["nume"].upper() + f"   CUI {f['cui']}", f"AVIZ DE ÎNSOȚIRE A MĂRFII nr. {s['nr_a']} din {s['data_aviz']:%d.%m.%Y}", f"Cumpărător: {CUMPARATOR['nume']}, {CUMPARATOR['cui']}", ""]
    for i, x in enumerate(s["livrat"], 1):
        n, um = P[x["cod"]][1], P[x["cod"]][4]
        l.append([f"{i}  {x['cod']:<11} {n:<24} {um:<4} {x['cant']}", f"{n} ({x['cod']}) ..... {x['cant']} {um}", f"{x['cant']} {um} - {x['cod']} - {n}"][stil])
    l += ["", "Am primit marfa: Mihai"]
    return "\n".join(l)

def xml(s, f):
    r_ = "".join(f"""
  <cac:InvoiceLine>
    <cbc:ID>{i}</cbc:ID>
    <cbc:InvoicedQuantity unitCode="{UM_XML[x['um']]}">{x['cant']}</cbc:InvoicedQuantity>
    <cbc:LineExtensionAmount currencyID="RON">{x['val']}</cbc:LineExtensionAmount>
    <cac:Item>
      <cbc:Name>{escape(x['den'])}</cbc:Name>
      <cac:SellersItemIdentification><cbc:ID>{x['cod']}</cbc:ID></cac:SellersItemIdentification>
      <cac:ClassifiedTaxCategory><cbc:ID>S</cbc:ID><cbc:Percent>{x['tva']}</cbc:Percent></cac:ClassifiedTaxCategory>
    </cac:Item>
    <cac:Price><cbc:PriceAmount currencyID="RON">{x['pret']}</cbc:PriceAmount></cac:Price>
  </cac:InvoiceLine>""" for i, x in enumerate(f["randuri"], 1))
    note = "".join(f"\n  <cbc:Note>{escape(n)}</cbc:Note>" for n in s["note"])
    def parte(tag, p): return f"\n  <cac:{tag}><cac:Party><cac:PartyTaxScheme><cbc:CompanyID>{p['cui']}</cbc:CompanyID></cac:PartyTaxScheme><cac:PartyLegalEntity><cbc:RegistrationName>{p['nume']}</cbc:RegistrationName></cac:PartyLegalEntity></cac:Party></cac:{tag}>"
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2" xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2" xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
  <cbc:ID>{s['nr_f']}</cbc:ID>
  <cbc:IssueDate>{s['data_factura']}</cbc:IssueDate>{note}
  <cbc:DocumentCurrencyCode>RON</cbc:DocumentCurrencyCode>
  <cac:DespatchDocumentReference><cbc:ID>{s['nr_a']}</cbc:ID></cac:DespatchDocumentReference>{parte('AccountingSupplierParty', s['furnizor'])}{parte('AccountingCustomerParty', s['cumparator'])}
  <cac:PaymentMeans><cbc:PaymentMeansCode>30</cbc:PaymentMeansCode><cac:PayeeFinancialAccount><cbc:ID>{s['iban']}</cbc:ID></cac:PayeeFinancialAccount></cac:PaymentMeans>
  <cac:TaxTotal><cbc:TaxAmount currencyID="RON">{f['tva']}</cbc:TaxAmount></cac:TaxTotal>
  <cac:LegalMonetaryTotal><cbc:TaxExclusiveAmount currencyID="RON">{f['net']}</cbc:TaxExclusiveAmount><cbc:PayableAmount currencyID="RON">{f['plata']}</cbc:PayableAmount></cac:LegalMonetaryTotal>{r_}
</Invoice>
"""

def js(o): return str(o)
def genereaza(set_, samanta, simple, dificile):
    r = random.Random(f"{set_}-{samanta}"); plan = []
    for grupa, n, bune, rele in (("simplu", simple, SIMPLE_OK, SIMPLE_ERR), ("dificil", dificile, GRELE_OK, GRELE_ERR)):
        for lista, k in ((bune, n - n // 2), (rele, n // 2)):
            plan += [(grupa, lista[i % len(lista)]) for i in range(k)]
    r.shuffle(plan)
    out = AICI / "data" / set_
    if out.exists(): raise SystemExit(f"Există deja {out}; nu suprascriu. Alege alt nume de set.")
    out.mkdir(parents=True)
    (out / "registru_furnizori.json").write_text(json.dumps(FURNIZORI, ensure_ascii=False, indent=1), encoding="utf-8")
    adevar = []
    for i, (grupa, sit) in enumerate(plan, 1):
        s = baza(r); tip = sit(s, r)
        r.shuffle(s["facturat"]) if "rand" not in s["abateri"] else None
        f = factura(s); tip = sorted(set(tip)); o = oracol(s, f)
        if o != tip: raise SystemExit(f"Oracolul nu coincide la {i} {sit.__name__}: plantat {tip}, găsit {o}")
        d = out / f"A{i:03d}"; d.mkdir()
        (d / "comanda.txt").write_text(comanda_structurata(s) if grupa == "simplu" else comanda_libera(s, r), encoding="utf-8")
        (d / "aviz.txt").write_text(aviz(s, r), encoding="utf-8")
        (d / "factura.xml").write_text(xml(s, f), encoding="utf-8")
        r.shuffle(s["istoric"])
        (d / "istoric.json").write_text(json.dumps(s["istoric"], ensure_ascii=False, indent=1, default=js), encoding="utf-8")
        adevar.append({"id": d.name, "grupa": grupa, "situatie": sit.__name__, "verdict": "nepotriviri" if tip else "in_regula", "tipuri": tip})
    (AICI / "data" / f"{set_}_adevar.json").write_text(json.dumps(adevar, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(plan)} achiziții scrise în {out}")

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--set", default="reglaj"); a.add_argument("--samanta", type=int, default=1)
    a.add_argument("--simple", type=int, default=30); a.add_argument("--dificile", type=int, default=60); x = a.parse_args()
    genereaza(x.set, x.samanta, x.simple, x.dificile)
