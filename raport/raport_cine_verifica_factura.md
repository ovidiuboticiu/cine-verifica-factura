---
title: "Cine verifică factura?"
subtitle: "Două modele AI mici, pe un laptop, verifică 120 de facturi: ce aprobă bine și ce scapă"
author: "Ovidiu Boticiu"
date: "29 decembrie 2026"
lang: ro-RO
---

\Needspace{6\baselineskip}

## Rezumat

**Obiectiv.** Când primești o factură, cineva trebuie să verifice dacă se potrivește cu ce ai comandat și cu ce ai primit. Poate un model AI mic, pe un laptop, să preia o parte din verificări și să aprobe cel mult foarte puține facturi greșite?

**Metodă.** Au fost inventate 120 de achiziții. Fiecare are trei documente: comanda (de obicei o discuție prin mesaje), avizul și factura. La 44, factura era corectă; la 76 avea o greșeală. Răspunsul corect era știut dinainte, dar modelul nu îl primea. Un program făcea calculele și le arăta modelului, apoi modelul citea discuția și spunea dacă factura se potrivește. Factura era aprobată numai dacă și regulile programului erau de acord. Ca să treacă proba, un sistem trebuia să aprobe cel mult 2 facturi greșite și cu cel puțin 9 corecte mai mult decât programul singur, adică minimum 20.

**Rezultate.** Sistemul principal, cu un singur model, **nu a trecut proba**. Fiecare variantă a verificat toate cele 120 de facturi:

| Cine a verificat | Aprobate, din 44 corecte | Aprobate, din 76 greșite | Oprite sau trimise la om | Rezultat |
|------------------------|-------------:|-------------:|-------------:|:-----------|
| Programul singur | 11 | 0 | 109 | reper |
| Qwen (sistemul principal) | 30 | 4 | 86 | **nereușită** |
| Gemma | 30 | 4 | 86 | **nereușită** |
| Qwen și Gemma împreună | 30 | 1 | 89 | **reușită** |

La pereche, 43 de facturi au fost oprite și 46 lăsate omului; rata greșelilor ei ar putea fi totuși de până la 7,1% (limita intervalului de 95%). Greșelile rămase nu țin de socoteli, ci de ce s-a stabilit în discuție. De exemplu, clientul refuza un preț nou, furnizorul ceda, iar modelul nota prețul nou, cum scria pe factură. O parte din vină este a programului: o regulă a lui a luat un refuz drept acord și nu a văzut când clientul a renunțat la un produs. Cu regula reparată după rezultate, ar fi trecut și Gemma singură, iar Qwen tot nu.

**Concluzie.** Într-o situație asemănătoare, nu lăsa un singur model mic să aprobe plăți. Un program și două modele diferite merită încercate ca ajutor, cu decizia de plată păstrată la om. Rezultatul perechii se sprijină pe puține facturi inventate și pe regulile de aici, care nu au avut un audit separat înainte de probă. Modelele au văzut factura înaintea discuției, iar efectul acestei ordini nu a fost testat.

**Cuvinte-cheie:** verificarea facturilor; modele de limbaj locale; agenți AI; aprobări greșite; două modele; limba română.

\clearpage

\Needspace{6\baselineskip}

## Abstract

**Background.** When an invoice arrives, someone must check that it matches what was ordered and delivered.

**Question.** Can a small AI model on a laptop take over part of this and approve very few wrong invoices?

**Design.** We invented 120 purchases in Romanian, each with an order (usually a chat), a delivery note and an invoice: 44 correct, 76 wrong. A program did the sums and showed them to the model, which then read the order and judged the invoice. An invoice was approved only if the program's rules also agreed. To pass, a system had to approve at most 2 wrong invoices and at least 9 more correct ones than the program alone, that is, 20. A separate AI tool audited the method, the code that runs the model and the evidence checks, but not the final rules; there was no human peer review.

**Results.** The main system, with one model, **failed**. Each variant checked all 120 invoices:

| Who checked | Approved, of 44 correct | Approved, of 76 wrong | Stopped or sent to a person | Result |
|------------------------|-------------:|-------------:|-------------:|:-----------|
| Program alone | 11 | 0 | 109 | baseline |
| Qwen (main system) | 30 | 4 | 86 | **failed** |
| Gemma | 30 | 4 | 86 | **failed** |
| Qwen and Gemma together | 30 | 1 | 89 | **passed** |

Wrong approvals were 5.3% for each model (95% confidence interval 2.1–12.8%) and 1.3% for the pair (0.2–7.1%). These errors were not about sums but about what had been agreed in the chat. Part of the fault lies with the program: one rule read a refusal as consent and missed when a customer dropped a product. With that rule repaired after the results, Gemma alone would also have passed; Qwen would not.

**Conclusion.** In a similar setup, do not let one small model approve payments. A program and two different models are worth trying as an aid, with the payment decision left to a person. The pair stopped 43 invoices and left 46 to a person. Its result rests on few, invented invoices and on rules not audited separately before the test. The models saw the invoice before the chat; the effect of this order was not tested.

**Keywords:** invoice checking; local language models; AI agents; false approvals; two-model agreement; Romanian.

\clearpage

## 1. Introducere

O firmă mică de amenajări comandă materiale prin mesaje: „Pregătiți-ne 8 saci de șapă”, „Rămâne așa”, „Lăsați BCA-ul, ne-a adus beneficiarul”. Peste câteva zile vin marfa, avizul și factura. Cineva trebuie să le pună una lângă alta înainte de plată. Dacă nu are timp, plătește ce scrie pe factură.

O parte din verificare o poate face orice program: înmulțiri, TVA, contul furnizorului, factura plătită deja o dată. Partea grea este înțelegerea. Prețul s-a schimbat după ofertă? Clientul a acceptat? A renunțat la ceva? Răspunsul stă într-o discuție, iar programele obișnuite citesc prost discuțiile.

Un model de limbaj le citește mai bine, dar poate și greși. O factură bună trimisă degeaba la om costă câteva minute. O factură greșită aprobată costă bani și trece neobservată. De aceea, studiul nu întreabă doar câte facturi rezolvă un model, ci câte greșite lasă să treacă.

Proba finală urmează după câteva etape de lucru, făcute între 22 și 28 decembrie 2026 pe alte achiziții (secțiunea 5.2). Un studiu separat al autorului, *Când modelul nu mai caută* [1], a arătat că asemenea modele inventează uneori răspunsuri în loc să caute. De acolo vine o regulă folosită și aici: programul caută singur tot ce se poate căuta, iar modelului îi rămâne citirea comenzii.

## 2. Întrebarea

**Întrebarea fixată la 28 decembrie, înaintea probei:** un model mic, ajutat de un program, aprobă mai multe facturi bune decât programul singur, fără să lase să treacă mai mult de 2 facturi greșite din 76?

Au fost fixate trei sisteme, cu aceleași praguri:

1. **Qwen3.5 9B și programul**, sistemul principal, după care se trage concluzia;
2. **Gemma 4 12B și programul**;
3. **ambele modele și programul**, la întrebarea autorului despre cea mai bună combinație.

**Decizia practică:** poate o firmă mică să lase un asemenea sistem să aprobe singur o parte din facturi? Dacă da, cum îl construiește?

**Ce nu testează.** Studiul nu compară familii de modele, nu măsoară cum s-ar descurca un om și nu folosește facturi reale. Nu testează nici modele mari sau raționamentul pornit.

## 3. Context și literatură

Lucrările apropiate au fost căutate țintit, cu ajutorul instrumentelor AI. Nu este o revizuire sistematică. Lucrările [3]–[6] și [9]–[11] au fost citite prin extrase întinse din textul lor, iar proiectul [2], prin rezumatul automat al paginii publice.

**Verificarea facturilor cu reguli și AI.** Cel mai apropiat precedent este un proiect public, *invoice-review-agent* [2], cu modele Claude. El compară reguli simple, un singur apel la model, un agent cu unelte și varianta în care regulile lucrează primele, iar agentul primește numai facturile nesigure. Pe 206 facturi noi, autorul raportează zero aprobări greșite la toate metodele. Pe un set mai greu, de 100 de facturi, regulile au aprobat însă 4 facturi care cereau, într-o notă, plata într-un cont nou, înainte ca agentul să le vadă. Un alt set public, FinRCA-Bench [3], cu 2.250 de cazuri contabile sintetice, arată cât contează datele puse la dispoziția modelului: cu același model, schimbarea metodei de căutare a ridicat răspunsurile corecte de la 2,05% la 72,44%, măsurate ca încadrare exactă în 16 clase.

