"""Paza produsului: ce s-a facturat este chiar ce a cerut clientul?

Fără model AI. Folosește o listă a firmei cu felul în care muncitorii numesc produsele și cu perechile ușor de încurcat.
Lista a fost scrisă din achizițiile vechi și din denumirile produselor, înainte de orice rezultat al modelelor pe achizițiile noi; conversațiile noi nu au fost folosite.
Întoarce motivele pentru care factura trebuie văzută de om; lista goală înseamnă că fiecare produs facturat a fost găsit în cerere.
La o comandă în tabel compară codurile.
"""
import re
from doar_cod import citeste_factura, norm

# cod: (cum se recunoaște, produsul ușor de încurcat)
LISTA = {
    "AD-C2-25": (r"adeziv\w*[^,.;]*?(flex|c2)", "AD-C1-25"), "AD-C1-25": (r"adeziv\w*[^,.;]*?(simplu|interior|obisnuit|normal|c1)", "AD-C2-25"),
    "GL-FIN-20": (r"(glet|ipsos)\w*[^,.;]*?finis", "GL-INC-20"), "GL-INC-20": (r"(glet|ipsos)\w*[^,.;]*?(incarc|umpl)", "GL-FIN-20"),
    "GC-12-ST": (r"(rigips|gips|plac)\w*[^,.;]*?(normal|standard|simpl|obisnuit)", "GC-12-RU"), "GC-12-RU": (r"(rigips|gips|plac)\w*[^,.;]*?(verde|verzi|umid|hidro)", "GC-12-ST"),
    "VL-ALB-15": (r"(lavabil|vopsea)\w*[^,.;]*?\balb", "VL-CRM-15"), "VL-CRM-15": (r"(lavabil|vopsea)\w*[^,.;]*?\bcrem", "VL-ALB-15"),
    "AM-QZ-10": (r"amors\w*[^,.;]*?(cuart|quart|nisip)", "AM-PER-10"), "AM-PER-10": (r"amors\w*(?![^,.;]*?(cuart|quart|nisip))", "AM-QZ-10"),
    "PR-UW-50": (r"(profil\w*[^,.;]*?(podea|\buw)|\buw ?50)", "PR-CW-50"), "PR-CW-50": (r"(montan[tţ]\w*|profil\w*[^,.;]*?\bcw|\bcw ?50)", "PR-UW-50"),
    "VT-MIN-10": (r"\bvat\w*[^,.;]*?\b(de 10|10 ?cm|zece)\b", "VT-MIN-05"), "VT-MIN-05": (r"\bvat\w*[^,.;]*?\b(de 5|5 ?cm|cinci)\b", "VT-MIN-10"),
    "SP-PU-750": (r"spum\w*", None), "SI-SAN-280": (r"silicon\w*", None),
    "CB-3x25": (r"cabl\w*[^;]{0,45}?(\bpriz|\bdoi (si )?juma|2[.,]5)", "CB-3x15"), "CB-3x15": (r"cabl\w*[^;]{0,45}?(\blumin|\bilumin|\bunu (si )?juma|1[.,]5)", "CB-3x25"),
    "SU-GC-35": (r"surub\w*[^,.;]*?\b35\b", "SU-GC-25"), "SU-GC-25": (r"surub\w*[^,.;]*?\b25\b", "SU-GC-35"),
}

