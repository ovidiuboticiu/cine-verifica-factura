"""Audit independent pentru ovidiuboticiu/banc-ambalaje, bd0e9767963bb0ba8b50a9d268a05a13a6a985cc.

Rulare din rădăcina copiei de lucru, cu Python 3.11+ și fișierul în alt dosar.
    python -X utf8 -B C:/cale/verificare_bd0e976.py
Nu apelează modele, nu scrie rezultate și nu are nevoie de pachete externe.
Folosește dicționarele de recunoaștere LISTA, REFUZ, ACORD și NUM din proiect.
Interpretarea fișierelor, aplicarea regulilor și statistica sunt refăcute aici.
Numai controlul de la sfârșit apelează implementările autorilor.

q = Qwen, g = Gemma, qg = pereche, prev = prevăzător, ind = îndrăzneț.
A = aprobat, S = oprit, H = la om. Ordinea coloanelor este cea din 6.1.
În 6.5, c, p, d sunt filtrele finale scoase (contradicție, produs, nepotriviri).
În 6.9, = și ! arată acordul și dezacordul dintre documente. OK indică acordul
cu comanda, F acordul doar cu factura, X altă valoare, ? lipsă.
Calculele sunt specifice formatelor și datelor de la acest commit.
"""
import sys
sys.dont_write_bytecode = True
import json, glob, math, re, statistics as st, xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter
from decimal import Decimal as D

def read(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))

def keyed(rows):
    d = {x['id']: x for x in rows}
    assert len(d) == len(rows) == 120 and set(d) == set(ids)
    return d

# Date și chei unice
ids = read('data/nou_selectie.json')
a = keyed(read('data/nou_adevar.json'))
b = keyed(read('rezultate/program_simplu_nou.json'))
agree = read('data/nou_acord.json')
good = {i for i in ids if a[i]['verdict'] == 'in_regula'}
bad = set(ids) - good
F = {}
E = {}
C = {}
V = {}
Cost = {}
Y = {}
R = {}

def num(x):
    return D(str(x).replace(',', '.')) if x != '' else None
for i in ids:
    root = ET.parse(f'data/nou/{i}/factura.xml')
    F[i] = {r.findtext('.//{*}SellersItemIdentification/{*}ID'): (D(r.findtext('{*}InvoicedQuantity')), D(r.findtext('.//{*}PriceAmount'))) for r in root.findall('{*}InvoiceLine')}
    E[i] = {r['cod']: (D(r['cant']), D(r['pret'])) for r in agree[i]['randuri']}

# Hotărârile extrase din apelurile efective
for m in 'qg':
    R[m] = keyed([json.loads(l) for l in open(glob.glob('rezultate/proba_finala/' + m + '*jsonl')[0], encoding='utf-8')])
    z = Counter()
    log = []
    extra = []
    hits = 0
    for i, x in R[m].items():
        vs = [json.loads(y['function']['arguments']) for t in x['conversatie'] for y in t.get('tool_calls', []) if y['function']['name'] == 'trimite_verdict']
        assert vs[0] == x['fara_paza'] and len(vs) == len(x['verificari'])
        v = vs[-1]['verdict'] if x['verificari'][-1]['rezultat'] == 'primit' else 'nesigur'
        assert v == x['cu_paza']['verdict']
        V[m, i] = v
        Cost[m, i] = sum(((x[k] or {}).get('durata_s', 0) for k in ['prima', 'revenire']))

        def pairs(vs):
            return {r['cod'].replace(' ', ''): (num(r['cantitate']), num(r['pret'])) for r in vs['convenit']}
        Y[m, i] = pairs(vs[0])
        last = pairs(vs[-1])
        C[m, i] = False
        if v == 'in_regula':
            for c, (q, p) in F[i].items():
                u, w = last.get(c, (None, None))
                if w != p or (c != 'TRANSP' and (u is None or u < q)):
                    C[m, i] = True
            if C[m, i] != bool(x['verificari'][-1]['contradictie']):
                raise ValueError((m, i, last, F[i]))
        for c in set(F[i]) & set(E[i]):
            for j in (0, 1):
                f = F[i][c][j]
                e = E[i][c][j]
                y = Y[m, i].get(c, (None, None))[j]
                k = ('=' if f == e else '!') + ('OK' if y == e else 'F' if y == f else '?' if y == None else 'X')
                z[k] += 1
                if y != e or f != e:
                    log.append((i, c, j, str(e), str(f), str(y)))
        extra.extend(((i, c) for c in F[i].keys() - E[i].keys()))
        hits += int(any((t.get('role') == 'tool' and t.get('content', '').strip() == Path(f'data/nou/{i}/comanda.txt').read_text(encoding='utf-8').strip() for t in x['conversatie'])))
    print(m, z, 'extra', len(extra), 'read', hits)
    print('Comparații diferite sau erori. ID, produs, 0 cantitate / 1 preț, acord, factură, răspuns', log)
    print('time', sum((Cost[m, i] for i in ids)) / 60, 'rev', sum((bool(x['revenire']) for x in R[m].values())))