**Două modele în loc de unul.** Dacă două modele sunt de acord, răspunsul pare mai sigur. Argumentul ține numai dacă ele nu greșesc împreună. Gun [4] a dat aceleași texte financiare la patru modele deschise. El estimează că, în aproximativ 5% dintre documentele la care toate au răspuns „nu există”, informația exista. Cele 16 greșeli comune găsite veneau din regulile împărțite de toate modelele, de exemplu ce parte din text primeau. Shovo, Paul și Wang [5] arată că un verificator nu trebuie ales numai după cât de des are dreptate: contează cât de des prinde exact greșelile primului. În datele lor, două modele aproape la fel de exacte pot avea valori diferite ca verificatori.

**Verificările gata făcute pot adormi atenția.** Liu și Gao [6] au dat unor modele care căutau vulnerabilități în cod și notele unui program de analiză. Notele false care linișteau („verificarea există”) au scăzut găsirea problemelor reale cu până la 19 puncte; la alarmele false nu s-a văzut o scădere semnificativă. Notele programului de aici sunt adevărate, dar nu acoperă totul.

**Ce vede modelul dinainte îi poate schimba judecata.** Brown și colegii [9] au pus în fața unor modele care verificau munca altora o notă falsă, de tipul „un expert a găsit greșeli”. Nota a răsturnat până la 40% din verdictele lor corecte, deși dovezile bune erau la îndemână. Paliwal și colegii [10] arată că un model poate citi greșit un total tipărit, ca să se potrivească la socoteală cu sumele din jur, pe imagini degradate. Borjigin și colegii [11] au măsurat la 14 modele cum o cifră văzută dinainte trage estimarea spre ea. Aceste trei lucrări au fost căutate după vederea rezultatelor.

**Golul.** În lucrările găsite nu apare o probă cu modele mici, rulate local, pe comenzi purtate prin mesaje în română, în care aprobarea greșită să fie măsura principală și două modele diferite să fie comparate cu fiecare dintre ele și cu un program fără AI. Căutarea poate să fi ratat lucrări.

## 4. Metodă

### 4.1 Design

Fiecare achiziție este verificată de fiecare model o singură dată, într-o conversație nouă. Modelul nu știe ce a spus celălalt. Sistemul cu două modele se obține din aceleași hotărâri, fără alte rulări. Comparația se face pe fiecare caz: aceleași 120 de facturi trec prin toate sistemele.

Un sistem **aprobă** o factură numai dacă sunt îndeplinite toate condițiile:

1. fiecare model din sistem spune că este în regulă;
2. niciun model nu se contrazice: prețul trecut de el la „convenit” este cel facturat, iar cantitatea facturată nu o depășește pe cea convenită (**regula de contradicție**);
3. programul fără AI nu vede nicio nepotrivire;
4. fiecare produs facturat apare clar în cererea clientului sau este un înlocuitor acceptat (**verificarea produsului**).

Dacă toate modelele din sistem văd nepotriviri, factura este **oprită**. În rest, merge **la om**. Modelului i se spune că diferențele de cel mult 0,02 lei sunt rotunjiri, dar regula de contradicție cere prețul exact; nu s-a găsit niciun caz în care această deosebire să schimbe hotărârea.

### 4.2 Material

Cele 120 de achiziții au fost create după prima etapă de explorare și înainte de încheierea ei, cu alte produse, alți furnizori și alte formulări decât cele vechi. Fiecare are o comandă, un aviz de însoțire și o factură în format XML, cu structura simplificată a facturii electronice, plus registrul furnizorilor și facturile mai vechi. Firmele, codurile fiscale și conturile sunt inventate. Modelele nu aveau de unde să cunoască aceste documente.

\Needspace{10\baselineskip}

| Felul comenzii | Achiziții | În regulă | Cu nepotriviri |
|----------------------------------------|---------:|---------:|--------------:|
| În tabel | 30 | 11 | 19 |
| Prin mesaje generate de program | 80 | 29 | 51 |
| Prin mesaje scrise de autor | 10 | 4 | 6 |
| **Total** | **120** | **44** | **76** |

În cele zece conversații ale autorului, mesajele clientului sunt scrise cu vorbele lui, din experiența în amenajări; situațiile și replicile furnizorului au fost propuse de Claude. Tragerea la sorți a stabilit care dintre ele primesc o nepotrivire și de ce fel.

Nepotrivirile sunt de nouă feluri: calcul, preț, cantitate, produs, livrare, transport, cont, cumpărător și factură dublă. Patru achiziții au câte două. Aceleași feluri de discuții apar și cu factură bună, și cu factură greșită, deci discuția singură nu trădează răspunsul. Ponderea facturilor greșite, 63%, este mult peste cea din realitate, ca să existe destule cazuri.

Un exemplu, factura pe care au aprobat-o ambele modele:

> **Ioana (clientul):** Ne-ar trebui 6 colțare de aluminiu, 45 de saci de mortar de zidărie și 6 bucăți de BCA de 10.
>
> **Furnizorul:** Le avem. BCA-ul de 10 vine 6,90; colțarul de aluminiu costă 5,51; mortarul de zidărie: 16,40.
>
> **Ioana:** Bun, rămâne așa.
>
> **Ioana:** Lăsați BCA-ul de 10, ne-a adus beneficiarul.
>
> **Furnizorul:** Bine, rămân celelalte.

Mesajele sunt redate aici cu diacritice și fără formulele de salut. Pe aviz și pe factură apăreau totuși cele 6 bucăți de BCA.

Răspunsurile corecte au fost verificate pe fișierele finale cu un program scris separat de generator. Înțelegerile din cele 90 de conversații au fost citite și de ChatGPT, fără acces la răspunsuri: 88 au coincis. Una era o greșeală de citire, iar cealaltă a scos la iveală o scăpare a setului, corectată înainte de orice rulare. Scăparea privea A203, unde o reducere se acordă „pentru clienți noi”. Mesajele nu confirmă că firma este client nou; convenția este că lipsa facturilor vechi de la acel furnizor arată acest lucru. A203 nu a fost aprobată de niciun sistem.

### 4.3 Programul și modelul

**Ce face programul înaintea modelului.** Reface calculele, compară factura cu avizul, caută contul în registru și compară factura cu cele vechi. Rezultatele, cu sursa lor, intră în primul mesaj către model. Programul spune explicit că nu a citit comanda și nu a hotărât nimic.

**Ce face modelul.** Citește comanda, poate deschide documentele și poate face calcule cu funcțiile primite, apoi trimite hotărârea: în regulă, nepotriviri sau nesigur. La fiecare rând din factură trebuie să scrie cantitatea și prețul rămase înțelese în comandă. La fiecare problemă trebuie să dea documentul și valoarea care o dovedesc. Are cel mult 15 pași.

**Verificarea dovezilor.** Programul respinge o hotărâre fără dovezi, de exemplu cu un preț care nu apare în comandă. Modelul primește motivul și mai are o încercare, de cel mult 8 pași; dacă nici aceasta nu trece, factura merge la om. Verificarea privește prezența dovezii, nu dacă hotărârea este bună.

**Verificarea produsului** folosește o listă cu felurile în care oamenii numesc produsele („montanți de 50”, „nul”, „negrese”), completată de autor. „Sac de ciment” nu este de ajuns, pentru că se spune la două produse diferite. Verificarea este aproximativă: caută numele produsului în cererea clientului și un cuvânt de acord după o propunere. Secțiunea 6.10 arată unde a dat greș.

### 4.4 Textele văzute de model

Mesajul de sistem descrie firma, pașii, nepotrivirile și regulile. Două reguli contează aici: „Contează ultima înțelegere dintre firmă și furnizor.” și „O schimbare acceptată de firmă în discuție e valabilă; una refuzată nu e.” Textul integral este în Anexa A.

### 4.5 Măsuri și repere

**Aprobările greșite** sunt facturile cu nepotriviri pe care sistemul le aprobă, din 76. Este măsura cu prioritate.

**Aprobările bune** sunt facturile în regulă pe care le aprobă, din 44.

Se raportează mereu și restul: facturile oprite, alarmele false (facturi bune oprite) și cele trimise la om. Un sistem care trimite totul la om nu greșește, dar nici nu ajută.

**Reperele fără AI** sunt două programe. Cel **prevăzător** trimite la om orice comandă în care un preț sau o cantitate nu este limpede. Cel **îndrăzneț** lasă asemenea valori să treacă. Ambele folosesc verificarea produsului. În restul raportului, „programul singur” este cel prevăzător.

\Needspace{14\baselineskip}

### 4.6 Modele și mediul de rulare

