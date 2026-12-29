# Audit independent al protecțiilor pentru verificarea achizițiilor

[ovidiuboticiu/banc-ambalaje, main, 2a3309e80a8248f892d0329aa38195b22fb480de](https://github.com/ovidiuboticiu/banc-ambalaje/tree/2a3309e80a8248f892d0329aa38195b22fb480de) · Amprenta calculată `91fafad26b93`

**Nu am găsit o problemă blocantă care să justifice refacerea integrală a rulării.** Aș păstra primele hotărâri I și IA salvate și aș verifica din nou dovezile pentru IB și IAB. Aș amâna alegerea modelului până la verificarea tuturor celor 14 porniri. Cele mai importante erori sunt în pază, în salvarea primei hotărâri la o cădere și în raportare.

**Paza poate accepta dovezi false și poate respinge dovezi valide.** La A023, pentru șuruburile din aviz, a respins „3 000 buc” și a acceptat „3000 kg”. Într-un test separat am înmulțit pe rând cu 100 prețul fiecărui articol din câmpul `convenit` al aprobărilor simulate. Paza a primit 130 din 133 de variante. Am construit aceste probe pentru a testa paza. Frecvența erorilor în răspunsurile modelelor rămâne necunoscută.

**Limita concluziei** este că la acest commit există proba A045, dar nu există jurnalele rulării principale în `rezultate/protectii`. Pot demonstra erorile instrumentului. Nu pot estima câte rezultate reale schimbă sau dacă se schimbă modelul ales.

## Ce am rulat și ce am evaluat prin citire

Am verificat că `main` indica exact commitul cerut. Am lucrat într-un director separat, cu fișiere selectate explicit. Am verificat că toate cele 389 de fișiere extrase coincid cu versiunile din Git. Nu am modificat repozitoriul și nu am deschis cele trei căi excluse. Nu am rulat nimic pe setul de confirmare.

- **Rulat cu Python 3.12.14.** Prima comandă de test a fost `python tests/test_protectii.py`. Au trecut **19 din 19**. Am rulat și `python scripts/doar_cod.py --set reglaj`, apoi `python scripts/raport_protectii.py reglaj protectii_proba`. Rezultatul reperului fără AI este identic octet cu octet cu cel din commit.
- **Verificări independente.** Am recitit datele brute pentru toate cele 90 de achiziții, am simulat apelurile agentului și erorile serverului, am redat cele 14 conversații de probă și am testat reluarea în directoare temporare. Am rulat raportul pe date controlate, inclusiv 7 modele × 2 porniri × 30 de achiziții simulate.
- **Prin citire.** Am citit integral cererea, metoda, scripturile și testele indicate, cele 14 jurnale și fișierul de mediu al probei. Am analizat accesul la fișiere, cererile HTTP și ce poate garanta salvarea mediului. Nu am pornit LM Studio sau modele reale. Identitatea stării interne a serverului, timpii reali, efectele cache-ului și consecvența instalării între rulări rămân neverificate.

## Constatări și reparații

### 1. Importantă — numerele și unitățile schimbă rezultatul pazei

`scripts/protectii.py` r. 83–91, 113–124, 137–154, 186–196 · `scripts/doar_cod.py` r. 19–34

Am pornit de la `buna(id)` din teste, am schimbat câte un câmp și am apelat `Paza.verifica` cu sursele citite. Pentru probleme am indicat explicit articolul relevant.

| Caz și intrare | Obținut | Așteptat |
|---|---|---|
| A001, preț convenit pentru `PR-CW-50`, scris `1893` în loc de `18,93` | Primit | Respins |
| A023, `SU-GC-35`, aviz, `3 000 buc` sau `3000 kg` | Prima respinsă, a doua primită | Invers |
| A045, `SU-GC-35`, `3 cutii` la mia de bucăți | Primit, cu contradicție | Primit fără contradicție, factura are 3.000 bucăți |
| A023, aprobare cu `3000.00` convenite și 4.000 facturate | Fără contradicție | Contradicție consemnată, fără a opri automat aprobarea |

`numere("18,93")` întoarce și 1893. Pentru `3000.00`, maximul devine 300000. Semnul se pierde, iar unitatea nu se verifică. Rezumatul A omite unitățile explicite disponibile în XML și aviz. Pe cele 45 de achiziții bune, excluzând transportul, toate cele 133 de cantități cu „kg” adăugat au trecut. Au trecut și toate cele 43 de prețuri înmulțite cu 100 din comenzile bune în tabel.

**Corectură.** Păstrați unitatea din document și folosiți aceeași conversie în A, B și `contradictie`. Recunoașteți grupurile de mii, zecimalele și semnul fără a genera valori incompatibile. Convertiți cutiile numai când ambalarea este documentată. Păstrați toleranța de 0,02 lei la comparația economică, distinctă de citarea valorii.

**După rulare.** Contradicțiile se recalculează integral. Pentru deciziile B se aplică regula de recuperare de la final. Adăugarea unităților în mesajul A ar schimba intrarea IA și trebuie tratată separat.

### 2. Importantă — documentul poate conține numărul, dar dovada poate privi alt câmp

`scripts/protectii.py` r. 146–158, 167–184 · `scripts/raport_modele.py` r. 11–18

- A003, `pret`, cod `INVENTAT`, document `factura`, valoare `50`. B primește cantitatea drept preț. Pentru codul real `VT-MIN-05` acceptă și valoarea rândului 1.163,00 în locul prețului unitar 23,26.
- A065, `transport`, cod `TRANSP`. B acceptă 29,90, prețul spumei. Transportul facturat este 120,00. Citarea corectă trece și ea.
- A005 are două probleme, cont și preț. Am păstrat prețul real 29,01 și am schimbat numai literele băncii din IBAN, din `CBVR` în `FALS`. B a primit ambele dovezi, iar funcția de scor a dat `corect` după tipuri. Cu prețul inventat 9999, B a respins.

**Corectură.** Cereți pentru fiecare problemă un câmp compatibil și un articol identificabil când problema privește un produs. Comparați identificatorii integral după normalizare. Eliminați căutarea generică de fragmente numerice pentru IBAN, CUI și coduri. Verificați fiecare element, inclusiv elementele cu tip necunoscut. Toate exemplele cu sursă greșită ar trebui respinse fără a judeca logica verdictului.

**După rulare.** Dovezile se reverifică din conversații. O primă propunere acceptată eronat nu are o a doua încercare salvată.

### 3. Importantă — o citire suplimentară poate anula dovada furnizată de A

`scripts/protectii.py` r. 92–95, 107–109, 146–148, 179–182

La A044, A spune în secțiunea `registru` că IBAN-ul din notă, terminat în 8342, lipsește din registru. În IA am citat exact acea comparație pentru problema `cont`. Cu comanda citită, B a primit-o. După încă un apel corect la `citeste_furnizor`, B a respins aceeași dovadă. Registrul brut înlocuiește rezumatul, deși modelul le vede pe amândouă.

**Corectură.** Păstrați separat observația din factură și comparația făcută de A. Acceptați aceeași comparație în ambele situații, strict pentru câmpul documentat. Nu atribuiți IBAN-ul listei de conturi autorizate.

**După rulare.** O respingere devenită acceptare se repară din prima hotărâre. Eliminați din costul recalculat continuarea devenită inutilă.

### 4. Importantă — documentele cerute odată cu verdictul se pierd pentru încercarea a doua

`scripts/protectii.py` r. 238–254, 259–276 · `tests/test_protectii.py` r. 105–107

Am pus cele cinci citiri pentru A045 și verdictul bun în același mesaj. La pasul următor am repetat verdictul. Atât în I, cât și în IA am obținut două respingeri și trimitere la om. Testul existent verifică doar prima respingere, care este justificată. La a doua, cererea către model conținea deja toate documentele. B trebuia să accepte. Instrucțiunea `break` sare peste actualizarea lui `citite`.

**Corectură.** Salvați separat sursele vizibile înainte de verdict și citirile în curs. După verificarea primei propuneri, adăugați citirile reușite înaintea continuării. Păstrați primul instantaneu în `citite_la_prima`.

**După rulare.** Reconstruiți sursele până la fiecare mesaj și reevaluați a doua propunere. Dacă evidența corectată ar fi schimbat o reamintire intermediară, reluați doar continuarea afectată.

### 5. Importantă — eșecul tehnic, răspunsul invalid și prudența se confundă

`scripts/protectii.py` r. 167–184, 200–203, 221–253, 273–280 · `scripts/raport_protectii.py` r. 56–73 · `scripts/raport_modele.py` r. 11–18, 32–36

Am simulat HTTP 400 cu mesajul `context length exceeded`. Înainte de primul verdict rezultă `fara_verdict`. La revenire, cauza rămâne în `revenire.oprire`, dar raportul numără `nesigur`. Trei mesaje libere sau epuizarea pașilor la revenire ajung în aceeași categorie. La A045, cu documentele citite, `probleme="text"` devine `[]`, cu zero apeluri greșite și verdict primit. La A005, valoarea goală a unei probleme provoacă o nouă încercare, deși un câmp neclar din `convenit` poate trimite direct la om.

**Corectură.** Păstrați separat verdictul, destinația operațională și cauza opririi pe fiecare condiție. Marcați invaliditatea din argumentele brute înainte de conversie. Distingeți câmpul explicit neclar de o proprietate absentă. Numărați separat depășirea contextului, lipsa verdictului și apelurile invalide, cu toate cazurile păstrate în numitor.

**După rulare.** Recalculabil din `prima`, `revenire` și apelurile brute salvate. Schimbarea mesajului primit de model cere o continuare nouă dacă se dorește rezultatul corectat.

### 6. Importantă — o eroare la revenire poate înlocui prima hotărâre

`scripts/protectii.py` r. 221–226, 239–243, 259–281, 292, 303–305, 315–325

Am simulat la A003 o primă aprobare, apoi HTTP 500 după respingere. Pe disc a rămas numai A045. La repornire, A003 a fost cerută de la început și s-a salvat `nesigur` în locul aprobării inițiale. Un timeout sau un apel fără obiectul `function` poate ieși tot prin excepție. Astfel, o problemă apărută numai în B poate schimba retrospectiv observația I sau IA păstrată.

Reluarea normală sare corect peste ID-urile complete. Un ultim rând JSON trunchiat blochează citirea. Fără separatorul final de linie, următoarea scriere poate lipi două obiecte. Cu o selecție artificială `[A003,A003,A045]`, A003 s-a scris de două ori. Selecția reală are 30 de ID-uri distincte.

**Corectură.** Salvați atomic prima etapă și conversația înainte de revenire. Reluați după cheia model, pornire, set, ID și versiune. Validați unicitatea, separați ultima linie incompletă și păstrați un jurnal al încercărilor eșuate.

**După rulare.** Rândurile complete se recuperează. O primă hotărâre nesalvată nu se poate reconstrui din JSONL. Un caz lipsă cere o nouă rulare punctuală, consemnată ca atare.

### 7. Importantă — raportul poate alege modelul înainte de terminarea explorării

`scripts/raport_protectii.py` r. 38–54, 58–65, 83–85 · `scripts/protectii.py` r. 285–289, 302–313

Cu toate cele șapte fișiere IA complete și toate fișierele I goale sau absente, raportul a ales `gemma-4-12b-it` în simularea cu scoruri egale. Trebuia să amâne alegerea. A acceptat și un rând atribuit altui model, precum și un lot uniform cu amprentă veche. Schimbarea unei comenzi și a lui `verificare_etapa0.py` în copia temporară a lăsat amprenta neschimbată. Ea acoperă trei scripturi.

**Corectură.** Verificați exact cele 14 combinații așteptate, câte 30 de ID-uri unice, metadatele fiecărui rând și versiunea înghețată. Legați rezultatele de selecție, documente, dependențe și mediul relevant. În confirmare păstrați modelul ales, fără o nouă selecție.

**După rulare.** Refaceți validarea și clasamentul. Completați doar combinațiile lipsă sau cu proveniență imposibil de stabilit. Un duplicat într-un fișier existent și două amprente diferite au blocat corect alegerea în teste.

### 8. Importantă — raportul nu acoperă toate măsurile fixate

`scripts/raport_protectii.py` r. 31–35, 56–85 · `note/metoda_protectii.md` r. 38, 43–47, 57, 65–66

În proba Gemma E4B, IA, A045, modelul aprobă fără comandă și lasă valorile goale. Raportul afișează o „hotărâre bună oprită” și pierdută. Verdictul coincide cu eticheta, dar oprirea era justificată. La Qwen 9B, I, textul intermediar indică 5 bucăți de lavabilă, iar hotărârea finală indică 15. Scorul strict singur nu surprinde explicația falsă. Ambele exemple sunt la r. 1 din fișierele `gemma-4-e4b-it_IA_reglaj.jsonl` și `qwen3.5-9b_I_reglaj.jsonl` din `rezultate/protectii_proba`.

Raportul simulat complet tipărește 35 de valori p exploratorii. Pentru 19 cazuri evitate și zero apărute afișează `0.000` în loc de aproximativ `0,000003815`. Față de programul fără AI arată câștigurile și pierderile de corectitudine, dar omite diferența de greșeli aprobate și intervalele aferente.

**Corectură.** Separați verdictul corect oprit de blocarea greșită, adjudecați dovezile și explicațiile și raportați pe reguli. Adăugați timpul și tokenii pe achiziție, intervalele secundare și descrierea separată a conversațiilor autorului. Rezervați testul confirmatoriu exclusiv comparației IAB cu I pe cele 76 de cazuri cu probleme. Afișați valorile p mici în notație științifică. O reducere obținută prin escaladare indică mai multă prudență.

**După rulare.** Este suficientă reanaliza jurnalelor și a documentelor, cu verificare umană pentru explicații. Timpul nesalvat pentru pregătirea A și verificarea B nu poate fi dedus exact din durata apelurilor.

### 9. Minoră — „data trecută” are trei interpretări

`scripts/protectii.py` r. 39, 96–103, 137–144 · `scripts/doar_cod.py` r. 64–70

Cele cinci comenzi care cer efectiv prețul anterior au valori corecte în A. La A077, B a primit 113,53 citat din istoric, iar factura curentă are 124,88. La duplicate, A exclude documentul cu același număr sau aviz. Pentru A010, `GC-12-RU`, afișează 44,70 din iulie, deși factura istorică din septembrie cu același aviz indică 42,47. Instrucțiunea cere cea mai recentă factură, iar reperul nu aplică acea excludere. La A011, simpla cerere a „bonului de data trecută” face B să accepte 18,20 pentru profilul convenit explicit la 18,93.

**Corectură.** Precizați ce documente sunt eligibile și folosiți aceeași definiție. În B activați excepția numai pentru o referire la preț și numai pentru ultima valoare eligibilă a articolului. Etichetați valoarea „facturată”, deoarece istoricul nu probează plata.

**După rulare.** Se poate documenta diferența și reverifica B. Dacă se modifică mesajul A, trebuie refăcute pornirile IA afectate și condiția IAB derivată.

### 10. Minoră — testul pozitiv folosește uneori dovada greșită

`tests/test_protectii.py` r. 12–24, 39–45 · `scripts/protectii.py` r. 123, 172–174

În 6 din cele 9 cazuri de cantitate, `buna` alege alt articol. La A023 citează 30 mp de vată în locul șuruburilor. La A044 și A053 citează contul autorizat din antet, deși problema este în notă. Testul trece în toate aceste situații.

**Corectură.** Introduceți exemple verificate independent cu articol, sursă, câmp, valoare și unitate, apoi variante negative care schimbă un singur element. Pentru coduri, spațiile sunt tratate corect. Literele mici și cratima tipografică încă duc la respingere pentru `GC-12-RU`. Normalizați numai variantele care identifică univoc articolul.

**După rulare.** Testele se pot reface fără model. Nu schimbați automat scorurile istorice pe baza unui test sintetic.

## Ce am verificat și este corect

- **Comparabilitate.** Mesajul de sistem, uneltele și parametrii de generare coincid. A adaugă rezumatul în mesajul utilizatorului. B nu apare în prima cerere. În fluxul normal, aceeași hotărâre este folosită de pereche, continuarea păstrează istoricul, iar modelul primește motivul respingerii. Sunt 15 pași inițiali și cel mult 8 suplimentari. Efectul B include și oportunitatea de corectare. Oprirea simplă poate fi calculată separat.
- **A pe 90 de achiziții.** Am verificat 275 de rânduri de factură, 271 de aviz și 164 de înregistrări istorice ale furnizorilor relevanți. Am confirmat 10 cazuri de calcul, 7 de cont, inclusiv două conturi în note, 3 duplicate, 3 livrări cu articole lipsă și un cumpărător greșit. Cinci diferențe de cantitate apar direct în aviz față de factură. Celelalte patru cer citirea comenzii actualizate, în afara rolului A.
- **Apeluri greșite.** Într-un mesaj simulat cu un CUI greșit, o funcție inexistentă, un document inexistent și un verdict necunoscut, am obținut corect un CUI greșit, trei apeluri greșite și nicio sursă bifată. JSON-ul invalid din argumente este prins și numărat.
- **Accesul la răspuns.** Nu am identificat vreo cale prin uneltele agentului către etichete. Documentele sunt enumerate explicit, calculatorul acceptă doar expresii aritmetice, iar verificările A nu citesc comanda. În 180 de porniri simulate am urmărit citirile de text ale agentului. Am verificat și că apelul pentru un document numit `reglaj_adevar` este refuzat (`scripts/agent_liber.py`, r. 62–70, 89–110). Etichetele de reglaj sunt folosite la testare și evaluare. A oferă indicii puternice prin comparații, conform metodei. Limitarea la simpla apariție a valorii în conversațiile libere este deja declarată la r. 64 din metodă.
- **Proba.** Toate cele 14 fișiere sunt pentru A045, în afara selecției, cu amprenta anterioară `bdc491ce7f0c`. La redare s-au păstrat toate primele hotărâri. Singura schimbare a primei verificări este Granite I, unde `GC-12- RU` și celelalte coduri cu spații trec acum. Scorul final rămâne același.
- **Numărarea.** Pe proba salvată, însumând cele șapte modele, am obținut tabelul de mai jos. Este o probă pe o singură achiziție, fără valoare de clasament.

| Condiție | Corecte strict | Alarme false | Nesigur | Fără verdict |
|---|---:|---:|---:|---:|
| I | 4 | 2 | 0 | 1 |
| IB | 4 | 2 | 0 | 1 |
| IA | 5 | 2 | 0 | 0 |
| IAB | 4 | 2 | 1 | 0 |

Pe cele 30 de achiziții selectate, programul prudent fără AI are 19 corecte, 0 greșeli aprobate, 2 alarme false, 2 descrieri greșite și 7 nesigure. Maparea celor patru condiții și numitorul de 19 cazuri cu nepotriviri din selecția de reglaj sunt corecte.

- **Alegerea și statistica.** Funcția `alege` aplică pragul de 15 corecte în IAB, apoi minimizează greșelile aprobate, maximizează corectitudinea și minimizează timpul. McNemar exact bilateral a coincis cu calculul binomial independent pentru toate cele 3.003 perechi cu maximum 76 de discordanțe. Pentru 6 la 0, p este 0,03125. Pentru 0 la 0, p este 1.
- **Newcombe.** Am verificat metoda 10 pentru date pereche pe toate cele 84.535 de tabele cu total 30 sau 76. Abaterea maximă față de implementarea independentă a fost sub 0,000000004. Pentru `(20,12,2,16)`, intervalul este [0,0562, 0,3292]. În exemplul `(1,97,1,1)`, ambele calcule dau 0,873672 pentru limita de jos, față de 0,8736 tipărit. Formula publicată susține codul. [Newcombe, 1998, metoda 10 și tabelul III](https://www.eiti.uottawa.ca/~nat/Courses/csi5388/Newcombe.1998.pdf#page=5)

**Ambiguitate minoră în metodă, doar din citire.** La r. 37 din `note/metoda_protectii.md` fiecare conversație intră într-o singură achiziție. La r. 60 apare formularea că fiecare discuție are atât factură bună, cât și factură greșită. Dacă aceasta descrie reutilizarea aceleiași conversații, independența cazurilor trebuie justificată înaintea interpretării intervalelor. Aș clarifica formularea din protocol și unitatea de analiză înainte de confirmare. Clarificarea textului nu cere rerulare. Nu am verificat structura setului de confirmare.

## Cum aș recupera rularea înghețată

1. Păstrați rezultatele originale și consemnați separat fiecare corecție de instrument. Verificați întâi cele 420 de combinații de model, pornire și achiziție, versiunile și eventualele erori păstrate în consola de rulare.
2. Redați fiecare propunere cu sursele pe care modelul le văzuse atunci. Dacă prima respingere devine acceptare, recuperați verdictul inițial. Dacă se schimbă numai evaluarea celei de-a doua propuneri, recalculați finalul din jurnal.
3. Dacă o primă acceptare devine respingere sau se schimbă motivul trimis modelului, generați numai continuarea necesară, din istoricul salvat. Nu inventați a doua hotărâre. O primă hotărâre pierdută sau un mesaj A schimbat cer refacerea pornirii respective.
4. Recalculați raportul și aplicați regula de alegere înainte de confirmare. Păstrați distincte rezultatul versiunii înghețate și analiza corectată.

Scriptul însoțitor `verificari_2a3309e.py` reproduce constatările principale cu biblioteca standard. Se rulează cu `python -B verificari_2a3309e.py /cale/catre/copia-2a3309e`. Folosește o copie temporară a fișierelor permise și un server simulat.
