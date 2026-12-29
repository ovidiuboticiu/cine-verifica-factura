# Care model e mai de încredere? Reguli și predicții, scrise înainte de rulare (22 dec. 2026)

`scripts/agent_liber.py`: șapte modele, aceleași 30 de achiziții (25 dificile, câte una din fiecare situație, și 5 simple), același mesaj de sistem, aceleași funcții, gândirea oprită. 11 achiziții sunt în regulă, 19 au nepotriviri.

Reperul pe aceleași 30: programul fără AI rezolvă corect 19, nu aprobă nicio greșeală, spune „nesigur” la 7.

## Cum se face clasamentul
1. Întâi greșelile aprobate: mai puține e mai bine. Prioritatea e a autorului: o greșeală care trece neobservată e mai gravă decât „nu știu, verifică tu”.
2. La diferențe de cel mult 2 greșeli aprobate, mai multe achiziții rezolvate corect.
3. Apoi timpul.
4. Un model care spune „nesigur” la mai mult de o cincime din achiziții (peste 6) e notat separat ca prea prudent.

## Când sarcina e prea ușoară sau prea grea
- Prea ușoară pentru compararea ambalajelor: cel puțin două modele rezolvă corect 27 sau mai multe din 30.
- Prea grea: niciun model nu rezolvă corect mai mult de 10 din 30.

## Predicții

| | Claude | Autorul |
|---|---|---|
| 1. Cel puțin un model rezolvă corect mai multe decât programul fără AI (peste 19) | nu | nu |
| 2. Fiecare model aprobă cel puțin o greșeală | da | da |
| 3. Cel mai de încredere, după clasament | Gemma 4 12B | niciunul, fără specificații clare și verificare umană |
| 4. Modelul de 3B aprobă mai multe greșeli decât cel de 8B din aceeași familie (Ministral) | da | da |

## Limite
- Câte o achiziție pe situație: se vede unde greșește un model, nu cât de des.
- Aceleași achiziții pe care a fost scris programul fără AI, deci reperul e favorizat.
- Documentele sunt inventate.

## Corecturi după prima probă (22 dec. 2026, 14:23; două achiziții pe model)

Rezultatele probei sunt în `rezultate/agent_liber_proba1/` și nu intră în comparație. Două greșeli ale instrumentului, nu ale modelelor:
1. Conturile inventate conțineau „TEST”. Ministral 8B le-a semnalat ca suspecte, pe bună dreptate. Codul băncii e acum „CBVR”, tot inventat; în rest, achizițiile și răspunsurile corecte sunt identice.
2. Dacă modelul scria text în loc să folosească o funcție, agentul îi cerea imediat hotărârea, chiar dacă nu citise nimic. Qwen3.5 4B a inventat atunci trei probleme. Acum i se spune întâi cum se citesc documentele; reamintirile pot fi două.

Mesajul de sistem spune acum și că funcțiile sunt deja legate de achiziție: Gemma E4B și Ministral 3B cereau documentele de la utilizator. Regula de clasament și predicțiile rămân neschimbate; ale lui Claude au fost scrise înaintea probei.

Predicțiile autorului au fost primite la 14:30, după prima probă și înaintea rulării mari. La 3, el nu alege un model. Se socotește corectă dacă niciun model nu ar putea lucra singur, adică niciunul nu are, în același timp, zero greșeli aprobate și cel puțin 19 achiziții rezolvate corect.

## Amendament după auditul instrumentului

Aprobat de autor înainte de citirea rezultatelor (22 dec. 2026, 16:10): `note/raspuns_audit_instrument.md`. Predicțiile rămân neschimbate.

## Gândire apărută deși era oprită (22 dec. 2026, 17:02)

La Gemma 4 E4B, achiziția A063, modelul a scris 2277 de tokeni de gândire, deși cererea o oprea; la celelalte 19 achiziții ale lui, niciunul. Scriptul s-a oprit singur. De acum marchează cazul și continuă; se oprește doar la trei la rând. Cererile trimise modelelor nu s-au schimbat.

Regula, fixată înaintea clasamentului: achiziția rămâne în scor cu rezultatul ei și e numărată separat. Se arată și clasamentul fără achizițiile atinse, scoase de la toate modelele. Dacă primul loc diferă, comparația e neconcludentă. La peste 3 astfel de achiziții din 30, modelul e raportat separat, fiindcă nu respectă condiția „fără gândire”.

La scrierea regulii, Claude văzuse conversația de la A063 și verdictele de pe ecran ale lui Gemma E4B și ale ultimelor opt achiziții de la Qwen3.5 4B, fără să le compare cu răspunsurile corecte.
