# Ce protecție reduce aprobările greșite la verificarea achizițiilor?

**Evaluare independentă înainte de rulare · 23 decembrie 2026**

Am analizat „Metoda pentru compararea protecțiilor”, versiunea propusă la 23 decembrie. Trimiterile la rânduri sunt la fișierul primit. Am folosit rezultatele celor 30 de achiziții așa cum au fost comunicate. Nu am verificat jurnalele inițiale și nu am rulat modele, protecții sau simulări. Exemplele numerice de mai jos sunt calcule de proiectare.

## Verdict

**Aș modifica metoda înainte de etapa 1.** Cele patru condiții pot separa contribuțiile lui A și B. Planul le folosește împreună doar pe achizițiile care au inspirat protecțiile și numai la modelele selectate după rezultat. Pe lotul nou, comparația I–IAB poate confirma doar efectul pachetului pentru un model.

Aș alege dinainte un model care rulează acceptabil pe laptop. Aș muta toate cele patru condiții pe aceleași 120 de achiziții noi și aș păstra programul fără AI. Aș renunța în acest studiu la clasamentul celor șapte modele și la concluzii despre familii.

În lotul vechi, cel mai bun model după numărul de rezolvări a avut 20 de reușite și 6 aprobări greșite. Programul a avut 19 și 0. Diferența netă de o rezolvare nu spune câte cazuri a câștigat și câte a pierdut fiecare. Nici zero-ul programului, scris pe acele cazuri, nu este validare independentă. Întrebarea practică este **ce rezolvă modelul în plus față de program și ce aprobări greșite introduce în schimb**.

O problemă este **blocantă** când împiedică răspunsul la întrebarea indicată, **importantă** când poate schimba interpretarea rezultatului și **minoră** când afectează mai ales claritatea sau reproducerea.

## 1. Ce putem separa prin I, IA, IB și IAB?

### Blocantă pentru atribuirea efectului — lipsesc IA și IB din etapa 3 (r. 16–27, 31–35)

**Motiv.** Dacă I aprobă greșit 8 cazuri și IAB doar 2, aceleași cifre pot apărea când A rezolvă singură problema, când B o rezolvă singură sau când doar combinația funcționează. Pe cele 30 de cazuri, documentul marchează corect rezultatele drept exploratorii.

**Corectură.** Pentru același model și aceleași achiziții, păstrați instrucțiunile I în toate cele patru condiții. Notați cu `r` proporția aprobărilor greșite între cazurile în care aprobarea este interzisă. O diferență pozitivă în tabel înseamnă reducerea riscului.

| Întrebare | Reducerea măsurată |
|---|---|
| Cât ajută A fără B? | r(I) − r(IA) |
| Cât ajută A când există B? | r(IB) − r(IAB) |
| Cât ajută B fără A? | r(I) − r(IB) |
| Cât ajută B când există A? | r(IA) − r(IAB) |
| Cât ajută pachetul complet? | r(I) − r(IAB) |

Interacțiunea se vede comparând primele două reduceri. Dacă A evită aceleași greșeli pe care le oprea B, B poate deveni redundantă după A. Dacă B funcționează numai când A furnizează dovezi verificabile, efectul poate crește. Verificați și identitatea cazurilor. Nu adunați câștigurile separate.

**Alegerea mea pentru analiză.** Aș declara principale cele două întrebări despre eliminarea pe rând a unei protecții din sistemul complet, IAB față de IB și IAB față de IA. Aș folosi corecția Holm pentru aceste două teste, cu prag global de 5%. Celelalte comparații și interacțiunea rămân estimări secundare. Dacă miza este strict pachetul, se poate alege dinainte un singur test IAB față de I.

### Importantă — instrucțiunile și regulile de lucru se pot schimba simultan (r. 19–26)

**Motiv.** I precizează și prioritatea problemelor suprapuse. Aceasta poate completa politica de decizie. În plus, un model căruia A îi livrează registrul poate totuși primi ordinul de a-l interoga personal.

**Corectură.** Fixați o singură politică, aceleași surse accesibile, același format al răspunsului și aceeași cerință de dovadă. Scrieți în toate condițiile că o verificare deja furnizată cu sursa ei nu trebuie repetată. Păstrați L ca reper istoric. Pentru o afirmație despre efectul instrucțiunilor este necesar și L pe cazurile noi, cu restul identic. Altfel, I doar ține instrucțiunile constante.