# Politica de aprobare
def dec(i, s, off=''):
    t = b[i]
    d = bool(t['nepotriviri'])
    p = bool(t['produs'])
    if s in ('prev', 'ind'):
        return 'S' if d else 'H' if p or (s == 'prev' and t['valori']) else 'A'
    if all((V[m, i] == 'nepotriviri' for m in s)):
        return 'S'
    if not all((V[m, i] == 'in_regula' for m in s)):
        return 'H'
    return 'H' if d and 'd' not in off or (p and 'p' not in off) or ('c' not in off and any((C[m, i] for m in s))) else 'A'

def approved(s, off=''):
    return {i for i in ids if dec(i, s, off) == 'A'}

# Reimplementarea reperelor fără AI folosind dicționarele înghețate
from collections import defaultdict
import unicodedata, sys
from decimal import ROUND_HALF_UP
sys.path.insert(0, str(Path('scripts').resolve()))
from paza_produs import LISTA, REFUZ, ACORD
from doar_cod import NUM

def low(s):
    return ''.join((z for z in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(z)))

def bow(s):
    return set((z if z.isdecimal() else z[:5] for z in re.findall('[a-z]{3,}|[0-9]+', low(s))))
deliv = {}
reg = {x['cui']: x['iban'] for x in read('data/nou/registru_furnizori.json')}

def rebuild(i, split=False, protect=False):
    d = Path('data/nou') / i
    t = (d / 'comanda.txt').read_text(encoding='utf-8')
    av = (d / 'aviz.txt').read_text(encoding='utf-8')
    xml = ET.parse(d / 'factura.xml').getroot()
    lines = xml.findall('{*}InvoiceLine')
    item = {r.findtext('.//{*}SellersItemIdentification/{*}ID'): r.findtext('.//{*}Name') for r in lines}
    vendor, client = [n.text for n in xml.findall('.//{*}CompanyID')]
    number = xml.findtext('{*}ID')
    note = xml.findtext('.//{*}DespatchDocumentReference/{*}ID')
    hist = [h for h in read(d / 'istoric.json') if h['cui'] == vendor]
    defects = set()
    if any((h['nr_aviz'] == note or h['nr_factura'] == number for h in hist)):
        defects.add('duplicat')
    if client != 'RO90000011':
        defects.add('cumparator')
    accounts = [xml.findtext('.//{*}PayeeFinancialAccount/{*}ID')] + re.findall('RO[0-9]{2}[A-Z]{4}[0-9]{10,}', ' '.join((n.text for n in xml.findall('.//{*}Note'))))
    if set(accounts) - set(reg[vendor]):
        defects.add('cont')

    def amt(x):
        return D(xml.findtext('.//{*}' + x))
    net, tax, pay = map(amt, ['TaxExclusiveAmount', 'TaxAmount', 'PayableAmount'])
    amounts = [D(l.findtext('{*}LineExtensionAmount')) for l in lines]
    gaps = [net - sum(amounts), net + tax - pay, net * D('.21') - tax] + [q * p - v for (q, p), v in zip(F[i].values(), amounts)]
    if any((abs(x.quantize(D('.01'), rounding=ROUND_HALF_UP)) > D('.02') for x in gaps)):
        defects.add('calcul')
    delivery = {}
    for row in av.splitlines():
        sku = re.search('\\b[A-Z]{2}-[A-Z0-9x]+-[A-Z0-9]+\\b', row)
        if sku:
            if ' - ' in row:
                n = row.split()[0]
            elif '.....' in row:
                n = row.split()[-2]
            else:
                n = row.split()[-1]
            delivery[sku[0]] = D(n)
    goods = set(item) - {'TRANSP'}
    deliv[i] = delivery
    if goods != set(delivery):
        defects.add('livrare')
    if any((F[i][c][0] != delivery[c] for c in goods & delivery.keys())):
        defects.add('cantitate')

    def money(s):
        return D(s.replace('.', '').replace(',', '.'))
    if 'TRANSP' in item and F[i]['TRANSP'][1] not in {money(w) for line in low(t).splitlines() if 'transport' in line for w in re.findall('[\\d.]+,\\d\\d', line)}:
        defects.add('transport')
    quant = defaultdict(set)
    price = defaultdict(set)
    prod = set()
    if '|' in t:
        for row in t.splitlines():
            if '|' not in row:
                continue
            code, name, n, p = row.split('|')
            code = code.split()[-1]
            quant[code].add(D(n.split()[0]))
            price[code].add(money(p.split()[0]))
        prod = goods - set(quant)
        if prod:
            defects.add('produs')
    else:
        msgs = [(int('Casa Renova' in r.split(': ')[0]), low(r.split(': ', 1)[1])) for r in t.splitlines()]
        for c in goods:
            tagged = [(k, m) for k, (buyer, m) in enumerate(msgs) if c in LISTA and re.search(LISTA[c][0], m)]
            if protect and any((msgs[k][0] and re.search('\\b(lasati|scoateti)\\b', m) for k, m in tagged)):
                prod.add(c)
            if any((msgs[k][0] for k, m in tagged)):
                continue
            ks = [k for k, m in tagged if re.search('nu mai (am|avem)|va pot da|in loc|\\bstoc', m)]
            reply = next((m for buyer, m in msgs[ks[0] + 1:] if buyer), '') if ks else ''
            if not re.search(ACORD, reply) or re.search(REFUZ, reply) or (protect and re.search('prefer sa nu|doar celelalte', reply)):
                prod.add(c)
        for buyer, msg in msgs:
            for part in re.split(('[,;]' if split else ',') + '\\s+|\\s+(?:plus|si)\\s+|\\.\\s', msg):
                pattern = '\\d[\\d.]*,\\d\\d'
                token = bow(part if buyer else re.sub(pattern, '', part))
                scores = {c: len(token & bow(item[c])) for c in goods}
                best = max(scores.values())
                codes = [c for c in scores if scores[c] == best]
                if not best or len(codes) != 1:
                    continue
                c = codes[0]
                if buyer:
                    q = re.search('\\b\\d+\\b', part) or re.search('\\b(?:' + '|'.join(NUM) + ')\\b', part)
                    if q and 'cutii' not in part:
                        quant[c].add(D(NUM.get(q[0], q[0])))
                elif 'transport' not in part:
                    price_token = re.search(pattern, part)
                    if price_token:
                        price[c].add(money(price_token[0]))
                    elif 'data trecuta' in part:
                        previous = [l for h in sorted(hist, key=lambda h: h['data']) for l in h['randuri'] if l['cod'] == c]
                        if previous:
                            price[c].add(D(previous[-1]['pret']))
    for c in goods:
        if len(quant[c]) == 1 and max(quant[c]) < F[i][c][0]:
            defects.add('cantitate')
        if len(price[c]) == 1 and F[i][c][1] not in price[c]:
            defects.add('pret')
    return {'id': i, 'nepotriviri': sorted(defects), 'produs': sorted(prod), 'valori': any((len(x[c]) != 1 for c in goods for x in [quant, price])) if '|' not in t else False}

