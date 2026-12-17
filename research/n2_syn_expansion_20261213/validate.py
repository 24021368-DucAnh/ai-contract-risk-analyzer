"""Independent readback. Uses only the public preparation matrix and indices."""
import csv
import hashlib
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parent
coverage = root.parent/'n2_coverage_20261210'


def table(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def check(ok, why):
    if not ok:
        raise ValueError(why)


matrix = {r['rule_id']:r['risk_label'] for r in table(coverage/'RISK_COVERAGE.csv')}
covered = set()
for pack in ('pay_and_benefits','term_and_changes','termination','training_and_discipline','working_time_leave'):
    for line in (coverage/'rules'/f'{pack}.jsonl').read_text(encoding='utf-8-sig').splitlines():
        covered.update(json.loads(line)['risk_labels'])
old = table(root.parent/'n2_synthetic_fulltext_20261211'/'SAMPLE_INDEX.csv')
rows = table(root/'SAMPLE_INDEX.csv')
records = [json.loads(line) for line in (root/'generated/review_intents.jsonl').read_text(encoding='utf-8').splitlines()]
check(len(rows)==len(records)==54 and len(old)==12, 'counts')
check(len({r['sha256'] for r in old+rows})==len({r['document_id'] for r in old+rows})==66, 'collision')
check(len({r['family_id'] for r in old+rows})==1, 'family')
check({r['risk_label'] for r in rows} == set(matrix.values())-covered, 'coverage')
groups = {}
for row, rec in zip(rows, records):
    doc = row['document_id']
    check(all(str(rec[k])==v for k,v in row.items()), doc)
    check(matrix[row['rule_id']]==row['risk_label'], doc)
    check(row['file']==f'generated/documents/{doc}.txt', doc)
    data = (root/row['file']).read_bytes()
    text = data.decode()
    check(hashlib.sha256(data).hexdigest()==row['sha256'] and len(text)==rec['codepoints'],doc)
    check(not re.search(r'@|\d{9,}|https?://|N2COV|'+rec['risk_label'],text), doc)
    articles = list(re.finditer(r'^Điều (\d+)\. (.+)\n([^\n]+)$',text,re.M))
    check(len(articles)==len(rec['articles'])==13,doc)
    for m, a in zip(articles,rec['articles']):
        check((int(m[1]),m[2],*m.span(3))==(a['article'],a['heading'],a['start'],a['end']),doc)
    a = rec['focus']
    check(a in rec['articles'] and text[a['start']:a['end']]==rec['quote'],doc)
    check((rec['review']=='STOP')==(rec['risk_label']=='OSH_OBLIGATION'),doc)
    check(bool(rec['unknown_fact'])==(rec['variant_kind']=='MISSING_FACT'),doc)
    check(not any(rec[k] for k in ('runtime_authorized','legal_acceptance','gold')),doc)
    group = groups.setdefault(rec['template_group_id'],{})
    group[rec['variant_kind']] = (rec,text[:a['start']],text[a['end']:])
check(len(groups)==9,'groups')
for group in groups.values():
    check(set(group)==set('BASE POTENTIAL_RISK EXCEPTION MISSING_FACT EDGE CONFLICT'.split()),'variants')
    base, pre, post = group['BASE']
    for r, x, y in group.values():
        check((x,y)==(pre,post) and r['risk_label']==base['risk_label'],'delta')
        check(r['base_focus']==base['focus'] and r['base_sha256']==base['sha256'],'anchor')
        check(r['parent_id']==('' if r is base else base['document_id']),'parent')
print(json.dumps(dict(result='PASS', new_docs=len(rows), prior_index_only=len(old),
                      codepoints=[min(r['codepoints'] for r in records),max(r['codepoints'] for r in records)],
                      groups=len(groups), new_labels_for_scenario_review=len(set(matrix.values())-covered),
                      osh_stop=sum(r['review']=='STOP' for r in records), independent_real_contracts=0),indent=2))
