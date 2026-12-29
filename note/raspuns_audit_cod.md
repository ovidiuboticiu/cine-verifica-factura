# Răspuns la auditul codului protecțiilor

25 decembrie 2026. Auditul (`audit_cod_protectii.md`) a venit în timpul primei rulări, la Ministral 3B, înainte să fie citit vreun rezultat al ei. Rularea se reia de la capăt cu versiunea corectată; rezultatele făcute cu versiunea veche rămân în `rezultate/protectii` și nu intră în analiză.

Instrucțiunile modelului, funcțiile și mesajul cu verificările programului sunt identice cu cele din versiunea înghețată prima dată (verificat pe toate cele 90 de achiziții). S-au schimbat doar paza, salvarea și raportul.

| Constatare | Hotărâre |
|---|---|
| 1. Numere și unități: „1893” trecea drept „18,93” | Corectat: fiecare număr are o singură citire; unitatea greșită se respinge; cutiile se transformă doar dacă ambalajul scrie în conversație. Semnul minus nu e tratat. |
| 2. Dovada din alt câmp | Corectat la cantitate, preț, transport și la identificatori (cont, CUI, numere de documente) |
| 3. O citire în plus anula dovada din verificările programului | Corectat |
| 4. Documentele cerute odată cu verdictul nu contau la a doua încercare | Corectat |
| 5. Eșecurile tehnice confundate cu prudența | Corectat: „eșec la revenire” e separat, iar raportul numără cauzele. O listă invalidă se întoarce modelului ca apel greșit. O problemă fără valoare rămâne motiv de respingere, cum cere metoda. |
| 6. Prima hotărâre se putea pierde la o cădere | Corectat: se salvează înainte de revenire, iar rularea continuă de la ea |
| 7. Raportul putea alege modelul prea devreme | Corectat: cere exact cele 14 rulări, complete și cu aceeași amprentă, care acoperă acum și achizițiile |
| 8. Măsuri lipsă din raport | În parte: cauzele eșecurilor și valorile p mici. Intervalele secundare, timpul pe achiziție și citirea explicațiilor se adaugă în analiză, fără rulare nouă. |
| 9. „Data trecută” | Corectat în pază: doar dacă e vorba de preț și doar ultima factură. Mesajul cu verificările rămâne neschimbat. |
| 10. Teste cu dovada greșită | Corectat; testele sunt acum 30 |

**Limită rămasă:** în conversațiile libere, paza verifică doar dacă numărul apare în text. Un preț greșit care coincide cu o cantitate din conversație poate trece.

Generalizările la cutii (orice mărime, nu doar o mie) și la numerele scrise în litere folosesc și ce știam despre setul nou de achiziții: cutii de 100 și „opt doze”. Nu s-a rulat nimic pe el.

**Formularea din metodă despre conversații:** aceleași feluri de discuții apar în achiziții diferite, unele cu factură bună, altele cu factură greșită. Nicio conversație nu e folosită de două ori.