# Comparație cu fișierul arhivat, apoi controlul etichetelor de referință
saved = b
b = {i: rebuild(i) for i in ids}
for i in ids:
    for k in ['nepotriviri', 'produs', 'valori']:
        u, v = (b[i][k], saved[i][k])
        if k == 'produs':
            v = sorted((w.split(':')[0] for w in v))
        if k == 'valori':
            v = bool(v)
        if u != v:
            raise ValueError((i, k, u, v))
for i in ids:
    t = set(b[i]['nepotriviri']) & {'calcul', 'cont', 'cumparator', 'duplicat', 'livrare'}
    if 'TRANSP' in F[i] and num(agree[i]['transport'] or '') != F[i]['TRANSP'][1]:
        t.add('transport')
    if F[i].keys() - E[i].keys() - {'TRANSP'}:
        t.add('produs')
    if any((F[i][c][1] != E[i][c][1] for c in E[i].keys() & F[i].keys())):
        t.add('pret')
    if any((deliv[i][c] != F[i][c][0] for c in deliv[i].keys() & F[i].keys())):
        t.add('cantitate')
    if any((F[i][c][0] > E[i][c][0] for c in E[i].keys() & F[i].keys())):
        t.add('cantitate')
    if t != set(a[i]['tipuri']) or bool(t) != (i in bad):
        raise ValueError((i, t, a[i]['tipuri']))
print('6.9', [(i, x['grupa'], x['situatie']) for i, x in a.items() for c in F[i].keys() & E[i].keys() if F[i][c] != E[i][c] and x['grupa'] == 'simplu'])
print('Comenzi citite înainte de prima decizie', sum(('comanda' in R[m][i]['citite_la_prima'] for i in ids for m in 'qg')))
for s in ('prev', 'ind', 'q', 'g', 'qg'):
    print(s, [sum((dec(i, s) == v for i in bag)) for v, bag in zip('AASSHH', [good, bad, bad, good, good, bad])], sorted(approved(s) & bad))
for i in sorted(bad & (approved('q') | approved('g'))):
    print(i, [dec(i, m) for m in 'qg'], [V[m, i] for m in 'qg'], [C[m, i] for m in 'qg'], [Y[m, i] == F[i] for m in 'qg'])