### Blocantă pentru interpretarea lui B — ce înseamnă „document citit” și „dovadă”? (r. 26–27, 40–41)

**Motiv.** Dacă B cere un apel al modelului, poate respinge o verificare făcută corect de A. Dacă orice rezumat al lui A bifează automat toate citirile, B devine mai permisivă în IAB. În plus, prezența unei valori în document nu dovedește că a fost folosită corect.

**Exemplu.** Avizul conține 10 găleți și 12 saci. Factura cere 12 găleți. Modelul citează „12” din aviz și aprobă. Cifra există, dar aparține altui articol. Chiar și două citate exacte, „10 găleți” și „12 găleți”, pot însoți o aprobare greșită.

**Corectură.** Definiți pentru fiecare decizie dovezile obligatorii, inclusiv ce se întâmplă dacă modelul nu citează nimic. B consultă același jurnal de proveniență în ambele condiții. O informație livrată de A este eligibilă numai pentru câmpul documentat. Verificați documentul, articolul, câmpul, valoarea și unitatea. Pentru calcule păstrați operanzii și sursele. Distingeți datele livrate de datele efectiv citate. B nu are acces la răspunsul etalon. Dacă B verifică doar citirea și citatele, descrieți exact această limită. Verificarea logicii verdictului ar fi o funcție suplimentară.

### Importantă — B combină oprirea, explicația și o nouă încercare (r. 27)

**Motiv.** Un rezultat mai bun poate veni din oprirea unei aprobări, din informația primită în motivul respingerii sau din timpul suplimentar. „Cel mult două respingeri” poate fi implementat în mai multe feluri.

**Corectură.** Aș fixa două propuneri în total. După prima respingere se comunică motivul, după a doua cazul merge la om. Păstrați prima propunere, fiecare motiv, verdictul final, timpul și tokenii. Fixați limitele comune și raportați consumul suplimentar. Pentru a izola efectul mesajului ar trebui o reîncercare de control fără motiv specific. Aș lăsa această întrebare pentru alt studiu.

**Economie pe CPU.** Dacă B rămâne invizibilă până la prima propunere și nu schimbă niciun pas anterior, aceeași propunere poate încheia I și porni verificarea IB. Procedați identic pentru IA și IAB. Numai propunerile respinse cer o continuare reală, din aceeași stare. Puteți calcula și ce ar fi făcut o simplă oprire cu trimitere la om. Din jurnalul inițial nu puteți deduce răspunsul după feedback. Dacă prezența lui B schimbă instrucțiunile inițiale, rulați separat.

## 2. Face A aproape toată munca?

### Importantă pentru comparația sistemelor, blocantă pentru o afirmație despre contribuția modelului (r. 26, 33)

**Motiv.** A identifică furnizorul, compară contul, caută duplicate, verifică aritmetica și semnalează diferențele. Dacă o singură diferență impune oprirea, verdictul poate fi dedus printr-o regulă scurtă, chiar dacă A nu îl scrie. Se schimbă simultan accesul la informații, volumul textului, numărul de pași și interpretarea datelor. Nu se poate ști din descriere câtă muncă rămâne modelului.

**Corectură.** Păstrați A și adăugați un reper ieftin, **aceeași ieșire A + reguli fixe, fără model**. Regulile aplică politica stabilită, inclusiv toleranțele și prioritatea problemelor. Când informațiile sunt insuficiente, trimit cazul la om. Dacă programul existent face exact asta pe aceleași intrări, folosiți-l o singură dată. Dacă modelul primește și alte surse, consemnați diferența sau oferiți acces echivalent.

Comparați acest reper în primul rând cu IA, apoi cu IAB pentru rezultatul practic. Pe fiecare caz marcați separat ce decide corect numai modelul, ce decide corect numai programul, ce aprobări greșite apar și ce cazuri rămân la om. Cuantificați câte verdicte sunt deja determinate de ieșirea A conform politicii. Egalitatea totalurilor poate ascunde erori pe cazuri diferite.

Includeți cazuri în care diferența numerică are interpretări diferite. De exemplu, pentru 10 bucăți comandate și 8 livrate, o factură pentru 8 poate fi admisibilă dacă politica permite livrarea parțială, iar una pentru 10 poate fi nejustificată. Dacă informația decisivă se află într-o observație scrisă în română, verificați că ambele sisteme au acces la ea. Pentru a izola strict căutarea ar trebui o variantă A care livrează doar date brute. Aș amâna-o.

