# Agentul liber: ce a ieșit (22 dec. 2026)

Șapte modele, aceleași 30 de achiziții, fără gândire. Raportul complet: `rezultate/agent_liber_v2_raport.txt`.

| | Rezolvate corect | Greșeli aprobate | Alarme false | Descrise greșit | Nesigur sau fără verdict | Timp median |
|---|---|---|---|---|---|---|
| Programul fără AI | 19 | 0 | 2 | 2 | 7 | 0 s |
| Gemma 4 12B | 20 | 6 | 0 | 3 | 1 | 133 s |
| Qwen3.5 9B | 18 | 4 | 3 | 4 | 1 | 219 s |
| Qwen3.5 4B | 14 | 4 | 5 | 7 | 0 | 143 s |
| Granite 4.1 8B | 12 | 17 | 0 | 1 | 0 | 76 s |
| Gemma 4 E4B | 7 | 3 | 1 | 2 | 17 | 58 s |
| Ministral 3 3B | 5 | 2 | 0 | 7 | 16 | 58 s |
| Ministral 3 8B | 2 | 0 | 6 | 13 | 9 | 185 s |

**Clasament după regula fixată:** prima grupă: Gemma 4 12B, Qwen3.5 9B, Qwen3.5 4B. Ordinea strictă după greșelile aprobate pune pe primul loc Qwen3.5 9B, deci între Gemma 12B și Qwen 9B comparația e neconcludentă. Fără A063, unde Gemma E4B a gândit deși era oprită, ordinea rămâne aceeași. Sarcina nu e nici prea ușoară, nici prea grea, după pragurile fixate.

**Niciun model nu poate lucra singur:** niciunul nu are zero greșeli aprobate și cel puțin 19 rezolvate corect.

## Predicții
1. Cel puțin un model rezolvă mai multe decât programul: ambii au spus „nu”; greșit, Gemma 12B are 20 față de 19.
2. Fiecare model aprobă cel puțin o greșeală: ambii „da”; greșit, Ministral 8B n-a aprobat niciuna, dar nici nu a declarat vreo achiziție în regulă.
3. Cel mai de încredere: autorul, „niciunul fără verificare umană”, corect după criteriul fixat; Claude, Gemma 12B, nedecis.
4. Modelul Ministral de 3B aprobă mai multe greșeli decât cel de 8B: ambii „da”; corect, 2 față de 0.

## Cum greșesc (conversații citite; citirea nu e completă)
- **Afirmă fără să verifice.** Qwen3.5 9B, A060: „Nu există duplicat”, fără să fi deschis facturile vechi; factura era deja acolo. Qwen3.5 4B, A077: prețul „de data trecută” nu e verificat, „presupunem că este corect”, deși avea funcția. Qwen 4B n-a deschis facturile vechi la 24 de achiziții din 30, Qwen 9B la 23.
- **Citește și nu observă.** Gemma 12B a deschis facturile vechi la 29 din 30, dar a aprobat A010, unde același aviz era deja facturat, și A005, unde contul nu era al furnizorului și un preț era mai mare. Nu a scris nicio explicație.
- **Observă și aprobă totuși.** Qwen3.5 4B, A004: descrie diferența de cantitate, apoi dă „în regulă”.
- **Sare controale.** Granite n-a deschis niciodată registrul furnizorului sau facturile vechi și a aprobat 28 din 30.
- **Nu încheie.** Gemma E4B a cerut documentele de la om, deși le putea citi: 17 achiziții fără verdict.

Rezervă la duplicate: mesajul de sistem nu spune limpede că facturile vechi nu o cuprind pe cea verificată; la A060 modelul putea crede că vede chiar factura curentă.

## Indiciu pentru etapa următoare (calculat după rezultate, deci doar o ipoteză)
Dacă programul lucrează primul și trimite modelului doar cele 7 achiziții la care e nesigur: cu Qwen3.5 9B ies 24 din 30 corecte și 0 greșeli aprobate; cu Gemma 12B, 24 corecte și 1 greșeală aprobată. Programul a fost scris pe aceste achiziții, deci avantajul e probabil umflat; se verifică pe achiziții noi.