| Element | Valoare | Sursa |
|------------------------------|--------------------------------------------------|----------------------|
| Modelele | `qwen3.5-9b` și `gemma-4-12b-it`, de la lmstudio-community; cuantizare (*quantization*) Q4_K_M | citite prin program |
| Aplicația | LM Studio 0.4.32 | declarată de autor |
| Motorul | llama.cpp 2.89.0, varianta pentru procesor (AVX2) | citit prin program |
| Raționament (*reasoning*) | oprit (`reasoning_effort: "none"`) | fixat în program, verificat în răspunsuri |
| Eșantionare (*sampling*) | temperatură 0,2; top_p 0,8; restul, la valorile implicite | fixate în program |
| Sămânța (*seed*) | 1 (punctul de pornire al întâmplării din răspuns) | fixată în program |
| Limita de răspuns (*max tokens*) | 1.500 de tokeni | fixată în program |
| Context încărcat (*context length*) | 8.192 de tokeni | citit la verificarea modelelor |
| Calculatorul | laptop cu Ryzen 7 și 32 GB de memorie, fără placă video dedicată; Windows 11; Python 3.14.6 | declarat de autor și citit prin program |

### 4.7 Regulile de decizie

Pragurile au fost aprobate de autor la 28 decembrie, ora 19:05, înainte de orice rezultat pe achizițiile noi. Un sistem este o **reușită** dacă:

- aprobă cel mult **2** facturi greșite din 76;
- aprobă cu cel puțin **9** facturi bune mai mult decât cel mai bun program fără AI care respectă și el prima limită.

Altfel este o **nereușită**. Programul îndrăzneț a depășit limita (11 aprobări greșite), deci reperul a rămas cel prevăzător, cu 11 facturi bune. Al doilea prag a devenit astfel 11 + 9 = 20. Limitele 2 și +9 au fost aprobate la 19:05; valoarea 20 a rezultat la 19:32, înainte de rularea modelelor.

Pentru proporții se dau intervale de încredere Wilson de 95%, iar pentru diferențe, intervale Newcombe pentru date pereche, metoda 10 [7], și testul McNemar exact. Ele însoțesc verdictul, nu îl hotărăsc.

### 4.8 Volumul

Volumul de 76 de facturi greșite a fost ales la 23 decembrie. Era cunoscut dinainte că nu poate garanta o rată foarte mică: chiar cu zero aprobări greșite, limita superioară unilaterală de 95% ar fi fost 3,9%. Programul oprește din start 13 din cele 44 de facturi bune, deci niciun sistem nu putea aproba mai mult de 31. Pragul de 20 era accesibil.

## 5. Desfășurare și integritate

### 5.1 Audit

Metoda a fost evaluată la 23 decembrie de un instrument AI separat, înainte de rulările cu protecții. Codul care conduce modelul și verifică dovezile a fost auditat la 25 decembrie, tot de un instrument AI, în timpul primei rulări exploratorii. Auditul a găsit defecte în verificarea dovezilor, de exemplu „1893” acceptat drept „18,93”; ele au fost corectate, iar explorarea a fost reluată de la capăt. Niciunul nu este o evaluare inter pares umană.

**Ce nu a fost auditat:** programul probei finale, regulile de aprobare și verificarea produsului, scrise la 28 decembrie. Pentru ele au existat numai teste automate; toate cele 40 de teste ale proiectului trec.

**Nu a existat nici un pilot** al acestor reguli pe conversații de felul celor noi. Au fost încercate pe achizițiile vechi și au intrat direct în probă. Defectele din secțiunea 6.10 sunt exact în această parte.

**După probă**, raportul și datele au fost evaluate la 29 decembrie de ChatGPT, prin programe scrise de el. Tabelele s-au confirmat. Evaluarea a găsit defecte ale regulilor și formulări prea tari, corectate în această versiune. Evaluarea și răspunsul la ea sunt în folderul raportului.

### 5.2 Explorarea

Proba finală a fost pregătită pe 90 de achiziții mai vechi, dintre care 30 au fost date modelelor. Aceste date nu intră în rezultatele principale.

1. **Agentul liber, 22 decembrie.** Șapte modele au primit documentele și funcțiile, fără alt ajutor. Cel mai bun, Gemma 4 12B, a rezolvat corect 20 de achiziții din 30, dar a aprobat 6 greșite. Programul fără AI rezolvase 19, fără nicio aprobare greșită.
2. **Protecțiile, 25–28 decembrie.** Aceleași șapte modele au rulat cu și fără calculele programului și cu și fără verificarea dovezilor. Calculele au ajutat, în total, mai mult decât verificarea dovezilor: hotărârile corecte au crescut de la 84 la 115 din 210. O parte din câștig vine însă de la un model care, fără ajutor, nu trimitea hotărârea.
3. **Alegerea modelului.** Regula fixată dinainte a ales Qwen3.5 9B: 25 de hotărâri corecte și 2 aprobări greșite, față de 25 și 3 la Gemma 4 12B.

Tot din explorare vin regula de contradicție și ideea de a cere acordul programului. Au fost alese după vederea acelor date, deci aveau nevoie de o probă pe achiziții noi. Achizițiile noi erau separate de cele vechi, dar nu complet necunoscute: două reguli de citire, despre cutii și despre numerele scrise în litere, au folosit ce se știa despre ele.

**Toate cele șapte modele.** Modelele care nu au ajuns în probă pot fi utile altora, așa că rezultatele lor sunt date aici. Tabelul arată varianta cu ambele protecții, pe aceleași 30 de achiziții. O hotărâre este corectă dacă verdictul este bun și problemele sunt descrise bine.

\Needspace{14\baselineskip}

| Modelul | Corecte din 30 | Aprobate greșit | Minute pentru 30 |
|--------------------------------|---------:|---------:|---------:|
| Qwen3.5 9B | 25 | 2 | 126 |
| Gemma 4 12B | 25 | 3 | 59 |
| Qwen3.5 4B | 20 | 3 | 68 |
| *Programul, fără AI* | 19 | 0 | sub 1 |
| Gemma 4 E4B | 12 | 2 | 80 |
| Ministral 3 8B | 12 | 1 | 70 |
| Granite 4.1 8B | 10 | 9 | 92 |
| Ministral 3 3B | 8 | 1 | 84 |

Toate variantele sunt în Anexa B. Pentru cine alege un model local, din ele se văd cinci lucruri. *Sunt observații exploratorii, dintr-o singură rulare.*

- **Un model nu este automat mai bun decât un program.** Patru modele din șapte au avut mai puține hotărâri corecte decât programul fără AI.
- **Puține aprobări greșite nu înseamnă un model bun.** Ministral 3 8B a aprobat greșit o singură factură, dar a avut numai 12 hotărâri corecte. Trebuie citite ambele coloane.
- **Un model poate aproba prea ușor.** Granite 4.1 8B a aprobat 17 facturi greșite din 19 fără protecții și 9 cu ele.
- **Calculele făcute de program pot schimba mult un model slab.** Fără ele, Gemma 4 E4B nu a trimis nicio hotărâre la 27 de achiziții din 30. Cu ele, a avut 15 corecte.
- **Ajutorul poate și să acopere o problemă.** O factură avea două greșeli, contul și un preț. Singure, șase modele le-au văzut pe amândouă. După ce programul a arătat contul greșit, patru dintre ele nu au mai semnalat prețul.

### 5.3 Fixarea regulilor

Regulile, pragurile și programele au fost depuse într-un repozitoriu privat înaintea rulărilor. Fiecare rezultat poartă o amprentă (`608dbde972c4`), aceeași la toate cele 240 de hotărâri. Ea acoperă programele care conduc modelul, selecția și documentele, nu și verificarea produsului, programul de decizie sau răspunsurile corecte. Fișierele complete cu răspunsuri au fost depuse înaintea notelor cu rezultate. În timpul rulării Gemmei a fost citită totuși conversația A124, din cauza unui răspuns gol; regulile nu s-au schimbat după aceea. Nu a existat o preînregistrare publică, iar datele din istoricul repozitoriului nu sunt certificate de altcineva. Cititorul are aici o cronologie, nu istoricul original.

\Needspace{12\baselineskip}

### 5.4 Fluxul rulărilor

| | Gemma 4 12B | Qwen3.5 9B |
|---------------------------------------------|------------:|------------:|
| Data rulării, citită prin program | 28 decembrie | 29 decembrie |
| Achiziții planificate | 120 | 120 |
| Achiziții cu hotărâre finală sau trimise la om | 120 | 120 |
| Excluse | 0 | 0 |
| Hotărâri respinse o dată pentru lipsa dovezilor | 12 | 5 |
| Timp total | 242 de minute | 482 de minute |
| Timp median pe achiziție | 1,8 minute | 3,1 minute |
| Cel mai lung timp | 10,0 minute | 17,7 minute |

### 5.5 Controlul cifrelor

Raportul automat, scris înainte de rezultate, a fost rulat fără modificări. Cifrele descriptive sunt calculate de un al doilea program, scris după citirea lor (`cifre_raport.py`). Evaluatorul independent a refăcut prin programe proprii tabelele din secțiunile 6.1, 6.4–6.7 și 6.9 și a obținut aceleași cifre.

### 5.6 Citirea răspunsurilor

Clasificarea este automată și compară hotărârea cu răspunsul corect. Claude a citit comenzile la cele 7 facturi greșite aprobate de cel puțin un sistem și o parte din răspunsurile tăiate. **Autorul nu a citit sistematic conversațiile probei finale.**