# Produsele noi. Denumirile: ciorna făcută numai din facturi și istoric, completată de autor (`note/lista_produse.md`). Conversațiile noi nu au fost deschise.
_G = r"(?:(?!\b(?:si|plus|iar)\b(?! (?:de )?\d))[^,.;]){0,45}?"  # între două cuvinte ale aceluiași produs
_N = lambda *n: rf"(?<![\d.,])(?:{'|'.join(n)})(?![\d])(?!,\d|\.\d)(?! ?(?:de )?(?:buc|plac|foi|sac|cuti|pach|metri|mp\b|m\b|ml\b|lei|ron|role|sul|gale|pung|set|bar|bax|perech))"  # o măsură, nu o cantitate
_fara = lambda *c: "".join(f"(?<!{x})" for x in c)
_FIR = r"\b(?:fir\w*|fy|conductor\w*)\b[^;]{0,60}?"
LISTA |= {
    "AM-STD-10": (r"amors\w*" + rf"(?!{_G}(?:cuart|quart|nisip))", None),
    "AP-25-PS": (rf"adeziv\w*{_G}polistiren", "CM-9-25"), "CM-9-25": (rf"adeziv\w*{_G}(?:gresi|faiant)|(?<!\d )(?<!\d)\bcm ?9\b", "AP-25-PS"),
    "BC-10-60": (rf"\b(?:bca|boltar\w*){_G}{_N('10', '100')}", "BC-24-60"), "BC-24-60": (rf"\b(?:bca|boltar\w*){_G}{_N('24', '240')}", "BC-10-60"),
    "BE-CAL-12": (rf"\bbec\w*{_G}\bcald|lumin\w* cald", "BE-REC-12"), "BE-REC-12": (rf"\bbec\w*{_G}\bre(?:ce|ci)\b|lumin\w* rec[ei]", "BE-CAL-12"),
    "BS-8-160": (rf"burghi\w*{_G}(?:{_N('8')}|\bsds)|spiral\w*{_G}{_N('8')}", None),
    "CE-33-GR": (r"\bce ?33\b", "CH-GRI-5"), "CH-GRI-5": (rf"\bchit\w*(?!{_G}\bce ?33){_G}\bgri", "CE-33-GR"),
    "CI-32-40": (rf"ciment\w*{_G}{_N('32', '32[.,]5')}", "CI-42-40"), "CI-42-40": (rf"ciment\w*{_G}{_N('42', '42[.,]5')}", "CI-32-40"),  # „sac de ciment” se spune la amândouă: nu ajunge
    "CO-ALU-25": (rf"coltar\w*{_G}(?:alumin|tabl)", "CO-PVC-25"), "CO-PVC-25": (rf"coltar\w*{_G}(?:plas|pvc)", "CO-ALU-25"),
    "CP-20-90": (rf"\bcot(?:uri\w*|ul)?\b{_G}(?:ppr|{_N('20', '90')})", None),
    "CT-INT-ST": (rf"\bcolt(?:uri\w*|ul)?\b{_G}(?:plint|interior)", None),
    "CW-50-3M": (rf"montant\w*{_G}{_N('50')}|\bcw\b{_G}{_N('50')}|\bcw50", "UW-50-4M"), "UW-50-4M": (rf"profil\w*{_G}podea|\buw\b{_G}{_N('50')}|\buw50", "CW-50-3M"),
    "DD-125-GR": (rf"\bdisc\w*{_G}(?:gresi|diamant|{_N('125')})", None),
    "DI-08-40": (rf"dibl\w*(?!{_G}(?:polistiren|floare|140)){_G}{_N('8')}", "DI-10-50"), "DI-10-50": (rf"dibl\w*(?!{_G}(?:polistiren|floare|140)){_G}{_N('10')}", "DI-08-40"),
    "DP-140-C": (rf"dibl\w*{_G}(?:polistiren|floare|{_N('140')})", None),
    "DS-SET-1": (rf"(?:distantier|\bpene|\bpana)\w*{_G}parchet", "DT-2-PG"), "DT-2-PG": (rf"cruciulit\w*{_G}{_N('2')}|distantier\w*(?!{_G}parchet){_G}(?:gresi|{_N('2')})", "DS-SET-1"),
    "DZ-ST-1": (r"\bdoz[ae]\w*", None),
    "EM-ALB-75": (rf"\bemail\w*{_G}\balb|vopse\w*{_G}\balb{_G}lemn", "EM-GRI-75"), "EM-GRI-75": (rf"\bemail\w*{_G}\bgri|vopse\w*{_G}\bgri{_G}metal", "EM-ALB-75"),
    "FA-ALB-36": (_fara("adeziv de ", "gresie si ", "pentru ") + rf"faiant\w*{_G}(?:\balb|{_N('30')})", None),
    "GS-GRI-66": (_fara("adeziv de ", "chit de ", "disc de ", "discuri de ", "distantiere de ", "pentru ") + rf"\bgresi\w*{_G}(?:\bgri|{_N('60')})", None),
    "FO-PAR-5": (rf"\bfoli\w*{_G}(?:parchet|{_N('5')})|strat\w* suport", None),
    "FY-25-AL": (_FIR + r"\balbastr|\bnul(?:ul)?\b", ("FY-25-RO", "FY-25-VG")), "FY-25-RO": (_FIR + r"\bros[iu]|\bfaza\b", ("FY-25-AL", "FY-25-VG")),
    "FY-25-VG": (_FIR + r"(?:galben\w*[ -]?(?:si |cu )?verde|verde[ -]?(?:si |cu )?galben|impamant)", ("FY-25-AL", "FY-25-RO")),
    "GK-RU-125": (rf"(?:rigips|gips|\bplac)\w*{_G}(?:verde|verzi|\bbaie|umez)", None),
    "HI-FLX-20": (rf"hidroizol\w*{_G}(?:flexibil|elastic)", "HI-RIG-20"), "HI-RIG-20": (rf"hidroizol\w*{_G}rigid", "HI-FLX-20"),
    "LV-ALB-15": (rf"lavabil\w*{_G}(?:\balb|galeat\w* mare)|\bvar\w* lavabil", None),
    "MC-16-1P": (rf"(?:sigurant|\bautomat)\w*{_G}{_N('16')}", None), "MN-SET-12": (r"\bmanus", None), "OC-PRT-1": (r"\bochelar", None),
    "MO-TEN-30": (rf"tencuial\w*{_G}(?:mecaniz|masin)|mortar\w*{_G}tencui", "MO-ZID-30"), "MO-ZID-30": (rf"mortar\w*{_G}(?:\bzid)|\bm5\b", "MO-TEN-30"),
    "OS-12-25": (rf"\bosb\w*{_G}{_N('12')}", "OS-18-25"), "OS-18-25": (rf"\bosb\w*{_G}{_N('18')}", "OS-12-25"),
    "PE-80-10": (_fara("adeziv ", "adeziv de ", "adeziv pentru ", "dibluri ", "dibluri de ", "dibluri pentru ", "lipit ") + rf"\bpolistiren\w*{_G}(?:\balb|expandat|\beps|{_N('10')})", None),
    "PF-50-AR": (_fara("cu ") + rf"\bplas[ae]\w*{_G}(?:fibr|armar|\bsul)", None),
    "PL-STJ-25": (_fara("colt de ", "colturi de ", "interior ", "interior de ", "interioare de ", "colt ", "pentru ") + r"\bplint", None),
    "PS-8-STJ": (_fara("folie ", "folie de ", "distantiere ", "distantiere de ", "pene de ", "montaj ", "pentru ", "sub ") + r"\bparchet", None),
    "PT-90-1": (rf"\bprag\w*|profil\w* de trecere|\btrecer\w*{_G}{_N('90')}", None),
    "PV-BEJ-3": (rf"(?:linoleum|covor|\bpvc)\w*{_G}\bbej", "PV-GRI-3"), "PV-GRI-3": (rf"(?:linoleum|covor|\bpvc)\w*{_G}\bgri", "PV-BEJ-3"),
    "RC-12-38": (rf"robinet\w*{_G}(?:coltar|chiuvet|lavoar)", None), "SF-LAV-1": (r"\bsifo[na]\w*", None),
    "SA-AUT-25": (r"autonivel", "SA-USC-30"), "SA-USC-30": (rf"\bsap[ae]\w*(?!{_G}autonivel){_G}(?:la sac|\busca|ciment)", "SA-AUT-25"),
    "SG-25-NG": (rf"surub\w*(?!{_G}{_N('35', '45', '55')}){_G}(?:\bnegr|{_N('25')})|\bnegres\w*{_G}{_N('25')}", None),
    "TD-ALB-25": (rf"decorativ\w*{_G}\balb", "TD-GRI-25"), "TD-GRI-25": (rf"decorativ\w*{_G}\bgri", "TD-ALB-25"),
    "TE-PX-16": (rf"\bpex\w*{_G}{_N('16')}|teav\w*{_G}{_N('16')}{_G}\bpex|incalzire\w*(?: in| prin)? pardos\w*(?!{_G}{_N('20')})", "TE-PX-20"),
    "TE-PX-20": (rf"\bpex\w*{_G}{_N('20')}|teav\w*{_G}{_N('20')}{_G}\bpex", ("TE-PX-16", "TP-PPR-20")),
    "TP-PPR-20": (_fara("cot ", "coturi ", "coturi de ", "cot de ") + rf"\bppr\b{_G}{_N('20')}|teav\w*{_G}{_N('20')}{_G}\bppr|teav\w* verde\w*{_G}{_N('20')}", "TE-PX-20"),
    "TU-PV-110": (rf"(?:\btub|teav|scurger)\w*{_G}{_N('110')}", "TU-PV-50"), "TU-PV-50": (rf"(?:\btub|teav|scurger)\w*{_G}{_N('50')}", "TU-PV-110"),
}
REFUZ = r"^\W*nu\b|\bnu (vreau|accept|sunt|mai|merge|e bine|trimite)|\bnu-?mi treb|\blasa\b|din alta parte|mai bine (nu|astept)|\bastept sa va vina"
ACORD = r"\b(da|ok|okay|bine|merge|perfect|de acord|sigur|trimite\w*|accept)\b"


