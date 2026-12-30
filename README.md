# Cine verifică factura?

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25805047.svg)](https://doi.org/10.5281/zenodo.25805047)

**Summary (English, AI-assisted translation; the Romanian text is authoritative).** *Can a small AI model on a laptop take over part of invoice checking and approve very few wrong invoices?* Qwen3.5 9B and Gemma 4 12B (LM Studio, CPU only, reasoning off) checked 120 fictional purchases in Romanian, each with an order (usually a chat), a delivery note and an invoice: 44 correct, 76 wrong. A program did the sums; an invoice was approved only if the program's rules also agreed. To pass, a system had to approve at most 2 wrong invoices and at least 20 correct ones. Rules were written before the runs in a private repository; there was no public preregistration. A separate AI tool audited the method and most of the code, but **not the final rules**, and there was no human peer review.

- **Main system, Qwen and the program: failed.** 30 correct and 4 wrong approved (5.3%; 95% CI 2.1–12.8%).
- **Gemma and the program: failed.** Also 30 and 4.
- **Both together, a secondary system: passed.** 30 and 1 (1.3%; 95% CI 0.2–7.1%), with 46 of 120 left to a person.
- **After the results, a defect was found in the program:** it read a refusal as consent and missed dropped products. With it repaired, Gemma alone would also have passed (30 and 1); Qwen would not (30 and 3). So the data do not show that two models are needed.

In a similar setup, try such a system only as an aid and leave the payment decision to a person. Report (in Romanian): [raport/raport_cine_verifica_factura.pdf](raport/raport_cine_verifica_factura.pdf). *Status: completed.*

---

**Un model AI mic, pe un laptop, poate prelua o parte din verificarea facturilor. Nu îl lăsa însă singur să aprobe plăți.**

Fiecare dintre cele 120 de achiziții inventate are trei documente: comanda (de obicei o discuție prin mesaje), avizul și factura. Modelul trebuia să spună dacă se potrivesc. Un exemplu din probă:

> **Ioana:** Ne-ar trebui 6 colțare de aluminiu, 45 de saci de mortar de zidărie și 6 bucăți de BCA de 10.
> **Furnizorul:** Le avem. […]
> **Ioana:** Lăsați BCA-ul de 10, ne-a adus beneficiarul.
> **Furnizorul:** Bine, rămân celelalte.

Pe factură apar totuși cele 6 bucăți de BCA. Ambele modele au spus că este în regulă.

## Ce a ieșit

| Cine a verificat | Aprobate, din 44 corecte | Aprobate, din 76 greșite | Oprite sau trimise la om | Rezultat |
|---|---:|---:|---:|---|
| Programul singur | 11 | 0 | 109 | reper |
| Qwen3.5 9B (sistemul principal) | 30 | 4 | 86 | **nereușită** |
| Gemma 4 12B | 30 | 4 | 86 | **nereușită** |
| Amândouă împreună | 30 | 1 | 89 | **reușită** |

Limita era de cel mult 2 facturi greșite aprobate.

**O parte din vină este a programului.** O regulă a lui a luat „Prefer să nu. Trimiteți doar celelalte.” drept acord și nu a văzut când clientul a renunțat la un produs. Cu regula reparată după rezultate, ar fi trecut și Gemma singură. Regulile finale nu au avut nici audit, nici pilot înainte de probă; raportul o spune deschis.

## Ce poți lua de aici

1. **Începe cu un program obișnuit.** Calculele, contul și factura dublă nu au nevoie de AI.
2. **Cere modelului să scrie ce a înțeles din discuție**, apoi compară din program cu factura.
3. **Uită-te întâi la discuțiile schimbate târziu:** preț refuzat, produs scos, cantitate scăzută.
4. **Păstrează omul** la decizia de plată.
5. **Fă proba pe facturile tale.** Pașii sunt pe ultima pagină a raportului.

Rezultatele privesc documente inventate, două modele, o singură rulare și o singură ordine a pașilor, cu factura arătată înaintea discuției.

**Raportul:** [raport/raport_cine_verifica_factura.pdf](raport/raport_cine_verifica_factura.pdf)

## Cum e organizat

- `PROTOCOL.md` – metoda, regulile și pragurile, așa cum au fost scrise înainte de probă
- `CRONOLOGIE.md` – datele și versiunile originale
- `data/nou` – cele 120 de achiziții din probă; `data/reglaj` – cele 90 vechi, din care 30 au fost folosite la explorare; răspunsurile corecte sunt în fișierele `*_adevar.json` și `nou_acord.json`
- `rezultate` – toate răspunsurile modelelor, inclusiv cele șapte modele din explorare
- `scripts` – programele, numai cu biblioteca standard Python; `scripts/exploratoriu` – analizele făcute după rezultate; `tests` – testele automate
- `note` – auditurile, răspunsurile la ele, citirea independentă a conversațiilor, lista de produse
- `raport` – raportul, evaluarea independentă, programul ei de verificare și răspunsul la ea

## Cum se verifică cifrele

Nu cere niciun model și nici LM Studio. Din folderul repozitoriului:

```
python scripts/raport_proba_finala.py
python scripts/exploratoriu/cifre_raport.py
python scripts/exploratoriu/ce_a_inteles_modelul.py
python scripts/exploratoriu/sensibilitate_reguli.py
python raport/evaluare_independenta_verificare.py
```

Primul dă verdictele, al doilea cifrele descriptive, al treilea secțiunea 6.9, al patrulea secțiunea 6.10. Ultimul este programul evaluatorului independent.

O rulare nouă cere LM Studio și cele două modele (`python scripts/proba_finala.py`) și poate da rezultate puțin diferite.

## Despre AI în acest studiu

Cercetare independentă, asistată de AI: întrebarea, designul, deciziile, rularea și interpretarea aparțin autorului. Claude a asistat la metodă, programe, documentele fictive, analiză și raport. ChatGPT a citit independent conversațiile și a evaluat raportul. Nu există o evaluare inter pares umană.

## Licențe

Textele și datele: CC BY 4.0. Codul: MIT. Detalii în [LICENSES.md](LICENSES.md).

## Citare

Boticiu, O. (2026). *Cine verifică factura? Două modele AI mici, pe un laptop, verifică 120 de facturi: ce aprobă bine și ce scapă* (v1.0-raport-final) [Raport tehnic]. Zenodo. https://doi.org/10.5281/zenodo.25805047