## 3. Favorizează selecția norocul?

### Importantă — pragurile aleg saltul observat pe un lot mic (r. 31–35)

**Motiv.** Da. Din șapte modele, unele pot avea o rulare I neobișnuit de slabă sau una IAB neobișnuit de bună. Regula „+5 corecte sau −3 aprobări greșite” admite un model care câștigă cinci rezolvări, dar aprobă greșit mai des. Admite și un model care doar transferă deciziile la om. Un model cu două aprobări greșite în I nu poate trece al doilea prag, chiar dacă le elimină pe ambele. Dacă A ajută și B anulează câștigul, modelul poate fi eliminat înainte de comparația care ar arăta acest lucru.

**Corectură.** Alegeți acum un singur model pe criterii de utilizare documentate, cum ar fi timpul pe laptop, memoria și suportul pentru instrumente. Dacă păstrați selecția, definiți înainte eligibilitatea după un minim de rezolvări automate, apoi ordonați după mai puține aprobări greșite în IAB, mai multe rezolvări corecte, timp și un criteriu fix de departajare. Precizați ce faceți dacă nu se califică nimeni sau dacă sunt peste trei candidați. Nu înlocuiți modelul după ce vedeți lotul nou.

O evaluare pe date independente rămâne utilă pentru modelul selectat. Ea nu confirmă că modelul este cel mai bun dintre cele șapte. Riscul de selecție pe un rezultat fluctuant este bine documentat de [Cawley și Talbot, 2010](https://www.jmlr.org/papers/v11/cawley10a.html).

### Blocantă pentru întrebarea despre familii (r. 6, 14, 31–33)

**Motiv.** Un singur finalist nu permite compararea familiilor. Și la un reprezentant pe familie, familia se confundă cu modelul, dimensiunea, cuantizarea și modul de utilizare a instrumentelor.

**Corectură.** Scoateți întrebarea din concluzia principală. Dacă o păstrați exploratoriu, fixați reprezentanții dinainte, folosiți aceleași cazuri și comparați direct reducerile riscului între modele. Un rezultat semnificativ la un model și nesemnificativ la altul nu demonstrează că efectele diferă. Pentru generalizare la familii ar trebui mai mulți reprezentanți comparabili din fiecare.

## 4. Ajung 120 de achiziții noi?

**Da pentru o comparație limitată la lotul nou și pentru unele efecte mari. Nu pentru a demonstra că rata este sub 2%, că protecțiile sunt echivalente sau că sistemul poate aproba autonom în practică.**

### Importantă — numărul relevant depinde de întrebare (r. 38–45)

**Motiv.** Contează câte achiziții au interdicție de aprobare. O diferență tolerată nu intră automat în acest grup. Dacă toate cele aproximativ 76 de nepotriviri interzic aprobarea, calculul de circa 4% din proiect este corect pentru o **limită superioară unilaterală de 95%**.

| Situație ipotetică, fără erori observate | Limită superioară unilaterală de 95% |
|---|---:|
| 0 aprobări greșite din 76 de cazuri interzise | 3,87% |
| 0 alarme false din 44 de cazuri aprobabile | 6,58% |
| 0 aprobări greșite din 120 de cazuri, dacă toate ar interzice aprobarea | 2,47% |
| 0 aprobări greșite din 149 de cazuri interzise | 1,99% |

**Corectură.** Specificați exact numitorii și tipul intervalului înainte de test. La zero erori, limita binomială exactă este `1 − 0,05^(1/n)`. La 0/76, capătul superior al intervalului bilateral de 95% este 4,74%. Pentru o limită unilaterală sub 2% sunt necesare minimum 149 de cazuri interzise independente, cu zero erori, pentru un sistem stabilit dinainte. Păstrați separat și cazuri aprobabile. [Explicația formulei și a diferenței dintre limite](https://faculty.washington.edu/fscholz/DATAFILES498B2008/ConfidenceBounds.pdf).

Aceste limite presupun un model de eșantionare binomial adecvat. La cazuri alese deliberat în proporții fixe, prezentați întâi rezultatul pentru lotul construit și pe tipuri. La variante dependente ale aceluiași scenariu, analizați pe grupuri. Nicio limită din tabel nu garantează riscul pe facturi reale.

### Importantă — zero erori și dovada unei îmbunătățiri sunt întrebări diferite

**Motiv.** La comparații pe aceleași achiziții contează cazurile în care sistemele diferă. Două exemple ipotetice pe 76 de achiziții interzise arată aceeași reducere netă de 6/76, adică 7,9 puncte procentuale.

| Aprobări greșite evitate | Aprobări greșite nou introduse | Test McNemar exact, bilateral, neajustat |
|---:|---:|---:|
| 6 | 0 | p = 0,0313 |
| 8 | 2 | p = 0,1094 |

„Evitată” include și trecerea la om. Nu înseamnă automat rezolvare corectă. La 3 evitate și 0 introduse, p = 0,25. Pragul de selecție de trei cazuri nu este o dovadă statistică.

**Corectură.** Pentru fiecare comparație raportați ambele sensuri, diferența în puncte procentuale și un interval de 95% pentru date pereche, de exemplu [Newcombe, 1998](https://pubmed.ncbi.nlm.nih.gov/9839354/). Folosiți testul exact McNemar pentru perechi independente și declarați ajustarea testelor principale. Exemplele din tabel sunt pentru câte o comparație izolată.

**Cât de ușor se vede un efect?** Pentru 76 de cazuri independente, un singur test bilateral la 5% și ipotezele de mai jos, probabilitatea de a detecta diferența este aproximativ cea din ultima coloană.

| Proporție cu eroare evitată | Proporție cu eroare introdusă | Reducere netă | Putere |
|---:|---:|---:|---:|
| 5% | 0% | 5 puncte | 18% |
| 10% | 0% | 10 puncte | 78% |
| 15% | 5% | 10 puncte | 41% |

Acestea sunt scenarii, nu predicții din cele 30 de achiziții. Am însumat probabilitățile binomiale pentru numărul de perechi discordante și, condiționat de acesta, pentru direcția lor, folosind regiunea de respingere a testului exact bilateral. [Metoda de calcul pentru proporții pereche](https://www.ncss.com/wp-content/themes/ncss/pdf/Procedures/PASS/Tests_for_Two_Correlated_Proportions-McNemar_Test.pdf). Cu două teste principale ajustate, puterea poate scădea. Cele șase greșeli ale agentului liber nu estimează câte vor rămâne după repararea instrucțiunilor.

## 5. Ce aș scoate și ce lipsește?

| Gravitate și problemă | De ce contează | Corectură concretă |
|---|---|---|
| **Blocantă** pentru utilitate. Abținerea poate câștiga singură (r. 37–42) | „Trimite tot la om” și „respinge tot” obțin zero aprobări greșite. | Păstrați riscul ca măsură principală. Raportați alături rezolvările automate corecte din total, aprobările corecte dintre cazurile aprobabile, alarmele false și trimiterile la om. Stabiliți dinainte ce pierdere de automatizare acceptați. Fără un prag justificat, descrieți schimbul și evitați desemnarea unui câștigător global. |
| **Blocantă** pentru validare. Lipsește o descriere a etalonului independent (r. 25–27, 33, 37–41) | Aceeași eroare de logică în A, program și evaluator poate primi punctaj maxim. Unele cazuri pot cere obligatoriu control uman. | Fixați separat decizia permisă, motivele acceptate, toleranțele, prioritățile și dovezile necesare. Verificați etichetele pe documentele finale, independent de codul evaluat, înainte de rezultate. Țineți etalonul ascuns sistemelor. O escaladare obligatorie este respectarea regulii, dar nu o rezolvare automată. |
| **Importantă**. Alt punct de pornire poate produce aceleași tipare (r. 33–35) | Alte numere și formulări nu garantează scenarii noi. Un autor sau șablon poate trăda verdictul. | Separați loturile după scenarii de bază, furnizori și șabloane. Distribuiți între autori atât cazuri valide, cât și nevalide. Includeți documente cu probleme suprapuse, duplicate mascate, excepții valide și dovezi lipsă. Rezervați și exemple unde fiecare regulă ar putea bloca pe nedrept. |
| **Importantă**. „Blocare greșită” este ambiguă (r. 40–41) | Un verdict corect din întâmplare poate încălca cerința de dovadă. Două respingeri pot aparține aceleiași achiziții. | Separați verdictul corect fără dovadă, verdictul corect cu dovadă respins eronat și verdictul greșit acceptat. Raportați pe regulă atât evenimentele, cât și achizițiile unice afectate și pierderile finale. Evaluați explicațiile după o grilă, fără a vedea condiția. |
| **Importantă**. „Programul întâi” poate ascunde erori (r. 28) | Modelul nu mai vede o aprobare greșită pe care programul o consideră sigură. | Păstrați analiza secundară numai dacă trimiterea la model se decide din ieșirea programului, fără etalon, iar modelul ar primi exact aceleași intrări și aceeași stare. Numărați separat greșelile fiecărei ramuri și costul programului. |
| **Importantă**. Reluări și defecțiuni (r. 48–50) | O modificare după citirea rezultatelor poate adapta sistemul la test. Eliminarea răspunsurilor invalide poate favoriza o condiție. | Fixați limitele de timp și pași, ordinea echilibrată, conversații noi și aceeași stare a registrelor. Înregistrați separat eșecurile tehnice și răspunsurile invalide, fără excluderi selective. Versionați remedierea și refaceți toate comparațiile afectate. Dacă ajustați politica după rezultate, păstrați acea analiză exploratorie și confirmați pe alt lot. |
| **Minoră**. Costul este greu de reprodus (r. 31, 42, 49) | O „rulare” poate însemna o achiziție, un lot sau mai multe încercări. | Notați modelul exact, cuantizarea, setările de generare, contextul, versiunea instrumentelor, timpul pe achiziție, tokenii și reîncercările. Separați costul experimental cu răspunsuri reutilizate de costul fiecărei variante folosite singure. |

### Fișa minimă de rezultate

Pentru fiecare sistem, publicați tabelul deciziilor. Dacă o categorie nu există, marcați-o ca atare. „Alarmă” înseamnă o decizie de neconformitate, distinctă de abținere. Un eșec tehnic se înregistrează o singură dată în tabel și separat se notează dacă a ajuns la om.

| Decizia etalon | Aprobă | Semnalează neconformitate | Cere control uman | Eșec tehnic | Total |
|---|---:|---:|---:|---:|---:|
| Aprobarea este justificată | | | | | |
| Neconformitate care interzice aprobarea | | | | | |
| Control uman obligatoriu, dacă există | | | | | |

Păstrați și un rând de date pentru fiecare achiziție cu rezultatele tuturor condițiilor, ca să puteți reconstitui perechile. Dacă există control obligatoriu, arătați separat aprobările din această categorie și totalul tuturor aprobărilor interzise. Nu confundați „ce proporție dintre cazurile interzise a fost aprobată?” cu „ce proporție dintre aprobările emise a fost greșită?”. A doua depinde și de amestecul de cazuri și este nedefinită dacă nu există aprobări.

## 6. Cât de mult s-a răspuns deja în literatura disponibilă?

Am căutat în română și engleză studii și implementări publice despre confruntarea celor trei documente, accesul la dovezi, controalele programate și aprobările greșite. Am verificat afirmațiile centrale din cele patru trimiteri ale proiectului în texte, fragmente indexate sau rezumate disponibile. Nu am reprodus rezultatele autorilor. Căutarea este orientativă.

### Cel mai apropiat precedent practic

**[mmerlyn/invoice-review-agent](https://github.com/mmerlyn/invoice-review-agent)** este un proiect public cu rezultate raportate de autor. Compară reguli, date pregătite de cod pentru un singur apel, un agent cu instrumente și varianta în care programul decide primul. Urmărește aprobările greșite înainte și după control. Pe un lot dificil de 100 de facturi, autorul raportează patru aprobări greșite în varianta cu programul primul. Schimbarea contului apărea în observații, iar programul aproba înainte ca agentul să poată interveni. Următorul lot proaspăt a revenit la distribuția inițială și nu a retestat exact acea dificultate.

Acest proiect acoperă deja o parte mare din ideea practică. Este o demonstrație tehnică cu Claude, nu o validare independentă a combinației A × B pe modele mici locale în română. Merită citit mai ales pentru că documentează erori produse de reguli înaintea agentului și aprobări corecte blocate din cauza formatului citării.

### Studii și teste conexe

| Sursa | Rezultat relevant și limita comparației |
|---|---|
| [FinRCA-Bench, Ghawate](https://arxiv.org/abs/2608.18534) | Pe 2.250 de cazuri sintetice de reconciliere financiară, autorul separă accesul la documente de diagnostic. Cu modelul și instrucțiunile fixe, metoda de recuperare a datelor schimbă mult rezultatul. Este un precedent direct pentru problema A. Diagnosticul cu 16 clase diferă de aprobarea sau oprirea unei facturi. |
| [Cadel, Can Coding Agents Do Accounting?](https://cadel.ai/blog/ai-agents-invoice-reconciliation-benchmark) | Raport tehnic comercial cu șapte sisteme pe 35 de cazuri sintetice de transport. Compară fluxuri complete și costuri. Nu izolează A și B. |
| [Keel, Sökel, tabelele 3–4 și §7](https://arxiv.org/abs/2612.27703) | Creșterea 67,8% → 83,9% apare în text. Pentru Qwen3.5 4B, primul strat ajunge deja la 83,1%, iar următorul coboară la 77,1%. Câștigul total poate ascunde pierderi intermediare. Sarcinile sunt întrebări despre date. |
| [Mingbird, tabelul 11](https://arxiv.org/abs/2610.02001) și [Harness Leverage Across Model Size, Wang și Huang](https://arxiv.org/abs/2611.21407) | Primul studiu raportează 0,861 → 0,755 la dezactivarea a patru controale pe Gemma 4 E2B. În al doilea, eliminarea a șase verificări produce diferențe cu intervale care includ zero la toate cele patru dimensiuni analizate. Condițiile diferă. Nu putem presupune dinainte că B va ajuta. |
| [Reason Less, Verify More, Reddy și colab., tabelele 2 și 6](https://arxiv.org/abs/2607.07405) | Se confirmă 29,6% → 42,0% la succesul sarcinii în domeniul rezervărilor aeriene. La o anumită regulă pentru bagaje, aproximativ 95% dintre blocări au fost greșite. Procentul nu se aplică tuturor controalelor. Un motiv bun pentru evaluare pe regulă. |
| [Requirement-Bound Verified Commissioning, Iscan](https://arxiv.org/abs/2609.30219) | Rezumatul raportează 0/83 și apoi 1/146 în afara testului inițial. Numitorii sunt planurile acceptate, nu toate planurile care trebuiau oprite. Domeniul este mecatronica. Nu comparați direct ratele cu 0/76 din proiect. |

**Concluzie despre noutate.** Nu am identificat în sursele verificate o evaluare care să combine exact aceleași patru condiții, pe aceleași achiziții noi în română, la un agent mic local, cu aprobarea interzisă ca rezultat principal și cu un reper fără AI pe aceleași date pregătite. Aceasta este o posibilă contribuție. Nu revendicați prioritatea pentru verificarea facturilor prin reguli și AI sau pentru ideea de a opri o decizie nesusținută.

## 7. Varianta minimă pe care aș aproba-o

1. **Cele 30 vechi rămân pentru dezvoltare.** Alegeți un model dinainte. Verificați pe câteva exemple separate că A și B respectă regulile, apoi înghețați instrucțiunile, programul, criteriile și analiza.
2. **Pregătiți cele 120 noi fără a consulta rezultatele sistemelor.** Fixați compoziția, de exemplu 76 de cazuri cu aprobare interzisă și 44 aprobabile, dacă aceasta este împărțirea justificată. Verificați independent etalonul și păstrați-l separat.
3. **Comparați pe fiecare achiziție I, IA, IB, IAB și programul fără AI.** Adăugați regulile pe ieșirea A numai dacă programul existent nu oferă deja acest reper. Reutilizați prima propunere numai în condițiile descrise la §1.
4. **Publicați câștigurile și pierderile pe aceleași cazuri.** Arătați câte aprobări greșite devin decizii corecte, câte devin trimiteri la om și câte apar pentru prima dată. Prezentați separat ce aduce modelul peste program.

Chiar fără reutilizarea răspunsurilor, sunt **480 de evaluări model–achiziție** înainte de reîncercări, față de **660–840** în planul inițial dacă etapa 3 are loc (420 în etapa 1, între 0 și 180 în etapa 2 și 240 în etapa 3). Nu este o estimare de ore. Modelele și condițiile au costuri diferite.

**Decizia mea.** Aș elimina selecția intermediară și aș păstra cele patru condiții pe lotul nou. Dacă bugetul permite doar I și IAB, aș restrânge întrebarea la efectul pachetului. Dacă singurul câștig este că mai multe cazuri ajung la om, rezultatul merită raportat drept reducere a aprobărilor riscante prin abținere. O creștere a capacității de verificare autonomă cere și rezolvări corecte suplimentare.
