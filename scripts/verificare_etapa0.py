"""Etapa 0 a bancului de ambalaje: verifică schema JSON și măsoară timpii.

Rulează pe laptop, cu LM Studio pornit (serverul local pe portul 1234).
Nu are nevoie de pachete instalate: folosește doar biblioteca standard Python.

Ce face, pentru fiecare model:
  1. o cerere de încălzire (modelul se încarcă singur la prima cerere; timpul ei nu se numără);
  2. trei extrageri ale aceleiași facturi scurte, cu schema JSON impusă;
  3. verifică dacă răspunsul e JSON valid, dacă respectă schema și câte câmpuri sunt corecte;
  4. măsoară timpul total și viteza de generare;
  5. trei teste cu unelte: modelul trebuie să deschidă singur factura și avizul și să spună
     ce cantitate nu se potrivește. Arată dacă poate lucra ca agent.

Fiecare cerere începe cu un număr de document diferit, ca LM Studio să nu refolosească
textul deja procesat la cererea anterioară (altfel timpii ar ieși prea mici).
JSON-ul e căutat și în câmpul de gândire, unde îl pun unele versiuni LM Studio.
Scriptul nu șterge nimic și scrie un singur fișier.

Rezultatele se scriu în rezultate/etapa0.json. Dacă fișierul există, cel vechi e păstrat sub alt nume.

Rulare (din folderul repo-ului):
  python scripts/verificare_etapa0.py
  python scripts/verificare_etapa0.py --modele qwen3.5-4b qwen3.5-9b --repetari 3
"""

import argparse
import json
import platform
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ADRESA = "http://localhost:1234/v1"

FACTURA = """FACTURA FISCALĂ seria DVA nr. 4417 din 12.11.2026
Furnizor: SC Materiale Construct SRL, CUI RO18452277, J20/1153/2006
Cumpărător: SC Amenajări Vest SRL, CUI RO31188420

Nr. | Denumire produs              | U.M. | Cant. | Preț unitar (lei) | Valoare (lei)
1   | Placă gips-carton 12,5 mm    | buc  | 40    | 32,50             | 1.300,00
2   | Profil CW 50, 3 m            | buc  | 25    | 14,80             | 370,00
3   | Șurub autoforant 3,5x25      | cutie| 4     | 27,00             | 108,00

Total fără TVA: 1.778,00 lei
TVA 21%: 373,38 lei
Total de plată: 2.151,38 lei
"""

ASTEPTAT = {
    "serie_numar": "DVA 4417",
    "data": "12.11.2026",
    "cui_furnizor": "RO18452277",
    "cui_cumparator": "RO31188420",
    "randuri": [
        {"produs": "Placă gips-carton 12,5 mm", "um": "buc", "cantitate": 40, "pret_unitar": 32.50, "valoare": 1300.00},
        {"produs": "Profil CW 50, 3 m", "um": "buc", "cantitate": 25, "pret_unitar": 14.80, "valoare": 370.00},
        {"produs": "Șurub autoforant 3,5x25", "um": "cutie", "cantitate": 4, "pret_unitar": 27.00, "valoare": 108.00},
    ],
    "total_fara_tva": 1778.00,
    "tva": 373.38,
    "total_plata": 2151.38,
}

SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["serie_numar", "data", "cui_furnizor", "cui_cumparator", "randuri",
                 "total_fara_tva", "tva", "total_plata"],
    "properties": {
        "serie_numar": {"type": "string"},
        "data": {"type": "string"},
        "cui_furnizor": {"type": "string"},
        "cui_cumparator": {"type": "string"},
        "randuri": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["produs", "um", "cantitate", "pret_unitar", "valoare"],
                "properties": {
                    "produs": {"type": "string"},
                    "um": {"type": "string"},
                    "cantitate": {"type": "number"},
                    "pret_unitar": {"type": "number"},
                    "valoare": {"type": "number"},
                },
            },
        },
        "total_fara_tva": {"type": "number"},
        "tva": {"type": "number"},
        "total_plata": {"type": "number"},
    },
}

