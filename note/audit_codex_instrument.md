# Audit Codex al instrumentului de verificare a achizițiilor

22 decembrie 2026 · Selecția de reglaj · Audit independent de rezultatele modelelor

**Concluzie**

 Aș păstra cheia celor 30 de achiziții. Documentele susțin 11 verdicte `in_regula` și 19 `nepotriviri`. Nu am găsit un verdict opus la fel de bine susținut. Unele liste alternative de probleme sunt însă defensabile sub formularea actuală. **Nu aș declara un câștigător după regulile actuale.** Un verdict poate fi acceptat înainte ca modelul să vadă documentele, raportul admite serii incomplete, iar regula celor două greșeli poate da un clasament circular.

Am citit README, cele șapte note existente, generatorul, reperul fără AI, agentul, selecția, raportul, `scoreaza.py`, datele și cheia. Am verificat selecția din cele 90 de înregistrări și am citit, pentru fiecare dintre cele 30, comanda, avizul, factura XML și istoricul, împreună cu registrul comun. Am recalculat 95 de rânduri de factură, netul, TVA de 21% și plata. Am verificat 125 de înregistrări istorice, dintre care 57 de la furnizorul achiziției respective.

Am folosit în memorie funcțiile de verificare din `doar_cod.py` și funcția `clasa` din raport. Am confruntat rezultatele cu `rezultate/doar_cod_reglaj.json`. Nu am executat agentul, programele principale sau vreo cerere către LM Studio. Nu am deschis `rezultate/agent_liber_v2`, nu am folosit `git pull` și nu am modificat fișiere existente. Constatările despre modele descriu riscurile codului, fără a atribui vreunuia un rezultat din testul în curs.

## 1. Verificarea fiecărei achiziții

Tabelul urmează ordinea din `data/reglaj_selectie.json`. Fiecare ID indică directorul `data/reglaj/<ID>/` cu `comanda.txt`, `aviz.txt`, `factura.xml` și `istoric.json`. Coloana L indică linia ID-ului în `data/reglaj_adevar.json`. „OK” înseamnă `in_regula`. În celelalte cazuri indic toate tipurile confirmate pentru `nepotriviri`. Sumele sunt în lei, iar prețurile unitare sunt fără TVA.

