# Metoda și regulile, așa cum au fost scrise înainte de probă

Textele de mai jos sunt copiate neschimbate din nota de metodă a repozitoriului privat de lucru. Au fost scrise între 23 și 28 decembrie 2026; datele și versiunile originale sunt în [CRONOLOGIE.md](CRONOLOGIE.md). Au fost lăsate deoparte observațiile de parcurs, ideile pentru alte studii și rezultatele, care sunt în raport.

**Nu este un protocol scris o singură dată.** Partea a doua schimbă întrebarea principală și regulile din prima. Abaterile sunt explicate în raport, secțiunea 5.7.

**Termeni:** *paza* este verificarea făcută de program asupra hotărârii modelului; *paza produsului* este „verificarea produsului” din raport; *IA* înseamnă modelul cu verificările programului primite gata făcute; *setul de reglaj* sunt achizițiile vechi, din explorare.

# Partea 1. Compararea protecțiilor (23–27 decembrie 2026)

Versiunea 2, 23 dec. 2026, după evaluarea independentă (`audit_metoda_protectii.md`). Scrisă înainte de codul protecțiilor și de orice rulare cu protecție. Stare: aprobată de autor pe 23 dec. 2026, înainte de orice rulare cu protecție.

## Întrebările
1. La același model mic, cât scad greșelile aprobate când programul caută și calculează (A), când oprește hotărârile nesusținute (B) sau când le face pe amândouă?
2. Ce rezolvă modelul în plus față de programul fără AI și ce greșeli aprobate aduce în schimb?

Nu se trag concluzii despre familii de modele: fiecare e reprezentată de unul sau două modele, cu mărimi diferite.

## Condițiile
| | Programul caută și calculează (A) | Programul păzește hotărârea (B) |
|---|---|---|
| I – instrucțiuni reparate | nu | nu |
| IA | da | nu |
| IB | nu | da |
| IAB – complet | da | da |

Reper: programul fără AI, pe aceleași achiziții. Agentul liber deja rulat rămâne reper istoric.

- **Aceleași instrucțiuni în toate condițiile**, cu aceeași cerință de dovadă și cu fraza că o verificare primită gata făcută, cu sursă, nu trebuie repetată. Ordinea problemelor suprapuse se scrie explicit.
- **A** dă date cu sursa lor: furnizorul, contul comparat, facturile vechi comparate, calculele, diferențele dintre factură și aviz. Nu interpretează conversația și nu dă verdictul. Programul fără AI pornește de la aceleași date; dacă nu, diferența se notează.
- **B** verifică documentul, articolul, câmpul, valoarea și unitatea, după o listă de dovezi obligatorii pentru fiecare hotărâre. Datele livrate de A sunt acceptate doar pentru câmpul documentat. Formatul citării se normalizează înainte de verificare. O valoare neclară poate rămâne goală și marcată; atunci cazul merge la om. B nu vede răspunsul corect și nu verifică logica verdictului.
- **Două propuneri în total:** după prima respingere modelul primește motivul; după a doua, cazul merge la om.

## O pornire, două condiții
B rămâne invizibilă până la prima hotărâre și instrucțiunile nu o pomenesc. Aceeași primă hotărâre încheie condiția I și intră la verificare în IB; la fel, IA și IAB. Se rulează în plus doar continuările celor respinse, din aceeași stare. Se poate calcula și ce ar fi făcut simpla oprire, fără a doua încercare.

## Etapele
1. **Explorare:** cele 7 modele, cele 30 de achiziții vechi, toate cele patru condiții. 14 porniri, circa 17 ore, plus continuările.
2. **Alegerea unui singur model, după regula de mai jos.**
3. **Confirmare:** modelul ales, toate cele patru condiții și programul fără AI, pe 120 de achiziții noi: 76 cu nepotriviri și 44 în regulă. Circa 9–19 ore, după model, plus continuările.