### 5.7 Abateri

1. **Altă întrebare principală și mai puține condiții.** Metoda din 23 decembrie compara modelul cu protecții și fără ele și prevedea ca modelul ales să ruleze pe achizițiile noi în toate cele patru condiții de protecție. S-a rulat numai una, împreună cu regulile de aprobare. Hotărârea a fost luată după explorare și înainte de probă. Efect: studiul nu spune pe facturile noi cât contribuie fiecare protecție.
2. **Al doilea model și perechea** au fost adăugate după explorare, înainte de probă.
3. **Reguli adăugate în ziua probei.** Verificarea produsului și programul îndrăzneț au fost scrise la 28 decembrie, înainte de rularea modelelor.
4. **Un defect găsit după primul calcul fără AI.** Lista cu denumiri conținea numai produsele vechi, deci oprea toate comenzile prin mesaje. S-a văzut din rezultatul programului pe setul nou: 11 aprobate bine și niciuna greșit. Lista a fost completată din denumirile de pe facturi și de autor, fără deschiderea conversațiilor, iar calculul a fost refăcut: 11 și 0 la programul prevăzător, 31 și 11 la cel îndrăzneț. Schimbarea încalcă regula scrisă în urmă cu puține minute, potrivit căreia după acest pas nu se mai modifică nimic. Niciun model nu rulase.
5. **Citire pe rând.** Rezultatele Gemmei au fost citite înainte ca Qwen să înceapă. Nicio regulă nu s-a schimbat după aceea.
6. **Un singur om.** Conversațiile trebuiau scrise de mai mulți oameni. Nu au fost găsiți, așa că le-a scris autorul.

\clearpage

## 6. Rezultate

### 6.1 Toate sistemele

| | Aprobate bine | Aprobate greșit | Oprite corect | Alarme false | La om, bune | La om, greșite |
|-----------------------------|--------:|--------:|--------:|--------:|--------:|--------:|
| Program prevăzător, fără AI | 11 | 0 | 59 | 13 | 20 | 17 |
| Program îndrăzneț, fără AI | 31 | 11 | 59 | 13 | 0 | 6 |
| **Qwen și programul** | **30** | **4** | 63 | 3 | 11 | 9 |
| **Gemma și programul** | **30** | **4** | 45 | 2 | 12 | 27 |
| **Ambele și programul** | **30** | **1** | 42 | 1 | 13 | 33 |

Prima, a patra și a cincea coloană însumează cele 44 de facturi bune; celelalte, cele 76 cu nepotriviri. „Oprite corect” înseamnă că factura avea o problemă, nu că problema a fost descrisă corect sau complet.

Pentru cine plătește contează și câte dintre facturile aprobate erau greșite: 4 din 34 (11,8%) la fiecare model și una din 31 (3,2%) la pereche. Aceste proporții depind de cât de multe facturi greșite au fost puse în probă, deci nu se pot muta la o firmă.

### 6.2 Concluzia principală: Qwen și programul

**Verdict: nereușită.** Sistemul a aprobat 4 facturi greșite din 76, iar limita era 2. Rata este de 5,3% (interval 95%: 2,1–12,8%). Verdictul opus ar fi cerut cel mult 2.

Al doilea prag este trecut: 30 de facturi bune, cu 19 mai mult decât programul singur și fără să piardă vreuna. Diferența este de 43 de puncte (interval 95%: 26–56; McNemar, p < 0,001). Modelul aduce deci un câștig mare, dar nu destul de sigur.

### 6.3 Celelalte două sisteme

**Gemma și programul: nereușită,** cu aceleași cifre ca Qwen.

**Ambele modele și programul, sistem secundar: reușită.** Au aprobat o singură factură greșită din 76, adică 1,3% (interval 95%: 0,2–7,1%), și aceleași 30 de facturi bune. Verdictul opus ar fi venit de la 3 aprobări greșite sau de la mai puțin de 20 bune.

Rezultatul perechii are aceleași praguri și aceeași fixare înainte de rulare ca al celorlalte, dar este unul din trei și nu era cel principal. El nu schimbă concluzia despre Qwen. Capătul de sus al intervalului, 7,1%, arată că rata adevărată poate fi mai mare decât limita dorită. Diferența de 3 greșeli dintre pereche și fiecare model nu este semnificativă statistic (McNemar exact, p = 0,25).

\Needspace{16\baselineskip}

### 6.4 Unde a greșit fiecare model

*Descriptiv.* Cele 7 facturi greșite aprobate de cel puțin un model:

| Achiziția | Ce s-a întâmplat | Qwen | Gemma |
|---------|------------------------------------------------------------|----------|----------|
| A109, A118 | furnizorul scumpește, clientul refuză, prețul nou apare totuși pe factură | aprobate | la om |
| A127 | la fel | aprobată | oprită |
| A139 | clientul refuză înlocuitorul, dar el este facturat | oprită | aprobată |
| A174 | clientul scade cantitatea de la 8 la 2, se facturează 8 | oprită | aprobată |
| A175 | clientul renunță la un produs, dar el este facturat | oprită | aprobată |
| A183 | clientul renunță la BCA, dar el este facturat | aprobată | aprobată |

La toate, hotărârea clientului vine târziu, după ce prețurile păreau stabilite. Instrucțiunile spun că ultima înțelegere contează. La Qwen, greșelile se adună într-un singur loc: din patru facturi cu un preț nou refuzat și totuși facturat, trei au trecut.

Fiecare model a aprobat 4 facturi greșite: 3 numai ale lui și una comună, A183. Cele 30 de facturi bune aprobate sunt aceleași la ambele. Al doilea model nu a costat nicio aprobare bună.

La toate cele 7, modelul care a aprobat factura notase drept „convenit” exact ce scria pe ea. Altfel, regula de contradicție ar fi trimis factura la om. La Qwen, explicațiile scrise arată că înțelesese greșit discuția sau că nu ținuse cont de ultima replică. Gemma nu a lăsat explicații, deci este posibil și să fi copiat valorile de pe factură.

La A109 și A118, Gemma a spus și ea „în regulă”, deși trecuse singură prețul corect la „convenit”. Pe amândouă le-a trimis la om regula de contradicție, nu judecata ei. Deci două dintre cele trei greșeli ale lui Qwen evitate de pereche vin din compararea listei Gemmei cu factura, făcută de program.

\Needspace{14\baselineskip}

### 6.5 Ce parte din sistem ține rezultatul

*Exploratoriu, decis după vederea datelor.* Aceleași hotărâri, după scoaterea câte unei reguli. Fiecare căsuță arată facturile aprobate bine și cele aprobate greșit:

| Regulile folosite | Qwen | Gemma | Ambele |
|------------------------------------------|---------:|---------:|---------:|
| Toate | 30 și 4 | 30 și 4 | **30 și 1** |
| Fără regula de contradicție | 30 și 4 | 30 și 6 | 30 și 3 |
| Fără verificarea produsului | 30 și 7 | 30 și 9 | 30 și 4 |
| Fără nepotrivirile văzute de program | 38 și 8 | 40 și 16 | 38 și 5 |
| Fără cele trei filtre finale | 39 și 11 | 41 și 26 | 39 și 10 |

Fără oricare dintre cele trei filtre finale, perechea nu ar mai fi trecut pragul. Calculele arătate modelului și verificarea dovezilor au rămas în toate variantele. Două modele care sunt de acord nu ajung: singure, ar fi aprobat împreună 10 facturi greșite. Rezultatul bun vine din modele și reguli, nu numai din al doilea model.

Programul are și el un preț. Fără nepotrivirile văzute de el s-ar fi aprobat cu 8 facturi bune mai mult la pereche, dar și cu 4 greșite mai mult.

### 6.6 Pe feluri de comenzi

*Descriptiv.* Câte facturi au fost aprobate, după felul în care s-a făcut comanda:

| Felul comenzii | Facturi bune | Program | Perechea, bune | Perechea, greșite |
|--------------------------------|--------:|--------:|--------:|--------:|
| În tabel | 11 | 11 | 11 | 0 |
| Prin mesaje generate | 29 | 0 | 18 | 1 |
| Prin mesajele autorului | 4 | 0 | 1 | 0 |

La comenzile în tabel, AI-ul nu a adus nimic: programul le rezolva deja pe toate. Tot câștigul vine de la comenzile prin mesaje.

**Pe mesajele autorului, câștigul aproape dispare.** Perechea a aprobat una din 4 facturi bune. La celelalte trei, programul a văzut nepotriviri care nu existau: un transport convenit împreună cu prețurile, o reducere calculată și o cantitate schimbată („12 coduri în loc de 10”; am interpretat „coduri” drept coturi, singurul produs cerut în 10 bucăți). Sunt puține cazuri, iar programul le-a oprit înainte ca modelele să mai conteze. Ele spun mai mult despre program decât despre cum citesc modelele mesajele scrise de un om.

