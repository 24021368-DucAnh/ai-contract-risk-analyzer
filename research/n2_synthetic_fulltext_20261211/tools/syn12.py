"""Local deterministic authoring/checking of one provisional synthetic batch.

No production imports, model calls, network, original-contract or Gold access.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from dataclasses import asdict,dataclass
from pathlib import Path

KINDS=('BASE','POTENTIAL_RISK','EXCEPTION','MISSING_FACT')
EXPECTED_HOLDS={'HOLD_RUNTIME':16,'ATVSLD_HOLD_REPRODUCIBILITY':2,'BR011_BR015_runtime_citation':'HOLD',
    'C5':'INCOMPLETE_FIRST_ATTEMPT','C6':'OPEN','X25':'PENDING_INDEPENDENT_SIGNOFF','ND293_runtime':'EXCLUDED'}
PII=re.compile(r'\b[^\s@]+@[^\s@]+\.[^\s@]+\b|\b\d{9,12}\b')
SOURCE_INPUTS=('RIGHTS_AND_SCOPE.json','REUSED_LAW_REFERENCES.json','legal_delta/PROVISIONS.jsonl','legal_delta/SOURCE_RECEIPTS.json',
    'legal_delta/BLLD18_SELECTED_CONTEXT_PAGES.pdf','legal_delta/ND145_SELECTED_CONTEXT_PAGES.pdf','legal_delta/REUSED_PROVISIONS.jsonl')


@dataclass(frozen=True)
class Finding:
    code:str
    severity:str
    document_id:str
    message:str


def sha(raw):return hashlib.sha256(raw).hexdigest()
def nfc(text):return unicodedata.normalize('NFC',text.replace('\r\n','\n').replace('\r','\n'))
def canonical(obj):return nfc(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'))).encode('utf8')
def dump(obj):return json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+'\n'


def _safe(root,name):
    p=Path(name)
    if p.is_absolute() or p.drive or '..' in p.parts or '://' in name:
        raise ValueError('unsafe relative path')
    q=(root/p).resolve()
    if not q.is_relative_to(root.resolve()):raise ValueError('resolved path escaped root')
    return q


def _validate_spec(s):
    if s.get('schema_version')!='syn12_v1' or s.get('data_status')!='PROVISIONAL' or s.get('assistance')!='AI-assisted':
        raise ValueError('Only PROVISIONAL/AI-assisted schema is supported')
    if s.get('split')!='UNASSIGNED_REVIEW_ONLY' or not s.get('root_family_id'):
        raise ValueError('No dataset split or independence claim authorized')
    if s.get('minimum_sections',0)<12 or s.get('minimum_codepoints',0)<4000:
        raise ValueError('This fulltext packet requires at least12sections/4000codepoints; not a legal completeness test')
    ts=s.get('templates',[])
    if len(ts)!=3 or len({t['template_group_id'] for t in ts})!=3:
        raise ValueError('Need exactly3unique authored template groups')
    if 'PROVISIONAL / AI-assisted' not in s['header']:
        raise ValueError('Common fictitious/provisional marker required')
    for t in ts:
        rows=t['sections'];ids=[x['section_id'] for x in rows]
        if len(rows)<s['minimum_sections'] or len(set(ids))!=len(ids) or t['target_section_id'] not in ids:
            raise ValueError('Unique full sections and exact target needed')
        vs=t['variants']
        if len(vs)!=4 or {v['kind'] for v in vs}!=set(KINDS):
            raise ValueError('Need base/potential/exception/missingfact once each')
        bodies=[nfc(v['target_body']).strip() for v in vs]
        if len(set(bodies))!=4:raise ValueError('Four distinct canonical variant bodies required')
        keys=set(vs[0]['facts'])
        if any(set(v['facts'])!=keys for v in vs):raise ValueError('Consistent fact fields required')
        mf=next(v for v in vs if v['kind']=='MISSING_FACT')
        if not any(x is None for x in mf['facts'].values()):raise ValueError('Missing-fact variant must retain an UNKNOWN')
        target=next(x for x in rows if x['section_id']==t['target_section_id'])
        base=next(v for v in vs if v['kind']=='BASE')
        if nfc(base['target_body'])!=nfc(target['body']):
            raise ValueError('Base target differs from authored template')
        if any(not isinstance(v['facts'],dict) or any(x is not None and not isinstance(x,str) for x in v['facts'].values()) for v in vs):
            raise ValueError('Facts are literal synthetic assertions or null UNKNOWN, not inferred numbers')


def _render(s,t,body):
    parts=[nfc(s['header']).strip()+'\n\n',nfc(t['title']).strip()+'\n\n'];spans=[];cursor=sum(map(len,parts))
    for sec in t['sections']:
        heading=nfc(sec['heading']).strip();text=nfc(body if sec['section_id']==t['target_section_id'] else sec['body']).strip()
        start=cursor;bs=start+len(heading)+1;be=bs+len(text)
        block=heading+'\n'+text+'\n\n';parts.append(block);cursor+=len(block)
        spans.append({'section_id':sec['section_id'],'start':start,'end':be,'body_start':bs,'body_end':be,'heading':heading})
    # Keep final LF and preserve every computed body boundary.
    text=''.join(parts)
    if len(text)<s['minimum_codepoints'] or PII.search(text):
        raise ValueError('Too short or identity-like email/long digit token found; no actual identity allowed')
    return text,spans


def build(spec):
    _validate_spec(spec)
    sh=sha(canonical(spec));records=[];texts={};changes=[];intents=[]
    for t in spec['templates']:
        parent=None
        variants={v['kind']:v for v in t['variants']}
        for kind in KINDS:
            v=variants[kind];did=f'SYN12-{len(records)+1:04d}';text,spans=_render(spec,t,v['target_body'])
            target=next(x for x in spans if x['section_id']==t['target_section_id']);a,z=target['body_start'],target['body_end']
            body=text[a:z];anchors={}
            for field,value in v['facts'].items():
                if value is None:
                    anchors[field]={'status':'UNKNOWN','spans':[]};continue
                value=nfc(value);matches=[[a+m.start(),a+m.end()] for m in re.finditer(re.escape(value),body)]
                if not matches:raise ValueError('Fact literal missing in target: '+field)
                anchors[field]={'status':'LITERAL_MATCH_ONLY_NOT_GOLD_EVIDENCE','spans':matches,'unique_match':len(matches)==1}
            row={'document_id':did,'relative_path':'documents/'+did+'.txt','template_group_id':t['template_group_id'],
                'family_id':spec['root_family_id'],'split':spec['split'],'variant_kind':kind,'data_status':'PROVISIONAL','assistance':'AI-assisted',
                'parent_document_id':parent['document_id'] if parent else None,'parent_sha256':parent['sha256'] if parent else None,
                'sha256':sha(text.encode('utf8')),'codepoints':len(text),'spec_sha256':sh,'section_spans':spans,
                'target_section_id':t['target_section_id'],'target_span':[a,z],'target_body':body,
                'offset_unit':'UNICODE_CODEPOINT_0_BASED_HALF_OPEN','facts':v['facts'],'fact_literal_anchors':anchors,
                'risk_label':None,'basis':None,'human_signoff':None,'outcome':'UNADJUDICATED','gold_eligible':False,
                'analysis_date':spec['analysis_date'],'event_date':spec['event_date'],
                'technical_spans_are_gold_evidence':False,'closed_set_independence':'UNKNOWN_NOT_CHECKED'}
            records.append(row);texts[did]=text
            intents.append({'document_id':did,'review_intent':kind,'risk_hypotheses':t['risk_hypotheses'],
                'basis_references':t['basis_references'],'review_question':v['review_question'],
                'status':'PROVISIONAL_AI_ASSISTED_REVIEW_HYPOTHESIS_NOT_LABEL','human_adjudication':None})
            if parent:
                before=parent['target_span'];after=row['target_span']
                changes.append({'document_id':did,'parent_document_id':parent['document_id'],'parent_sha256':parent['sha256'],
                    'derived_sha256':row['sha256'],'before_span':before,'after_span':after,
                    'before_body_sha256':sha(parent['target_body'].encode('utf8')),'after_body_sha256':sha(body.encode('utf8')),
                    'allowed_region_kind':'ONE_TARGET_SECTION_BODY_ONLY','outside_region_expected_unchanged':True})
            else:parent=row
    return {'texts':texts,'records':records,'changes':changes,'intents':intents}


def materialize(root):
    root=Path(root);out=root/'generated'
    if out.exists():raise FileExistsError('Generated batch already exists; do not silently rebuild completed work')
    spec=json.loads((root/'spec.json').read_text(encoding='utf8'));b=build(spec)
    input_hashes={name:sha(_safe(root,name).read_bytes()) for name in SOURCE_INPUTS if _safe(root,name).exists()}
    (out/'documents').mkdir(parents=True)
    for r in b['records']:(out/r['relative_path']).write_text(b['texts'][r['document_id']],encoding='utf8',newline='\n')
    for name,rows in [('records.jsonl',b['records']),('changes.jsonl',b['changes']),('review_intents.jsonl',b['intents'])]:
        (out/name).write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in rows),encoding='utf8',newline='\n')
    stats={'documents':12,'template_groups':3,'conservative_batch_families':1,'derived_variants':9,
        'new_real_contracts':0,'accepted_gold':0,'human_decisions':0,'runtime_ready':False,'independent_family_claim':False,
        'codepoints':{r['document_id']:r['codepoints'] for r in b['records']}}
    (out/'statistics.json').write_text(dump(stats),encoding='utf8',newline='\n')
    files={p.relative_to(out).as_posix():sha(p.read_bytes()) for p in sorted(out.rglob('*')) if p.is_file()}
    (out/'manifest.json').write_text(dump({'batch_id':spec['batch_id'],'data_status':'PROVISIONAL','assistance':'AI-assisted',
        'spec_sha256':sha(canonical(spec)),'spec_file_sha256':sha((root/'spec.json').read_bytes()),'files':files,
        'input_files':input_hashes,'codepoint_spans_not_gold':True,'model_requests':0,'legal_acceptance':False}),encoding='utf8',newline='\n')
    return out


def check_batch(root):
    root=Path(root).resolve();out=root/'generated';findings=[]
    def add(code,did='',message='',severity='ERROR'):findings.append(Finding(code,severity,did,message))
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d:raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    def doc(name):return json.loads(_safe(root,name).read_text(encoding='utf8'),object_pairs_hook=unique)
    def lines(name):return [json.loads(s,object_pairs_hook=unique) for s in _safe(root,name).read_text(encoding='utf8').splitlines() if s.strip()]
    try:
        spec=doc('spec.json');expected=build(spec);ee={r['document_id']:r for r in expected['records']}
        status=doc('STATUS.json');rights=doc('RIGHTS_AND_SCOPE.json')
        if status['holds']!=EXPECTED_HOLDS:add('HOLD_CHANGED',message='Global HOLDs must remain unchanged.')
        for key in ['runtime_changed','T1_T2_opened','Gold_RC02_changed','pushed','merged','legal_acceptance']:
            if status.get(key) is not False:add('SCOPE_CHANGED',key,'No data/runtime/external promotion authorized.')
        for key in ['project_model_requests','new_gold','human_reviews_completed']:
            if type(status.get(key)) is not int or status[key]!=0:add('SCOPE_CHANGED',key,'Required integer0 for model/Gold/human decisions.')
        if (rights.get('third_party_contracts_used') is not False or rights.get('real_identity_data_used') is not False
                or rights.get('model_inference_authorized') is not False or rights.get('publication_authorized') is not False
                or rights.get('merge_authorized') is not False or not {'LOCAL_AUTHORING','LOCAL_GENERATOR_VALIDATOR','LOCAL_REVIEW'}<=set(rights.get('allowed_use',[]))):
            add('RIGHTS_SCOPE_CHANGED',message='Only user-authorized local project-authored fiction is permitted.')
        if status.get('assistance')!='AI-assisted' or status.get('data_status')!='PROVISIONAL' or status.get('split')!='UNASSIGNED_REVIEW_ONLY':
            add('SCOPE_CHANGED',message='Provisional assistance and unassigned split required.')
        if (set(rights.get('allowed_use',[]))!={'LOCAL_AUTHORING','LOCAL_GENERATOR_VALIDATOR','LOCAL_REVIEW'}
            or rights.get('legal_ownership_claim') is not False or rights.get('human_permission_signature_created') is not False
            or type(rights.get('project_model_requests')) is not int or rights['project_model_requests']!=0):
            add('RIGHTS_SCOPE_CHANGED',message='No extra rights, ownership, signatures or model authorization.')
        reused=doc('REUSED_LAW_REFERENCES.json');snapshot=lines('legal_delta/REUSED_PROVISIONS.jsonl')
        ids=[x['citation_id'] for x in snapshot]
        if (len(set(ids))!=len(ids) or set(ids)!=set(reused['reused_ids']) or reused.get('local_snapshot')!='legal_delta/REUSED_PROVISIONS.jsonl'
            or sha(_safe(root,reused['local_snapshot']).read_bytes())!=reused.get('local_snapshot_sha256')):
            add('CITATION_UNRESOLVED',message='Reused snapshot must match declared IDs/hash.')
        declared=set(ids)|{x['citation_id'] for x in lines('legal_delta/PROVISIONS.jsonl')}
        if any(c not in declared for t in spec['templates'] for c in t['basis_references']):
            add('CITATION_UNRESOLVED',message='Every intent citation must resolve in the bound local inventory.')
        manifest=doc('generated/manifest.json')
        expected_flags={'batch_id':spec['batch_id'],'data_status':'PROVISIONAL','assistance':'AI-assisted','codepoint_spans_not_gold':True,'model_requests':0,'legal_acceptance':False}
        if any(type(manifest.get(k)) is not type(v) or manifest.get(k)!=v for k,v in expected_flags.items()):
            add('MANIFEST_METADATA_MISMATCH',message='Manifest flags must bind provisional local-only output.')
        file_names={r['relative_path'] for r in expected['records']}|{'records.jsonl','changes.jsonl','review_intents.jsonl','statistics.json'}
        actual={p.relative_to(out).as_posix() for p in out.rglob('*') if p.is_file()}-{'manifest.json'}
        if actual!=file_names or set(manifest['files'])!=file_names:
            add('DOCUMENT_INVENTORY_MISMATCH',message='Exactly12canonical texts and four metadata files required; unlisted content was not read.')
            return findings
        for name,digest in manifest['files'].items():
            if sha(_safe(out,name).read_bytes())!=digest:add('FILE_HASH_MISMATCH',name,'Generated file differs from manifest.')
        if manifest.get('spec_sha256')!=sha(canonical(spec)) or manifest.get('spec_file_sha256')!=sha((root/'spec.json').read_bytes()):
            add('SPEC_BINDING_MISMATCH',message='Authoring source changed since generation.')
        if manifest.get('data_status')!='PROVISIONAL' or manifest.get('legal_acceptance') is not False or manifest.get('model_requests')!=0:
            add('GOLD_PROMOTION_NOT_ALLOWED',message='Manifest is provisional and does not authorize model or legal acceptance.')
        if set(manifest.get('input_files',{}))!=set(SOURCE_INPUTS):add('INPUT_BINDING_MISMATCH',message='All local source/rights input files must be bound.')
        for name in SOURCE_INPUTS:
            if sha(_safe(root,name).read_bytes())!=manifest.get('input_files',{}).get(name):add('INPUT_BINDING_MISMATCH',name,'Local source/rights input differs from generation input.')
        rr=lines('generated/records.jsonl');byid={}
        for r in rr:
            did=r['document_id']
            if did in byid:add('DUPLICATE_ID',did,'Duplicate canonical document record.')
            byid[did]=r
        if set(byid)!=set(ee) or len(rr)!=12:add('DOCUMENT_INVENTORY_MISMATCH',message='Record IDs must equal exactly12expected opaqueIDs.')
        texts={did:_safe(out,e['relative_path']).read_bytes() for did,e in ee.items()}
        for did,r in byid.items():
            e=ee.get(did)
            if e is None:continue
            try:
                path=_safe(out,r['relative_path'])
                if r['relative_path']!=e['relative_path']:raise ValueError('record path is not expected opaque document path')
            except (ValueError,TypeError):
                add('UNSAFE_PATH',did,'Refuse unexpected/outside document path before content read.');continue
            if canonical(r)!=canonical(e):add('RECORD_METADATA_MISMATCH',did,'Every record field must equal deterministic source output.')
            raw=texts[did];text=raw.decode('utf8')
            if sha(raw)!=r['sha256']:add('DOCUMENT_HASH_MISMATCH',did,'Canonical bytes differ from record.')
            if text!=expected['texts'][did]:add('TEXT_SPEC_MISMATCH',did,'Canonical text differs from authored controlled variant.')
            if text!=nfc(text) or '\r' in text or PII.search(text):add('CANONICAL_OR_IDENTITY_UNSAFE',did,'Text must be NFC/LF with no identity-like email/longdigit token.')
            if r['target_span']!=e['target_span'] or r['section_spans']!=e['section_spans']:
                add('SPAN_MISMATCH',did,'Technical offsets must be codepoint/halfopen and match exact section occurrence.')
            if r['family_id']!=spec['root_family_id']:add('FAMILY_MISMATCH',did,'All12variants share one conservative authoring root.')
            if r['split']!='UNASSIGNED_REVIEW_ONLY':add('SPLIT_NOT_AUTHORIZED',did,'No Dev/heldout assignment authorized.')
            if (r['data_status']!='PROVISIONAL' or r['assistance']!='AI-assisted' or r['gold_eligible'] is not False
                    or any(r[k] is not None for k in ['risk_label','basis','human_signoff']) or r['outcome']!='UNADJUDICATED'):
                add('GOLD_PROMOTION_NOT_ALLOWED',did,'Intent, literalanchors and sectionspans are not accepted annotations.')
            if r.get('facts')!=e['facts'] or r.get('fact_literal_anchors')!=e['fact_literal_anchors']:
                add('FACT_ANCHOR_MISMATCH',did,'Unknowns and asserted literal occurrences must match source; no semantic/Gold evidence inferred.')
            if r['parent_document_id']!=e['parent_document_id'] or r['parent_sha256']!=e['parent_sha256']:
                add('PARENT_HASH_MISMATCH',did,'Wrong base document/revision hash.')
            parent=e['parent_document_id']
            if parent:
                base_text=texts[parent].decode('utf8');a,z=ee[parent]['target_span'];x,y=e['target_span']
                if base_text[:a]!=text[:x] or base_text[z:]!=text[y:]:add('UNCONTROLLED_EDIT',did,'Characters outside one allowed targetbody changed.')
        if lines('generated/changes.jsonl')!=expected['changes']:add('CHANGE_AUDIT_MISMATCH',message='Nineparent/derived/spanaudit records must match reproducible controlled edits.')
        if lines('generated/review_intents.jsonl')!=expected['intents']:add('REVIEW_INTENT_MISMATCH',message='Intent sidecar differs; it never becomes Gold.')
        stats=doc('generated/statistics.json')
        for key,value in {'documents':12,'template_groups':3,'conservative_batch_families':1,'derived_variants':9,'new_real_contracts':0,'accepted_gold':0,'human_decisions':0}.items():
            if type(stats.get(key)) is not int or stats[key]!=value:add('COUNT_MISMATCH',key,'Counts are synthetic document/control units only.')
        expected_stats={'documents':12,'template_groups':3,'conservative_batch_families':1,'derived_variants':9,
            'new_real_contracts':0,'accepted_gold':0,'human_decisions':0,'runtime_ready':False,'independent_family_claim':False,
            'codepoints':{r['document_id']:r['codepoints'] for r in expected['records']}}
        if canonical(stats)!=canonical(expected_stats):add('STATISTICS_METADATA_MISMATCH',message='All counts and flags must match deterministic output.')
        laws=lines('legal_delta/PROVISIONS.jsonl');receipts=doc('legal_delta/SOURCE_RECEIPTS.json')
        sources={s['source_id']:s for s in receipts['sources']}
        if len(laws)!=4 or set(sources)!={'BLLD18','ND145'}:add('LAW_SOURCE_BINDING_MISMATCH',message='Exactly four scoped newprovisions and two official sourcebindings expected.')
        for p in laws:
            s=sources.get(p['source_id'])
            if (not s or p['source_hash']!=s['original_sha256'] or p['content_sha256']!=sha(p['content'].encode('utf8'))
                    or not p['source_locator'] or not p['original_pdf_pages_1based']):
                add('LAW_SOURCE_BINDING_MISMATCH',p['citation_id'],'New provision content/hash/locator must bind declared original source.')
        for source in sources.values():
            if sha(_safe(root,source['selected_pdf']).read_bytes())!=source['selected_pdf_sha256']:
                add('LAW_SOURCE_BINDING_MISMATCH',source['source_id'],'Derived page bytes mismatch; not an original signedfile.')
        add('LEGAL_REVIEW_PENDING',message='Original/selected source binding does not certify amendments, applicability, lawful contract or Gold.',severity='PENDING')
        add('INDEPENDENCE_NOT_ESTABLISHED',message='12fictional texts,3template strata,1conservative family; no closedset inspection or model quality result.',severity='PENDING')
    except (OSError,UnicodeError,json.JSONDecodeError):
        add('REQUIRED_FILE_INVALID',message='Required local batch/source file missing or not valid UTF8/JSON; no outside contents read.')
    except (KeyError,TypeError,ValueError,AttributeError):
        add('INVALID_BATCH_SCHEMA',message='Invalid authored spec, record types, duplicateJSONkeys or unsafe local source reference.')
    return findings


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['build','check']);p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    a=p.parse_args()
    if a.action=='build':
        materialize(a.root)
    fs=check_batch(a.root);result={'errors':sum(f.severity=='ERROR' for f in fs),'pending':sum(f.severity=='PENDING' for f in fs),
        'project_model_requests':0,'legal_acceptance':False,'findings':[asdict(f) for f in fs]}
    print(json.dumps(result,ensure_ascii=True,indent=2));return 1 if result['errors'] else 0


if __name__=='__main__':raise SystemExit(main())
