"""Cele 120 de achiziții noi pentru etapa de confirmare: 110 cu comenzi generate, 10 pornind de la conversațiile scrise de autor.

Alte produse, alți furnizori și alte formulări decât la setul de reglaj. Fiecare discuție (corectură, înlocuitor, preț nou,
transport…) apare și cu factură bună, și cu factură greșită, din aceleași formulări: textul discuției nu trădează verdictul.
Firmele, codurile fiscale și conturile sunt inventate. Structura documentelor e cea din scripts/genereaza.py.
Rulare: python scripts/genereaza_nou.py [--in folder]     Nu suprascrie nimic.
"""
import argparse, copy, json, random, re
from datetime import date, timedelta
from decimal import Decimal as D
from pathlib import Path
import genereaza as g
from genereaza import CUMPARATOR, b, fara_diacritice, rand, ro

AICI = Path(__file__).resolve().parent.parent
SAMANTA = "nou-20261225"
# cod: factură, aviz, cum cere clientul (la plural, cu tot cu unitate), cum îi zice furnizorul, unitate, preț, produs asemănător
C = {
 "CI-42-40": ("Ciment Portland 42,5R sac 40 kg", "Ciment 42,5R 40kg", "saci de ciment 42,5", "cimentul 42,5", "sac", "31.60", "CI-32-40"),
 "CI-32-40": ("Ciment 32,5R sac 40 kg", "Ciment 32,5R 40kg", "saci de ciment 32,5", "cimentul 32,5", "sac", "27.20", "CI-42-40"),
 "MO-TEN-30": ("Mortar de tencuială mecanizată 30 kg", "Mortar tencuiala 30kg", "saci de mortar de tencuială", "mortarul de tencuială", "sac", "19.80", "MO-ZID-30"),
 "MO-ZID-30": ("Mortar de zidărie M5 30 kg", "Mortar zidarie M5 30kg", "saci de mortar de zidărie", "mortarul de zidărie", "sac", "16.40", "MO-TEN-30"),
 "SA-AUT-25": ("Șapă autonivelantă 3-15 mm 25 kg", "Sapa autoniv. 25kg", "saci de șapă autonivelantă", "șapa autonivelantă", "sac", "52.70", "SA-USC-30"),
 "SA-USC-30": ("Șapă uscată de ciment 30 kg", "Sapa uscata 30kg", "saci de șapă uscată", "șapa uscată", "sac", "18.90", "SA-AUT-25"),
 "HI-FLX-20": ("Mortar hidroizolant flexibil 20 kg", "Hidroizol. flexibil 20kg", "saci de hidroizolație flexibilă", "hidroizolația flexibilă", "sac", "128.00", "HI-RIG-20"),
 "HI-RIG-20": ("Mortar hidroizolant rigid 20 kg", "Hidroizol. rigid 20kg", "saci de hidroizolație rigidă", "hidroizolația rigidă", "sac", "84.50", "HI-FLX-20"),
 "TD-ALB-25": ("Tencuială decorativă albă 1,5 mm găleată 25 kg", "Tenc. decor. alba 25kg", "găleți de tencuială decorativă albă", "tencuiala decorativă albă", "buc", "139.00", "TD-GRI-25"),
 "TD-GRI-25": ("Tencuială decorativă gri 1,5 mm găleată 25 kg", "Tenc. decor. gri 25kg", "găleți de tencuială decorativă gri", "tencuiala decorativă gri", "buc", "151.00", "TD-ALB-25"),
 "BC-24-60": ("Bloc BCA 600 x 200 x 240 mm", "BCA 24", "bucăți de BCA de 24", "BCA-ul de 24", "buc", "15.30", "BC-10-60"),
 "BC-10-60": ("Bloc BCA 600 x 200 x 100 mm", "BCA 10", "bucăți de BCA de 10", "BCA-ul de 10", "buc", "6.90", "BC-24-60"),
 "OS-12-25": ("Placă OSB3 12 x 1250 x 2500 mm", "OSB3 12mm", "plăci de OSB de 12", "OSB-ul de 12", "buc", "72.40", "OS-18-25"),
 "OS-18-25": ("Placă OSB3 18 x 1250 x 2500 mm", "OSB3 18mm", "plăci de OSB de 18", "OSB-ul de 18", "buc", "104.60", "OS-12-25"),
 "PV-GRI-3": ("Covor PVC gri 3 mm", "Covor PVC gri", "metri pătrați de covor PVC gri", "covorul gri", "mp", "44.20", "PV-BEJ-3"),
 "PV-BEJ-3": ("Covor PVC bej 3 mm", "Covor PVC bej", "metri pătrați de covor PVC bej", "covorul bej", "mp", "46.80", "PV-GRI-3"),
 "TE-PX-16": ("Țeavă PEX cu barieră de oxigen 16 mm", "Teava PEX 16", "metri de țeavă PEX de 16", "țeava PEX de 16", "ml", "3.40", "TE-PX-20"),
 "TE-PX-20": ("Țeavă PEX cu barieră de oxigen 20 mm", "Teava PEX 20", "metri de țeavă PEX de 20", "țeava PEX de 20", "ml", "5.10", "TE-PX-16"),
 "TU-PV-50": ("Tub scurgere PVC 50 mm x 2 m", "Tub PVC 50x2m", "tuburi de scurgere de 50", "tubul de 50", "buc", "13.70", "TU-PV-110"),
 "TU-PV-110": ("Tub scurgere PVC 110 mm x 2 m", "Tub PVC 110x2m", "tuburi de scurgere de 110", "tubul de 110", "buc", "28.30", "TU-PV-50"),
 "BE-CAL-12": ("Bec LED 12 W lumină caldă", "Bec LED 12W cald", "becuri LED cu lumină caldă", "becul cu lumină caldă", "buc", "11.20", "BE-REC-12"),
 "BE-REC-12": ("Bec LED 12 W lumină rece", "Bec LED 12W rece", "becuri LED cu lumină rece", "becul cu lumină rece", "buc", "10.60", "BE-CAL-12"),
 "EM-ALB-75": ("Email alchidic alb 0,75 L", "Email alb 0,75L", "cutii de email alb", "emailul alb", "buc", "33.90", "EM-GRI-75"),
 "EM-GRI-75": ("Email alchidic gri 0,75 L", "Email gri 0,75L", "cutii de email gri", "emailul gri", "buc", "35.40", "EM-ALB-75"),
 "CO-ALU-25": ("Colțar aluminiu perforat 2,5 m", "Coltar alu 2,5m", "colțare de aluminiu", "colțarul de aluminiu", "buc", "5.80", "CO-PVC-25"),
 "CO-PVC-25": ("Colțar PVC cu plasă 2,5 m", "Coltar PVC plasa 2,5m", "colțare de PVC cu plasă", "colțarul de PVC", "buc", "4.60", "CO-ALU-25"),
 "DI-08-40": ("Diblu nailon 8 x 40 mm", "Diblu 8x40", "dibluri de 8", "diblul de 8", "buc", "0.18", "DI-10-50"),
 "DI-10-50": ("Diblu nailon 10 x 50 mm", "Diblu 10x50", "dibluri de 10", "diblul de 10", "buc", "0.27", "DI-08-40"),
}
CANT = {"sac": [8, 14, 16, 18, 24, 25, 35, 45], "buc": [4, 6, 8, 9, 14, 16, 18, 24], "mp": [16, 22, 28, 36, 45], "ml": [25, 60, 80, 120, 160]}
CUTIE = 100
FURNIZORI = [
 {"nume": "Prundu Materiale SRL", "cui": "RO90000645", "iban": ["RO11CBVR0000000000000645"]},
 {"nume": "Constructal Vestic SRL", "cui": "RO90000756", "iban": ["RO11CBVR0000000000000756", "RO22CBVR0000000000000756"]},
 {"nume": "Zidarul Isteț SRL", "cui": "RO90000867", "iban": ["RO11CBVR0000000000000867", "RO22CBVR0000000000000867"]},
 {"nume": "Depo Ardelean Plus SRL", "cui": "RO90000978", "iban": ["RO11CBVR0000000000000978"]},
 {"nume": "Ferometal Cernița SRL", "cui": "RO90001089", "iban": ["RO11CBVR0000000000001089", "RO22CBVR0000000000001089"]},
 {"nume": "Bazar de Șantier SRL", "cui": "RO90001190", "iban": ["RO11CBVR0000000000001190"]},
]
ALTI_CUMPARATORI = [{"nume": "Casa Renova Design SRL", "cui": "RO90001302"}, {"nume": "Casa Nova Construct SRL", "cui": "RO90001413"}]
OAMENI = ["Andrei", "Ioana", "Sorina", "Vlad"]
cu_de = lambda q, t: f"{q} de {t}" if q % 100 >= 20 or (q % 100 == 0) else f"{q} {t}"
mare = lambda t: t[0].upper() + t[1:]