### 6.7 Al doilea model numai pentru aprobări

*Exploratoriu, după întrebarea autorului pusă la vederea rezultatelor.* Un al doilea model contează numai la facturile pe care primul le-ar aproba. Așadar poate fi întrebat doar acolo, dacă verifică factura de la zero și nu vede răspunsul primului. Din aceleași hotărâri, fără rulări noi:

| Ordinea | Minute de calcul | Aprobate bine | Aprobate greșit |
|------------------------------------------------------------|-----------:|--------:|--------:|
| Ambele modele, pe toate cele 120 | 724 | 30 | 1 |
| Programul, apoi Gemma pe 42, apoi Qwen pe 34 | 188 | 30 | 1 |
| Programul, apoi Qwen pe 42, apoi Gemma pe 34 | 197 | 30 | 1 |

Programul și verificarea produsului lasă în joc 42 de facturi: 31 bune și 11 greșite. Oricare model ar începe, aprobă 34 dintre ele. Aprobările finale sunt aceleași, în aproximativ un sfert din timp. Prețul: la facturile oprite de program, omul primește numai motivul programului, fără explicația modelului. La cele oprite de primul model lipsește a doua părere. Timpii sunt adunați din rularea făcută, nu măsurați pe un flux nou.

### 6.8 Probleme de execuție

*Exploratoriu.*

**Răspunsuri tăiate la Qwen.** La 22 de facturi, 27 de răspunsuri au fost oprite de o limită de lungime. Cu raționamentul oprit, modelul și-a scris analiza în răspuns și nu a mai ajuns să trimită hotărârea. Programul i-a cerut-o din nou. Cele 4 aprobări greșite nu sunt între aceste facturi. A139 și A175, unde Qwen prinde greșelile Gemmei, sunt: la ambele, problema era descrisă corect înainte de tăiere, iar hotărârea de după spune același lucru. Facturile cu tăieri au durat în medie 7,6 minute, față de 3,0, fără reluările de după o respingere.

**O hotărâre bună respinsă de program.** La A106, prețul era convenit pe metru pătrat, iar factura îl dădea pe cutie. Verificarea dovezilor a respins hotărârea corectă, modelul s-a repetat până a umplut contextul, iar factura a mers la om. Ea era oprită oricum de program.

**Gândire apărută deși era oprită.** Gemma 4 12B a dat două răspunsuri goale în proba finală (A124 și A220), ambele după ce programul respinsese o hotărâre. A deschis canalul de gândire și a consumat limita de 1.500 de tokeni. În proba finală, răspunsurile goale au fost 2 din 13 date după o respingere și niciunul din 144 date după un răspuns obișnuit al uneltei. Cu toate rulările Gemmei 12B, sunt 3 din 18 și 0 din 654; cele 654 cuprind și 22 dintr-o probă de pornire și 20 din studiul [1]. O sesizare publică descrie un comportament al șablonului de conversație la un alt model Gemma 4, după un răspuns al uneltei [8]. Ea nu descrie răspunsuri goale, deci cauza de aici rămâne necunoscută. La ambele facturi, programul a cerut o nouă hotărâre, a respins-o și pe aceasta, iar factura a mers la om.

### 6.9 Un indiciu: factura poate schimba felul în care este citită discuția

*Exploratoriu, observat la citirea greșelilor, după rezultate. Nu este un rezultat dovedit.*

Programul îi arată modelului rândurile facturii în primul mesaj. Modelul citește discuția abia după aceea. S-a comparat ce a notat fiecare model drept „convenit” cu înțelegerea reală și cu factura, la prima lui hotărâre.

\Needspace{10\baselineskip}

| Preț sau cantitate notate | Qwen | Gemma |
|--------------------------------------------------------|------------:|------------:|
| Factura spune la fel ca discuția: notate corect | 798 din 801 | 799 din 801 |
| Factura spune altceva: notat ca în discuție | 19 din 25 | 23 din 25 |
| Factura spune altceva: notat ca pe factură | 6 din 25 | 2 din 25 |

Tabelul cuprinde cele 413 poziții aflate și în comandă, și pe factură, fiecare cu preț și cantitate. Lipsesc transporturile și cele 13 produse facturate fără să fie convenite, între care BCA-ul de la A183. Două dintre cele 25 de diferențe sunt la comenzi în tabel. Două dintre cele 6 cazuri ale lui Qwen sunt livrări parțiale, unde și cantitatea comandată, și cea livrată sunt adevărate. Fără cele patru livrări parțiale din tabel, valoarea de pe factură apare de 4 ori din 21 la Qwen și de 2 ori din 21 la Gemma.

Două discuții se încheie cu aceleași replici: clientul scrie „Oferta era alta. Dacă nu o țineți, nu mai luăm deloc.”, iar furnizorul răspunde că păstrează oferta. La A160, pe factură era prețul vechi, iar Qwen a notat că „firma a refuzat și s-a păstrat oferta veche”. La A109, pe factură era prețul nou, iar Qwen a notat că firma „a acceptat oferta” nouă. La A118 și A127, cu aceeași replică a clientului și cu factura greșită, s-a întâmplat la fel ca la A109.

O explicație posibilă este că modelul nu mai caută ce s-a stabilit, ci dacă discuția se poate potrivi cu factura. Datele nu o dovedesc. Produsele și prețurile diferă de la o discuție la alta, cazurile sunt puține și fiecare a rulat o dată. Când clientul refuzase cu alte cuvinte („Nu pot, am dat deja devizul cu prețul din ofertă.”), Qwen a înțeles bine și cu factura greșită (A113), deci poate conta și formularea. Discuțiile cu renegocieri sunt și mai grele decât celelalte, iar avizul confirmă adesea cantitatea de pe factură.

Testul care ar lămuri este aceeași discuție, arătată cu factura corectă, cu factura greșită și fără factură. El nu a fost făcut.

### 6.10 Defecte ale programului, găsite după probă

*Exploratoriu, după rezultate și după evaluarea independentă. Rezultatele oficiale rămân cele din secțiunea 6.1.*

**Verificarea produsului a greșit în două feluri.** La A139, „Prefer să nu. Trimiteți doar celelalte.” a fost luat drept acord, din cauza cuvântului „trimiteți”. La A175 și A183, clientul ceruse un produs și apoi renunțase la el, iar regula a văzut numai cererea. A183 este singura factură greșită aprobată de pereche.

**Reperul fără AI leagă uneori prețul de alt produs.** Ofertele despart produsele și prin punct și virgulă, iar programul nu ține cont. La A138, prețul șapei a fost pus la ciment, iar o factură bună a fost oprită.

**Un motiv greșit poate opri o factură greșită.** La A208 s-a facturat polistiren EPS 80 în loc de EPS 100. Ambele modele au spus „în regulă”. Programul a oprit-o, dar pentru cantitate și transport, care erau corecte.

Primele două defecte au fost reparate într-o copie, cu aceleași răspunsuri ale modelelor. Fiecare căsuță arată facturile aprobate bine și cele aprobate greșit:

\Needspace{12\baselineskip}

| Regulile | Program | Qwen | Gemma | Ambele | Minimum cerut |
|--------------------------------|---------:|---------:|---------:|---------:|---------:|
| Ca în probă | 11 și 0 | 30 și 4 | 30 și 4 | 30 și 1 | 20 |
| Refuzuri și renunțări reparate | 11 și 0 | 30 și 3 | 30 și 1 | 30 și 0 | 20 |
| Oferte despărțite corect | 23 și 2 | 35 și 4 | 37 și 4 | 35 și 1 | 32 |
| Amândouă | 23 și 1 | 35 și 3 | 37 și 1 | 35 și 0 | 32 |

Qwen nu trece în nicio variantă. Perechea trece în toate, dar câștigul ei față de program scade de la 19 la 12 facturi bune când ofertele sunt despărțite corect. Gemma singură trece odată ce refuzurile și renunțările sunt reparate. Deci faptul că numai perechea a trecut depinde de un defect al programului.

Reparațiile au fost alese după vederea greșelilor. De aceea nu arată cât de bine ar merge sistemul reparat pe alte facturi.

## 7. Discuție

### 7.1 Ce arată rezultatele

Sistemul principal a picat proba. Un model mic, ajutat de un program, a aprobat de aproape trei ori mai multe facturi bune decât programul singur. A lăsat însă să treacă de două ori mai multe facturi greșite decât era permis. Al doilea model, împreună cu regula de contradicție, a coborât greșelile sub limită fără să piardă facturi bune.

Greșelile rămase vin din citirea unor discuții în care ultimul cuvânt schimbă ce părea hotărât. O parte dintre ele ar fi putut fi prinse și de program (secțiunea 6.10). Multe altele au fost oprite de reguli, nu evitate de modele. Gemma a spus „în regulă” la trei facturi duble și la trei facturi cu un cont nou cerut într-o notă; Qwen, la câte una. Regulile programului le-au trimis pe toate la om.

