# Răspuns la auditul instrumentului (22 dec. 2026)

Auditul: `note/audit_codex_instrument.md`. A fost făcut în timp ce agentul liber rula, fără acces la rezultate. Nici răspunsul de aici nu a folosit rezultatele rulării mari; raportul a fost încercat doar pe proba veche, exclusă din comparație.

Agentul, datele și răspunsurile corecte nu se schimbă în timpul rulării. S-a schimbat doar raportul.

| Constatare | Verificare | Ce se face |
|---|---|---|
| Răspunsurile corecte se susțin: 11 în regulă, 19 cu nepotriviri | confirmată de auditor pe toate cele 30 | nimic de schimbat |
| Un verdict poate fi dat înainte ca modelul să vadă documentele | confirmată în cod | raportul arată ce primise modelul înainte de verdict; în varianta următoare a agentului, verdictul se acceptă doar după citirea documentelor |
| Regula celor două greșeli poate da un clasament circular | confirmată cu exemplul auditorului | amendamentul de mai jos |
| Rezultatele incomplete nu se văd clar | confirmată | raportul nu face clasament până nu are 7 modele cu câte 30 de achiziții |
| Un model care respinge tot ar putea câștiga | confirmată: 0 greșeli aprobate, 4 corecte, 11 alarme false | pragul din amendament |
| Trei achiziții admit și altă listă de probleme (A047, A064, A065) | acceptată | scorul inițial rămâne principal; alături se arată și scorul cu listele alternative |
| Răspunsuri care se contrazic sau au formă greșită | confirmată | se numără separat |
| Reluarea poate amesteca regimuri diferite | posibilă în cod | se verifică la final configurațiile salvate; proba a doua a folosit aceeași configurație și face parte din rulare |
| Mesajul de sistem nu spune ce se întâmplă când două tipuri se suprapun și nu definește destul de clar istoricul | acceptată | se precizează în varianta următoare a agentului |
| Programul fără AI nu poate vedea un produs înlocuit într-o comandă din conversație | confirmată în cod | limită a reperului; nu se schimbă acum |
| Prea puține cazuri pentru unele tipuri; „cumpărător” lipsește | confirmată | limită declarată; se corectează la setul de test nou |

## Amendament la regula de clasament

Stare: aprobat de autor pe 22 dec. 2026, la 16:10, înainte de citirea rezultatelor.

1. Intră în clasament doar modelele cu mai mult de 10 achiziții rezolvate corect. E pragul „prea grea”, fixat deja înainte de rulare.
2. Se ia cel mai mic număr de greșeli aprobate dintre ele. Modelele cu cel mult 2 în plus formează prima grupă.
3. În grupă: întâi mai multe corecte, apoi timpul (mediana pe achizițiile cu verdict).
4. Celelalte modele se grupează la fel.
5. „Prea prudent” înseamnă peste 6 achiziții nerezolvate, fie „nesigur”, fie fără verdict.
6. Se publică și ordinea strictă: greșeli aprobate, corecte, timp. Dacă primul loc diferă, comparația dintre cele două modele e neconcludentă.