**Regula de alegere (în condiția IAB):** cel puțin 15 achiziții corecte din 30; apoi cele mai puține greșeli aprobate, cele mai multe corecte, timpul cel mai scurt. Dacă niciun model nu ajunge la 15, etapa 3 nu se face și se raportează asta. Modelul nu se schimbă după ce se văd achizițiile noi. Rezultatul spune cum se poartă modelul ales, nu că e cel mai bun dintre cele șapte.

## Achizițiile noi
- Alte scenarii de bază, furnizori și formulări. Zece conversații au mesajele clientului scrise de autor, cu vorbele lui; situațiile și replicile furnizorului sunt scrise de Claude. Fiecare conversație intră într-o singură achiziție. Care dintre ele primesc o nepotrivire și de ce tip se stabilește prin tragere la sorți. Restul achizițiilor au comenzi generate de program.
- Modificare din 25 decembrie 2026, înainte de orice rulare a protecțiilor: versiunea aprobată cerea comenzi scrise de mai mulți oameni, dar nu s-au găsit alte persoane. Rezultatele pe cele zece conversații se prezintă separat, doar descriptiv: vin de la un singur om, din construcții, și sunt prea puține pentru o concluzie proprie.
- Obligatoriu: contul nou cerut doar într-o observație, duplicate mascate, probleme suprapuse, livrări parțiale valide, dovezi lipsă și cazuri bune pe care fiecare regulă le-ar putea opri pe nedrept.
- Răspunsul corect se verifică pe documentele finale, independent de codul testat, înainte de rulare, și nu e accesibil sistemelor.

## Măsurile
**Principală:** greșelile aprobate din cele 76 de cazuri cu nepotriviri, IAB față de I. Un singur test: McNemar exact, bilateral, 5%.

**Alături, întotdeauna:** corecte, alarme false, trimise la om, eșecuri tehnice. O scădere obținută doar prin trimiterea la om se numește „mai multă prudență”, nu „verificare mai bună”.

**Secundare, ca estimări cu interval de 95%:** A fără B și cu B; B fără A și cu A; IA și IAB față de programul fără AI, caz cu caz; blocările greșite pe fiecare regulă; verdictele corecte cu explicație falsă; timpul și tokenii pe achiziție.

## Ce se poate și ce nu se poate afirma
- La 0 greșeli aprobate din 76, limita superioară unilaterală de 95% e 3,9%. Sub 2% ar cere cel puțin 149 de cazuri cu nepotriviri, fără nicio greșeală.
- Cu 76 de cazuri, testul vede de obicei o scădere de 10 puncte fără greșeli noi (putere 78%), dar rar una de 5 puncte (18%). „Nu s-a văzut o diferență” nu înseamnă „protecția nu ajută”.
- Limitele presupun cazuri independente și se referă la achizițiile construite, nu la facturile reale ale unei firme.

## Reguli de lucru
- Instrucțiunile, protecțiile, programul, regula de alegere și analiza se îngheață înainte de etapa 1, după încercări pe achiziții din afara celor 30. Între etapa 1 și etapa 3 se pot corecta doar erori de instrument, consemnate.
- Conversație nouă la fiecare achiziție, aceleași limite de timp și pași, aceleași setări și aceeași versiune de LM Studio.
- Eșecurile tehnice și răspunsurile invalide se numără separat și nu se exclud.