def gaseste(t):
    """Produsele numite într-un text; fiecare bucată de text e dată unui singur produs."""
    out = set()
    for cod, (tipar, _) in LISTA.items():
        for m in re.finditer(tipar, t):
            if cod.startswith("CB") and re.search(r"cabl", t[m.start() + 4:m.end()]): continue  # a trecut la cablul următor
            out.add(cod); break
    return out


def produse_neclare(comanda, coduri):
    """`comanda`: textul comenzii; `coduri`: codurile facturate, fără transport."""
    if "|" in comanda: return [f"{c}: nu e în comandă" for c in coduri if not re.search(rf"(?<![\w-]){re.escape(c)}(?![\w-])", comanda)]
    mesaje = [m.groups() for m in (re.match(r"\[.*?\] (.*?): (.*)", l) for l in comanda.splitlines()) if m]
    client = [("Casa Renova" in cine, norm(m)) for cine, m in mesaje]; out = []
    for c in coduri:
        if c not in LISTA: out.append(f"{c}: produs necunoscut"); continue
        if any(e and c in gaseste(m) for e, m in client): continue
        pereche = LISTA[c][1]; pereche = (pereche,) if isinstance(pereche, str) else pereche or ()
        oferta = next((i for i, (e, m) in enumerate(client) if not e and c in gaseste(m) and re.search(r"nu mai (avem|am)|va pot da|in loc|\bstoc", m)), None)
        if oferta is not None:
            raspuns = next((m for e, m in client[oferta + 1:] if e), "")
            if raspuns and not re.search(REFUZ, raspuns) and re.search(ACORD, raspuns): continue
            out.append(f"{c}: oferit în loc, dar neacceptat clar"); continue
        cerut = [x for x in pereche if any(e and x in gaseste(m) for e, m in client)]
        out.append(f"{c}: clientul a cerut {' sau '.join(cerut)}" if cerut else f"{c}: nu apare clar în cererea clientului")
    return out


def verifica(folder):
    f = citeste_factura(folder / "factura.xml")
    return produse_neclare((folder / "comanda.txt").read_text(encoding="utf-8"), [r["cod"] for r in f["randuri"] if r["cod"] != "TRANSP"])