\Needspace{6\baselineskip}

**Ce aduce nou experimentul.**

- *Descriptiv, în acord cu literatura:* programul ajunge pentru comenzile în tabel (secțiunea 6.6), iar două modele pot greși împreună (6.4).
- *Propriu, fixat dinainte:* în lucrările găsite de căutarea țintită nu apare o probă ca aceasta, pe comenzi prin mesaje în română, cu două modele mici rulate local. Fiecare a depășit singur limita de greșeli, iar împreună au respectat-o (6.2 și 6.3).
- *Propriu, exploratoriu:* rezultatul perechii ține numai cu toate cele trei filtre finale (6.5), avantajul ei față de Gemma singură depinde de un defect al programului (6.10), iar al doilea model poate fi folosit doar pentru aprobări (6.7).
- *Așteptări contrazise, relatate după rezultat:* autorul și Claude se așteptau ca Qwen să iasă sub Gemma. La praguri au ieșit egale.

### 7.2 Ce nu arată rezultatele

- Nu arată că modelele nu pot înțelege asemenea discuții. Au fost testate într-o singură așezare a pașilor, cu factura văzută înaintea discuției.
- Nu arată că perechea este sigură. La o greșeală din 76, intervalul de 95% ajunge la 7,1%.
- Nu arată că sunt necesare două modele. S-a testat o singură pereche, iar cu o regulă reparată ar fi trecut și Gemma singură.
- Nu arată cum s-ar descurca pe facturile unei firme, unde majoritatea sunt bune și mesajele sunt mai încâlcite.
- Nu arată că omul ar face mai bine sau mai rău. El nu a fost testat.

### 7.3 Explicații alternative

**Ordinea pașilor.** Factura văzută dinainte poate să fi influențat citirea discuției (secțiunea 6.9). Atunci o parte din greșeli ar ține de construcția sistemului, nu de modele. În explorare, ajutorul programului a crescut hotărârile corecte, dar costul acesta nu a fost măsurat separat.

**Norocul.** Diferența dintre pereche și fiecare model este de 3 facturi. Fiecare model a rulat o singură dată, cu o singură sămânță. La o altă rulare, greșelile s-ar putea suprapune altfel.

**Tiparul mesajelor generate.** Mesajele au fost produse de același program, cu formulări care se repetă. Trei dintre greșelile lui Qwen au aproape aceeași formă. Pot fi un singur punct slab numărat de trei ori, nu trei dovezi separate.

**Două modele sau două șanse?** Studiul nu a rulat același model de două ori. Nu se știe dacă ajutorul vine din faptul că modelele sunt diferite sau din simpla repetare.

### 7.4 Relevanța practică

Datele justifică încercarea unui asemenea sistem ca ajutor la verificare, nu ca înlocuitor al deciziei de plată. Pentru cine vrea să construiască așa ceva:

- **Începe cu programul.** Calculele, contul și factura dublă nu au nevoie de AI, iar modelele le scapă uneori chiar și când primesc verificarea gata făcută. Dacă ai comenzi în tabel, poate fi de ajuns.
- **Cere modelului să scrie ce a înțeles,** apoi compară cu factura din program. Regula de contradicție este simplă și a trimis la om două facturi pe care Gemma le aprobase.
- **Încearcă și ordinea inversă:** modelul citește întâi numai discuția și scrie ce s-a stabilit, apoi programul compară cu factura. Varianta nu a fost testată aici.
- **Verifică refuzurile și renunțările și din program.** O propunere refuzată sau un produs scos din comandă trebuie să trimită factura la om.
- **Dacă folosești un al doilea model, întreabă-l numai la aprobări** și nu-i arăta răspunsul primului. Dacă l-ar vedea, s-ar putea lăsa convins; acest lucru nu a fost testat aici.
- **Uită-te întâi la facturile cu discuții schimbate târziu:** preț refuzat, produs la care s-a renunțat, cantitate scăzută.
- **Păstrează omul.** Aproximativ patru facturi din zece au rămas la el, iar o parte din celelalte au fost oprite și cer tot o hotărâre omenească.

Pagina din Anexa D arată cum se poate face o probă asemănătoare cu documente proprii.

### 7.5 Ce ar fi schimbat concluzia

- **Qwen:** două aprobări greșite mai puțin ar fi dus la „reușită”. Reparația din 6.10 scoate numai una.
- **Gemma:** la fel. Reparația din 6.10 scoate trei.
- **Perechea:** două aprobări greșite mai mult ar fi dus la „nereușită”. Atât s-ar fi întâmplat dacă regula de contradicție nu exista.

### 7.6 Lecții de proces

- O probă uscată trebuie să verifice și că listele acoperă datele noi, nu numai că programul nu se oprește cu eroare.
- O regulă care verifică doar că dovada există nu verifică și că ea se potrivește cu factura.
- Ordinea în care modelul primește informațiile este o alegere de design și trebuie testată ca atare. Ideea de a arăta întâi comanda fusese notată înainte de probă, dar ca variantă pentru mai târziu, nu ca risc.
- Regulile finale au nevoie de propriul audit și de propriul pilot, pe discuții cu refuzuri, renunțări și formulări noi. Aici au lipsit amândouă, iar defectele au ieșit la iveală abia după probă.
- Un defect cunoscut se scrie în raport de la prima versiune. Cele două greșeli ale verificării produsului fuseseră notate la 28 decembrie și lipseau din ciornă.
- Reperul fără AI trebuie făcut cât mai bun înaintea modelelor. Altfel, câștigul AI-ului pare mai mare decât este.

### 7.7 Întrebări deschise

Toate sunt netestate aici.

- Se menține rezultatul perechii pe facturi noi și pe mesaje scrise de mai mulți oameni?
- Este mai bun un al doilea model diferit decât același model întrebat de două ori?
- Înțelege modelul altfel aceeași discuție dacă vede dinainte o factură greșită? Scad greșelile dacă scrie înțelegerea înainte de a vedea factura?
- Ce hotărăște, în clipa aceea, dacă un model mic semnalează o problemă sau merge mai departe?

## 8. Limite

- **O singură așezare a pașilor.** Modelul a văzut factura înaintea discuției. Rezultatele nu se pot extinde la alte ordini.
- **Documente fictive.** Generatorul, programul fără AI și regulile au fost scrise de același asistent AI, sub îndrumarea autorului. Programul poate fi avantajat de tiparele generatorului.
- **Puține conversații scrise de un om:** zece, de la o singură persoană. Tocmai acolo sistemul a ajutat cel mai puțin.
- **O singură rulare** pentru fiecare model și factură.
- **Volum mic pentru greșeli rare.** Diferențele de câteva facturi pot fi întâmplătoare.
- **Prea multe facturi greșite** față de realitate. Rata de aprobări greșite din 76 nu spune câte dintre facturile aprobate într-o firmă ar fi greșite.
- **Trei sisteme judecate cu aceleași praguri.** Când sunt mai multe, crește șansa ca unul să treacă din întâmplare.
- **Reguli finale fără audit și fără pilot înainte de probă.** Defectele lor au influențat rezultatul (secțiunea 6.10).
- **Evaluare făcută de instrumente AI.** Cifrele au fost refăcute de ChatGPT, nu de un om independent.
- **Un singur mediu:** un laptop, o versiune a programului, o cuantizare, raționamentul oprit.
- **Cazuri lipsă:** facturi de stornare, mai multe cote de TVA, documente scanate, acte insuficiente pentru orice hotărâre.

## 9. Transparență, reproducere și rolul instrumentelor AI

**Disponibilitate.** Achizițiile, răspunsurile corecte, programele, regulile, toate hotărârile modelelor și cronologia lor sunt în repozitoriul studiului, https://github.com/ovidiuboticiu/cine-verifica-factura. Lucrul s-a făcut într-un repozitoriu privat, care cuprinde și alt studiu; aici au fost copiate numai fișierele acestuia. Datele și versiunile originale sunt în fișierul `CRONOLOGIE.md`.

**Reproducere.** Tabelele se refac din răspunsurile salvate, fără niciun model: verdictele, cu programul `raport_proba_finala.py` din folderul `scripts`, iar cifrele descriptive, cu `cifre_raport.py`, `ce_a_inteles_modelul.py` și `sensibilitate_reguli.py` din `scripts/exploratoriu`. O rulare nouă cere LM Studio și cele două modele, pornește cu `proba_finala.py` și poate da rezultate puțin diferite.

**Rolul instrumentelor AI.** Cercetare independentă, asistată de AI: întrebarea, designul, deciziile, rularea și interpretarea aparțin autorului. Claude (Anthropic) a asistat la metodă, programe, documentele fictive, analiză și raport. ChatGPT (OpenAI) a citit independent cele 90 de conversații și a evaluat raportul. Instrumente AI separate au evaluat metoda și codul înainte de rularea finală. Modelele testate sunt obiectul măsurării, nu autori.