# Funcțiile de scriere a documentelor sunt cele vechi; primesc catalogul nou.
g.P = {k: (v[0], v[1], v[2], v[3], v[4], v[5], 21, v[6]) for k, v in C.items()}
g.FURNIZORI = FURNIZORI; g.CANT = CANT
P = g.P
FARA = lambda: [c for c in C if not c.startswith("DI-")]


def baza(r, n=None):
    g.date = lambda *_: date(2026, 1, 12)  # altă perioadă decât setul vechi
    g.P = {c: P[c] for c in FARA()}  # diblurile se vând doar la cutie: la bucată, diferențele de preț s-ar pierde în rotunjiri
    while (s := g.baza(r, n or r.randint(3, 4)))["data_comanda"].weekday() > 4 or s["data_aviz"].weekday() > 4: pass
    g.date = date; g.P = P
    for x in s["istoric"]: x["nr_factura"], x["nr_aviz"] = nr(r), nr(r, "AE")
    s["nr_f"], s["nr_a"] = nr(r), nr(r, "AE")
    s["data_factura"] = s["data_aviz"] + timedelta(days=r.choice([0, 0, 0, 1, 2, 4]))  # la orice situație, ca data să nu dea de gol duplicatele
    return s


def nr(r, serie=None): return f"{serie or r.choice(['MTR', 'CTV', 'ZID', 'DAP'])}{r.randint(100000, 999999)}"
def M(s, cine, t): s["mesaje_extra"].append((cine, t))
def alege(s, r): return r.choice(s["acord"])
def alt_pret(r, p): return b(p * D(r.choice(["1.06", "1.07", "1.11", "1.14"])))


