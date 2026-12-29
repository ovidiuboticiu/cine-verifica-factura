# Trierea evaluării independente

*Raportul evaluat se numea „Doi verificatori sunt mai buni decât unul?”. Numele s-a schimbat după evaluare, fiindcă datele nu arată că sunt necesari doi. Evaluarea s-a făcut în repozitoriul privat de lucru; `note/metoda_protectii.md` este aici `PROTOCOL.md`, fără observațiile de parcurs.*

29 decembrie 2026. Evaluarea: `evaluare_independenta_chatgpt.md`, cu scriptul `evaluare_independenta_verificare.py`, pe versiunea `bd0e976`. Verdictul ei: publicabil după corecturi, nicio constatare blocantă.

**Cum s-a verificat.** Scriptul evaluatorului a fost citit și rulat pe o copie curată a versiunii evaluate. Rulează până la capăt și confirmă tabelele din raport. Calculele de sensibilitate au fost refăcute pe alt drum, prin modificarea programelor originale într-o copie: aceleași cifre. Niciun model nu a fost rulat. „Corectăm” înseamnă în text; regulile, datele și rezultatele oficiale nu se schimbă.

## Constatări importante

| Constatare | Verificare | Decizie |
|---|---|---|
| F1. „Prefer să nu. Trimiteți doar celelalte.” este luat drept acord (A139) | Confirmată în `paza_produs.py`; era notată la 28 decembrie în `note/metoda_protectii.md`, dar lipsește din raport | Corectăm |
| F2. Un produs cerut și apoi retras rămâne „cerut” (A129, A175, A183) | Confirmată; la fel, notată și omisă din raport | Corectăm |
| Cu F1 și F2 reparate după rezultate: Qwen 30/3, Gemma 30/1, perechea 30/0 | Refăcut, identic | Se adaugă ca analiză exploratorie. Gemma singură ar fi trecut și ea |
| F3. Reperul leagă uneori prețul unui produs de altul (A138, A205) | Confirmată | Corectăm |
| Cu ofertele despărțite și la punct și virgulă: programul 23/2, Qwen 35/4, Gemma 37/4, perechea 35/1, prag 32 | Refăcut, identic. Verdictele rămân, câștigul perechii scade de la 19 la 12 | Se adaugă ca analiză exploratorie |
| F4. A208 este oprită din alte motive decât cel real | Confirmată: programul semnalează cantitatea și transportul, nu EPS 80 în loc de EPS 100 | Corectăm |
| Două dintre cele trei greșeli evitate de pereche față de Qwen vin din compararea listei Gemmei cu factura | Confirmată (A109, A118); la 6.4 raportul o spune, în Rezumat nu | Corectăm |
| Pragul 20 a fost calculat, nu fixat de la început | Confirmată: fixate au fost 2 și +9; 20 = 11 + 9, înaintea rulărilor cu modele | Corectăm |
| Lista produselor a fost completată după „După acest pas nu se mai schimbă nimic” | Confirmată (`note/metoda_protectii.md`, rândul 234) | Se scrie explicit ca abatere |
| „Răspunsurile brute au fost depuse înainte de a fi citite” este prea tare | Confirmată: conversația A124 a fost citită în timpul rulării Gemma (`db0dfc6`) | Corectăm |
| Setul nou exista înainte de încheierea explorării, iar două generalizări au folosit informații din el | Confirmată (`note/raspuns_audit_cod.md`, rândul 22) | Corectăm |
| Riscul ordinii „nu a fost semnalat înainte de probă” | Parțial: ideea „comanda înaintea facturii” apare în `dfac56c`, dar ca variantă viitoare, nu ca risc | Corectăm formularea |
| Întrebarea din Rezumat cere zero greșeli, regula admite două | Confirmată | Corectăm |
| Recomandarea „două modele pentru plăți” este prea largă | Confirmată | O restrângem: merită testat ca ajutor, decizia de plată rămâne la om |
| „Când greșesc amândoi la fel, mai rămâne numai omul” | Confirmată ca greșită: la A183 o regulă despre retrageri putea opri factura | Corectăm |
| Al doilea model numai pentru aprobări: explicațiile și opririle unanime se pierd | Confirmată | Precizăm |
| A203: reducerea pentru client nou nu e confirmată explicit în mesaje | Confirmată; nu schimbă niciun verdict | Precizăm |
| 6.9: ce intră și ce lipsește din tabel (413 poziții, 13 produse neconvenite, 14 transporturi, 2 diferențe din tabele) | Confirmată | Precizăm; adăugăm explicațiile alternative |
| Sursa [8] nu descrie blocajul de la noi | Confirmată: alt model Gemma 4 (26B), vLLM, bloc gol scris de model, nu răspuns gol | Corectăm autorul, titlul și afirmația |
| Gemma: 0 din 654 nu s-a putut reconstitui, evaluatorul are 612 | Cifra noastră este bună. Diferența de 42: 22 dintr-o probă de pornire și 20 din studiul *Când modelul nu mai caută* | Dăm în text cifrele probei finale, 2 din 13 și 0 din 144, și compoziția totalului |
| A124 și A220 „au primit hotărârea” | Incompletă: și a doua a fost respinsă, ambele au ajuns la om | Corectăm |

## Constatări minore

Se corectează în text: ce acoperă amprenta, denumirea programului de reper, „numai modelele” devine „fără cele trei filtre finale”, 7,6 minute fără reluări, metoda 10 a lui Newcombe, „coduri” interpretat drept coturi, regula pentru cantitate, precizările la sursele [2]–[6] și [9], alinierea Rezumatului cu Abstractul, cele 43 de facturi oprite pe lângă cele 46 trimise la om.

**Predicțiile** au fost scrise în timpul rulării, dar depuse în Git abia după rezultat. În raport devin „așteptări relatate”.

## Ce nu facem

- Nu înlocuim rezultatele oficiale cu cele reparate: formulările noi au fost alese după vederea greșelilor.
- Nu reparăm programele acestui studiu și nu rulăm din nou. Reparațiile rămân pentru o versiune viitoare, cu achiziții noi.

## Ce ar fi schimbat trierea

O cifră din tabelele principale care nu se reproduce, un răspuns corect greșit la una dintre cele 7 facturi sau o regulă schimbată după rezultatele modelelor. Nu s-a găsit niciuna.

## Starea corecturilor

Făcute la 29 decembrie 2026, într-o singură rundă, în `raport_cine_verifica_factura.md`. Defectele programului și calculul de sensibilitate sunt în secțiunea 6.10 (`scripts/exploratoriu/sensibilitate_reguli.py`), iar lipsa auditului și a pilotului pentru regulile finale, în 5.1, 7.6 și 8.

**Completare, 29 decembrie 2026, seara.** La o recitire s-a văzut că nu toate constatările minore ajunseseră în raport, deși această triere spunea „toate”. Au fost adăugate în varianta din repozitoriul public al studiului: cele 43 de facturi oprite de pereche și limita de 7,1% în Rezumat, sensul exact al coloanei „oprite corect”, proporția greșelilor dintre facturile aprobate (4 din 34 și 1 din 31), calculul fără livrările parțiale (4 și 2 din 21) și toleranța de 0,02 lei.

**Rămâne nefăcut:** versiunea exactă a proiectului citat la [2] este dată prin dată (29 noiembrie 2026), nu prin commit. Commitul nu a putut fi citit.