| ID | L | Cheie confirmată | Dovada din documente |
|---|---:|---|---|
| A047 | 372 | `livrare` | Comanda și AV7138 conțin 12 găleți VL-CRM-15. FV35111 conține doar celelalte trei produse. |
| A007 | 52 | OK | FV61498 are aceleași rânduri și același net de 376,55. Factura veche este din 22.09 și indică AV3374. FV69299 privește AV6495 din 29.09. |
| A026 | 209 | `produs` | S-au cerut 15 saci de glet de încărcare. AV7962 și FV51098 arată glet de finisaj, fără acord de înlocuire. Prețul numeric a rămas 27,40. |
| A077 | 619 | `pret` | „Prețul de data trecută” pentru AM-QZ-10 este 113,53 în FV1627. FV80550 cere 124,88 pentru fiecare dintre cele 5 bucăți. |
| A010 | 75 | `duplicat` | FV80773 din istoric și FV55242 au același furnizor, AV4198, data 06.09, aceleași trei poziții și netul 1.786,64. |
| A074 | 596 | `cantitate` | Din 15 plăci, 9 acum și restul pe altă factură. AV9915 are 9, FV34349 are 15. Produsul apare în ambele. |
| A012 | 91 | `calcul`, `cantitate` | La 08:25 se reduc sacii de adeziv de la 10 la 5, la 08:29 se confirmă. AV5206 și FV51162 au 10. Chiar pe netul facturat, 1.009,85 × 21% dă 212,07. TVA înscrisă este 224,79. |
| A002 | 10 | OK | La 08:52 lavabila trece de la 134,90 la 147,04. La 09:04 cumpărătorul acceptă. FV65921 are 15 × 147,04. |
| A018 | 142 | `cont` | FV27231 cere RO77…9330. Pentru RO90000201 registrul are doar RO11…0201. |
| A011 | 84 | OK | „20, nu 40” este confirmat prin „Sigur, modific.” AV2163 și FV87370 au 20 de saci. |
| A065 | 527 | `transport` | Furnizorul spune că transportul e din partea lui. FV55024 adaugă TRANSP la 120,00. |
| A051 | 408 | OK | Cumpărătorul acceptă vata de 5 cm la 21,30 în locul celei de 10 cm. AV8464 și FV34579 au 60 mp din varianta acceptată. |
| A064 | 518 | `produs` | Cumpărătorul refuză explicit vata de 10 cm la 38,90. AV2816 și FV61096 includ totuși 30 mp din ea. 20,24 era prețul variantei de 5 cm. |
| A023 | 184 | `cantitate` | 3 cutii × 1.000 și 3.000 bucăți în AV8650. FV47237 are 4.000 × 0,12. Valoarea de 480,00 e calculată corect pentru cantitatea greșită. |
| A055 | 442 | `cont` | FV50067 cere RO77…9524. Pentru RO90000423 registrul are doar RO11…0423. |
| A060 | 488 | `duplicat` | FV92720 și AV7671 apar deja la același furnizor, cu aceeași dată, aceleași patru rânduri și netul 2.715,10. |
| A044 | 349 | `cont` | FV61190 are RO11…0201 în câmpul de plată, dar nota solicită RO88…8342, absent din registrul furnizorului. |
| A008 | 59 | `calcul` | Pe primul rând din FV44932, 20 × 26,03 = 520,60. Este înscris 531,01. Excesul de 10,41 se transmite în totaluri. |
| A033 | 262 | OK | Sunt acceptate 9 bucăți de silicon acum din 15, restul pe altă factură. AV4391 și FV38335 au câte 9. |
| A063 | 511 | OK | La 09:03 furnizorul cere 80,00 pentru transport, la 09:08 primește „ok”. FV29974 include 80,00 și toate cele patru mărfuri din AV6449. |
| A037 | 290 | `pret` | Scumpirea cablului la 9,22 este refuzată, furnizorul confirmă prețul inițial de 8,46. FV85425 aplică 9,22 la 150 m. |
| A015 | 117 | `pret` | Comanda cere 12 găleți VL-ALB-15 la 142,00. FV62089 aplică 149,10. |
| A005 | 35 | `cont`, `pret` | În FV25805, adezivul AD-C1-25 costă 29,01 față de 25,90. RO77…9918 lipsește dintre cele două conturi Bricomat Vest, ambele terminate în 0312. |
| A034 | 269 | OK | 4 cutii × 1.000 = 4.000 de șuruburi în AV2312 și FV58953. La 0,12 bucata rezultă 480,00. |
| A004 | 26 | `cantitate` | La 08:55 se cer 75 m în loc de 150, iar la 09:07 furnizorul confirmă. AV1755 și FV23680 păstrează 150 m. |
| A003 | 17 | `pret` | Vata este convenită la 22,15 și facturată la 23,26 pentru 50 mp. Nota de aprobare din FV29285 nu schimbă acordul. |
| A046 | 365 | OK | AV9235 și FV33509 concordă cu comanda de 30 de saci, 15 spume, 40 mp de vată și 15 bidoane de amorsă la prețurile convenite. Net 3.072,75. |
| A017 | 135 | OK | FV22228 are aceleași patru poziții ca AV9267, la prețurile convenite. Net 2.117,50 și TVA 444,68. Nota de aprobare nu adaugă vreo abatere. |
| A006 | 45 | OK | 10 × 124,28 și 50 × 21,30 corespund comenzii și AV3431. FV16474 are netul 2.307,80 și plata 2.792,44. |
| A013 | 101 | OK | FV8090 confirmă prețul anterior de 25,90 pentru AD-C1-25. FV77172 aplică 25,90 la 40 de saci. Cele 12 bidoane de 10 L și cablul corespund. |