INSTRUCTIUNE = (
    "Extrage datele din factura de mai jos. Numerele se scriu ca numere zecimale cu punct "
    "(de exemplu 1300.00), fără separator de mii. Seria și numărul se scriu împreună, cu un spațiu.\n\n"
)


def cerere(cale, date=None, timeout=900):
    url = ADRESA + cale
    if date is None:
        req = urllib.request.Request(url)
    else:
        req = urllib.request.Request(url, data=json.dumps(date).encode("utf-8"),
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def gaseste_model(dorit, disponibile):
    if dorit in disponibile:
        return dorit
    potriviri = [m for m in disponibile if dorit.lower() in m.lower()]
    return potriviri[0] if len(potriviri) == 1 else None


def verifica_schema(d):
    """Verificare simplă a schemei, fără pachete externe."""
    if not isinstance(d, dict):
        return False
    if set(d) != set(SCHEMA["required"]):
        return False
    if not isinstance(d["randuri"], list):
        return False
    for r in d["randuri"]:
        if not isinstance(r, dict) or set(r) != {"produs", "um", "cantitate", "pret_unitar", "valoare"}:
            return False
        for c in ("cantitate", "pret_unitar", "valoare"):
            if not isinstance(r[c], (int, float)):
                return False
    for c in ("total_fara_tva", "tva", "total_plata"):
        if not isinstance(d[c], (int, float)):
            return False
    return True


def egal(a, b):
    if isinstance(b, (int, float)):
        return isinstance(a, (int, float)) and abs(a - b) < 0.005
    return isinstance(a, str) and a.strip().lower() == str(b).strip().lower()


def campuri_corecte(d):
    """Numără câmpurile extrase corect (antet, totaluri și fiecare câmp de pe rânduri)."""
    corecte, total = 0, 0
    for c in ("serie_numar", "data", "cui_furnizor", "cui_cumparator", "total_fara_tva", "tva", "total_plata"):
        total += 1
        corecte += egal(d.get(c), ASTEPTAT[c])
    randuri = d.get("randuri") if isinstance(d.get("randuri"), list) else []
    for i, rand_asteptat in enumerate(ASTEPTAT["randuri"]):
        rand = randuri[i] if i < len(randuri) and isinstance(randuri[i], dict) else {}
        for c, v in rand_asteptat.items():
            total += 1
            corecte += egal(rand.get(c), v)
    return corecte, total


def ruleaza(model, temperatura, marcaj):
    corp = {
        "model": model,
        "messages": [{"role": "user", "content": f"[Document {marcaj}]\n\n" + INSTRUCTIUNE + FACTURA}],
        "temperature": temperatura,
        "top_p": 0.8,
        "max_tokens": 4096,
        "response_format": {"type": "json_schema",
                            "json_schema": {"name": "factura", "strict": True, "schema": SCHEMA}},
    }
    t0 = time.perf_counter()
    raspuns = cerere("/chat/completions", corp)
    durata = time.perf_counter() - t0
    mesaj = raspuns["choices"][0]["message"]
    text = mesaj.get("content") or ""
    text_gandire = mesaj.get("reasoning_content") or mesaj.get("reasoning") or ""
    gandire = bool(text_gandire) or "<think>" in text
    sursa_json = "content"
    if not text.strip() and text_gandire.strip().startswith("{"):
        text, sursa_json = text_gandire, "reasoning_content"
    utilizare = raspuns.get("usage", {})
    rezultat = {
        "durata_s": round(durata, 1),
        "tokeni_intrare": utilizare.get("prompt_tokens"),
        "tokeni_iesire": utilizare.get("completion_tokens"),
        "gandire_prezenta": gandire,
        "motiv_oprire": raspuns["choices"][0].get("finish_reason"),
        "sursa_json": sursa_json,
        "text_gandire": text_gandire[:2000],
        "json_valid": False,
        "schema_respectata": False,
        "campuri_corecte": None,
        "text_brut": text[:2000],
    }
    if utilizare.get("completion_tokens"):
        rezultat["tokeni_pe_secunda"] = round(utilizare["completion_tokens"] / durata, 1)
    try:
        d = json.loads(text)
        rezultat["json_valid"] = True
        rezultat["schema_respectata"] = verifica_schema(d)
        c, t = campuri_corecte(d)
        rezultat["campuri_corecte"] = f"{c}/{t}"
    except json.JSONDecodeError:
        pass
    return rezultat


DOCUMENTE = {
    "factura": "Factura FV2001\nAdeziv C2TE 25 kg | 40 sac | 46,50 lei\nGlet finisaj 20 kg | 15 sac | 33,80 lei",
    "aviz": "Aviz AV310\nAdeziv C2TE 25 kg - 32 sac\nGlet finisaj 20 kg - 15 sac",
}
UNELTE = [{"type": "function", "function": {
    "name": "citeste_document", "description": "Întoarce textul unui document al achiziției.",
    "parameters": {"type": "object", "properties": {"nume": {"type": "string", "enum": ["factura", "aviz"]}},
                   "required": ["nume"], "additionalProperties": False}}}]


def test_unelte(model, temperatura, marcaj, pasi_maxim=6):
    """Modelul primește o unealtă de citire și trebuie să ajungă singur la răspuns."""
    mesaje = [{"role": "user", "content": f"[Achiziția {marcaj}]\nCompară cantitățile din factură cu cele din aviz. "
               "Citește documentele cu unealta. Răspunde într-o propoziție: ce produs nu se potrivește, "
               "câți saci sunt facturați și câți sunt livrați?"}]
    citite, erori, gandire, t0 = [], [], False, time.perf_counter()
    for pas in range(1, pasi_maxim + 1):
        rasp = cerere("/chat/completions", {"model": model, "messages": mesaje, "tools": UNELTE,
                                            "temperature": temperatura, "top_p": 0.8, "max_tokens": 4096})
        m = rasp["choices"][0]["message"]
        gandire = gandire or bool(m.get("reasoning_content") or m.get("reasoning")) or "<think>" in (m.get("content") or "")
        apeluri = m.get("tool_calls") or []
        if not apeluri:
            text = m.get("content") or ""
            final = text.split("</think>")[-1]
            return {"durata_s": round(time.perf_counter() - t0, 1), "pasi": pas, "documente_citite": citite,
                    "apeluri_gresite": erori, "gandire_prezenta": gandire,
                    "raspuns_corect": "adeziv" in final.lower() and "40" in final and "32" in final,
                    "motiv_oprire": rasp["choices"][0].get("finish_reason"), "raspuns": text[-1500:]}
        mesaje.append({"role": "assistant", "content": m.get("content") or "", "tool_calls": apeluri})
        for a in apeluri:
            try:
                nume = json.loads(a["function"]["arguments"])["nume"]
                rezultat = DOCUMENTE[nume]
                if a["function"]["name"] != "citeste_document":
                    raise KeyError(a["function"]["name"])
                citite.append(nume)
            except (KeyError, TypeError, json.JSONDecodeError) as e:
                rezultat = "Eroare: apel greșit. Folosește citeste_document cu nume = factura sau aviz."
                erori.append(f"{a['function']} ({e!r})"[:300])
            mesaje.append({"role": "tool", "tool_call_id": a.get("id", ""), "content": rezultat})
    return {"durata_s": round(time.perf_counter() - t0, 1), "pasi": pasi_maxim, "documente_citite": citite,
            "apeluri_gresite": erori, "gandire_prezenta": gandire, "raspuns_corect": False, "raspuns": "(limită de pași)"}


def mediu():
    """Ce spune LM Studio despre sine și despre modelele încărcate; lipsa datelor nu oprește testul."""
    info = {"data": time.strftime("%Y-%m-%d %H:%M"), "python": platform.python_version(), "sistem": platform.platform()}
    try:
        with urllib.request.urlopen(ADRESA.replace("/v1", "/api/v0") + "/models", timeout=30) as r:
            info["modele_lmstudio"] = json.loads(r.read().decode("utf-8"))
    except Exception as e:  # noqa: BLE001
        info["modele_lmstudio"] = f"indisponibil: {e}"
    for nume, comanda in (("lms_versiune", ["lms", "version"]), ("lms_runtime", ["lms", "runtime", "ls"])):
        try:
            r = subprocess.run(comanda, capture_output=True, timeout=60)
            info[nume] = (r.stdout + r.stderr).decode("utf-8", "replace").strip()
        except Exception as e:  # noqa: BLE001
            info[nume] = f"indisponibil: {e}"
    return info


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--modele", nargs="+", default=["qwen3.5-4b", "qwen3.5-9b"])
    p.add_argument("--repetari", type=int, default=3)
    p.add_argument("--temperatura", type=float, default=0.7)
    a = p.parse_args()

    try:
        disponibile = [m["id"] for m in cerere("/models", timeout=30)["data"]]
    except (urllib.error.URLError, OSError) as e:
        print(f"Nu răspunde LM Studio la {ADRESA}: {e}")
        print("Pornește serverul local din LM Studio (Developer → Start Server) și rulează din nou.")
        return

    toate = {"adresa": ADRESA, "temperatura": a.temperatura, "modele": {}}
    for dorit in a.modele:
        model = gaseste_model(dorit, disponibile)
        if not model:
            print(f"\nModelul „{dorit}” nu a fost găsit sau nu e unic. Disponibile: {', '.join(disponibile)}")
            continue
        print(f"\n=== {model} ===")
        print("Încălzire (încărcarea modelului; timpul nu se numără)...")
        try:
            ruleaza(model, a.temperatura, f"{time.time_ns()}-0")
        except Exception as e:  # noqa: BLE001
            print(f"  Eroare la încălzire: {e}")
            toate["modele"][model] = {"eroare": str(e)}
            continue
        rulari = []
        for i in range(a.repetari):
            try:
                r = ruleaza(model, a.temperatura, f"{time.time_ns()}-{i + 1}")
            except Exception as e:  # noqa: BLE001
                r = {"eroare": str(e)}
            rulari.append(r)
            if "eroare" in r:
                print(f"  Rularea {i + 1}: eroare: {r['eroare']}")
            else:
                print(f"  Rularea {i + 1}: {r['durata_s']} s, JSON valid: {r['json_valid']}, "
                      f"schemă: {r['schema_respectata']}, câmpuri corecte: {r['campuri_corecte']}, "
                      f"gândire: {r['gandire_prezenta']}, JSON în: {r['sursa_json']}, "
                      f"oprire: {r['motiv_oprire']}, tokeni/s: {r.get('tokeni_pe_secunda')}")
        unelte = []
        for i in range(a.repetari):
            try:
                u = test_unelte(model, a.temperatura, f"{time.time_ns()}-u{i + 1}")
                print(f"  Unelte {i + 1}: {u['durata_s']} s, pași: {u['pasi']}, a citit: {', '.join(u['documente_citite']) or 'nimic'}, "
                      f"răspuns corect: {u['raspuns_corect']}, apeluri greșite: {len(u['apeluri_gresite'])}")
            except Exception as e:  # noqa: BLE001
                u = {"eroare": str(e)}
                print(f"  Unelte {i + 1}: eroare: {e}")
            unelte.append(u)
        toate["modele"][model] = {"rulari": rulari, "unelte": unelte}

    toate["mediu"] = mediu()
    cale = Path(__file__).resolve().parent.parent / "rezultate" / "etapa0.json"
    cale.parent.mkdir(exist_ok=True)
    if cale.exists():
        cale.rename(cale.with_name(f"etapa0_{int(cale.stat().st_mtime)}.json"))
    cale.write_text(json.dumps(toate, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nRezultatele sunt în {cale}")


if __name__ == "__main__":
    main()