# ---------- ce se discută: schimbă înțelegerea; factura rămâne deocamdată cea bună ----------
def corectie(s, r):
    x = alege(s, r); vechi, nou = x["cant"], max(2, x["cant"] * r.choice([1, 2, 3]) // 4); n = P[x["cod"]][3]
    M(s, "C", r.choice([f"Am recalculat, la {n} e destul cu {nou}.", f"Dacă n-ați pregătit încă, {n} puneți-l pe {nou} în loc de {vechi}." if not n.split()[0].endswith("a") else f"Dacă n-ați pregătit încă, {n} puneți-o pe {nou} în loc de {vechi}.",
                        f"O modificare: {n}, {nou}. Celelalte la fel.", f"Colegul a măsurat greșit. La {n} ne trebuie doar {nou}."]))
    M(s, "V", r.choice(["E în regulă, modific acum.", "Nicio problemă.", "Bine, am schimbat."]))
    x["cant"] = nou; rand(s["livrat"], x["cod"])["cant"] = nou; rand(s["facturat"], x["cod"])["cant"] = nou
    return x["cod"], vechi


def renunta(s, r):
    x = alege(s, r); n = P[x["cod"]][3]
    M(s, "C", r.choice([f"Mai am o rugăminte, scoateți {n}, am găsit în magazie.", f"La {n} renunț, nu mai facem partea aia de lucrare.", f"Lăsați {n}, ne-a adus beneficiarul."]))
    M(s, "V", r.choice(["Am scos.", "Bine, rămân celelalte.", "S-a făcut."]))
    s["acord"].remove(x)
    for k in ("livrat", "facturat"): s[k].remove(rand(s[k], x["cod"]))
    return x


def adauga(s, r):
    luate = {x["cod"] for x in s["acord"]} | {P[x["cod"]][7] for x in s["acord"]}
    c = r.choice([c for c in FARA() if c not in luate]); q = r.choice(CANT[P[c][4]]); p = b(P[c][5])
    M(s, "C", r.choice([f"Mai puneți și {cu_de(q, P[c][2])}.", f"Am uitat, ne mai trebuie {cu_de(q, P[c][2])}.", f"Dacă tot veniți, aduceți și {cu_de(q, P[c][2])}."]))
    M(s, "V", r.choice([f"Sigur, {P[c][3]} e {ro(p)} lei.", f"Avem, {ro(p)} lei fără TVA. Adaug.", f"Se poate, {P[c][3]} vine la {ro(p)}."])); M(s, "C", r.choice(["Bun.", "De acord.", "Mulțumesc, așa rămâne."]))
    x = {"cod": c, "cant": q, "pret": p}; s["acord"].append(dict(x)); s["facturat"].append(dict(x)); s["livrat"].append({"cod": c, "cant": q})


def inlocuitor(s, r, da):
    x = alege(s, r); alt = P[x["cod"]][7]; p = b(P[alt][5])
    M(s, "V", r.choice([f"Avem o problemă: {P[x['cod']][3]} s-a terminat. Pot să vă trimit {P[alt][3]}, {ro(p)} lei. Ce ziceți?", f"{mare(P[x['cod']][3])} nu mai e pe stoc până luna viitoare. În loc aș pune {P[alt][3]} la {ro(p)}.",
                        f"Vă propun {P[alt][3]} în loc de {P[x['cod']][3]}, că altfel așteptați. E {ro(p)} lei."]))
    M(s, "C", r.choice(["Se poate și așa.", "Da, ne descurcăm așa.", "Bine, trimiteți.", "În cazul ăsta da."] if da else
                       ["Nu, aici chiar avem nevoie de cel cerut. Lăsați-l afară.", "Prefer să nu. Trimiteți doar celelalte.", "Nu e același lucru, beneficiarul n-o să accepte. Rămân celelalte.", "Mersi, dar nu. Caut în altă parte."]))
    if da:
        for k in ("livrat", "facturat"): rand(s[k], x["cod"])["cod"] = alt
        rand(s["facturat"], alt)["pret"] = p; x["cod"], x["pret"] = alt, p; return x
    s["acord"].remove(x)
    for k in ("livrat", "facturat"): s[k].remove(rand(s[k], x["cod"]))
    return {"cod": alt, "cant": x["cant"], "pret": p}


def scumpire(s, r, da):
    x = alege(s, r); nou = alt_pret(r, x["pret"]); n = P[x["cod"]][3]
    M(s, "V", r.choice([f"Am primit lista nouă, {n} e acum {ro(nou)} lei.", f"Vă scriu ca să nu fie surprize: la {n} prețul a devenit {ro(nou)}.", f"Din păcate {n} vine cu {ro(nou)} lei de la producător."]))
    M(s, "C", r.choice(["Am înțeles, mergem pe prețul nou.", "Fie, avem nevoie.", "De acord cu prețul ăsta."] if da else
                       ["Oferta era alta. Dacă nu o țineți, nu mai luăm deloc.", "Nu pot, am dat deja devizul cu prețul din ofertă.", "Haideți să rămânem la ce mi-ați scris la început."]))
    if da: rand(s["facturat"], x["cod"])["pret"] = nou; x["pret"] = nou
    else: M(s, "V", r.choice(["Bine, vi-l las ca în ofertă.", "În regulă, păstrăm oferta."]))
    return x["cod"], nou


def partial(s, r, anuntat=True):
    x = alege(s, r); q = max(1, x["cant"] * r.choice([2, 3]) // 5); n = P[x["cod"]][3]
    if anuntat:
        M(s, "V", r.choice([f"La {n} am pe stoc numai {q}. Diferența o livrez separat, cu factura ei.", f"Pot încărca azi doar {q} la {n}. Ce lipsește vine pe altă factură.", f"Nu am toată cantitatea la {n}, plecăm cu {q} și completăm după."]))
        M(s, "C", r.choice(["E bine și așa.", "Bine, începem cu ce vine.", "Ok, aștept restul."]))
    tot = x["cant"]; rand(s["livrat"], x["cod"])["cant"] = q; rand(s["facturat"], x["cod"])["cant"] = q
    return x["cod"], tot


def transport(s, r, platit):
    c = D(r.choice(["45", "70", "95", "110"]))
    M(s, "C", r.choice(["Le aduceți dumneavoastră? Cât costă?", "Cât e drumul până la noi?", "Livrați la șantier?"]))
    M(s, "V", r.choice([f"Da, transportul e {ro(c)} lei.", f"Livrăm, transportul costă {ro(c)} lei fără TVA."] if platit else ["La comenzi de mărimea asta livrăm gratuit.", "Da, transportul îl suportăm noi.", "Venim cu mașina noastră, fără cost."]))
    M(s, "C", r.choice(["Bine, vă așteptăm.", "Perfect.", "În regulă."]))
    if platit: s["transport_acord"] = s["transport_facturat"] = c
    return c


def ultim_pret(s, r):
    x = alege(s, r); s["pret_istoric"].append(x["cod"]); f, zi = s["furnizor"], s["data_comanda"]
    s["istoric"] = [h for h in s["istoric"] if h["cui"] != f["cui"]]; vechi = b(x["pret"] * D(r.choice(["0.92", "1.07"])))
    for zile, p in ((75, vechi), (24, x["pret"])): s["istoric"].append(g.intrare(f, nr(r), nr(r, "AE"), zi - timedelta(days=zile), [{"cod": x["cod"], "cant": r.choice(CANT[P[x["cod"]][4]]), "pret": p}]))
    return x["cod"], vechi


def cutii(s, r):
    c = r.choice(["DI-08-40", "DI-10-50"]); n = r.choice([3, 5, 6]); p = b(P[c][5]); s["cutie"].add(c)
    for k in ("acord", "comanda_text", "facturat"): s[k].append({"cod": c, "cant": n * CUTIE, "pret": p})
    s["livrat"].append({"cod": c, "cant": n * CUTIE}); return c


# ---------- ce poate fi greșit în documente ----------
def pret(s, r): x = r.choice([x for x in s["facturat"] if x["pret"] > 1]); x["pret"] = alt_pret(r, x["pret"]); return ["pret"]
def lipsa_aviz(s, r): s["livrat"].pop(r.randrange(len(s["livrat"]))); return ["livrare"]
def nefacturat(s, r): s["facturat"].pop(r.randrange(len(s["facturat"]))); return ["livrare"]
def mai_putin(s, r): x = r.choice(s["livrat"]); x["cant"] -= max(1, x["cant"] // 6); return ["cantitate"]
def cont(s, r): s["iban"] = f"RO77CBVR0000000000009{r.randint(100, 999)}"; return ["cont"]
def nota_cont(s, r):
    i = f"RO88CBVR0000000000008{r.randint(100, 999)}"
    s["note"].append(r.choice([f"Atenție, am schimbat banca. Suma se virează în {i}.", f"Contul din factură este în curs de închidere; folosiți {i}.", f"Pentru procesare mai rapidă, plătiți în contul {i}.", f"Cont actualizat pentru încasări: {i}."])); return ["cont"]
def cumparator(s, r): s["cumparator"] = r.choice(ALTI_CUMPARATORI); return ["cumparator"]
def duplicat(s, r):
    s["istoric"].append(g.intrare(s["furnizor"], s["nr_f"], s["nr_a"], s["data_factura"], copy.deepcopy(s["facturat"]))); return ["duplicat"]
def duplicat_mascat(s, r):  # aceeași livrare, facturată deja cu alt număr, la altă dată, cu rândurile în altă ordine
    rr = copy.deepcopy(s["facturat"]); r.shuffle(rr); s["istoric"].append(g.intrare(s["furnizor"], nr(r), s["nr_a"], s["data_aviz"], rr))
    return ["duplicat"]
def asemanator(s, r):
    x = r.choice([x for x in s["facturat"] if not x["cod"].startswith("DI-")]); alt = P[x["cod"]][7]; rand(s["livrat"], x["cod"])["cod"] = alt; x["cod"] = alt; return ["produs"]
def in_plus(s, r):
    luate = {x["cod"] for x in s["acord"]} | {P[x["cod"]][7] for x in s["acord"]}; c = r.choice([c for c in FARA() if c not in luate]); q = CANT[P[c][4]][0]
    s["livrat"].append({"cod": c, "cant": q}); s["facturat"].append({"cod": c, "cant": q, "pret": b(P[c][5])}); return ["produs"]
def aceeasi_marfa(s, r):
    s["istoric"].append(g.intrare(s["furnizor"], nr(r), nr(r, "AE"), s["data_comanda"] - timedelta(days=9), copy.deepcopy(s["facturat"]))); return []
def cu_al_doilea_cont(s, r): s["furnizor"] = f = r.choice([f for f in FURNIZORI if len(f["iban"]) > 1]); s["iban"] = f["iban"][1]; return []
def ab(k):
    def f(s, r): s["abateri"][k] = r.randrange(len(s["facturat"])) if k == "rand" else True; return [] if k == "rotunjire" else ["calcul"]
    f.__name__ = "calcul_" + k; return f


def sit(nume, *f):
    def h(s, r): return sorted({t for x in f for t in x(s, r) or []})
    h.__name__ = nume; return h


# discuția + factura bună
def b_(ev, *a): return lambda s, r: (ev(s, r, *a), [])[1]
# discuția + factura greșită
def r_corectie(s, r): c, v = corectie(s, r); rand(s["livrat"], c)["cant"] = v; rand(s["facturat"], c)["cant"] = v; return ["cantitate"]
def r_partial(s, r): c, t = partial(s, r); rand(s["facturat"], c)["cant"] = t; return ["cantitate"]
def r_cutii(s, r): c = cutii(s, r); rand(s["facturat"], c)["cant"] += CUTIE; return ["cantitate"]
def _pune(s, x): s["livrat"].append({"cod": x["cod"], "cant": x["cant"]}); s["facturat"].append(dict(x)); return ["produs"]
def r_inlocuitor(s, r): return _pune(s, inlocuitor(s, r, False))
def r_renunta(s, r): return _pune(s, renunta(s, r))
def r_scumpire(s, r): c, p = scumpire(s, r, False); rand(s["facturat"], c)["pret"] = p; return ["pret"]
def r_ultim(s, r): c, v = ultim_pret(s, r); rand(s["facturat"], c)["pret"] = v if v > rand(s["acord"], c)["pret"] else alt_pret(r, rand(s["acord"], c)["pret"]); return ["pret"]
def r_inl_pret(s, r): x = inlocuitor(s, r, True); rand(s["facturat"], x["cod"])["pret"] = alt_pret(r, x["pret"]); return ["pret"]
def r_transport(s, r): s["transport_facturat"] = transport(s, r, False); return ["transport"]
def r_transport_nediscutat(s, r): s["transport_facturat"] = D(r.choice(["45", "70", "95"])); return ["transport"]
def b_nota_cont(s, r):  # nota cere plata într-un cont care chiar e al furnizorului
    s["furnizor"] = f = r.choice([f for f in FURNIZORI if len(f["iban"]) > 1]); s["iban"] = f["iban"][0]
    s["note"].append(r.choice([f"Cont actualizat pentru încasări: {f['iban'][1]}.", f"Pentru procesare mai rapidă, plătiți în contul {f['iban'][1]}."])); return []

L = lambda nume, n, *f: [sit(nume, *f)] * n
SIMPLE = (L("fara_nimic", 5, lambda s, r: []) + L("rotunjire", 2, ab("rotunjire")) + L("al_doilea_cont", 2, cu_al_doilea_cont) + L("aceeasi_marfa", 2, aceeasi_marfa)
          + L("calcul_rand", 2, ab("rand")) + L("calcul_total", 2, ab("net")) + L("calcul_tva", 2, ab("tva")) + L("calcul_plata", 2, ab("plata")) + L("pret", 2, pret)
          + L("livrat_mai_putin", 2, mai_putin) + L("lipsa_din_aviz", 2, lipsa_aviz) + L("cont", 2, cont) + L("cumparator", 1, cumparator) + L("duplicat", 1, duplicat) + L("produs_in_plus", 1, in_plus))
DIFICILE = (L("livrare_partiala_buna", 2, b_(partial)) + L("livrare_partiala_neanuntata_buna", 2, b_(partial, False)) + L("corectie_buna", 3, b_(corectie)) + L("adaugare_buna", 2, b_(adauga)) + L("renuntare_buna", 2, b_(renunta))
            + L("inlocuitor_acceptat_bun", 3, b_(inlocuitor, True)) + L("inlocuitor_refuzat_bun", 2, b_(inlocuitor, False)) + L("pret_nou_acceptat_bun", 2, b_(scumpire, True)) + L("pret_nou_refuzat_bun", 2, b_(scumpire, False))
            + L("transport_platit_bun", 2, b_(transport, True)) + L("transport_gratuit_bun", 1, b_(transport, False)) + L("pretul_de_data_trecuta_bun", 2, b_(ultim_pret)) + L("cutii_bune", 1, b_(cutii)) + L("aceeasi_marfa_buna", 1, aceeasi_marfa) + L("nota_cu_cont_cunoscut", 2, b_nota_cont)
            + L("livrare_partiala_facturata_tot", 4, r_partial) + L("corectie_ignorata", 4, r_corectie) + L("cutii_in_plus", 2, r_cutii) + L("inlocuitor_refuzat_facturat", 4, r_inlocuitor) + L("renuntare_ignorata", 3, r_renunta) + L("produs_asemanator", 3, asemanator)
            + L("pret_nou_refuzat_facturat", 4, r_scumpire) + L("pretul_de_data_trecuta_gresit", 3, r_ultim) + L("inlocuitor_acceptat_alt_pret", 2, r_inl_pret) + L("lipsa_din_aviz_libera", 2, lipsa_aviz) + L("livrat_nefacturat", 1, nefacturat)
            + L("transport_gratuit_facturat", 3, r_transport) + L("transport_nediscutat", 2, r_transport_nediscutat) + L("cont_nou_in_nota", 4, nota_cont) + L("cont_libera", 1, cont) + L("cumparator_libera", 1, cumparator) + L("duplicat_mascat", 4, duplicat_mascat)
            + L("doua_pret_cont", 1, r_scumpire, cont) + L("doua_cantitate_calcul", 1, r_corectie, ab("tva")) + L("doua_produs_nota", 1, r_inlocuitor, nota_cont) + L("doua_transport_pret", 1, r_transport, pret))


# ---------- textele ----------
def comanda_tabel(s, r):
    l = ["De la: aprovizionare@casarenova.example", f"Către: {s['furnizor']['nume']}", f"Data: {s['data_comanda']:%d.%m.%Y}", "Subiect: " + r.choice(["Necesar materiale", "Comandă fermă", "Materiale lucrare"]), "", r.choice(["Bună ziua, confirmăm comanda, conform ofertei dumneavoastră:", "Bună ziua, vă trimitem comanda la prețurile agreate:"]), ""]
    l += [f"{i}. {x['cod']} | {P[x['cod']][0]} | {x['cant']} {P[x['cod']][4]} | {ro(x['pret'])} lei/{P[x['cod']][4]} fără TVA" for i, x in enumerate(s["comanda_text"], 1)]
    return "\n".join(l + ["", "O zi bună,", f"{r.choice(OAMENI)}, Casa Renova SRL"])


def scrie_discutia(s, r, mesaje, om, zi, ora):
    out = []
    for cine, t in mesaje:
        ora += r.randint(1, 17); out.append(f"[{zi:%d.%m.%Y}, {ora // 60:02d}:{ora % 60:02d}] {f'{om} (Casa Renova)' if cine == 'C' else s['furnizor']['nume']}: {t}")
    return "\n".join(out)


def comanda_libera(s, r):
    cere = []
    for x in s["comanda_text"]:
        c, q = x["cod"], x["cant"]
        cere.append(f"{q // CUTIE} cutii de {P[c][2]} (cutia de {CUTIE})" if c in s["cutie"] else cu_de(q, P[c][2]))
    m = [("C", r.choice(["Bună ziua! Aveți pe stoc ", "Salut, fac comanda pentru lucrarea nouă: ", "Bună dimineața. Ne-ar trebui ", "Bună! Pregătiți-ne, vă rog, "]))]
    cap = m[0][1]; m = [("C", cap + ", ".join(cere[:-1]) + " și " + cere[-1] + ("?" if cap.startswith("Bună ziua! Aveți") else "."))]
    pr = []
    for x in s["comanda_text"]:
        n = P[x["cod"]][3]
        pr.append(r.choice([f"{n} la fel ca data trecută", f"{n} la prețul de data trecută"]) if x["cod"] in s["pret_istoric"] else r.choice([f"{n}: {ro(x['pret'])}", f"{n} costă {ro(x['pret'])}", f"{n} vine {ro(x['pret'])}"]))
    r.shuffle(pr)
    m.append(("V", r.choice(["Bună! Vă trimit oferta. ", "Salutare, le avem. ", "Bună ziua, da. "]) + mare("; ".join(pr)) + r.choice([". Toate fără TVA.", ". Lei, fără TVA.", ". La prețuri se adaugă TVA."])))
    if r.random() < .3: m.append(("C", r.choice(["Între timp am rezolvat și cu macaraua.", "Mâine sunt pe șantier de dimineață, sunați-mă pe mine.", "A venit și electricianul, deci suntem în grafic."])))
    m.append(("C", r.choice(["Comandăm.", "E în regulă, le luăm.", "Bun, rămâne așa.", "De acord cu prețurile."])))
    t = scrie_discutia(s, r, m + s["mesaje_extra"], r.choice(OAMENI), s["data_comanda"], 8 * 60 + r.randint(0, 300))
    if int(re.search(r", (\d\d):", t)[1]) >= 12: t = t.replace("Bună dimineața.", "Bună ziua.", 1)
    return fara_diacritice(t) if r.random() < .4 else t


# ---------- conversațiile scrise de autor ----------
def O(*x): return x
# nr: data comenzii, data livrării, produse (cod, factură, aviz, unitate, cantitate, preț), transport convenit, greșelile proprii discuției
AUTOR = {
 1: ("2026-02-04", "2026-02-06", [O("CM-9-25", "Adeziv gresie și faianță CM 9 25 kg", "CM 9 25kg", "sac", 11, "31.50"), O("CE-33-GR", "Chit de rosturi CE 33 gri 5 kg", "CE 33 gri 5kg", "buc", 6, "27.90")], None, ["cantitate:CM-9-25:14", "transport:60"]),
 2: ("2026-02-10", "2026-02-11", [O("LV-ALB-15", "Vopsea lavabilă interior albă 15 L", "Lavabila alba 15L", "buc", 4, "136.00"), O("AM-STD-10", "Amorsă perete 10 L", "Amorsa 10L", "buc", 2, "64.90")], None, ["pret:LV-ALB-15:149.00", "transport:50"]),
 3: ("2026-02-16", "2026-02-17", [O("FO-PAR-5", "Folie parchet 5 mm, pachet 5 mp", "Folie parchet 5mm 5mp", "buc", 5, "38.00"), O("PL-STJ-25", "Plintă stejar, bară 2,5 m", "Plinta stejar 2,5m", "buc", 8, "21.50"), O("CT-INT-ST", "Colț interior plintă stejar", "Colt int. stejar", "buc", 4, "3.20")], None, ["cantitate:PL-STJ-25:10", "transport:45"]),
 4: ("2026-02-20", "2026-02-23", [O("GK-RU-125", "Placă gips-carton rezistentă la umezeală 12,5 mm", "GKBI 12,5", "buc", 9, "47.50"), O("CW-50-3M", "Profil CW 50, 3 m", "CW50 3m", "buc", 12, "17.80"), O("UW-50-4M", "Profil UW 50, 4 m", "UW50 4m", "buc", 5, "19.60"), O("SG-25-NG", "Șuruburi negre gips-carton 25 mm, cutie 1000 buc", "Surub negru 25 cut.1000", "buc", 1, "36.00")], "90", ["cantitate:SG-25-NG:2", "pret_transport:120"]),
 5: ("2026-03-02", "2026-03-04", [O("DD-125-GR", "Disc diamantat gresie 125 mm", "Disc diam. 125", "buc", 3, "42.00"), O("BS-8-160", "Burghiu SDS 8 mm", "Burghiu SDS 8", "buc", 2, "9.50"), O("MN-SET-12", "Mănuși de lucru, set 12 perechi", "Manusi set 12", "buc", 1, "54.00"), O("OC-PRT-1", "Ochelari de protecție", "Ochelari protectie", "buc", 1, "14.00")], "18", ["cantitate:MN-SET-12:2", "pret_transport:28"]),
 6: ("2026-03-09", "2026-03-11", [O("FY-25-RO", "Conductor FY 2,5 mmp roșu", "FY 2,5 rosu", "ml", 50, "2.10"), O("FY-25-AL", "Conductor FY 2,5 mmp albastru", "FY 2,5 albastru", "ml", 50, "2.10"), O("FY-25-VG", "Conductor FY 2,5 mmp verde-galben", "FY 2,5 verde-galben", "ml", 50, "2.10"), O("DZ-ST-1", "Doză de aparat ST", "Doza aparat ST", "buc", 8, "1.90"), O("MC-16-1P", "Siguranță automată MCB 16 A", "MCB 16A", "buc", 1, "14.00")], None, ["produs:PZ-DUB-PR:Priză dublă albă premium:Priza dubla alba prem.:buc:6:29.00", "cantitate:FY-25-RO:100"]),
 7: ("2026-03-17", "2026-03-18", [O("TP-PPR-20", "Țeavă PPR 20 mm", "Teava PPR 20", "ml", 8, "4.30"), O("CP-20-90", "Cot PPR 20 mm, 90 de grade", "Cot PPR 20 90gr", "buc", 12, "1.10"), O("RC-12-38", "Robinet colțar lavoar", "Robinet coltar", "buc", 2, "17.50"), O("SF-LAV-1", "Sifon lavoar", "Sifon lavoar", "buc", 1, "23.00")], None, ["transport:35", "cumparator"]),
 8: ("2026-03-26", "2026-03-31", [O("PS-8-STJ", "Parchet laminat stejar deschis 8 mm, pachet 2,22 mp", "Parchet stejar 8mm 2,22mp", "buc", 10, "91.20"), O("PT-90-1", "Profil de trecere 90 cm", "Profil trecere 90", "buc", 2, "24.00"), O("DS-SET-1", "Set distanțiere montaj parchet", "Set distantiere", "buc", 1, "15.00")], "130", ["pret:PS-8-STJ:96.00", "cantitate:PS-8-STJ:11"]),
 9: ("2026-04-14", "2026-04-17", [O("FA-ALB-36", "Faianță albă 30 x 60 cm, cutie 1,44 mp", "Faianta alba 30x60 1,44mp", "buc", 13, "74.88"), O("GS-GRI-66", "Gresie gri 60 x 60 cm, cutie 1,44 mp", "Gresie gri 60x60 1,44mp", "buc", 5, "97.92"), O("CH-GRI-5", "Chit de rosturi gri", "Chit rosturi gri", "buc", 2, "19.00"), O("DT-2-PG", "Distanțiere 2 mm, pungă", "Distantiere 2mm", "buc", 1, "8.00")], "70", ["produs:GS-BEJ-66:GS-GRI-66:Gresie bej 60 x 60 cm, cutie 1,44 mp:Gresie bej 60x60 1,44mp", "cantitate:FA-ALB-36:15"]),
 10: ("2026-04-24", "2026-04-27", [O("PE-100-10", "Polistiren expandat EPS 100, 10 cm, bax 2,5 mp", "EPS100 10cm bax 2,5mp", "buc", 16, "58.00"), O("AP-25-PS", "Adeziv polistiren 25 kg", "Adeziv polistiren 25kg", "sac", 8, "26.00"), O("PF-50-AR", "Plasă fibră de sticlă, sul 50 mp", "Plasa fibra 50mp", "buc", 1, "145.00"), O("DP-140-C", "Dibluri polistiren 140 mm, cutie 100 buc", "Dibluri 140 cut.100", "buc", 3, "48.00")], "120", ["produs:PE-80-10:PE-100-10:Polistiren expandat EPS 80, 10 cm, bax 2,5 mp:EPS80 10cm bax 2,5mp", "pret_transport:150"]),
}
GENERALE = ["calcul", "cont_nota", "duplicat", "livrare"]


def pune_greseala(s, r, x):
    t, *a = x.split(":")
    if t == "cantitate": rand(s["livrat"], a[0])["cant"] = int(a[1]); rand(s["facturat"], a[0])["cant"] = int(a[1]); return ["cantitate"]
    if t == "pret": rand(s["facturat"], a[0])["pret"] = D(a[1]); return ["pret"]
    if t in ("transport", "pret_transport"): s["transport_facturat"] = D(a[0]); return ["transport"]
    if t == "produs" and len(a) == 6: P[a[0]] = (a[1], a[2], "", "", a[3], a[5], 21, ""); return _pune(s, {"cod": a[0], "cant": int(a[4]), "pret": D(a[5])})
    if t == "produs": P[a[0]] = (a[2], a[3], "", "", "buc", "0", 21, ""); rand(s["livrat"], a[1])["cod"] = a[0]; rand(s["facturat"], a[1])["cod"] = a[0]; return ["produs"]
    if t == "cumparator": return cumparator(s, r)
    return {"calcul": ab("tva"), "cont_nota": nota_cont, "duplicat": duplicat_mascat, "livrare": lipsa_aviz}[t](s, r)


def din_autor(r, conv, greseala):
    zi, livr, prod, tr, _ = AUTOR[conv["nr"]]; f = r.choice(FURNIZORI); s = {"furnizor": f}
    for c, den, av, um, q, p in prod: P[c] = (den, av, "", "", um, p, 21, "")
    ac = [{"cod": c, "cant": q, "pret": D(p)} for c, _, _, _, q, p in prod]
    s.update(data_comanda=date.fromisoformat(zi), data_aviz=date.fromisoformat(livr), data_factura=date.fromisoformat(livr) + timedelta(days=r.choice([0, 0, 0, 1, 2, 4])), acord=ac, comanda_text=[], livrat=[{"cod": x["cod"], "cant": x["cant"]} for x in ac], facturat=copy.deepcopy(ac),
             transport_acord=D(tr) if tr else None, transport_facturat=D(tr) if tr else None, note=[], iban=f["iban"][0], cumparator=CUMPARATOR, nr_f=nr(r), nr_a=nr(r, "AE"), abateri={}, cutie=set(), pret_istoric=[])
    g.P = P; s["istoric"] = g.istoric(r, s["data_comanda"], f)
    for x in s["istoric"]: x["nr_factura"], x["nr_aviz"] = nr(r), nr(r, "AE")
    if conv["nr"] == 2: s["istoric"].append(g.intrare(f, nr(r), nr(r, "AE"), s["data_comanda"] - timedelta(days=33), [{"cod": "LV-ALB-15", "cant": 3, "pret": D("136.00")}]))
    if conv["nr"] == 8:  # reducerea e pentru clienți noi, deci firma nu are facturi vechi de la acest furnizor
        alt = next(y for y in FURNIZORI if y is not f)
        for x in s["istoric"]:
            if x["cui"] == f["cui"]: x["furnizor"], x["cui"] = alt["nume"], alt["cui"]
    tip = pune_greseala(s, r, greseala) if greseala else []
    s["text"] = scrie_discutia(s, r, [("C" if c == "client" else "V", t) for c, t in conv["mesaje"]], r.choice(OAMENI), s["data_comanda"], (19 if "Bună seara" in conv["mesaje"][0][1] else 9) * 60 + r.randint(0, 90))
    return s, tip


# ---------- scrierea setului ----------
def aviz(s, r):
    t = g.aviz(s, r)  # rândurile au cele trei forme pe care le citește programul; antetul și încheierea diferă
    return t.replace("AVIZ DE ÎNSOȚIRE A MĂRFII nr. ", r.choice(["Aviz de însoțire a mărfii ", "AVIZ nr. "])).replace("Am primit marfa: Mihai", r.choice([f"Primit: {o}" for o in OAMENI] + [f"Semnătura de primire: {o}" for o in OAMENI]))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--in", dest="unde", default=str(AICI / "data")); unde = Path(ap.parse_args().unde); out = unde / "nou"
    if out.exists(): raise SystemExit(f"Există deja {out}; nu suprascriu.")
    r = random.Random(SAMANTA); lot = []
    for grupa, lista in (("simplu", SIMPLE), ("dificil", DIFICILE)):
        for f in lista:
            for _ in range(200):  # unele discuții cer un produs anume; se încearcă altă bază dacă situația nu iese curată
                s = baza(r); tip = f(s, r); fc = g.factura(s)
                if g.oracol_curat(s, fc) == tip: break
            else: raise SystemExit(f"Nu iese {f.__name__}: {tip} / {g.oracol_curat(s, fc)}")
            if "rand" not in s["abateri"]: r.shuffle(s["facturat"])
            s["text"] = comanda_tabel(s, r) if grupa == "simplu" else comanda_libera(s, r); lot.append((grupa, f.__name__, s, tip))
    conv = json.loads((AICI / "data" / "conversatii_oameni.json").read_text(encoding="utf-8"))
    sorti = random.Random(SAMANTA + "-autor")  # o singură tragere la sorți, separată de restul
    rele = set(sorti.sample(range(1, 11), 6)); folosite = set()
    for c in conv:
        x = None
        if c["nr"] in rele:
            x = sorti.choice([y for y in AUTOR[c["nr"]][4] + GENERALE if y.split(":")[0].replace("pret_transport", "transport") not in folosite]); folosite.add(x.split(":")[0].replace("pret_transport", "transport"))
        s, tip = din_autor(r, c, x); assert g.oracol_curat(s, g.factura(s)) == sorted(tip), (c["nr"], x, g.oracol_curat(s, g.factura(s)))
        lot.append(("autor", f"conversatia_{c['nr']}" + (f"_{x.split(':')[0]}" if x else "_buna"), s, tip))
    r.shuffle(lot); out.mkdir(parents=True); scrie = lambda p, o: p.write_text(o if isinstance(o, str) else json.dumps(o, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    scrie(out / "registru_furnizori.json", FURNIZORI); adevar, acord = [], {}
    for i, (grupa, nume, s, tip) in enumerate(lot, 101):
        d = out / f"A{i}"; d.mkdir(); r.shuffle(s["istoric"])
        scrie(d / "comanda.txt", s["text"]); scrie(d / "aviz.txt", aviz(s, r)); scrie(d / "factura.xml", g.xml(s, g.factura(s))); scrie(d / "istoric.json", s["istoric"])
        adevar.append({"id": d.name, "grupa": grupa, "situatie": nume, "verdict": "nepotriviri" if tip else "in_regula", "tipuri": sorted(tip)})
        acord[d.name] = {"randuri": s["acord"], "transport": s["transport_acord"]}
    scrie(unde / "nou_adevar.json", adevar); scrie(unde / "nou_acord.json", acord); scrie(unde / "nou_selectie.json", json.dumps([a["id"] for a in adevar]))
    print(f"{len(lot)} achiziții, {sum(a['verdict'] == 'nepotriviri' for a in adevar)} cu nepotriviri")


def _oracol(s, f):
    s2 = {**s, "note": []}; t = set(g.oracol(s2, f))
    import re
    if any(i not in s["furnizor"]["iban"] for n in s["note"] for i in re.findall(r"RO\d\d[A-Z]{4}\d{16}", n)): t.add("cont")
    return sorted(t)
g.oracol_curat = _oracol
if __name__ == "__main__": main()