for off in ('', 'c', 'p', 'd', 'cpd'):
    for s in ('q', 'g', 'qg'):
        ap = approved(s, off)
        print(off, s, len(ap & good), len(ap & bad), ' '.join(sorted(ap & bad)))
for group in ('simplu', 'dificil', 'autor'):
    u = {i for i in ids if a[i]['grupa'] == group}
    print(group, len(u), len(u & good), len(u & approved('prev')), len(u & good & approved('qg')), len(u & bad & approved('qg')), Counter(((dec(i, 'prev'), dec(i, 'qg')) for i in u)))
for m, n in ['qg', 'gq']:
    print(m, sum((Cost[m, i] for i in approved('ind'))) / 60, sum((Cost[n, i] for i in approved(m))) / 60)
    print('issues', [(i, a[i]['situatie'], dec(i, m)) for i in sorted(bad & approved(m, 'cpd'))])


# Intervale Wilson și Newcombe 10. McNemar bilateral exact.
def wil(k, n):
    z = st.NormalDist().inv_cdf(0.975)
    d = n + z * z
    mid = (k + z * z / 2) / d
    rad = z * math.sqrt(k * (1 - k / n) + z * z / 4) / d
    return (mid - rad, mid + rad)

def paired(x, y, U):
    n = len(U)
    X = x & U
    Y = y & U
    p = len(X) / n
    q = len(Y) / n
    lp, hp = wil(len(X), n)
    lq, hq = wil(len(Y), n)
    a = len(X - Y)
    b = len(Y - X)
    disc = a + b
    print('pairs', a, b, 'p', min(1, 2 * sum((math.comb(disc, j) for j in range(min(a, b) + 1))) / 2 ** disc))
    for correction in [0.5]:
        phi = (len(X & Y) * n - len(X) * len(Y) - correction * n) / math.sqrt(len(X) * len(Y) * (n - len(X)) * (n - len(Y)))
        w = lambda a, b: math.sqrt(a * a + b * b - 2 * phi * a * b)
        print(correction, phi, p - q - w(p - lp, hq - q), p - q + w(hp - p, q - lq))
for k, n in [(1, 76), (4, 76), (0, 76), (11, 76), (30, 44), (11, 44)]:
    print(k, n, wil(k, n))
paired(approved('q'), approved('prev'), good)
paired(approved('q'), approved('qg'), bad)
print('0 upper', 1 - 0.05 ** (1 / 76))
print('Analize de sensibilitate, valori absolute bune și greșite')
for sp, pr in [(0, 0), (0, 1), (1, 0), (1, 1)]:
    b = {i: rebuild(i, sp, pr) for i in ids}
    print('separator', sp, 'refuz', pr)
    for k in ('prev', 'ind', 'q', 'g', 'qg'):
        print(k, len(approved(k) & good), len(approved(k) & bad), end=' | ')
    print()
b = {i: rebuild(i) for i in ids}
print('Control suplimentar, cu implementarea autorilor')

# Control cu scripturile autorilor, fără a lansa agentul
import protectii as p
assert p.amprenta('nou') == '608dbde972c4'
total = 0
for m in 'qg':
    for i, x in R[m].items():
        order = set()
        folder = Path('data/nou').resolve() / i
        obj = p.Achizitie(folder)
        data = p.verificari(obj)
        assert p.mesaj_verificari(data) in x['conversatie'][0]['content']
        gate = p.Paza(obj, data)
        vnum = 0
        for msg in x['conversatie']:
            seen = set()
            for call in msg.get('tool_calls', []):
                fn = call['function']
                args = json.loads(fn['arguments'])
                if fn['name'] == 'citeste_document':
                    seen.add(args['nume'])
                if fn['name'] in p.NUMITE and args['cui'] == gate.f['cui_f']:
                    seen.add(p.NUMITE[fn['name']])
                if fn['name'] == 'trimite_verdict':
                    chk = x['verificari'][vnum]
                    status, motives = gate.verifica(args, order)
                    assert status == chk['rezultat'] and gate.contradictie(args) == chk['contradictie'] and (json.loads(json.dumps(motives)) == chk['motive']), (i, m, status, chk)
                    vnum += 1
                    total += 1
            order.update(seen)
        assert vnum == len(x['verificari'])
print('Verificări de dovezi reproduse cu codul proiectului', total)
import raport_proba_finala as rp
for m in ['q', 'g', 'qg']:
    for i in ids:
        vote = rp.decizie([rp.vot(R[k][i]) for k in m], saved[i]['nepotriviri'], saved[i]['produs'])
        assert vote == {'S': 'oprit', 'A': 'aprobat', 'H': 'om'}[dec(i, m)]
print('360 de decizii finale identice.')
