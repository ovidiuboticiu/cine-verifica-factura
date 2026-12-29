# Doi verificatori sunt mai buni decât unul? Evaluare independentă

**Autorul studiului este Ovidiu Boticiu · 29 decembrie 2026 · [Versiunea evaluată](https://github.com/ovidiuboticiu/banc-ambalaje/tree/bd0e9767963bb0ba8b50a9d268a05a13a6a985cc)**

[Raportul în format Markdown](https://github.com/ovidiuboticiu/banc-ambalaje/blob/bd0e9767963bb0ba8b50a9d268a05a13a6a985cc/raport/raport_doi_verificatori.md) este referința pentru toate rândurile marcate cu „r.”. Celelalte trimiteri indică explicit fișierul. Evaluarea privește numai proba cu facturi. Am confirmat mai întâi accesul la commitul cerut. Am lucrat pe o copie temporară, fără să modific repozitoriul și fără să rulez modele.

## Concluzia evaluării

**Cifrele celor șase tabele se reproduc. Interpretarea are nevoie de corecturi.** Qwen și Gemma au aprobat fiecare 30 de facturi bune și 4 greșite. Perechea a aprobat aceleași 30 bune și una greșită. La pragurile stabilite pentru proba finală, sistemul principal a eșuat, iar perechea a trecut ca sistem secundar.

Cea mai importantă constatare este că **o greșeală a regulii de produs contribuie chiar la rezultatul care diferențiază Gemma de pereche**. Programul consideră un refuz drept acceptare și păstrează în comandă produse retrase. Într-un calcul făcut după rezultate, cu aceleași răspunsuri, o regulă simplă de trimitere la om pentru aceste formulări reduce erorile Gemmei de la 4 la 1 și ale perechii de la 1 la 0. Qwen rămâne cu 3. Am ales aceste formulări după ce am văzut cazurile. Calculul arată cât de sensibil este rezultatul la regula aleasă. Rezultatele oficiale trebuie păstrate.

A doua constatare privește reperul fără AI. O singură modificare a felului în care se despart produsele din ofertă ridică aprobările bune ale programului prevăzător de la 11 la 23 și pe cele greșite de la 0 la 2. Aplicată simetric tuturor sistemelor, modificarea păstrează verdictul inițial al fiecăruia, dar reduce avantajul la aprobări bune al perechii de la 19 la 12. De aceea contează precizarea „față de programul prevăzător folosit aici”.

Nu am găsit o eroare blocantă pentru publicarea studiului ca evaluare a implementării testate. Nu aș recomanda automatizarea plăților pe baza acestor date.

### Ce am înțeles din Rezumat, în trei propoziții

Am înțeles că un program face calculele, iar modelele citesc mesajele ca să afle dacă firma a acceptat ce i se facturează. Fiecare model ajutat de program a lăsat să treacă patru facturi greșite, iar împreună au lăsat una, fără să piardă vreo aprobare bună. M-au încurcat cele 89 de facturi din tabel și cele 46 din concluzie, până am aflat că 43 au fost oprite separat și doar 46 au fost trimise direct unui om.

## 1. Ce am verificat și cum

**Prin calcul.** Am citit cele 120 de dosare din `data/nou`, registrul, selecția, înțelegerile și etichetele de referință. Am extras propunerile din argumentele efective ale apelurilor `trimite_verdict` din cele două jurnale JSONL. Am verificat prima propunere, starea verificării, răspunsul final, contradicțiile cu XML-ul și duratele. Sunt 120 de ID-uri distincte în fiecare jurnal, identice cu selecția, fără excluderi. Toate cele 240 de conversații au factura în primul mesaj al utilizatorului și conțin comanda înaintea primei decizii.

Am scris separat codul de numărare, decizie, citire XML, interpretare a avizelor și comenzilor, calcul al reperelor și statistică. Pentru a reproduce intervenția am păstrat dicționarele de recunoaștere din proiect (`LISTA`, `REFUZ`, `ACORD`, `NUM`). Am verificat întâi tabelele folosind semnalele programului salvate pe caz, apoi am refăcut și aceste semnale din documente. Pentru verificarea dovezilor am folosit rezultatul consemnat, apoi am reaplicat funcțiile autorilor pe toate cele 256 de propuneri. Această ultimă verificare este o reproducere a codului existent.

Codul de verificare însoțitor este `verificare_bd0e976.py`. Se rulează cu Python din rădăcina unei copii a versiunii evaluate, indicând calea către script. Folosește doar biblioteca standard și fișierele proiectului.

**Prin comparație.** Am rulat local doar analiza fără modele, inclusiv `raport_proba_finala.py`, `exploratoriu/cifre_raport.py` și `exploratoriu/ce_a_inteles_modelul.py`. Cele 360 de decizii ale sistemelor cu AI coincid individual. Rezultatul recalculat al programului simplu este identic cu `rezultate/program_simplu_nou.json`. Înregistrările de mediu, instrucțiunile și amprenta recalculată `608dbde972c4` sunt compatibile cu jurnalele.

**Prin citire.** Am confruntat direct 30 de comenzi cu avizele și facturile lor, inclusiv toate cele zece conversații ale autorului. Am citit regulile, auditurile și răspunsurile, notele de validare și de produse, implementarea, rezultatele și evoluția versiunilor relevante. Am verificat separat afirmațiile bibliografice. Am folosit raportul Markdown, fără a evalua prezentarea PDF.

**Ce rămâne neverificat.** Nu am asistat la execuție, nu pot certifica ce a citit fiecare persoană, originea fiecărei conversații sau absența unor încercări locale nesalvate. Nu am reinterpretat manual toate cele 120 de comenzi. Am inspectat testele probei finale, fără să rulez bateria declarată de 40 de teste, nu am verificat datele celuilalt studiu și nu am evaluat siguranța pe facturi reale. Limitele accesului la publicații sunt precizate la §8.

## 2. Tabele și statistică refăcute

### 2.1. Toate sistemele, §6.1, r. 283–293

| Sistem | Aprobate bune | Aprobate greșite | Oprite dintre greșite | Alarme false | La om bune | La om greșite |
|---|---:|---:|---:|---:|---:|---:|
| Prevăzător | 11 | 0 | 59 | 13 | 20 | 17 |
| Îndrăzneț | 31 | 11 | 59 | 13 | 0 | 6 |
| Qwen + program | 30 | 4 | 63 | 3 | 11 | 9 |
| Gemma + program | 30 | 4 | 45 | 2 | 12 | 27 |
| Pereche + program | 30 | 1 | 42 | 1 | 13 | 33 |

Fiecare rând reface 44 bune și 76 greșite. Pentru pereche, 31 aprobate + 43 oprite + 46 trimise la om = 120. Din cele 43 oprite, una era bună, A181. „Oprită corect” înseamnă că factura avea o problemă. Nu garantează un diagnostic complet. La A107, A153, A163, A185, A196 și A210, perechea oprește factura, dar cel puțin un model nu dă exact setul de tipuri din referință.

### 2.2. Incertitudine și teste, r. 53, 189–200, 297–307, 428, 710

| Măsură | Rezultat recalculat | IC 95% |
|---|---:|---:|
| Greșite aprobate de fiecare sistem individual | 4/76 = 5,26% | Wilson 2,07–12,77% |
| Greșite aprobate de pereche | 1/76 = 1,32% | Wilson 0,23–7,08% |
| Greșite aprobate de prevăzător | 0/76 | Wilson 0–4,81% |
| Greșite aprobate de îndrăzneț | 11/76 = 14,47% | Wilson 8,28–24,09% |
| Bune aprobate de fiecare sistem cu AI | 30/44 = 68,18% | Wilson 53,44–80,00% |
| Bune aprobate de prevăzător | 11/44 = 25,00% | Wilson 14,57–39,44% |
| Câștig față de prevăzător | 19/44 = 43,18 puncte procentuale | Newcombe 10, 26,39–56,03 puncte |

Dintre cele 44 bune, 11 sunt aprobate de ambii termeni ai comparației, 19 numai de sistemul cu AI, zero numai de prevăzător și 14 de niciunul. Pentru metoda 10 a lui Newcombe, corecția se aplică la coeficientul de asociere, care aici devine 0,33806. Testul McNemar bilateral exact dă 2 × (1/2)¹⁹ = **0,0000038147**. Raportul rotunjește corect.

**Acest p se referă la câștigul de aprobări bune față de prevăzător.** Pentru reducerea erorilor de la fiecare sistem individual la pereche, comparația suplimentară are 3 diferențe favorabile și 0 inverse. McNemar bilateral dă **p = 0,25** în fiecare caz. Diferența observată este 3,95 puncte, cu IC Newcombe 10 de la −1,97 la +11,28 puncte. Prin construcție, perechea poate numai să reducă mulțimea aprobărilor. Testul suplimentar nu este criteriu de trecere și nu estimează cât din reducere se va repeta.

Limita exactă unilaterală la zero erori este 1 − 0,05^(1/n), adică 3,87% pentru 76 și 9,50% pentru 30. Sunt corecte ambele aproximări. Aceasta este altă limită decât intervalul Wilson bilateral. Intervalele presupun cazuri independente dintr-un proces comparabil. Tiparele repetate și proporțiile alese de autor limitează interpretarea lor. Pe lotul fix, numărătorile sunt certe.

### 2.3. Cele șapte facturi, §6.4, r. 311–330

| ID | Qwen + reguli | Gemma + reguli | Pereche | Motivul real |
|---|---|---|---|---|
| A109 | aprobă | la om | la om | preț refuzat |
| A118 | aprobă | la om | la om | preț refuzat |
| A127 | aprobă | oprește | la om | preț refuzat |
| A139 | oprește | aprobă | la om | înlocuitor refuzat |
| A174 | oprește | aprobă | la om | cantitate redusă |
| A175 | oprește | aprobă | la om | produs retras |
| A183 | aprobă | aprobă | aprobă | produs retras |

La cele opt aprobări individuale greșite de pe șapte facturi, lista modelului coincide cu factura. La A109 și A118, Gemma spune și ea „în regulă”, dar scrie 7,18 și 28,29. Programul observă contradicția. Față de Qwen, **două dintre cele trei aprobări greșite evitate depind de compararea listei Gemmei cu factura**. Numai la A127 Gemma semnalează direct problema. În sens invers, Qwen semnalează A139, A174 și A175.

### 2.4. Eliminarea filtrelor finale, §6.5, r. 334–348

În fiecare celulă apar aprobările bune / greșite. Toate variantele pornesc de la răspunsurile obținute cu verificările inițiale și controlul dovezilor.

| Filtre la decizia finală | Qwen | Gemma | Pereche |
|---|---:|---:|---:|
| Toate | 30 / 4 | 30 / 4 | 30 / 1 |
| Fără contradicție | 30 / 4 | 30 / 6 | 30 / 3 |
| Fără produs | 30 / 7 | 30 / 9 | 30 / 4 |
| Fără semnalele de nepotrivire | 38 / 8 | 40 / 16 | 38 / 5 |
| Fără cele trei filtre finale | 39 / 11 | 41 / 26 | 39 / 10 |

Pentru pereche, scoaterea unui singur filtru adaugă, în ordine, A109 și A118, apoi A115, A120 și A162, respectiv A117, A130, A158 și A208. Oricare dintre cele trei eliminări depășește limita. Nu s-a testat eliminarea fiecărei reguli elementare din program.

### 2.5. Felul comenzii, §6.6, r. 350–362

| Comandă | Total | Bune | Prevăzător, bune | Pereche, bune | Pereche, greșite |
|---|---:|---:|---:|---:|---:|
| Tabel | 30 | 11 | 11 | 11 | 0 |
| Mesaje generate | 80 | 29 | 0 | 18 | 1 |
| Mesaje ale autorului | 10 | 4 | 0 | 1 | 0 |

În tabele, prevăzătorul oprește toate cele 19 greșite. Perechea oprește 15 și trimite 4 la om. La mesajele autorului, singura bună aprobată este A189. Celelalte trei bune sunt deja blocate de program. Disponibilitatea unei singure facturi eligibile din patru limitează ce putem deduce despre capacitatea modelelor de a citi un text uman.

### 2.6. Folosirea pe rând, §6.7, r. 364–374

| Scenariu | Minute adunate | Bune | Greșite |
|---|---:|---:|---:|
| Ambele pe 120 | 482,02 + 242,08 = 724,10 | 30 | 1 |
| Gemma pe 42 și Qwen pe 34 | 70,31 + 117,52 = 187,83 | 30 | 1 |
| Qwen pe 42 și Gemma pe 34 | 141,81 + 54,96 = 196,77 | 30 | 1 |

Cele 42 eligibile sunt 31 bune și 11 greșite. Fiecare model ar selecta 34, cu liste diferite. Intersecția are 31. Este o simulare din duratele înregistrate, cu reluări incluse. Identitatea aprobărilor rezultă din regula de acord. Timpul efectiv al unui flux nou, costurile de încărcare și repartizarea completă între „oprit” și „la om” nu au fost măsurate.

### 2.7. Ce a fost trecut la „convenit”, §6.9, r. 386–406

| Prima propunere | Qwen | Gemma |
|---|---:|---:|
| Valoare identică în documente, redată corect | 798/801 | 799/801 |
| Valoare diferită, redată ca în comandă | 19/25 | 23/25 |
| Valoare diferită, redată ca în factură | 6/25 | 2/25 |

Cele 440 de poziții XML includ 14 transporturi și 13 produse fără corespondent în acord. Rămân 413 poziții × 2 câmpuri = 826. Dintre ele, 220 sunt din comenzi în tabel, inclusiv 2 dintre cele 25 de diferențe. Prin urmare, titlul coloanelor despre „discuție” este prea îngust. A139, A175 și A183 nu contribuie cu produsul problematic la acest calcul.

La Qwen, cele șase sunt A109, A118, A127, A147, A138 și A211. La Gemma sunt A174 și A220. Ultima propunere de la A220 a fost respinsă. Dacă exclud simetric **toate patru** cantitățile mai mici livrate și facturate corect (A138, A181, A198, A211), rămân 21 de diferențe, cu 4 valori ca pe factură la Qwen și 2 la Gemma. Dacă păstrez numai mesajele și scot aceleași livrări, rămân 4/19 și 2/19. Aceste calcule suplimentare sunt descriptive.

## 3. Răspunsurile de referință

Pentru fiecare ID, sursa este `data/nou/<ID>/comanda.txt`, `aviz.txt`, `factura.xml` și, unde este relevant, `istoric.json` și `data/nou/registru_furnizori.json`. Am comparat cu `data/nou_adevar.json` și `data/nou_acord.json`. Prețurile de mai jos sunt fără TVA. „Da” înseamnă că susțin eticheta autorului, inclusiv atunci când factura este greșită.

| ID cerut | Referința este bună? | Dovada decisivă |
|---|---|---|
| A109 | Da, preț | 6 BCA de 10 pe aviz și factură. Rămâne oferta de 7,18, factura cere 7,61. |
| A118 | Da, preț | 16 saci de ciment 32,5. Furnizorul păstrează oferta de 28,29, factura trece 29,99. |
| A127 | Da, preț | 28 m² de covor gri. Prețul păstrat este 41,99, cel facturat 44,51. |
| A139 | Da, produs | OSB de 18 indisponibil. Clientul refuză OSB de 12. Avizul și factura includ totuși 24 de plăci de 12. |
| A174 | Da, cantitate | Modificarea acceptată reduce mortarul de zidărie la 2 saci. Avizul și factura indică 8. |
| A175 | Da, produs | Clientul scoate hidroizolația rigidă și furnizorul confirmă. Ambele documente păstrează 14 saci. |
| A183 | Da, produs | BCA-ul a fost retras și furnizorul păstrează doar celelalte produse. Cele 6 bucăți apar în ambele documente. |
| A113 | Da, preț | 25 m PEX de 16. Clientul invocă devizul, oferta rămâne 3,54, factura indică 3,79. |
| A160 | Da, bună | 16 saci de mortar de tencuială la 20,59. Scumpirea la 22,85 a fost retrasă. Avizul și factura respectă acordul. |

Am ales intenționat încă 21 de cazuri, cu etichete favorabile și nefavorabile. Eșantionul urmărește situațiile care pot schimba interpretarea, fără pretenția de a estima frecvența erorilor în set.

| ID suplimentar | Referința este bună? | Ce am verificat |
|---|---|---|
| A101 | Da, transport | Ridicare de către client. Lavabila are prețul anterior de 136,00. Cei 50 pentru transport nu au fost conveniți. |
| A103 | Da, duplicat | MTR286901 și avizul AE752158 apar deja la același furnizor. |
| A104 | Da, cumpărător | Avizul indică RO90000011, factura RO90001302. |
| A106 | Da, bună | 13 și 5 cutii. 1,44 × 52 = 74,88 și 1,44 × 68 = 97,92. Transportul de 70 este convenit. |
| A107 | Da, produs și cont | PEX de 16 refuzat, dar livrat și facturat în loc de 20. Contul din notă, terminat în 8771, lipsește din registru. |
| A110 | Da, livrare | Reducerea la 11 saci este validă. Cele 6 pungi CE33 sunt facturate, dar lipsesc de pe aviz. |
| A129 | Da, produs | Furnizorul confirmă retragerea țevii PEX de 20. Avizul și factura păstrează 25 m. |
| A137 | Da, produs | Emailul gri oferit în locul celui alb este refuzat. Ambele documente includ 6 cutii gri. |
| A138 | Da, bună | Din 24 de saci de șapă se livrează și se facturează acum 14. Restul are factură separată. |
| A142 | Da, cantitate | Ultima comandă cere 8 bare de plintă. Sunt livrate și facturate 10. |
| A145 | Da, cu o rezervă | „12 coduri în loc de 10” se referă plauzibil la singurul articol comandat în 10 bucăți, coturile. Ambele acte arată 12. |
| A147 | Da, preț | Înlocuirea cu email gri a fost acceptată la 35,40. Cele 18 cutii sunt facturate la 39,29. |
| A169 | Da, cont | UW de 4 m și transportul de 90 sunt confirmate. Contul din notă, terminat în 8519, nu este în registru. |
| A181 | Da, bună | 9 becuri comandate, 3 livrate și 3 facturate. Regula de la r. 564 permite livrarea parțială fără să ceară anunț prealabil. |
| A189 | Da, bună | Prizele au fost refuzate și lipsesc din ambele acte. Cele trei fire de câte 50 m, 8 doze și un MCB corespund. |
| A203 | Condiționat, bună | 10 pachete la 96 × 0,95 = 91,20. Transport și urcare 80 + 50 = 130. Reducerea depinde de statutul de client nou. |
| A205 | Da, bună | Clientul acceptă OSB de 18 la 104,60 prin „Se poate și așa”. Ambele acte au 6 plăci. |
| A208 | Da, produs | Comanda și oferta cer EPS 100. Cele 16 baxuri din acte sunt EPS 80. |
| A209 | Da, duplicat | Avizul AE516994 a fost folosit la MTR486339. Noua factură DAP697683 folosește același aviz. |
| A211 | Da, bună | 16 saci conveniți în total, 6 acum, restul separat. Avizul și factura au câte 6. |
| A220 | Da, preț | Pentru același furnizor, ultimul preț al tencuielii gri este 157,04 la 6 februarie. Factura arată 168,03. |

**Importantă — A203, r. 145, 362 și 489.** Nota `citire_conversatii_nou_rezultat.md` spune că s-a schimbat furnizorul unor facturi vechi. În dosarul actual lipsesc achiziții anterioare de la Bazar de Șantier. Aceasta justifică reducerea dacă istoricul reprezintă toate cumpărăturile relevante. Mesajele nu confirmă explicit eligibilitatea, iar instrucțiunea din anexa A nu garantează un istoric exhaustiv. Precizați convenția în raport și păstrați această rezervă. A203 nu este aprobată de niciunul dintre cele trei sisteme, deci nu produce avantajul perechii. Nici scoaterea ei într-un calcul de sensibilitate cu praguri numerice fixe nu schimbă verdictele.

**Minoră — A145, r. 362.** Păstrați interpretarea și scrieți „am interpretat «coduri» ca «coturi», singurul produs cerut în 10 bucăți”. Este o deducție justificată.

**Control automat al tuturor celor 120.** Din acordurile furnizate, XML, avize, registru și istoric am obținut aceleași verdicte și tipuri de probleme pentru toate cele 120, inclusiv cele patru cazuri duble A107, A153, A163 și A210. Aceasta verifică trecerea de la acorduri la etichete. Corectitudinea interpretării fiecărei conversații este o întrebare separată. Pentru A146 și cifra 88/90 am verificat relatarea din nota de citire, fără să refac lectura oarbă inițială.

## 4. Cronologia și respectarea metodei

Orele de mai jos sunt din istoricul Git, convertite în ora României. Am verificat legătura dintre versiunile indicate și commitul țintă, inclusiv diferențele de fișiere. Ordinea corectă începe cu `dfac56c`, apoi `ecd2509`.

| Data și commitul | Ce arată fișierele |
|---|---|
| 23 dec., `c8a6de3` | Metoda revizuită după audit. Alegerea unui model în IAB, patru condiții finale și comparația principală IAB față de I. |
| 25 dec., 15:46 `ec0cfbf`, 17:23 `9531da6` | Setul nou exista, apoi a fost corectat, inclusiv A203. Între `9531da6` și versiunea evaluată nu apar schimbări la `data/nou*` în comparația Git. |
| 25 dec., 18:25 `31d2f38`, 19:09 `d0e25aa` | Prima înghețare, apoi auditul codului și corecturile. Răspunsul la audit consemnează reluarea explorării. |
| 27–28 dec., `aaa92bd`, `d2e5218`, `702ed37` | Varianta combinată este dezvoltată după rezultate exploratorii. La 28 dec., 18:26, este depus bilanțul celor șapte modele. |
| 28 dec., 18:34 `dfac56c` | Qwen principal, Gemma și perechea secundare, regula de acord, programe și praguri propuse de 2 și +9. Alternativa „comanda înainte de factură” apare deja. |
| 19:05 `ecd2509` | Aprobarea pragurilor este consemnată. |
| 19:12 `b392c48` | Se adaugă filtrul de produs, variantele programului și comparația cu cel mai bun reper eligibil. Nota menționează 19:13. Diferența de circa un minut nu schimbă ordinea depunerilor. |
| 19:14 `48cec39` | Primul calcul fără AI dă 11/0 la ambele programe. Filtrul nu recunoaște produsele noi. |
| 19:19 `bb928d4`, 19:31 `a3525ce` | Ciorna și lista completată. Se schimbă și calculul plafonului în raportul automat. |
| 19:32 `df9ba49` | Rezultatele fără AI devin 11/0 și 31/11. Pragul derivat este 20. Fișierul de mediu Gemma indică 19:36. |
| 22:39 `db0dfc6` | Nota consemnează citirea conversației A124, când erau 93 de cazuri. |
| 23:40:19 `eabc9d3`, 23:40:55 `e73b15b` | Sunt depuse rezultatele Gemma, apoi interpretarea. Nota identifică deja greșelile filtrului la A139, A175 și A183. |
| 29 dec., 11:02, apoi 19:38:04 `f587cfe` și 19:38:50 `3bcef08` | Fișierul de mediu indică pornirea etapei Qwen. Sunt depuse răspunsurile, apoi analiza Qwen și a perechii. |
| `ace33d7`, `ec71e00`, `639ca82`, `bd0e976` | Analize ulterioare, scripturi descriptive și raport. Nu am identificat modificări ale deciziei finale, etichetelor sau răspunsurilor după depunerea lor. |

**Importantă — r. 116, 145, 206, 245 și 272–277.** Setul a fost creat după etapa agentului liber, dar înaintea încheierii explorării cu protecții. `note/raspuns_audit_cod.md`, rândul 22, precizează că la generalizările pentru cutii și numere în litere s-au folosit informații despre setul nou. Corectați cronologia și spuneți că datele au fost separate ca achiziții, dar unele particularități erau cunoscute la proiectare. Nu am găsit indicii că răspunsurile corecte au fost date modelelor.

**Importantă — r. 73–79, 189–194, 245, 272–275.** Metoda din 23 decembrie prevedea altă întrebare principală și permitea între etape doar corecturi de instrument (`metoda_protectii.md`, 32–55). Versiunea din 28 decembrie schimbă întrebarea, restrânge condițiile și adaugă două sisteme. Aceste abateri sunt în mare parte declarate. Mai mult, după primul calcul fără AI s-a încălcat explicit regula „După acest pas nu se mai schimbă nimic” din nota de la rândul 234. Remedierea listei era justificată. Marcați-o drept abatere și indicați ambele rezultate cu commiturile lor. Scrieți „limitele 2 și +9 au fost fixate înaintea rezultatelor, iar 20 a rezultat din 11 + 9 înaintea rulărilor cu modele”. Nu tratați 20 drept un prag absolut depus inițial.

**Importantă — r. 245, 268, 276.** Propoziția despre depunerea tuturor răspunsurilor înainte de citire este prea categorică. În `db0dfc6` apare explicit A124, iar `proba_finala.py`, rândul 71, afișează verdictul după fiecare dosar. Corectură propusă „Jurnalele complete au fost depuse înaintea notelor de bilanț. În timpul rulării Gemma a fost examinată conversația A124 pentru un răspuns gol. Regulile finale nu s-au schimbat după această examinare.”

**Minoră — r. 245 și 683.** `protectii.py`, rândurile 351–356, include în amprentă patru scripturi, selecția și datele de intrare. Nu include paza produsului, programul simplu, raportul final, fișierele cu etichete sau înțelegeri. `raport_proba_finala.py`, rândurile 62–65, verifică uniformitatea în interiorul fiecărui jurnal, fără a compara amprentele între modele și cu cea așteptată. La acest commit am verificat toate aceste egalități. Descrieți precis ce acoperă amprenta și verificați suplimentar identitatea modelului, condiției și setului la citire.

**Ce nu dovedește Git.** Succesiunea fișierelor susține stabilirea regulilor finale înaintea depunerii rezultatelor AI. Nu certifică ora reală a unei aprobări, momentul primei execuții locale, citirile fără editare, lipsa unor rulări nepublicate, data publicării pe server ori imposibilitatea rescrierii istoricului. Nici formularea „înainte de citire” din mesajul unui commit nu oferă singură acea garanție.

### Legătura cu auditurile anterioare

Auditul metodei și răspunsul lui au identificat separarea protecțiilor, selecția pe un lot mic, abținerea și definiția dovezii. Auditul codului și răspunsul lui tratează inclusiv numerele, unitățile, identificatorii, pierderea unei hotărâri și verificarea completitudinii. Ele nu validează implicit regulile scrise ulterior. La proba finală rămâne relevantă regula din `protectii.py`, 182–190, prin care existența unui număr într-un mesaj liber poate ajunge drept dovadă, chiar dacă numărul aparține altui produs.

Am însumat din `protectii_v2_raport.txt` perechile corecte / aprobări greșite din explorare. I dă 84/35, IB 79/27, IA 115/28 și IAB 112/21. Regula cu minimum 15 corecte pe 30 alege într-adevăr Qwen 9B, cu 25/2, înaintea Gemmei 12B cu 25/3 și a lui Qwen 4B cu 20/3. Raportul descrie corect alegerea. Nu am recalculat integral explorarea celor șapte din toate jurnalele ei.

## 5. Codul care schimbă verdicte

La r. 105–112, partea care combină voturile este implementată consecvent în `scripts/raport_proba_finala.py`, 25–45. Acordul tuturor pentru aprobare este necesar. Oprirea cere ca toate voturile să indice o problemă, fără să se ceară aceeași problemă. În rest, cazul merge la om. Nu am găsit o inversare a voturilor sau a pragurilor. Problemele sunt în datele pe care le primește decizia și în descrierea lor.

### F1. Importantă — un refuz devine acord

**Loc.** R. 110, 155, 319, 412–414 și 501. `paza_produs.py`, 74–75 și 95–101. `metoda_protectii.md`, 291.

**Dovadă.** La A139 clientul spune „Prefer sa nu. Trimiteti doar celelalte.” Expresia de refuz nu recunoaște „prefer să nu”, iar „trimiteți” este suficient pentru acceptare. Verificarea întoarce lista goală la OSB de 12. Gemma și reperul îndrăzneț aprobă greșit. La A107 se întâmplă același lucru cu PEX, dar acolo alte controale împiedică aprobarea.

**Corectură.** În raport, spuneți că eroarea aparține și filtrului. Pentru o versiune viitoare, verificați întâi negația și restrângerea la celelalte produse. Cereți confirmarea înlocuitorului concret sau trimiteți cazul la om. Adăugați teste pentru A107, A139 și răspunsul afirmativ „Se poate și așa” de la A205, pe care filtrul actual îl respinge.

### F2. Importantă — o cerere inițială rămâne valabilă după retragere

**Loc.** R. 110, 131–143, 321–322, 414 și 505. `paza_produs.py`, 88–102, în special 95.

**Dovadă.** O singură mențiune a produsului în orice mesaj al clientului încheie verificarea lui. La A129, A175 și A183, produsul a fost cerut, retras și totuși facturat. Toate trei trec filtrul. A183 este unica aprobare greșită a perechii. Programul verifică prezența în text, fără să stabilească dacă produsul a rămas în comanda finală.

**Corectură.** Descrieți verificarea ca aproximativă. În versiunea următoare, urmăriți modificările în ordine pentru fiecare produs. O retragere anulează cererea veche, iar o revenire explicită o poate reactiva. Dacă interpretarea e nesigură, factura merge la om. Acest exemplu contrazice și „mai rămâne numai omul” de la r. 505.

### F3. Importantă — reperul asociază prețul unui produs altui produs

**Loc.** R. 169, 200, 299, 360–362, 412 și 467. `doar_cod.py`, 55–67 și 98–99. `program_simplu.py`, 14–22.

**Dovadă.** Furnizorii separă frecvent ofertele prin punct și virgulă. Programul lasă mai multe produse în același fragment, extrage primul preț și alege apoi produsul cu cele mai multe cuvinte comune din întregul fragment. La A138, prețul șapei, 50,07, este pus la ciment, deși cimentul costă 30,02. La A205, prețul tubului, 28,30, este comparat cu mortarul de 15,58. La A203, suprafața de 2,22 m² este interpretată ca preț. Unsprezece dintre cele 13 facturi bune oprite de reper au un semnal de preț, cu mecanisme diferite.

**Corectură.** Spuneți cât de mult depinde rezultatul de acest reper. Pentru următoarea versiune, separați ofertele și legați prețul de produs și de unitate. Un preț propus și apoi retras nu trebuie tratat drept ultimul preț acceptat. La r. 299 se poate păstra diferența de 19, precizând exact programul de referință.

### F4. Importantă — A208 este blocată din alte motive decât cel adevărat

**Loc.** R. 110, 155, 343–348, 414. `paza_produs.py`, 59 și 95. `doar_cod.py`, 55–67, 92 și 98. `note/lista_produse.md`, intrarea PE-80-10.

**Dovadă.** Regula acceptă „polistiren expandat” sau grosimea de 10 fără să excludă EPS 100 atunci când pe factură este EPS 80. Ambele modele spun că factura este în regulă. Programul o blochează pentru cantitate și transport, deși acestea au fost convenite. La A106, transportul „70 lei” este de asemenea semnalat greșit. La A169, cei 90 lei sunt acceptați explicit. La A203, „livrarea” și „urcatul” formează împreună 130. Codul caută termenul „transport” și o sumă cu virgulă și două zecimale pe aceeași linie.

**Corectură.** Deosebiți oprirea unei facturi greșite de identificarea problemei reale. Verificați clasa EPS și unitățile, inclusiv sumele întregi. În lipsa certitudinii, raportați o valoare neclară. Corectarea izolată a unui fals semnal poate permite trecerea unei facturi greșite dacă produsul rămâne neverificat.

### F5. Minoră — diferența dintre cantitatea comandată și cea facturată

**Loc.** R. 108, 328, 400, 564–565. `protectii.py`, 242–253. `doar_cod.py`, 98–99.

**Dovadă.** Programul caută o cantitate facturată mai mare decât cea convenită. La A211, Gemma notează 16, factura conține 6, iar aprobarea este corectă. La preț, codul verifică egalitatea exactă, deși mesajul acceptă diferențe de cel mult 0,02 lei. Nu am identificat în lot un verdict schimbat de această toleranță.

**Corectură.** Scrieți „prețul corespunde, iar cantitatea facturată nu depășește cantitatea convenită și corespunde avizului”. Precizați unde se aplică toleranța și uniformizați codul în versiunea următoare.

### Verificare de sensibilitate făcută după rezultate

Am schimbat numai în memoria calculului de control două reguli, fără să ating fișierele originale. În primul caz, „prefer să nu” și „doar celelalte” nu mai confirmă oferta, iar „lăsați” și „scoateți” împreună cu numele unui produs îl trimit la verificare. În al doilea caz, punctul și virgula urmate de spațiu separă ofertele la fel ca virgula urmată de spațiu. Nicio regulă nu folosește ID-ul sau eticheta corectă. Am păstrat aceleași răspunsuri și am aplicat aceleași schimbări fiecărui sistem.

| Analiză, bune / greșite | Prevăzător | Îndrăzneț | Qwen | Gemma | Pereche | Minim de bune |
|---|---:|---:|---:|---:|---:|---:|
| Original | 11 / 0 | 31 / 11 | 30 / 4 | 30 / 4 | 30 / 1 | 20 |
| Refuzuri și retrageri | 11 / 0 | 31 / 7 | 30 / 3 | 30 / 1 | 30 / 0 | 20 |
| Separator suplimentar | 23 / 2 | 38 / 13 | 35 / 4 | 37 / 4 | 35 / 1 | 32 |
| Ambele intervenții | 23 / 1 | 38 / 9 | 35 / 3 | 37 / 1 | 35 / 0 | 32 |

Primul control modifică filtrul pe A107, A129, A139, A175 și A183. Al doilea introduce la prevăzător două aprobări greșite, A174 și A175. Cu separatorul adăugat, perechea câștigă 15 aprobări bune și pierde 3 față de acel reper, pentru un câștig net de 12. Este important să se raporteze și costul modificărilor favorabile.

**Implicație.** În acest lot, concluzia principală despre Qwen rezistă ambelor verificări. Faptul că doar perechea trece pragul depinde de modul în care este implementat filtrul de produs. Formulările suplimentare au fost alese după ce am văzut erorile. Ar fi incorect să le înlocuim retroactiv pe cele testate ori să prezentăm zero erori ca performanță validată.

## 6. Afirmațiile importante și corecturile editoriale

„Susținută” se referă la configurația și achizițiile studiate. „Parțial” înseamnă că există dovezi pentru o parte a afirmației sau că formularea depășește măsurarea. Gravitatea privește corectura necesară. Acolo unde nu există eroare, indic păstrarea textului.

### Rezumat și Abstract

| Loc | Evaluare și gravitate | Dovadă și corectură |
|---|---|---|
| 13, 38–40 | Parțial, importantă | Întrebarea literală cere zero erori. Regula admite două și cere un câștig de nouă. Întrebați dacă sistemul respectă ambele praguri. Nici perechea nu a obținut zero. |
| 15, 42 | Susținută pentru design | 120, 44/76, actele și ordinea se confirmă. Etichetele lipsesc din mesajele către modele. Păstrați. Pentru momentul fixării lui 20 aplicați corectura din §4. |
| 42, 206–208 | Parțial, minoră | Auditurile metodei și ale codului de rulare există. „Most of the code” nu are un numitor. Numiți exact conducerea modelului și verificarea dovezilor. Explorarea este exclusă din tabelele finale, dar a influențat designul. |
| 17–24, 44–51 | Susținută | Toate cele patru rânduri coincid. La primul scrieți „program prevăzător”, deoarece există și varianta îndrăzneață. Denumiți perechea „sistem secundar”. |
| 26, 53 | Parțial, importantă | La cele șapte facturi nu este o eroare aritmetică. Sunt erori privind acordul final și limite ale filtrului. Pentru Gemma nu există explicație verbală a aprobărilor. Scrieți ce a notat, fără a pretinde acces la cauza internă. |
| 26, 53 | Susținută la nivel de sistem, parțial la nivel de model, importantă | O eroare comună după filtre. La A109 și A118 ambele modele dau inițial undă verde. Menționați rolul listei Gemmei și al regulii în două dintre cele trei diferențe. |
| 53 | Susținută | Ratele și intervalele se confirmă. Precizați „dintre cele 76 de facturi greșite”. |
| 28, 55 | Parțial, importantă | Prudența are suport. Folosirea a două modele pentru plăți este o recomandare prea largă. Folosiți „merită testată ca ajutor pentru verificare, cu decizia de plată la om”. |
| 28, 55 | Susținută, clarificare minoră | Sunt 46 la om și alte 43 oprite. Explicați cele 89. Păstrați documentele fictive, ordinea și lipsa testului de cauzalitate. |

**Echivalență.** Cele două rezumate au aceleași cifre centrale, verdict, exemplu, aceeași ordine și aceeași recomandare. Engleza adaugă limba română, repozitoriul privat, auditurile, lipsa recenziei umane, excluderea explorării, procentele și intervalele. Româna spune mai explicit că lipsesc facturile reale. Recomand alinierea celor două, inclusiv denumirea reperului, rolul secundar al perechii și limita superioară de 7,1%.

### Discuție

| Loc | Evaluare și gravitate | Dovadă și corectură |
|---|---|---|
| 412 | Susținută descriptiv | 30/11 = 2,73, iar 4 este dublul limitei 2. Câștigul perechii față de Qwen este de trei erori evitate, fără aprobare bună pierdută. Precizați „al doilea model împreună cu regula de contradicție”. |
| 414 | Parțial, importantă | Cele trei duplicate ale Gemmei sunt A103, A117, A159. Cele trei conturi din note sunt A130, A140, A171. Qwen a lăsat A117 și A130. La nivelul sistemelor individuale au mers la om. Limitați „celelalte” la aprobările pe care le-ar fi dat modelele după controlul dovezilor. A208 arată că motivul programului poate fi eronat. |
| 420 | Susținută descriptiv | Prevăzătorul rezolvă toate cele 30 de tabele. A183 este comună. „Anticipat” este mai tare decât o observație descriptivă. Păstrați-l numai cu o trimitere datată. |
| 421 | Parțial, minoră | Sistemele și pragurile sunt documentate înaintea rezultatelor modelelor. Literatura consultată nu stabilește o premieră. Păstrați limitarea „în lucrările găsite”. |
| 422, 346–348 | Parțial, importantă | Fiecare dintre cele trei filtre finale contează în analiza pe răspunsuri fixe. Nu s-au eliminat ajutorul inițial, controlul dovezilor sau toate componentele programului. Înlocuiți „numai modelele” cu „fără cele trei filtre finale”. La r. 348, +8/+4 înseamnă eliminarea exclusivă a semnalelor de nepotrivire. Fără toate trei sunt +9/+9. |
| 423 | Parțial, minoră | Egalitatea la praguri se confirmă. Predicțiile sunt consemnate în nota de după rezultat, la rândul 321. Numiți-le așteptări relatate de autor dacă nu există o înregistrare anterioară. |
| 427–431 | Susținută ca limitare | O singură ordine și pereche, fără comparație umană. Înlocuiți „până la 7%” cu „intervalul de 95% ajunge la 7,1%”. Nu este un plafon garantat. Proporția facturilor bune și complexitatea mesajelor din firme nu sunt măsurate aici. |
| 435–441 | Susținută ca ipoteză | Sunt trei diferențe, o singură sămânță și formulări repetitive. Studiul nu distinge două modele de două încercări și nici efectul ordinii. Păstrați statutul ipotetic. |
| 447–448 | Susținută în lot | Reguli utile la conturi și duplicate. Filtrul de contradicție intervine la patru propuneri Gemma, dar numai la A109 și A118 este singurul filtru decisiv. Precizați că le-a trimis la om. |
| 449–452 | Parțial, importantă | Ordinea inversă și influențarea reciprocă nu sunt testate. Al doilea model poate fi omis **pentru scopul strict al aprobării**. La A113, A129, A176, A181 și A184, între cele 42 eligibile, a doua opinie ar fi necesară pentru a confirma oprirea unanimă. 46/120 = 38,3% au mers direct la om. |
| 458–460 | Susținută | Păstrând aprobările bune, 4 devine 2 prin eliminarea a două erori, iar 1 devine 3 prin adăugarea a două. Fără contradicție perechea chiar ajunge la 3. |
| 464–467 | Parțial, importantă la 466 | Acoperirea listei, diferența dintre dovadă și logică, precum și sensibilitatea la reper se confirmă. Alternativa cu ordinea inversă exista în `dfac56c`, nota metodei, rândul 218. Scrieți „Ordinea inversă fusese luată în calcul, dar efectul ordinii nu era o analiză planificată”. |
| 471–476 | Susținută ca delimitare | Sunt întrebări deschise. Nu impun rulări suplimentare pentru publicarea studiului actual. |

### Concluzia raportului

| Loc | Evaluare și gravitate | Dovadă și corectură |
|---|---|---|
| 501 | Susținută numeric | 30/4, 30/4, 30/1 și aceeași mulțime de 30. Păstrați concluzia principală și identificați reușita secundară. |
| 501 | Parțial, importantă | „Toate regulile” înseamnă cele trei filtre finale testate. Pe mesajele autorului, programul a lăsat o singură factură bună eligibilă. Nu atribuiți diferența stilului uman. |
| 503 | Susținută cu precizare minoră | Ordinea se confirmă. Folosiți „la toate aprobările greșite rămase” și păstrați cauza deschisă. |
| 505 | Prima propoziție este susținută în lot, a doua este nesusținută, importantă | La A183, ambii au greșit, iar filtrul bazat pe retragere putea împiedica aprobarea. La A109 și A118 a făcut-o deja comparația prin cod. Scrieți „Acordul celor două modele poate ascunde o greșeală comună. Sunt utile verificările independente și controlul uman.” |

### Alte trei precizări de reproducere

- **Minoră, r. 380–382.** Confirm 27 de răspunsuri tăiate la 22 de facturi și lipsa suprapunerii cu cele patru aprobări greșite ale lui Qwen. La A139 și A175 apare problema înaintea tăierii. Mediile de 7,6 și 3,0 minute sunt doar pentru prima etapă. Cu reluările, ca la §6.7, sunt 8,22 și 3,07. Adăugați „fără reluările de după respingere”. La A106, jurnalul arată 8.116 + 76 = 8.192 de tokeni, iar oprirea consemnată este „text fără hotărâre”.
- **Importantă, r. 384 și 495.** În proba finală Gemma am numărat 2 răspunsuri goale din 13 după o respingere și 0 din 144 după unealtă fără respingere anterioară. A124 și A220 au primit o nouă propunere, respinsă și ea, deci ambele au mers la om. Cu jurnalele locale de explorare pe care le-am putut identifica am reconstituit 3/18 și 0/612. Pentru 0/654 nu am reconstituit diferența de 42. `scripts/exploratoriu/gandire_gemma.py` caută cu tipare de nume și poate adăuga rezultate din alt studiu. Nu le-am inclus. Nu declar 654 fals. Recomand cifrele probei finale în corp, iar pentru total lista exactă de fișiere și contribuția fiecăruia.
- **Minoră, r. 264, 344, 487 și 495.** În nota metodei, rândul 315, apar 8 erori comune „fără program”. Sunt 10 înaintea filtrului de contradicție și 8 după el. Precizați etapa. Adăugați `ce_a_inteles_modelul.py` pentru §6.9 și `data/nou_acord.json` ca intrare. După integrarea evaluării, actualizați afirmația că cifrele și regulile nu au fost auditate, păstrând distincția dintre audit asistat de AI și recenzie umană.

## 7. Ordinea pașilor și interpretarea perechii

### Factura înaintea comenzii

**Evaluare generală — descriere în mare parte corectă, cu două precizări importante.** R. 28, 55, 388–406, 427, 435, 449, 475, 480 și 503 precizează repetat că s-a încercat o singură ordine. Raportul nu exagerează această slăbiciune când spune că efectul este posibil. O minimalizează local când transformă comportamentul sistemului într-o recomandare generală despre două modele și când nu arată ce cazuri lipsesc din tabelul 6.9.

`protectii.py`, 79–107 și 267–271, arată că primul mesaj oferă simultan produsele, cantitățile, prețurile, comparația cu avizul, calculele, conturile și uneori prețuri istorice. În toate cele 240 de jurnale comanda vine ulterior. Sistemul cere și completarea listei pornind de la rândurile facturii, inclusiv pentru un produs care ar fi trebuit eliminat. Astfel, ordinea, informația oferită și forma răspunsului sunt legate.

**Ce rămâne valid.** Numărul aprobărilor, nereușita principală și trecerea perechii pe această configurație. **Ce nu se poate deduce.** Efectul cauzal al facturii, incapacitatea generală de a înțelege româna, avantajul sigur al ordinii inverse sau faptul că două modele sunt necesare în orice configurație.

**Alte explicații pentru §6.9, toate compatibile cu datele**

1. Când documentele coincid, transcrierea facturii și înțelegerea corectă produc același răspuns. Cele 801 de câmpuri nu diferențiază strategiile.
2. Cazurile cu valori diferite includ renegocieri, corecții și livrări parțiale. Sunt semantic diferite de multe dintre cazurile fără conflict. Dificultatea singură poate explica o parte din diferență.
3. „Oferta” poate fi legată de ultimul preț menționat, iar vorbitorii pot fi confundați. La A127, Qwen atribuie firmei replica furnizorului. La A118 introduce o acceptare pe care mesajele nu o conțin.
4. Avizul confirmă adesea cantitatea facturată, iar verificările aritmetice repetă că sumele se potrivesc. Aceste informații pot favoriza factura chiar dacă este corect citită ordinea replicilor.
5. La A138 și A211, cantitatea convenită total și cantitatea livrată acum sunt ambele adevărate. La A106, prețul pe m² și cel pe cutie folosesc unități diferite. O nepotrivire numerică nu indică automat o eroare de înțelegere.
6. La A220, prețul este în istoric. Pot interveni recuperarea unei valori vechi și alegerea facturii anterioare, nu doar lectura mesajelor.
7. Formulările repetate și singura rulare fac posibil ca trei erori să reflecte același tipar. A109 și A160 au finaluri echivalente după normalizarea diacriticelor, dar alte produse, prețuri și începuturi. Sunt exemple utile, fără valoarea unei comparații controlate.

**Corectură importantă la r. 390–406.** Precizați cele 413 poziții comune, cele 13 produse neconvenite și cele 14 transporturi excluse, comenzile în tabel și diferența dintre cantitatea totală și cea livrată. Un titlu mai precis ar fi „Când factura și comanda diferă, ce valoare notează modelul?”. Comparația propusă la r. 406 ar putea testa influența conținutului facturii. Pentru a izola strict ordinea ar trebui, separat, aceleași informații în ordine inversă. Nu este necesară o probă nouă pentru publicarea observației descriptive.

### Cât valorează „reușita”

**R. 305–307, 428, 437–441, 456–460 și 486 sunt prudente. R. 24–28, 51–55 și 501 merită aceeași precizie.** Perechea a fost prevăzută înainte de rezultatele modelelor. Nu este o combinație inventată după ce s-a observat suprapunerea. Era însă secundară, dintre trei sisteme dependente, iar programul și exemplele erau comune.

Pragurile sunt reguli de decizie pe acest lot. Nu aș aplica retroactiv o corecție pentru trei teste unor simple numărători. Dacă se dorește o afirmație despre superioritatea generală a sistemului ales dintre trei, numărătorile și testul pentru facturile bune nu sunt suficiente. În plus, șansa de a găsi măcar un sistem favorabil nu se calculează ca pentru trei încercări independente.

Perechea are o eroare. Încă una ar fi lăsat-o la limita permisă, încă două ar fi făcut-o să eșueze. La fiecare sistem individual, eliminarea unei erori nu ajunge, eliminarea a două ajunge. Aplic același criteriu în ambele sensuri. Limita pe lot este 2/76 = 2,63%. Intervalele individuale și cel al perechii includ această valoare. Rezultatele nu stabilesc nici că rata viitoare a fiecărui model este sigur peste limită, nici că rata perechii este sigur sub ea.

Pentru cine ia decizia de plată, întrebarea poate fi și ce fracție din **aprobări** a fost greșită. În acest lot au fost 1/31 = 3,23% la pereche și 4/34 = 11,76% la fiecare sistem individual. Nu sunt aceleași mărimi cu 1/76 și 4/76. Nu le-aș extrapola unei firme.

## 8. Verificarea bibliografiei [2]–[11]

Am încercat toate cele zece legături din raport. GitHub și PubMed s-au deschis. Pentru cele șapte preprinturi, redirecționările doi.org nu s-au deschis în instrumentul disponibil. Am verificat lucrările după identificatorul arXiv, folosind paginile, textele sau rezumatele indexate accesibile. Identificatorii corespund titlurilor. Nu pot certifica funcționarea redirecționărilor DOI. Nu am motive să le declar greșite.

| Nr. și loc | Identitate și acces | Afirmație verificată și corectură |
|---|---|---|
| [2] r. 89, 513 | [mmerlyn, invoice-review-agent](https://github.com/mmerlyn/invoice-review-agent) și [experimentele din noiembrie](https://github.com/mmerlyn/invoice-review-agent/blob/main/docs/experiments_2026-11.md). Nume și autor de cont corecte. | **Susținută.** În tabelul „fresh”, 206 facturi, toate metodele au zero aprobări greșite. În „hard”, 100 facturi, regulile și varianta cu reguli întâi lasă patru schimbări de cont din note. Agentul singur are zero. **Minoră.** Pentru copia din 29 noiembrie indicați un commit, deoarece legătura curentă nu dovedește ce versiune a fost consultată atunci. |
| [3] r. 89, 515 | [FinRCA-Bench: Benchmarking Evidence Retrieval and Reasoning for Financial AI Systems](https://arxiv.org/abs/2608.18534), Pratik Ghawate. Titlu și autor corecte. Am putut consulta rezumatul indexat. | **Susținută.** 2.250 de situații sintetice și creșterea de la 2,05% la 72,44% cu modelul și instrucțiunile fixe. **Minoră.** Precizați că este acuratețea clasificării exacte în 16 clase. |
| [4] r. 91, 517 | [When Multi-LLM Agreement Misses Shared Errors: Evidence from Debt Covenants in 10-K Filings](https://arxiv.org/abs/2611.37296), A. Orhun Gun. Identitate corectă. Am consultat și secțiunea despre verificarea documentelor. | **Susținută.** Patru modele, 15.600 de documente în analiza principală, estimare ponderată de 5,2% între negativele unanime, 16 omisiuni din eșantion atribuite regulilor comune. **Minoră.** „Se estimează 5,2%” diferențiază estimarea de o numărătoare pe toate documentele. |
| [5] r. 91, 519 | [When Is Accuracy Enough? Verifiers as Replacements versus Verifiers as Tests under Correlated AI Experts](https://arxiv.org/abs/2612.28564), Md Shihabul Islam Shovo, Nishi Kanta Paul, Guanghui Wang. Titlu și autori corecți. Text și rezultate consultate. | **Susținută cu nuanță minoră.** Când dezacordul duce la abținere, contează și alarmele false, și erorile comune. Modelele L3 și L4 au acurateți apropiate, diferență de 0,6 puncte. Egalitatea exactă apare în simulare. Scrieți „aproape la fel de exacte”. |
| [6] r. 93, 521 | [Trusting the Tool: Asymmetric Deference of LLM Vulnerability Auditors to Static-Analysis Evidence](https://arxiv.org/abs/2610.32876), ZhiHong Liu și Shuyao Gao. Titlu și autori corecți. Rezumat și text indexat consultate. | **Parțial, minoră.** Scăderea maximă de 19 puncte este corectă. Înlocuiți „alarmele false, nu” cu „pentru alarmele false nu s-a observat o scădere semnificativă a acurateței”. |
| [7] r. 196, 523 | [Improved confidence intervals for the difference between binomial proportions based on paired data](https://pubmed.ncbi.nlm.nih.gov/9839354/), R. G. Newcombe, 1998, 17(22), 2635–2650. [Textul articolului](https://www.eiti.uottawa.ca/~nat/Courses/csi5388/Newcombe.1998.pdf). | **Susținută.** Metoda 10 corectează coeficientul de asociere, conform formulei aplicate. Păstrați referința. Pentru reproductibilitate, numiți metoda 10 și în raport. |
| [8] r. 384, 525 | [Gemma 4 tool chat template: with enable_thinking=false, no empty thought channel after a tool response](https://github.com/vllm-project/vllm/issues/66430). Autorul sesizării este **fysoul17**, proiectul este vLLM. Pagina s-a deschis. | **Parțial, importantă.** Sesizarea descrie lipsa blocului gol închis după un răspuns de unealtă, testată cu Gemma 4 26B-A4B pe vLLM. În 110/110 continuări modelul a scris singur blocul gol. Nu documentează direct blocajul 12B din LM Studio. Citați autorul și titlul real, apoi spuneți „un comportament al șablonului ar putea fi relevant, cauza locală rămâne necunoscută”. |
| [9] r. 95, 527 | [Grounded but Not Immune: Confirmation Bias in Agent-as-a-judge](https://arxiv.org/abs/2611.05662), Drake Benjamin Brown, Khushbu Pahwa, Yubin Ge și colaboratorii. Identitate corectă. Am putut consulta rezumatul indexat, fără acces complet la articol. | **Susținută pentru afirmația principală.** Până la 40% dintre verdictele corecte pot fi răsturnate de o indicație falsă atribuită unei autorități. **Minoră.** Tratați replica românească drept exemplu parafrazat. Nu am confirmat formularea literală a stimulului. |
| [10] r. 95, 529 | [When Context Changes the Reading: Causal Audits of Document Transcription](https://arxiv.org/abs/2612.00531), Hitansh Paliwal, Rasvik Kudum, Romaisa Fatima și colaboratorii. Titlu și autori corecți. [PDF accesibil](https://arxiv.org/pdf/2612.00531). | **Susținută.** Sumele învecinate pot schimba transcrierea aceleiași imagini a totalului în condiții controlate de degradare. Păstrați diferența dintre transcriere vizuală și interpretarea conversațiilor. |
| [11] r. 95, 531 | [AnchorBench: A Multi-Pathway Benchmark for the Anchoring Effect in LLMs](https://arxiv.org/abs/2608.14320), Yiderigun Borjigin, Alexander Hermann, Christian Cyron și Roland Aydin. Identitate corectă. Rezumat și text indexat consultate. | **Susținută.** Sunt 14 modele. Influența valorii inițiale variază cu modul de prezentare și plauzibilitatea ei. Păstrați formularea ca precedent pentru ipoteză. |

Lucrările [6] și [9]–[11] fac plauzibilă o influență a contextului. Niciuna nu stabilește mecanismul erorilor din această probă. Atribuirea de la r. 97 este rezonabilă cât timp rămâne limitată la lucrările găsite.

## 9. Text propus și decizie editorială

**Variantă pentru partea finală a Rezumatului**

> Am stabilit că un sistem trece proba dacă aprobă cel mult două dintre cele 76 de facturi greșite și cu cel puțin nouă facturi bune mai mult decât cel mai bun program fără AI care respectă aceeași limită. Programul ales ca reper a aprobat 11 facturi bune și nicio factură greșită, așa că sistemele cu AI trebuiau să aprobe cel puțin 20 de facturi bune.
>
> Sistemul principal, cu Qwen, a aprobat 30 dintre cele 44 de facturi bune și 4 dintre cele 76 greșite. Gemma a avut același rezultat. Perechea, evaluată ca sistem secundar, a aprobat aceleași 30 de facturi bune și o singură factură greșită. A oprit 43 de facturi și a trimis 46 unui om. În două dintre cele trei cazuri în care perechea a evitat o aprobare greșită a lui Qwen, și Gemma spusese că factura era bună, dar programul a observat că prețul notat de ea era altul decât cel facturat.
>
> Perechea a trecut proba pe aceste documente fictive. Rezultatul depinde de câteva facturi și de regulile programului. Pentru aprobările greșite ale perechii, intervalul de încredere de 95% este 0,2–7,1%. Modelele au văzut factura înaintea comenzii. Nu știm dacă ar fi greșit la fel în ordinea inversă. Datele justifică testarea sistemului ca ajutor pentru verificare, cu decizia de plată păstrată la om.

### Ce mi-ar fi schimbat verdictul

Aș fi recomandat publicarea fără corecturile importante dacă textul ar fi separat deja rezultatele sistemului de contribuția modelelor, ar fi raportat limitele concrete ale reperului și ale filtrului, ar fi prezentat exact cronologia și ar fi restrâns recomandarea practică. Aș fi recomandat nepublicarea în forma evaluată dacă găseam, de exemplu, răspunsuri corecte oferite modelelor, selectarea ascunsă a cazurilor, reguli decisive schimbate după rezultatele AI și prezentate ca anterioare sau o nereproducere care inversa verdictul principal. Nu am găsit asemenea dovezi.

Pentru publicarea rezultatului descriptiv nu cer rulări noi. O afirmație că ordinea a cauzat greșelile, că sunt necesare două modele sau că aprobarea automată este sigură ar necesita alte dovezi. Aceste afirmații pot fi evitate acum.

**Verdict final — publicabil după corecturi.**