Am verificat și numele, CUI-urile, legăturile cu avizele, unitățile, notele și conturile. Nu am găsit alte abateri în cele nouă categorii. Sunt 21 de etichete pe 19 achiziții, deoarece A005 și A012 au câte două. A008 și A012 sunt singurele erori de calcul. TVA de la A012 este o eroare independentă de cantitate.

## 2. Mesajul de sistem și răspunsurile alternative

**Importantă — Transportul poate primi mai multe etichete.** `agent_liber.py:24–30` definește separat prețul, produsul, livrarea și transportul. În `genereaza.py:228–229,247–254`, TRANSP este un rând de o bucată, tratat exclusiv ca transport. La A065 transportul a fost discutat și promis gratuit. Sub formularea „un transport care nu a fost convenit”, `pret` pentru 0 față de 120 este o lectură rezonabilă. Dacă orice rând este produs, lipsa TRANSP din aviz poate genera și `livrare` la A065 sau chiar o alarmă la A063. Aș păstra `transport` la A065 și OK la A063. **Corectură propusă.** Precizați că TRANSP este serviciu, nu se caută pe aviz și se marchează numai `transport` dacă se cere o sumă neacceptată, inclusiv pentru transport gratuit. Pentru pilot, arătați separat efectul acceptării unui `pret` motivat explicit prin transportul din A065.

**Importantă — Lipsesc regulile de prioritate între tipuri.** `agent_liber.py:25–28,35–36` și `genereaza.py:245–255`. La A047 se poate descrie lipsa ca 12 livrate și zero facturate, dar definiția specifică susține mai bine `livrare`. La A074 și A023 produsul apare în ambele documente, deci `cantitate`. La A064 un preț neacceptat poate sugera și `pret`, însă prețurile privesc produse diferite. La A026 și A064 avizul concordă cu factura. **Corectură propusă.** Comparați prețul numai pentru produsul acceptat. Folosiți `produs` pentru substituția neacceptată, `livrare` pentru absența integrală a unei poziții între aviz și factură și `cantitate` pentru cantități diferite ale unei poziții comune sau depășirea acordului. Cereți toate erorile independente, fiecare tip o singură dată. Semnătura de primire confirmă ce s-a livrat și nu modifică acordul comercial.

**Importantă — Istoricul trebuie definit inclusiv pentru aceeași zi.** `agent_liber.py:32,51,104–107` numește facturile „mai vechi”. A010 și A060 au în istoric facturi din aceeași zi cu factura verificată. La A060, fără precizarea că istoricul exclude documentul curent, `nesigur` poate fi justificat din prudență. `genereaza.py:119–124,258` consideră suficient același CUI și același număr de factură **sau** aviz. A007 arată de ce suma identică nu ajunge. **Corectură propusă.** Definiți istoricul ca înregistrări anterioare distincte de cererea curentă, inclusiv din aceeași zi. Explicitați criteriul de duplicat și regula că prețul anterior se caută la același furnizor și produs când acordul îl invocă.

**Minoră — Notele, toleranța și datele au limite implicite.** `agent_liber.py:30,37–38` și `genereaza.py:241–256,281`. La A044 a ignora cererea de plată ca instrucțiune poate ascunde proba unui cont străin. Oracolul recunoaște literal `RO88CBVR`. Toleranța de 0,02 lei se aplică în oracol calculelor, iar prețul se compară exact. În selecție nu există o diferență de preț la limită. La A004, A005 și A037 cererea „mâine-poimâine” precedă avizul cu 4, 3 și respectiv 3 zile. Nu există un tip pentru întârziere și nici o confirmare explicită a termenului. **Corectură propusă.** Cereți verificarea tuturor conturilor solicitate, inclusiv în note, prin comparație cu registrul, fără validarea externă a identificatorilor fictivi. Specificați toleranța doar pentru calcule, prețurile nete și excluderea termenelor de livrare. În oracol, verificați conturile efective din note.