## În cod
- `scripts/genereaza_nou.py` – cele 120 de achiziții noi; `scripts/verifica_set_nou.py` – verificarea răspunsurilor corecte pe fișierele finale. Setul: 30 de comenzi în tabel, 80 de conversații generate, 10 ale autorului. Aceleași feluri de discuții apar în achiziții diferite, cu factură bună sau greșită; nicio conversație nu se repetă. Aspectul documentelor e cel vechi. Cazurile în care actele nu ajung pentru niciun verdict nu sunt incluse.
- La conversațiile 8 și 9 ale autorului, prețul corect rezultă dintr-un calcul (reducere de 5%, preț pe cutie). Regula care cere ca valoarea să apară în conversație le poate opri pe nedrept. Observat înainte de rulare; regula rămâne neschimbată, iar cazurile se numără la blocări greșite.
- `scripts/protectii.py` – cele patru condiții, din două porniri; `scripts/raport_protectii.py` – comparațiile și alegerea modelului; `tests/test_protectii.py` – testele.
- Dovada cerută: pentru „în regulă”, ce s-a convenit la fiecare rând din factură; pentru fiecare problemă, documentul și valoarea.
- La comenzile scrise liber, programul verifică doar dacă valoarea apare în conversație, nu și dacă aparține produsului potrivit.
- Când modelul aprobă, deși valorile convenite scrise de el nu se potrivesc cu factura, cazul doar se notează. Protecția nu îl oprește, fiindcă ar însemna să judece verdictul; se vede însă câte greșeli ar mai fi prins o asemenea regulă.
- Conversația care nu mai încape în memoria modelului se numără ca eșec tehnic al agentului.
- Proba se face pe o achiziție din afara celor 30. După probă se mai pot corecta instrucțiunile și protecțiile; apoi versiunea se îngheață. Scriptul refuză să amestece rezultate făcute cu versiuni diferite.

## Proba din 25 decembrie 2026
O achiziție (A045, în regulă, cinci produse) la cele șapte modele, în ambele porniri. O singură corectură, de instrument: paza nu recunoștea codurile scrise cu un spațiu în plus („GC-12- RU”) și a respins astfel o hotărâre bună de la Granite. Acum spațiile din coduri nu contează. Instrucțiunile și regulile nu s-au schimbat.

Observate și lăsate așa, fiindcă țin de modele, nu de instrument: Ministral 3B a citit „cinșpe” ca 5, iar Qwen 4B ca 35; în ambele cazuri paza a lăsat să treacă alarma falsă, pentru că numărul citat exista în document. Gemma E4B, fără verificările programului, a cerut documentele de la utilizator și n-a apelat nicio funcție.

**Versiunea înghețată:** 25 decembrie 2026, amprenta scripturilor `91fafad26b93`, scrisă în fiecare rezultat. De aici până la etapa de confirmare se corectează doar erori de instrument, consemnate.

**Versiunea nouă, după auditul codului:** 25 decembrie 2026, amprenta `8c5b9f5481aa`. Prima versiune avea defecte în pază, găsite de audit înainte de citirea vreunui rezultat (`raspuns_audit_cod.md`). Explorarea se reia de la capăt cu ea, în `rezultate/protectii_v2`.

## Precizări, 27 decembrie 2026
- **Rămân toate cele șapte modele.** În aceeași seară, la ora 19:10, se hotărâse oprirea la cinci, din cauza duratei: pe timpii măsurați, cele patru modele rămase cer 16–33 de ore. Hotărârea a fost retrasă după câteva minute, înainte de citirea vreunui rezultat.
- **Rezultatele primelor trei modele au fost citite la 27 decembrie, ora 19:15**, cu Gemma 4 12B în lucru; următoarele se pot citi pe măsură ce apar. Dacă explorarea se oprește înainte de șapte, se spune că hotărârea a fost luată după vederea lor. Instrucțiunile, protecțiile și regula de alegere nu se schimbă în funcție de ce se vede.
- **Ce se știa când s-a hotărât păstrarea celor șapte:** din rezultatele primelor trei modele fuseseră calculate numai duratele. Verdictele pe achiziție apar pe ecran în timpul rulării, deci autorul le putea vedea, dar nu fuseseră comparate cu răspunsurile corecte.
- **Confirmarea pe 120 de achiziții** nu mai urmează automat. Dacă un model trece pragul, autorul hotărăște după explorare dacă merită, iar hotărârea se consemnează cu motivul ei.

# Partea a 2-a. Proba finală (28 decembrie 2026)