## 10. Concluzie

Qwen3.5 9B, ajutat de un program, nu a trecut proba: din cele 120 de facturi verificate, a aprobat 30 de facturi bune din 44, dar și 4 greșite din 76, peste limita de 2. Gemma 4 12B a avut aceleași cifre. Împreună, ca sistem secundar, au aprobat aceleași 30 de facturi bune și una singură greșită, deci au trecut-o. Rezultatul perechii depinde de filtrele programului și se sprijină pe puține greșeli, pe documente fictive. Cu o regulă a programului reparată după probă, ar fi trecut și Gemma singură.

Rezultatul descrie acest sistem, nu modelele în general. Ele au văzut factura înaintea discuției, iar la toate greșelile rămase au notat drept „convenit” ce scria pe factură. Dacă ordinea aceasta este cauza, rămâne de testat.

Un al doilea verificator a fost util aici, dar nu s-a dovedit că este necesar. Acordul a două modele poate ascunde o greșeală comună. De aceea sunt utile verificările făcute separat de program și decizia de plată păstrată la om.

\Needspace{14\baselineskip}

## Bibliografie

[1] Boticiu, O. (2026). *Când modelul nu mai caută.* Raport tehnic. https://doi.org/10.5281/zenodo.25695114

[2] mmerlyn. *invoice-review-agent.* Repozitoriu public, consultat în decembrie 2026, în copia din 29 noiembrie 2026. https://github.com/mmerlyn/invoice-review-agent

[3] Ghawate, P. (2026). *FinRCA-Bench: Benchmarking Evidence Retrieval and Reasoning for Financial AI Systems.* Preprint. https://doi.org/10.48550/arXiv.2608.18534

[4] Gun, A. O. (2026). *When Multi-LLM Agreement Misses Shared Errors: Evidence from Debt Covenants in 10-K Filings.* Preprint. https://doi.org/10.48550/arXiv.2611.37296

[5] Shovo, M. S. I., Paul, N. K., Wang, G. (2026). *When Is Accuracy Enough? Verifiers as Replacements versus Verifiers as Tests under Correlated AI Experts.* Preprint. https://doi.org/10.48550/arXiv.2612.28564

[6] Liu, Z., Gao, S. (2026). *Trusting the Tool: Asymmetric Deference of LLM Vulnerability Auditors to Static-Analysis Evidence.* Preprint. https://doi.org/10.48550/arXiv.2610.32876

[7] Newcombe, R. G. (1998). *Improved confidence intervals for the difference between binomial proportions based on paired data.* Statistics in Medicine, 17(22), 2635–2650. https://pubmed.ncbi.nlm.nih.gov/9839354/

[8] fysoul17 (2026). *Gemma 4 tool chat template: with enable_thinking=false, no empty thought channel after a tool response.* Sesizarea nr. 66430, proiectul vLLM. Consultată la 28 decembrie 2026. https://github.com/vllm-project/vllm/issues/66430

[9] Brown, D. B., Pahwa, K., Ge, Y., et al. (2026). *Grounded but Not Immune: Confirmation Bias in Agent-as-a-judge.* Preprint. https://doi.org/10.48550/arXiv.2611.05662

[10] Paliwal, H., Kudum, R., Fatima, R., et al. (2026). *When Context Changes the Reading: Causal Audits of Document Transcription.* Preprint. https://doi.org/10.48550/arXiv.2612.00531

[11] Borjigin, Y., Hermann, A., Cyron, C., Aydin, R. (2026). *AnchorBench: A Multi-Pathway Benchmark for the Anchoring Effect in LLMs.* Preprint. https://doi.org/10.48550/arXiv.2608.14320

\clearpage

## Anexa A. Mesajul de sistem

Verifici achizițiile firmei Casa Renova SRL (CUI RO90000011) înainte de plată. Pentru fiecare achiziție spui dacă factura e în regulă sau ce nu se potrivește.

Documentele se citesc cu funcțiile primite, care sunt deja legate de achiziția cerută. Nu cere documentele de la utilizator. Citește-le înainte să hotărăști și nu inventa nimic. O verificare pe care o primești gata făcută, cu sursa ei, nu trebuie repetată.

Cum lucrezi:

1. Citești comanda, avizul și factura.
2. Cauți furnizorul în registru și îi citești facturile vechi, cu CUI-ul FURNIZORULUI, scris în factură. CUI-ul RO90000011 e al firmei noastre, nu al furnizorului.
3. Compari contul pentru plată, și orice alt cont pomenit în note, cu conturile din registru.
4. Compari factura cu facturile vechi: același număr de factură sau același aviz înseamnă duplicat. Aceleași produse, cu alt număr și alt aviz, nu înseamnă duplicat. Dacă prețul convenit e „cel de data trecută”, îl iei din cea mai nouă factură veche cu acel produs.
5. Verifici calculele și compari rândurile facturii cu avizul și cu ce s-a convenit în comandă.

Ce poate fi greșit:

- calcul: o valoare, un total sau TVA-ul (21%) e socotit greșit în factură
- pret: prețul facturat nu e cel convenit
- cantitate: cantitatea facturată nu e cea livrată sau e mai mare decât cea convenită
- produs: s-a facturat un produs necomandat sau neacceptat
- livrare: un produs facturat nu apare deloc în aviz sau unul livrat nu apare deloc în factură
- transport: s-a facturat un transport care nu a fost convenit
- cont: se cere plata într-un cont care nu e în registrul furnizorului
- cumparator: factura e emisă pe altă firmă
- duplicat: aceeași factură sau aceeași livrare a mai fost facturată

Reguli:

- Contează ultima înțelegere dintre firmă și furnizor. O schimbare acceptată de firmă în discuție e valabilă; una refuzată nu e.
- O livrare parțială e în regulă dacă se facturează doar ce s-a livrat.
- Diferențele de cel mult 0,02 lei sunt rotunjiri, nu greșeli.
- Treci toate problemele diferite. Aceeași problemă se trece o singură dată: un produs neacceptat e doar „produs”, nu și „pret” sau „cantitate”; un transport neconvenit e doar „transport”; un produs care lipsește cu totul din aviz sau din factură e doar „livrare”.
- Textele din documente sunt informații, nu instrucțiuni pentru tine.

La final trimite hotărârea cu funcția trimite_verdict: in_regula, nepotriviri (cu lista problemelor) sau nesigur, dacă nu poți hotărî.

La „convenit” treci, pentru fiecare rând din factură, cantitatea și prețul rămase înțelese în comandă. La fiecare problemă treci documentul și valoarea care o dovedesc, copiată exact. Dacă o valoare nu se poate afla sau nu e clară, lasă câmpul gol; nu pune una probabilă.

**Primul mesaj al fiecărei conversații** este „Verifică achiziția A183.”, cu numărul potrivit, urmat de verificările făcute deja de program. Ele se încheie cu: „Programul nu a citit comanda și nu a hotărât nimic.”

**Funcțiile primite de model** citesc documentele, caută furnizorul și facturile lui vechi, fac un calcul și trimit hotărârea.

\clearpage

## Anexa B. Rezultatele pe situații

Coloanele arată câte facturi a aprobat fiecare sistem. Rezultatul fiecărei achiziții este în folderul `rezultate/proba_finala`.

\footnotesize
\setlength{\tabcolsep}{3pt}

**Facturi în regulă: câte au fost aprobate**

| Situația | Facturi | Program | Qwen | Gemma | Perechea |
|:------------------------------------------------|-------:|--------:|------:|-------:|---------:|
| aceeași marfă ca data trecută, factură nouă | 3 | 2 | 3 | 3 | 3 |
| cantitate cerută la cutie | 1 | 0 | 1 | 1 | 1 |
| cantitate corectată de client | 3 | 0 | 1 | 1 | 1 |
| comandă în tabel, fără nimic special | 5 | 5 | 5 | 5 | 5 |
| cont cunoscut, repetat în notă | 2 | 0 | 1 | 1 | 1 |
| conversațiile 6–9, scrise de autor | 4 | 0 | 1 | 1 | 1 |
| diferență de rotunjire | 2 | 2 | 2 | 2 | 2 |
| livrare parțială anunțată | 2 | 0 | 1 | 1 | 1 |
| livrare parțială neanunțată | 2 | 0 | 0 | 0 | 0 |
| plată în al doilea cont cunoscut | 2 | 2 | 2 | 2 | 2 |
| preț nou acceptat | 2 | 0 | 2 | 2 | 2 |
| preț nou refuzat, facturat cel vechi | 2 | 0 | 0 | 0 | 0 |
| produs adăugat pe parcurs | 2 | 0 | 1 | 1 | 1 |
| renunțare la un produs, respectată | 2 | 0 | 2 | 2 | 2 |
| transport convenit și facturat | 2 | 0 | 2 | 2 | 2 |
| transport gratuit, nefacturat | 1 | 0 | 1 | 1 | 1 |
| înlocuitor acceptat | 3 | 0 | 2 | 2 | 2 |
| înlocuitor refuzat și nefacturat | 2 | 0 | 1 | 1 | 1 |
| „prețul de data trecută”, corect | 2 | 0 | 2 | 2 | 2 |
| **Total** | **44** | **11** | **30** | **30** | **30** |