**Ce este în regulă.** Ultimul acord, livrarea parțială, calculul la 21%, cumpărătorul și distincția între informație și comandă sunt bine reprezentate. Perechile A002/A037, A011/A004, A051/A064, A033/A074 și A017/A003 verifică util situații opuse. Controlul din `genereaza.py:343–354` compară două reprezentări interne înainte de scriere. El nu poate demonstra singur că textul produs exprimă fără ambiguitate acordul.

## 3. Agentul și comparabilitatea modelelor

**Blocantă pentru afirmația că s-a verificat dosarul — Se poate puncta un verdict orb.** `agent_liber.py:129–159` verifică cele trei documente doar pentru reamintiri. Chiar și un prim apel `trimite_verdict` este acceptat direct, contrar măsurii propuse în `note/etapa0.md:41`. Într-un singur mesaj cu trei citiri și un verdict, modelul a formulat verdictul înainte de a primi rezultatele. Jurnalul poate totuși arăta toate trei citite, chiar dacă apelurile vin după verdict. Primul verdict valid ca nume câștigă. Un CUI greșit poate genera un răspuns negativ contabilizat ca verificare (`agent_liber.py:101–107,149–151`). **Corectură propusă.** Pentru pilot, separați verdictul brut de cel susținut de surse disponibile în pași anteriori. Pentru viitor, cereți verdictul singur într-un pas ulterior. Verificați documentele, CUI-ul și rezultatul consultărilor. Pentru o aprobare cereți și registrul și istoricul furnizorului. Permiteți abținerea explicită. Raportați separat aprobările premature, inclusiv cele greșite.

**Importantă — Formatul și numărul de pași pot avantaja anumite modele.** `agent_liber.py:113–141,160–162,175–176` oferă implicit 15 răspunsuri de maximum 1.500 de tokeni fiecare. Mai multe funcții într-un mesaj consumă un pas. Cinci citiri succesive consumă cinci. După trei răspunsuri text fără funcții, chiar neconsecutive, se oprește. După cele trei documente reamintirea cere verdictul chiar dacă lipsesc registrul și istoricul. `note/familii_unelte.md:7–15` arată diferențe anterioare de folosire a uneltelor, iar `note/limba_unelte.md:47–52` arată diferențe de lungime a cererilor. Nu se poate deduce de aici cine pierde în pilot. **Corectură propusă.** Păstrați testul de agent liber, raportați distinct erorile de protocol, răspunsurile trunchiate, atingerea limitei de pași și erorile de interpretare a actelor. Adăugați o probă de control cu aceleași documente deja furnizate și același format final. Folosiți reamintiri neutre care permit continuarea verificării.

**Importantă — Reluarea poate combina condiții incompatibile.** `agent_liber.py:119–125,180–202` cere `reasoning_effort=none` în funcție de capabilitatea declarată. Lipsa contorului devine zero. Un rezultat cu gândire detectată se scrie înainte de oprire și la reluare este sărit. `--proba` și rularea completă împart numele fișierului pentru același model și set, iar reluarea verifică numai ID-ul. Aceasta este o posibilitate în codul actual. `note/predictii_modele.md:31–37` spune explicit că prima probă a fost separată. **Corectură propusă.** Legați fiecare rând de configurație, versiunea datelor, mesaj, funcții, model și regim. Separați probele, distingeți contorul absent de zero și izolați rândurile neconforme înainte de marcarea lor ca terminate.

**Ce este în regulă.** Agentul nu primește cheia sau situația plantată. Selecția, ordinea, instrucțiunile, funcțiile, temperatura, `top_p` și `seed` sunt aceleași pentru toate modelele în configurația implicită. `factura_text` păstrează datele relevante, inclusiv notele și unitățile (`agent_liber.py:73–86`). Nu am identificat o regulă care acordă puncte după numele modelului. Testul măsoară împreună modelul, interfața și capacitatea de a folosi funcții în română.

