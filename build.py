"""Render a self-contained replay from the supplied synthetic records."""
import json
from trace_check import check_ids
from pathlib import Path
from urllib.parse import urlencode
from trace_check import review

ROOT=Path(__file__).resolve().parent


def build():
    base=(ROOT/'baseline.jsonl').read_text().splitlines()
    lines=(ROOT/'boundary.jsonl').read_text().splitlines()
    initial=review(base)
    clients={s.split('/')[0] for s in initial['results']}
    checks={k:review(lines,k) for k in ('reviewed','merged')}
    if (initial['changed'] or len(clients)!=32 or sum(s.startswith('reserve-') for s in clients)!=8
        or clients!=set(checks['reviewed']['results']) or checks['merged']['changed']
        or checks['reviewed']['changed']!=32 or checks['reviewed']['hidden_by_return']!=20):
        raise ValueError('Recorded cohort changed')
    check_ids(initial,(ROOT/'baseline.ids').read_text().splitlines())
    check_ids(checks['reviewed'],(ROOT/'boundary.ids').read_text().splitlines())
    inventory=(ROOT/'reservations.jsonl').read_text().splitlines()
    audited=review(inventory)
    check_ids(audited,(ROOT/'reservations.ids').read_text().splitlines())
    if (len(base)!=168 or audited['hidden_by_return']!=4 or audited['changed']!=4):
        raise ValueError('Unexpected evidence')
    ledger=[]
    for record in map(json.loads,inventory):
        current=record['reviewed']
        ledger.append(dict(id=record['id'],writes=current['writes'],
                           changes=audited['results'][record['id']]['changes']))
    data=[]
    for line in lines:
        r=json.loads(line)
        item={'id':r['id']}
        for key in ('legacy','reviewed','merged'):
            q=r[key]['requests'][0]
            item[key]={'request':q['method']+' '+q['path']+'?'+urlencode([tuple(x) for x in q['query']]),
                       'answer':r[key]['answer']}
            if key!='legacy':
                result=checks[key]['results'][r['id']]
                item[key].update(same=result['same_return'],match=not result['changes'])
        a,b=r['legacy'],r['reviewed']
        if not (['region','west'] in a['requests'][0]['query'] and
                all(k!='region' for k,v in b['requests'][0]['query']) and
                a['answer'][::2]==b['answer'][::2] and
                (a['answer']!=b['answer'] or len(b['requests'])>1)):
            raise ValueError('Narrative mismatch')
        data.append(item)
    if data[0]['id']!='get-01' or data[0]['legacy']['request']!='GET /jump?region=west&page=2':
        raise ValueError('First example changed')
    template=(ROOT/'template.html').read_text(encoding='utf8').replace('__TRACES__',json.dumps(data).replace('<',r'\u003c'))

    return template.replace('__LEDGER__',json.dumps(ledger).replace('<',r'\u003c'))

if __name__=='__main__':
    (ROOT/'BST-005-Release-Review.html').write_text(build(),encoding='utf8')