## Proba finală pe cele 120 de achiziții: ce s-a fixat înainte de rulare (28 decembrie 2026)
Nicio achiziție nouă nu a fost dată vreunui model, iar programul fără AI nu a fost rulat pe ele.

- **Modelele:** Qwen3.5 9B, ales de regula fixată (principal), și Gemma 4 12B, adăugat la hotărârea autorului, după vederea explorării. Se raportează amândouă.
- **Sistemele:** Qwen 9B + program (principal); Gemma 12B + program; ambele modele + program. Al treilea răspunde la întrebarea autorului despre cea mai bună combinație și nu cere rulări în plus.
- **Regula:** aprobă numai dacă toate modelele din sistem aprobă, niciunul nu își contrazice lista „convenit” și programul fără AI nu vede o nepotrivire; oprește dacă toate văd nepotriviri; restul la om.
- **Abatere de la protocolul din 25 decembrie:** se rulează numai condiția cu programul care caută și calculează (IA, cu paza ei), nu toate patru. Măsura principală nu mai este IAB față de I, ci varianta combinată față de programul fără AI. Hotărâre luată după explorare, înainte de proba finală.
- **Pragurile (aprobate de autor la 28 decembrie 2026, ora 19:05, înainte de citirea vreunui rezultat nou):** reușită = cel mult 2 aprobări greșite din 76 și cel puțin 9 facturi bune aprobate în plus față de programul fără AI, din 44. Aceleași praguri pentru toate sistemele; concluzia principală se trage din sistemul principal.
- **Fără reparații înainte de probă.** Ideea ca modelul să scrie comanda înainte de a vedea factura ar schimba programul înghețat, iar protocolul permite între explorare și confirmare numai corectarea erorilor de instrument. Rămâne pentru o etapă următoare, cu alte achiziții.
- **Programele:** `scripts/proba_finala.py` (folosește neschimbat `protectii.py`, amprenta `8c5b9f5481aa`; amprenta cu setul nou: `608dbde972c4`) și `scripts/raport_proba_finala.py`. Pe setul de reglaj, raportul reproduce cifrele calculului explorator.

Explorator, pe cele 30 (`scripts/exploratoriu/combinatii_modele.py`): perechea Gemma 12B + Qwen 9B dă aceleași cifre ca Gemma singură (9 aprobate bine, 0 greșit, 5 la om). Fără program, perechea aprobă greșit 1 factură, față de câte 2 la fiecare model.

## Corecturi înainte de proba finală (28 decembrie 2026; aprobate de autor la ora 19:13)
Făcute numai pe achizițiile vechi. Pe cele noi s-a verificat doar că programele nu se opresc cu eroare (120 din 120), fără a afișa vreun verdict. Această secțiune are întâietate față de „ce s-a fixat înainte de rulare”, unde diferă, inclusiv față de punctul „Fără reparații”.

1. **Paza produsului** (`scripts/paza_produs.py`): produsul facturat trebuie să apară clar în cererea clientului sau să fie o înlocuire acceptată; altfel, la om. Pe cele 90 de achiziții vechi: 5 din 5 produse greșite prinse, nicio factură bună oprită din 45. Cifra e favorabilă: lista de denumiri a fost scrisă cunoscând felul în care au fost generate conversațiile vechi.
2. **Un reper mai puternic fără AI** (`scripts/program_simplu.py`). Programul prevăzător trimite la om și cantitățile sau prețurile neclare: pe cele 90, 28 de facturi bune aprobate din 45 și nicio aprobare greșită. Cel îndrăzneț lasă să treacă valorile neclare: 39 din 45, cu 2 aprobări greșite, ambele la comenzi modificate pe parcurs.
3. **Răspunsurile goale, tăiate sau cu raționament** se păstrează întregi; cererile către model nu se schimbă (amprenta programului rămâne `8c5b9f5481aa`).

**Regula de aprobare:** cea dinainte, plus paza produsului, la fel pentru toate sistemele.