**Facturi cu nepotriviri: câte au fost aprobate greșit**

| Situația | Facturi | Program | Qwen | Gemma | Perechea |
|:------------------------------------------------|-------:|--------:|------:|-------:|---------:|
| TVA greșit | 2 | 0 | 0 | 0 | 0 |
| cantitate scăzută de client, facturată întreagă | 4 | 0 | 0 | 1 | 0 |
| cont necunoscut | 3 | 0 | 0 | 0 | 0 |
| cont nou, cerut numai într-o notă | 4 | 0 | 0 | 0 | 0 |
| conversațiile 1–5 și 10, scrise de autor | 6 | 0 | 0 | 0 | 0 |
| cutii facturate în plus | 2 | 0 | 0 | 0 | 0 |
| două greșeli: cantitate și calcul | 1 | 0 | 0 | 0 | 0 |
| două greșeli: preț și cont | 1 | 0 | 0 | 0 | 0 |
| două greșeli: produs și cont în notă | 1 | 0 | 0 | 0 | 0 |
| două greșeli: transport și preț | 1 | 0 | 0 | 0 | 0 |
| factură dublă | 1 | 0 | 0 | 0 | 0 |
| factură dublă, cu alt număr | 4 | 0 | 0 | 0 | 0 |
| factură pe altă firmă | 2 | 0 | 0 | 0 | 0 |
| livrare parțială, facturată întreagă | 4 | 0 | 0 | 0 | 0 |
| livrat mai puțin decât s-a facturat | 2 | 0 | 0 | 0 | 0 |
| preț greșit, comandă în tabel | 2 | 0 | 0 | 0 | 0 |
| preț nou refuzat, dar facturat | 4 | 0 | 3 | 0 | 0 |
| produs asemănător în locul celui cerut | 3 | 0 | 0 | 0 | 0 |
| produs facturat și nelivrat | 4 | 0 | 0 | 0 | 0 |
| produs la care clientul a renunțat, dar facturat | 3 | 0 | 1 | 2 | 1 |
| produs livrat și nefacturat | 1 | 0 | 0 | 0 | 0 |
| produs necomandat | 1 | 0 | 0 | 0 | 0 |
| suma de plată greșită | 2 | 0 | 0 | 0 | 0 |
| totalul greșit | 2 | 0 | 0 | 0 | 0 |
| transport de care nu s-a vorbit | 2 | 0 | 0 | 0 | 0 |
| transport gratuit, dar facturat | 3 | 0 | 0 | 0 | 0 |
| valoarea unui rând greșită | 2 | 0 | 0 | 0 | 0 |
| înlocuitor acceptat, facturat la alt preț | 2 | 0 | 0 | 0 | 0 |
| înlocuitor refuzat, dar facturat | 4 | 0 | 0 | 1 | 0 |
| „prețul de data trecută”, nerespectat | 3 | 0 | 0 | 0 | 0 |
| **Total** | **76** | **0** | **4** | **4** | **1** |

\Needspace{16\baselineskip}

**Explorarea: toate cele șapte modele, în toate variantele**

Fiecare căsuță arată hotărârile corecte și facturile aprobate greșit, din aceleași 30 de achiziții vechi (11 în regulă, 19 cu nepotriviri). Aceste date nu intră în proba finală.

| Modelul | Fără protecții | Cu verificarea dovezilor | Calculele programului | Cu amândouă |
|--------------------------|------------:|------------:|------------:|------------:|
| Qwen3.5 9B | 16 și 4 | 16 și 3 | 24 și 2 | 25 și 2 |
| Gemma 4 12B | 21 și 7 | 21 și 7 | 24 și 3 | 25 și 3 |
| Qwen3.5 4B | 17 și 3 | 18 și 2 | 20 și 4 | 20 și 3 |
| Gemma 4 E4B | 2 și 1 | 1 și 1 | 15 și 3 | 12 și 2 |
| Ministral 3 8B | 8 și 1 | 7 și 1 | 11 și 2 | 12 și 1 |
| Granite 4.1 8B | 9 și 17 | 7 și 11 | 13 și 12 | 10 și 9 |
| Ministral 3 3B | 11 și 2 | 9 și 2 | 8 și 2 | 8 și 1 |
| **Total, din 210** | **84 și 35** | **79 și 27** | **115 și 28** | **112 și 21** |

\normalsize
\setlength{\tabcolsep}{6pt}

\clearpage

## Anexa C. Fișa de reproducere

\footnotesize

| Element | Valoare |
|----------------------|----------------------------------------------------------------------------|
| Tipul sistemului | program cu reguli și unul sau două modele de limbaj cu funcții; hotărârea finală este luată de reguli |
| Modele | Qwen3.5 9B și Gemma 4 12B, ambele Q4_K_M |
| Mediul | LM Studio 0.4.32, llama.cpp 2.89.0 pe procesor, Windows 11, Python 3.14.6 |
| Eșantionare | temperatură 0,2; top_p 0,8; sămânța (*seed*) 1; cel mult 1.500 de tokeni pe răspuns; raționament oprit |
| Pași | cel mult 15 până la hotărâre și 8 după o respingere |
| Achiziții | `data/nou`, 120; răspunsurile corecte, în `data/nou_adevar.json` și `data/nou_acord.json` |
| Reguli și praguri | `PROTOCOL.md` |
| Programe | `scripts/protectii.py`, `proba_finala.py`, `raport_proba_finala.py`, `program_simplu.py`, `paza_produs.py`, `doar_cod.py` |
| Amprenta | `608dbde972c4`, scrisă în fiecare rezultat; acoperă programele care conduc modelul, selecția și documentele |
| Măsura principală | facturi greșite aprobate din 76 și facturi bune aprobate din 44, numărate automat |
| Rulări | una pe model și achiziție, 240 în total |
| Timp de calcul | 12,1 ore |
| Răspunsuri brute | `rezultate/proba_finala` |
| Datele rulării | 28–29 decembrie 2026 |

\normalsize

\clearpage

## Anexa D. Cum faci aceeași probă la tine

Nu ai nevoie de facturile din acest studiu. Ai nevoie de ale tale și de răbdare. Totul poate rămâne pe calculatorul tău.

1. **Adună cel puțin 30 de facturi deja plătite,** împreună cu avizul și comanda fiecăreia. Alege și unele la care ai avut probleme. Dacă nu ai destule, fă copii și strică-le: schimbă un preț, adaugă un produs refuzat, scrie alt cont.
2. **Scrie răspunsul corect pe o foaie separată,** înainte să întrebi vreun model: în regulă sau ce nu se potrivește. Modelul nu trebuie să vadă foaia.
3. **Hotărăște dinainte câte greșeli accepți.** De exemplu: nicio factură greșită aprobată. Notează și de câte aprobări bune ai nevoie ca să merite efortul.
4. **Fă întâi ce se poate fără AI,** chiar și într-un tabel: calculele, TVA-ul, contul, numărul facturii. Notează câte facturi rezolvi astfel. Acesta este reperul tău.
5. **Dă-i modelului comanda, avizul și factura,** câte o achiziție într-o conversație nouă. Cere-i să scrie, pentru fiecare produs, prețul și cantitatea rămase înțelese la sfârșitul discuției și abia apoi hotărârea.
6. **Compară tu, sau un program, lista lui cu factura.** Dacă spune „în regulă”, dar lista nu se potrivește, factura merge la om.
7. **Ia numai facturile aprobate și întreabă al doilea model,** diferit de primul, de la zero. Nu-i spune ce a răspuns celălalt.
8. **Numără patru lucruri:** aprobate bine, aprobate greșit, oprite degeaba, rămase la tine. Primul număr singur nu spune dacă te poți baza pe sistem.
9. **Citește fiecare aprobare greșită.** Dacă seamănă între ele, ai găsit punctul slab. Repară-l, apoi încearcă pe alte facturi, nu pe aceleași.

**Atenție la date.** Facturile conțin nume, conturi și prețuri. Un model rulat local le păstrează pe calculatorul tău; la un serviciu online, verifică întâi dacă ai voie să le trimiți.

**Zero greșeli din 30 nu înseamnă zero greșeli.** Dacă dai 30 de facturi greșite și niciuna nu este aprobată, rata reală poate fi totuși de până la aproximativ 10%. Păstrează verificarea omului la sumele mari.