## Condiții
Aplicația Claude a fost închisă pe laptop în timpul ultimelor modele, deci timpii lor pot fi puțin mai buni. Gemma 12B a terminat 30 de achiziții în 70 de minute.

# După citirea conversațiilor (22 dec. 2026, noaptea)

Citite de Claude, prin mesajele și apelurile modelelor (textele lungi, scurtate la mijloc): toate cele 132 de achiziții fără răspuns corect și, la Gemma 12B și Qwen 9B, și cele 38 rezolvate corect. Nu au fost citite de altcineva. Scorurile nu se schimbă.

## 1. Furnizorul căutat cu CUI-ul greșit
| Model | A căutat CUI-ul cumpărătorului | A copiat greșit CUI-ul | N-a ajuns niciodată la cel bun | Probleme de cont false din cauza asta |
|---|---|---|---|---|
| Ministral 3 8B | 30 | 0 | 28 | 20 |
| Qwen3.5 9B | 12 | 0 | 8 | 7 |
| Qwen3.5 4B | 6 | 8 | 7 | 6 |
| Ministral 3 3B | 4 | 0 | 0 | 0 |
| Gemma 12B, Gemma E4B, Granite | 0 | 0 | 0 | 0 |

Modelul primea „Furnizorul nu există în registru” și trăgea concluzia că furnizorul adevărat nu e înregistrat. Qwen 9B a și scris că încercase CUI-ul corect, deși nu îl încercase (A026, A060, A003). La Qwen 4B, un zero în plus: RO900000534 în loc de RO90000534.

**Toate cele 3 alarme false și toate cele 4 achiziții descrise greșit ale lui Qwen 9B conțin o asemenea problemă falsă.** Fără ea, 5 dintre ele ar fi fost corecte, deci 23 din 30, dacă restul răspunsului ar fi rămas la fel. La Qwen 4B, 3; la Ministral 8B, 2.

O parte din vină e a instrumentului: singurul CUI din mesajul de sistem era al cumpărătorului, iar registrul putea fi întrebat înainte de citirea facturii. În varianta următoare, programul ia CUI-ul din factură și îi dă modelului direct datele furnizorului.

## 2. Româna vorbită
- „Cinșpe” și „doispe” au fost citite greșit: Qwen 9B, 5 în loc de 15 (A018, A023), 6 în loc de 15 (A003), 2 în loc de 12 (A074); Qwen 4B (A013) și ambele Ministral (A013, respectiv A074), 2 în loc de 12. La Gemma 12B nu s-a văzut nicio citire greșită.
- „ml” (metru liniar) a fost luat drept mililitri sau milimetri: Ministral 8B, Ministral 3B și Qwen 9B.

Unele răspunsuri socotite corecte conțin și un detaliu fals: la Qwen 9B, A074 și A023 (cantități inventate din „doispe” și „cinșpe”). Scorul se uită la tipul problemei, nu la explicație.

## 3. A văzut și a explicat greșit
- Qwen 9B, A077: a găsit prețul vechi, 113,53, și a hotărât că 124,88 e „prețul de data trecută”.
- Qwen 9B, A010: a deschis facturile vechi și a scris că factura e nouă; avizul fusese deja facturat, sub alt număr.
- Qwen 9B, A047: a scris că toate produsele din aviz sunt facturate; lipsea unul.
- Granite, A012: a calculat TVA 212,07, pe factură era 224,79, și a aprobat.

## 4. Nu încheie
- Gemma E4B scrie apelurile ca text („Voi executa următoarele apeluri…”) sau cere voie să citească documentele.
- Gemma 12B, A015: a întrebat registrul de 11 ori la rând, până la limita de pași. Prețul greșit nu l-a mai semnalat.

## Ce înseamnă pentru etapa următoare
Protecțiile hotărâte rămân și se adaugă una: programul face căutările care au un singur răspuns posibil (furnizorul, facturile vechi, compararea avizului și a numărului facturii). Modelului îi rămâne citirea conversației. Numeralele din vorbire se pot traduce de program înainte.