**Pragurile:** aceleași cifre, dar comparația se face cu cel mai bun program fără AI care respectă și el limita de 2 aprobări greșite din 76. Dacă niciunul nu o respectă, este de ajuns ca sistemul cu AI să o respecte.

**Ordinea:** întâi programele fără AI pe cele 120, câteva secunde. Dacă cel mai bun aprobă deja atâtea facturi bune încât un model nu mai poate aduce 9 în plus, modelele nu se mai rulează și se raportează asta. După acest pas nu se mai schimbă nimic.

Pe cele 30 de achiziții vechi, cu paza produsului: Qwen 9B, Gemma 12B și perechea lor aprobă bine 9 și greșit 0; programul prevăzător 5 și 0; programul îndrăzneț 9 și 1.

## Pasul fără AI pe cele 120 și un defect al pazei produsului (28 decembrie 2026, după ora 19:13)
Ambele programe fără AI: 11 facturi bune aprobate din 44, nicio aprobare greșită din 76, 13 alarme false. Rezultatul brut se păstrează (`rezultate/proba_finala_fara_ai.txt`, `rezultate/program_simplu_nou.json`).

**Rezultatul nu se poate folosi ca reper.** Lista de denumiri din `paza_produs.py` are numai cele 20 de produse vechi, iar achizițiile noi au alte produse. Paza a răspuns „produs necunoscut” la toate conversațiile, inclusiv la toate cele 33 bune, deci au putut trece doar comenzi în tabel. Aceeași pază ar fi blocat și sistemele cu AI: mesajul „rularea are rost”, afișat de raport, este greșit, fiindcă nu ține seama de facturile pe care pazele le opresc oricum.

**Cum s-a ajuns aici:** la proba uscată s-a verificat doar că programele nu se opresc cu eroare, nu și că lista acoperă produsele noi.

**Ce s-a văzut din setul nou până acum:** cifrele de mai sus, codurile produselor și numele vorbitorilor. Conversațiile nu au fost citite, iar niciun model nu a fost rulat.

## Lista produselor, completată de autor (28 decembrie 2026, ora 19:29)

Lista pazei acoperă acum toate cele 63 de produse noi (`note/lista_produse.md`). Ciorna a pornit numai din denumirile de pe facturi și din istoric, iar autorul a completat patru produse, din experiența lui; completările se adaugă la ciornă. „Sac de ciment” se spune la ambele feluri de ciment, deci nu dovedește care a fost cerut și trimite factura la om. Conversațiile noi nu au fost deschise. Testele verifică acum și acoperirea: fiecare cod facturat e în listă, iar fiecare denumire duce la un singur produs. Pe cele 90 de achiziții vechi, rezultatul a rămas identic.

Mesajul despre rostul rulării ține seama acum și de facturile bune pe care regulile fără AI le opresc oricum. Lista și regula au fost salvate înainte de a fi aplicate pe cele 120.

### Pasul fără AI, refăcut cu lista completă

| Program | aprobate bine (din 44) | aprobate greșit (din 76) | oprite corect | alarme false | la om, bune | la om, greșite |
|---|---|---|---|---|---|---|
| Prevăzător | 11 | 0 | 59 | 13 | 20 | 17 |
| Îndrăzneț | 31 | 11 | 59 | 13 | 0 | 6 |

Programul îndrăzneț depășește limita de 2 aprobări greșite, deci reperul este cel prevăzător: 11. Pragul pentru sistemele cu AI este 11 + 9 = 20 de facturi bune, cu cel mult 2 greșite.

Plafonul este 31: 13 facturi bune sunt oprite de program (la 11 dintre ele apare o nepotrivire de preț). Programul nu se modifică, fiindcă este înghețat și ar trebui reglat pe conversațiile noi. Paza produsului nu mai blochează singură nicio factură bună. Din cele 13 facturi cu produs greșit, 4 trec și de paza produsului, și de program; pe acestea trebuie să le prindă modelul.

Lista nu s-a mai modificat după acest pas.
