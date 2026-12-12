"""Validate the new crosswalk without reading restricted corpora or running a model."""
import json,csv,hashlib,re
from pathlib import Path
P=Path(__file__).resolve().parent
R=P.parent
def read(name):return json.loads((P/name).read_bytes())
def sha(x):return hashlib.sha256(x).hexdigest()
def check(ok,name):
    if not ok:raise ValueError(name)
def validate(docs,risks,anchors):
    sources=read('sources.json')
    known={r['source']:{f['sha256'] for f in r['preferred_and_reading_files']} for r in sources}
    matrix=list(csv.DictReader((R/'n2_coverage_20261210/RISK_COVERAGE.csv').read_text('utf-8-sig').splitlines()))
    check([(r['matrix_id'],r['label']) for r in risks]==[(m['rule_id'],m['risk_label']) for m in matrix[:21]],'matrix')
    check(len(docs)==len({d['sha256'] for d in docs})==len({d['document_id'] for d in docs})==96,'duplicates')
    check({d['family_id'] for d in docs}=={'N2_SYN12_CONSERVATIVE_AUTHORING_ROOT'},'family')
    check(len(anchors)==58 and anchors['L17.6']['artifact']==anchors['L17.7']['artifact']=='L17_G01','annex')
    for a,e in anchors.items():
        k,n=a.split('.')
        check(e['pdf_sha256'] in known[k] and e['runtime_admission'] is False and re.match(r'\s*Điều\s+'+n+r'\.',e['verbatim_window']),a)
    mapping={r['matrix_id']:r for r in risks}
    check({d['question_id'] for d in docs}=={q['id'] for r in risks for q in r['questions']} and len({d['question_id'] for d in docs})==33,'questions')
    check(len({v for r in risks for v in r['prior_vignette_ids']})==88,'vignettes')
    for k,r in mapping.items():
        check(r['documents'] and r['documents']==[d['document_id'] for d in docs if d['matrix_id']==k],k)
        check(r['special_holds']==[m['gate_status'] for m in matrix[21:] if m['risk_label']==r['label']],'holds')
        check(r['legal_acceptance'] is False and r['runtime_admission'] is False and r['gold_label'] is None,'promotion')
        check((r['previous_provenance'] or r['additional_anchors']) and set(r['additional_anchors'])<=anchors.keys(),'anchors')
        for ref in r['previous_provenance']:check(ref['pdf_sha256'] in known['L02'] and ref['pages'],'old PDF')
    base=(R/docs[0]['source']).read_bytes().decode()
    for d in docs:
        m=mapping[d['matrix_id']]
        check(d['review_target']==m['label'] and d['question_id'] in {q['id'] for q in m['questions']},'link')
        check(d['runtime_admission'] is False and d['gold_label'] is None and d['split']=='UNASSIGNED_REVIEW_ONLY','promotion')
        if d['matrix_id']=='N2COV-009':check(d['review']=='STOP_HOLD_REPRODUCIBILITY','OSH')
        path=R/d['source']
        check(path.resolve().parent in [P/'pairs',R/'n2_synthetic_fulltext_20261211/generated/documents',R/'n2_syn_expansion_20261213/generated/documents'] and path.stem==d['document_id'],'path')
        b=path.read_bytes()
        s=b.decode()
        i,j=d['focus']
        check(sha(b)==d['sha256'] and 0<=i<j<=len(s) and sha(s[i:j].encode())==d['focus_sha256'],'span')
        if path.parent==P/'pairs':
            check(s[:i]+s[j+1:]==base and s[j]=='\n' and 'ghi ở trên' not in s[i:j],'insertion')
    check(sha((P/'GATES.json').read_bytes())=='d782be090038c9bb66c0c09cdc7405acebc7b5d9a540c4112faa9a9c1cca9b4b','gates')
if __name__=='__main__':
    docs,risks,anchors=map(read,['documents.json','risk21.json','evidence.json'])
    validate(docs,risks,anchors)
    for obj,key,value,error in [(docs[0],'question_id','N2P0-C03','link'),(docs[0],'focus',[0,10],'span'),(docs[0],'split','TRAIN','promotion'),(risks[9],'special_holds',[],'holds'),(anchors['L17.6'],'artifact','L17_G02','annex'),(risks[0],'legal_acceptance',True,'promotion'),(docs[30],'review','APPROVED','OSH')]:
        before=obj[key]
        obj[key]=value
        try:validate(docs,risks,anchors)
        except ValueError as e:
            if str(e)!=error:raise
        else:raise ValueError('missed '+error)
        finally:obj[key]=before
    print('21 risk labels, 33 question IDs, 96 distinct full texts, 88 prior vignette references, 58 article windows, 7 adverse checks. Scope and integrity only.')