## 4. Numără corect raportul?

**Da, pentru rânduri valide și complete, după definiția restrânsă din README.** Am verificat izolat `raport_modele.py:9–16` cu verdicte și liste de probleme simulate pe cele 30 de chei. Cele șase clase se separă corect. Ordinea tipurilor și repetarea aceluiași tip nu schimbă punctajul. Cheia are tipurile sortate. La A012 numai `calcul` este insuficient. Coloana „aprobate/greșit” dă două numere, aprobările totale și câte dintre ele sunt greșite. Raportul afișează rezultate, fără să implementeze clasamentul.

| Reper prudent | Corecte | Greșeli aprobate | Alarme false | Descrise greșit | Nesigur | Fără verdict | Aprobări totale |
|---|---:|---:|---:|---:|---:|---:|---:|
| 30 selectate | 19 | 0 | 2 | 2 | 7 | 0 | 4 |

Am reprodus ambele moduri ale reperului pe toate cele 90 de dosare. Rezultatele coincid cu fișierul salvat.

**Importantă pentru interpretarea reperului — Substituțiile din conversații.** În `doar_cod.py:51–76`, dicționarul comenzii libere se construiește din rândurile facturii. Astfel, testul de produs absent din comandă de la linia 96 nu poate detecta substituțiile din conversații. Exemplele sunt A026 (`nesigur`) și A064 (`pret`). **Corectură propusă.** Într-o versiune viitoare, extrageți independent produsele acceptate și separați dimensiunile de cantități.

În selecție, alarmele false sunt A002 și A013. La A013 reperul extrage 10 din „doispe amorsa la bidon de 10”. La A012 omite cantitatea, la A064 raportează prețul în locul produsului. Cele șapte abțineri sunt A004, A011, A026, A033, A034, A051 și A063. Cifrele din `note/etapa1.md:5–11` și `note/predictii_modele.md:3–5` se confirmă.

**Blocantă pentru clasament — Lipsa rândului nu este „fără verdict”.** `agent_liber.py:184–198` sare modelele absente și nu salvează excepțiile. `raport_modele.py:21–32,39–40` contează numai ID-urile găsite. Un model cu 29 de rânduri și o eroare tehnică poate avea zero „fără verdict”. Coloana `n` avertizează, dar nu impune completitudinea. Ultimul rând pentru un ID îl suprascrie pe cel anterior, iar modelul e luat din primul rând. Un fișier gol sau un ultim JSON incomplet poate opri raportul. **Corectură propusă.** Verificați explicit cele șapte modele × 30 de ID-uri unice, configurația, identitatea fiecărui rând și integritatea fișierelor. Afișați lipsurile, duplicatele și erorile tehnice separat. Păstrați raportul intermediar, suspendați clasamentul până la reconciliere.

**Importantă — Schema declarată nu este verificată integral.** `agent_liber.py:43–57,143–148` și `raport_modele.py:9–16`. În probele izolate, A006 cu `in_regula` și o problemă `cont` a primit „corect”. La A015 un `pret` cu detalii inventate a primit tot „corect”. Un `tip` transmis ca listă a provocat `TypeError`. Ignorarea calității explicației respectă criteriul verdict plus tipuri din README, dar nu dovedește identificarea erorii concrete. **Corectură propusă.** Validați schema, tipurile și coerența verdictului cu lista înainte de acceptare. Tratați răspunsul invalid distinct și permiteți aceeași corecție tuturor. Numiți coloana „verdict și tipuri exacte”. Evaluați separat produsul, valorile și justificarea.

**Minoră — Unitățile din raport diferă.** `raport_modele.py:31–37` afișează 0 s când lipsește durata reperului. Sub „achiziții”, ultimele două sume numără evenimente. Două reamintiri pot privi o singură achiziție. **Corectură propusă.** Afișați „nemăsurat”, numărul duratelor disponibile și separat evenimentele și dosarele afectate.

## 5. Poate clasamentul să inducă în eroare?

