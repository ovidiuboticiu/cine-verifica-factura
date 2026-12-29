"""Explorator, după vederea datelor (27 dec. 2026): regulile bune puse împreună, pe hotărârile existente. Rulare din rădăcina repozitoriului, cu fișierele protectii_v2 prezente."""
import sys,json; sys.path.insert(0,'scripts')
from raport_modele import clasa
ad={a['id']:a for a in json.load(open('data/reglaj_adevar.json'))}; ids=json.load(open('data/reglaj_selectie.json'))
P={r['id']:r['prudent'] for r in json.load(open('rezultate/doar_cod_reglaj.json'))}
for m in ('ministral-3-3b-instruct-2512','granite-4.1-8b','gemma-4-e4b-it','gemma-4-12b-it','qwen3.5-4b','ministral-3-8b-instruct-2512','qwen3.5-9b'):
    R={r['id']:r for r in map(json.loads,open(f'rezultate/protectii_v2/{m}_IA_reglaj.jsonl'))}
    out={k:[] for k in('aprobat bine','aprobat gresit','oprit corect','oprit, explicatie gresita','alarma falsa','la om: era bun','la om: era gresit')}
    for i in ids:
        v=R[i]['cu_paza'] or {}; good=ad[i]['verdict']=='in_regula'; c=clasa(ad[i],v)
        con=bool(R[i]['verificari'] and R[i]['verificari'][-1]['contradictie'])
        if v.get('verdict')=='in_regula' and not con and P[i]['verdict']!='nepotriviri': k='aprobat bine' if good else 'aprobat gresit'
        elif v.get('verdict')=='nepotriviri': k='alarma falsa' if good else('oprit corect' if c=='corect' else 'oprit, explicatie gresita')
        else: k='la om: era bun' if good else 'la om: era gresit'
        out[k].append(i)
    print(m,{k:len(v) for k,v in out.items()},out['aprobat gresit'],[(i,P[i]['verdict']) for i in out['aprobat gresit']])
