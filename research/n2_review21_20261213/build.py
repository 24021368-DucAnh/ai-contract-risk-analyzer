"""Local synthetic QA. No model or runtime imports."""
from pathlib import Path
import json,csv,hashlib
P=Path(__file__).resolve().parent
R=P.parent
C=R/'n2_coverage_20261210'
A=R/'n2_synthetic_fulltext_20261211'
B=R/'n2_syn_expansion_20261213'
def records(path):
    return [json.loads(s) for s in path.read_bytes().splitlines() if s.strip()]
def table(path,sep=','):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter=sep))
def sha(b):return hashlib.sha256(b).hexdigest()
def emit(file,obj):
    dest=P/file
    data=(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode() if not isinstance(obj,bytes) else obj
    if dest.exists():
        if dest.read_bytes()!=data:dest.write_bytes(data)
    else:dest.write_bytes(data)
matrix=table(C/'RISK_COVERAGE.csv')
labels={r['rule_id']:r['risk_label'] for r in matrix[:21]}
old=[r for f in sorted((C/'rules').glob('*.jsonl')) if not f.name.startswith('SYNTHETIC') for r in records(f)]
cases=records(C/'rules/SYNTHETIC_REVIEW_CASES.jsonl')
prov={r['citation_id']:r for r in records(C/'corpus_candidate/PROVENANCE.jsonl')}
extra={'021':'14','010':'29 33','017':'36 37 39','018':'46 47 48','006':'98','011':'102 127 129 130','012':'124 125 127'}
anchors=json.loads((P/'evidence.json').read_bytes())
q={'N2COV-'+r['matrix']:r for r in table(P/'questions.tsv','\t')}
docs=[]
def add(root,docid,file,mid,kind,span,digest,quote,parent):
    raw=(root/file).read_bytes()
    text=raw.decode()
    a,b=span
    assert sha(raw)==digest and 0<=a<b<=len(text) and text[a:b]==quote
    docs.append(dict(document_id=docid,source=(root/file).relative_to(R).as_posix(),sha256=digest,parent=parent,focus=[a,b],focus_sha256=sha(quote.encode()),matrix_id=mid,review_target=labels[mid],variant=kind,family_id='N2_SYN12_CONSERVATIVE_AUTHORING_ROOT',split='UNASSIGNED_REVIEW_ONLY',gold_label=None,runtime_admission=False,review='STOP_HOLD_REPRODUCIBILITY' if mid.endswith('009') else 'PROVISIONAL/AI-assisted'))
for r in records(A/'generated/records.jsonl'):
    add(A/'generated',r['document_id'],r['relative_path'],'N2COV-'+{'G1':'010','G2':'007','G3':'016'}[r['template_group_id']],r['variant_kind'],r['target_span'],r['sha256'],r['target_body'],r['parent_document_id'])
for r in records(B/'generated/review_intents.jsonl'):
    assert labels[r['rule_id']]==r['risk_label']
    add(B,r['document_id'],r['file'],r['rule_id'],r['variant_kind'],[r['focus']['start'],r['focus']['end']],r['sha256'],r['quote'],r['parent_id'] or None)
base=(R/docs[0]['source']).read_bytes().decode()
(P/'pairs').mkdir(exist_ok=True)
supplement={'011':('F01','Việc trừ lương khi mất thẻ có phân biệt phạt tiền với bồi thường thiệt hại thực tế không?'),'021':('F02','Hai bên có được giao và giữ bản hợp đồng theo hình thức đã chọn không?')}
for d in docs:
    d['question_id']='N2P0-'+{'010':'A04','007':'C03','016':'E02'}[d['matrix_id'][-3:]] if d['document_id'].startswith('SYN12') else 'Q-'+d['matrix_id']
for i,r in enumerate(table(P/'pairs.tsv','\t')+table(P/'additional.tsv','\t')):
    start=base.index('\n',base.index('\nĐiều '+r['article']+'.')+1)+1
    for j,kind in enumerate(['probe','contrast'] if i<9 else ['probe']):
        docid=f'SYN18-{2*i+j+1:04}' if i<9 else f'CTX12-{i-8:04}'
        quote=r[kind]
        text=base[:start]+quote+'\n'+base[start:]
        file='pairs/'+docid+'.txt'
        emit(file,text.encode())
        add(P,docid,file,'N2COV-'+r['matrix'],kind,[start,start+len(quote)],sha(text.encode()),quote,docs[0]['document_id'])
        docs[-1]['question_id']=('N2SUP-' if r['question_id'].startswith('F') else 'N2P0-')+r['question_id']
out=[]
for m in matrix[:21]:
    k=m['rule_id']
    old_rules=[r for r in old if k in r['matrix_rule_ids']]
    refs=[r['rule_id'] for r in old_rules]
    aids=q[k]['anchors'].split() if k in q else ['L02.'+n for n in extra.get(k[-3:],'').split()]
    ids=sorted({i for r in old_rules for i in r['citation_ids']})
    evidence=[dict(citation=i,locator=prov[i]['article_locator'],pages=prov[i]['pdf_pages_1based'],pdf_sha256=prov[i]['source_sha256']) for i in ids]
    assert all(a in anchors for a in aids) and (aids or evidence)
    out.append(dict(matrix_id=k,label=labels[k],required_facts=m['required_facts'],exceptions=m['exceptions'],role_basis=m['allowed_role_basis'],questions=[dict(id=r['rule_id'],question=r['review_question'],gaps=r['open_evidence_gaps']) for r in old_rules] or [dict(id='Q-'+k,**q[k])],previous_provenance=evidence,additional_anchors=aids,prior_vignette_ids=[r['case_id'] for r in cases if r['rule_id'] in refs],documents=[d['document_id'] for d in docs if d['matrix_id']==k],special_holds=[r['gate_status'] for r in matrix[21:] if r['risk_label']==labels[k]],status='PROVISIONAL/AI-assisted',missing_facts_outcome='INSUFFICIENT_BASIS',runtime_admission=False,legal_acceptance=False,gold_label=None))
    if k[-3:] in supplement:
        tag,title=supplement[k[-3:]]
        out[-1]['questions'].append(dict(id='N2SUP-'+tag,question=title))
    for d in docs:
        if d['matrix_id']==k:assert d['question_id'] in {v['id'] for v in out[-1]['questions']},d
emit('documents.json',docs)
emit('risk21.json',out)
assert sha((P/'GATES.json').read_bytes())=='d782be090038c9bb66c0c09cdc7405acebc7b5d9a540c4112faa9a9c1cca9b4b'
print(len(out),len(docs),len(anchors))