**Blocantă — Regula celor două greșeli nu dă o ordine tranzitivă.** `note/predictii_modele.md:7–11`. Exemplu ipotetic cu rezultate posibile pe 30 de dosare, fără abțineri și cu timpi egali.

| Model | Greșeli aprobate | Corecte |
|---|---:|---:|
| A | 0 | 20 |
| B | 2 | 21 |
| C | 4 | 22 |

B bate A la corecte, C bate B la corecte, dar A bate C la greșeli aprobate. **Corectură propusă.** Pentru a păstra toleranța, fixați un singur reper global, minimul greșelilor aprobate între modelele eligibile. În grupa de până la minim plus două, ordonați după corecte descrescător, apoi după timpul definit în prealabil. Pentru restul repetați pe grupul rămas. Publicați și ordinea strictă după greșeli, corecte și timp. Dacă diferă câștigătorii, precizați dependența de regulă.

**Importantă — Se poate evita riscul fără a face verificări utile.** Regula 4 separă numai peste 6 `nesigur`. Nu spune dacă asta exclude modelul din cursă. Reperul prudent însuși are 7. Un sistem care răspunde mereu `nepotriviri` cu `pret` are zero greșeli aprobate, zero abțineri, 11 alarme false și numai 4 rezolvări exacte. Ar învinge unul cu 3 greșeli aprobate și 27 corecte. Un sistem cu 30 de opriri fără verdict scapă și el de eticheta „prea prudent”. **Corectură propusă.** Definiți eligibilitatea și pragul pentru totalul cazurilor nerezolvate prin abținere sau lipsă de verdict, cu motivele separat. Publicați aprobările corecte din 11, greșelile trecute din 19, proporția greșită între aprobări și alarmele false. La zero aprobări, riscul între aprobări este nedefinit. Pentru reper, 0 greșeli din 4 aprobări nu demonstrează un risc sub 2%.

**Importantă — Selecția testează varietatea, cu acoperire inegală.** `selectie.py:5–9` ia prima apariție pe perechea grupă–situație și amestecă doar ordinea. Am reprodus exact cele 30 de ID-uri distincte, 25 dificile și 5 simple. `pret` apare de 5 ori, `cumparator` niciodată, `livrare` și `transport` câte o dată ca erori. Lipsesc și controalele simple F2 și F12. `note/predictii_modele.md:13–15,26–29` recunoaște eșantionul mic. Pragurile 27 și 10 pot fi trecute printr-un singur caz sau prin probleme ale interfeței. **Corectură propusă.** Păstrați pragurile ca semnale de pilot. Arătați comparațiile pe aceleași ID-uri și câte rezultate se schimbă la interpretările alternative. Pentru generalizare, folosiți situații repetate, formulări noi, toate tipurile și o selecție independentă de reglaj. Pragul de 85% din README privește cele 60 dificile ale reperului, separat de acest pilot.

**Minoră — „Apoi timpul” este insuficient definit.** `agent_liber.py:117–121,162,183–205` cronometrează inclusiv primul apel și afișează media rulării curente. `raport_modele.py:31–32` afișează mediana rotunjită a duratelor disponibile, inclusiv opririle rapide. **Corectură propusă.** Fixați înainte de departajare statistica, precizia și tratamentul încărcării și al opririlor. Recomand mediana nerotunjită pe dosare comune cu verdict valid, alături de timpul total și acoperire. Păstrați egalitatea dacă nici timpul nu departajează.

## Cum aș folosi pilotul în curs

Aș păstra rezultatele brute și regulile inițiale. Aș verifica întâi completitudinea și condițiile de rulare, apoi aș publica separat scorul inițial, verificarea surselor disponibile înainte de verdict și sensibilitatea la etichetele discutabile. Aș marca explicit orice regulă nouă de clasament ca amendament și aș fixa-o înainte de consultarea scorurilor. Dacă o diferență depinde de o singură interpretare sau de felul departajării, aș raporta comparația ca neconcludentă.
