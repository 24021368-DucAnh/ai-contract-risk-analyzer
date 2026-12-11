import copy
import hashlib
import importlib.util
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT=Path(__file__).resolve().parents[1]
sp=importlib.util.spec_from_file_location('syn12_tool',ROOT/'tools/syn12.py')
tool=importlib.util.module_from_spec(sp);sys.modules[sp.name]=tool;sp.loader.exec_module(tool)


def sha(b):return hashlib.sha256(b).hexdigest()
def jl(p):return [json.loads(s) for s in p.read_text(encoding='utf8').splitlines() if s.strip()]
def writejl(p,rows):p.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf8')


@pytest.fixture
def spec():return json.loads((ROOT/'spec.json').read_text(encoding='utf8'))


@pytest.fixture
def packet(tmp_path,spec):
    r=tmp_path/'batch';r.mkdir()
    for name in ['spec.json','STATUS.json','RIGHTS_AND_SCOPE.json','REUSED_LAW_REFERENCES.json']:
        shutil.copyfile(ROOT/name,r/name)
    shutil.copytree(ROOT/'legal_delta',r/'legal_delta')
    tool.materialize(r)
    return r


def rebase_manifest(r):
    p=r/'generated/manifest.json';m=json.loads(p.read_text(encoding='utf8'))
    for name in m['files']:m['files'][name]=sha((r/'generated'/name).read_bytes())
    p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def alter_record(r,fn):
    p=r/'generated/records.jsonl';rows=jl(p);fn(rows);writejl(p,rows);rebase_manifest(r)


def errors(r):return {x.code for x in tool.check_batch(r) if x.severity=='ERROR'}


def test_build_exactly12_fulltexts_one_conservative_family(spec):
    b=tool.build(spec)
    assert len(b['records'])==len(b['texts'])==12
    assert len({r['template_group_id'] for r in b['records']})==3
    assert len({r['family_id'] for r in b['records']})==1
    assert len(b['changes'])==9
    for r in b['records']:
        t=b['texts'][r['document_id']]
        assert len(t)>=4000 and len(r['section_spans'])>=12
        assert 'PROVISIONAL / AI-assisted' in t
        assert 'không dùng để ký kết' in t.lower()
        assert r['risk_label'] is None and r['basis'] is None and r['human_signoff'] is None


def test_unicode_offsets_are_codepoints_not_utf8_bytes(spec):
    spec['header']='🧾 '+spec['header']
    b=tool.build(spec)
    for r in b['records']:
        text=b['texts'][r['document_id']];a,z=r['target_span']
        assert text[a:z]==r['target_body']
        assert len(text[:a].encode('utf8'))!=a


def test_every_uncontrolled_character_is_preserved(spec):
    b=tool.build(spec);rr={r['document_id']:r for r in b['records']}
    for c in b['changes']:
        base=b['texts'][c['parent_document_id']];child=b['texts'][c['document_id']]
        a,z=c['before_span'];x,y=c['after_span']
        assert base[:a]==child[:x] and base[z:]==child[y:]
        assert base[a:z]==rr[c['parent_document_id']]['target_body']
        assert child[x:y]==rr[c['document_id']]['target_body']


def test_unknown_facts_stay_null_and_no_risk_verdict_is_fabricated(spec):
    rows=tool.build(spec)['records']
    missing=[r for r in rows if r['variant_kind']=='MISSING_FACT']
    assert len(missing)==3 and all(any(v is None for v in r['facts'].values()) for r in missing)
    assert all(r['data_status']=='PROVISIONAL' and r['outcome']=='UNADJUDICATED' and not r['gold_eligible'] for r in rows)


def test_build_is_deterministic(spec):assert tool.build(copy.deepcopy(spec))==tool.build(copy.deepcopy(spec))


@pytest.mark.parametrize('mutation',[
    lambda s:s['templates'].append(copy.deepcopy(s['templates'][0])),
    lambda s:s['templates'][0]['variants'].pop(),
    lambda s:s['templates'][0].update(target_section_id='MISSING_SECTION'),
    lambda s:s.update(data_status='APPROVED'),
    lambda s:s.update(split='T1'),
    lambda s:s['templates'][0]['variants'][0].update(target_body='wrong BASE body'),
    lambda s:s['templates'][0]['sections'][0].update(body='Contact actual@example.com'),
])
def test_invalid_or_privacy_unsafe_source_is_rejected(spec,mutation):
    mutation(spec)
    with pytest.raises(ValueError):tool.build(spec)


def test_materialized_packet_is_readonly_valid_and_provisional(packet):
    before={p.relative_to(packet).as_posix():sha(p.read_bytes()) for p in packet.rglob('*') if p.is_file()}
    fs=tool.check_batch(packet)
    assert not [f for f in fs if f.severity=='ERROR']
    assert 'LEGAL_REVIEW_PENDING' in {f.code for f in fs}
    after={p.relative_to(packet).as_posix():sha(p.read_bytes()) for p in packet.rglob('*') if p.is_file()}
    assert before==after


def test_materialize_refuses_silent_overwrite(packet):
    with pytest.raises(FileExistsError):tool.materialize(packet)


def test_materialization_is_reproducible_in_separate_roots(tmp_path,spec):
    roots=[]
    for n in ['one','two']:
        r=tmp_path/n;r.mkdir();(r/'spec.json').write_text(json.dumps(spec,ensure_ascii=False),encoding='utf8');tool.materialize(r);roots.append(r)
    one={p.relative_to(roots[0]/'generated').as_posix():p.read_bytes() for p in (roots[0]/'generated').rglob('*') if p.is_file()}
    two={p.relative_to(roots[1]/'generated').as_posix():p.read_bytes() for p in (roots[1]/'generated').rglob('*') if p.is_file()}
    assert one==two


def test_uncontrolled_edit_is_caught_even_with_rebased_file_hash(packet):
    rows=jl(packet/'generated/records.jsonl');r=next(x for x in rows if x['parent_document_id'])
    p=packet/'generated'/r['relative_path'];t=p.read_text(encoding='utf8');p.write_text('X'+t[1:],encoding='utf8')
    alter_record(packet,lambda rr:next(x for x in rr if x['document_id']==r['document_id']).update(sha256=sha(p.read_bytes())))
    assert 'UNCONTROLLED_EDIT' in errors(packet)


def test_bad_codepoint_span_cannot_be_laundered_by_manifest(packet):
    def f(rr):
        r=rr[1];p=packet/'generated'/r['relative_path'];t=p.read_text(encoding='utf8');a,z=r['target_span']
        r['target_span']=[len(t[:a].encode()),len(t[:z].encode())]
    alter_record(packet,f)
    assert 'SPAN_MISMATCH' in errors(packet)


def test_wrong_parent_hash(packet):
    alter_record(packet,lambda rr:rr[1].update(parent_sha256='0'*64))
    assert 'PARENT_HASH_MISMATCH' in errors(packet)


def test_duplicate_id(packet):
    alter_record(packet,lambda rr:rr.append(copy.deepcopy(rr[0])))
    assert 'DUPLICATE_ID' in errors(packet)


@pytest.mark.parametrize('field,value,code',[('family_id','OTHER','FAMILY_MISMATCH'),('split','T2','SPLIT_NOT_AUTHORIZED'),('gold_eligible',True,'GOLD_PROMOTION_NOT_ALLOWED')])
def test_metadata_cannot_promote_or_split_data(packet,field,value,code):
    alter_record(packet,lambda rr:rr[1].update({field:value}))
    assert code in errors(packet)


@pytest.mark.parametrize('extra',[False,True])
def test_missing_or_extra_document_is_not_ignored(packet,extra):
    d=packet/'generated/documents'
    if extra:(d/'UNDECLARED.txt').write_text('synthetic extra',encoding='utf8')
    else:next(d.glob('*.txt')).unlink()
    assert 'DOCUMENT_INVENTORY_MISMATCH' in errors(packet)


def test_unsafe_reference_does_not_read_outside_batch(packet,tmp_path,monkeypatch):
    secret=tmp_path/'outside.txt';secret.write_text('PRIVATE_FIXTURE',encoding='utf8')
    alter_record(packet,lambda rr:rr[1].update(relative_path='../../outside.txt'))
    old=Path.read_bytes
    def guarded(p):
        assert p.resolve()!=secret.resolve(),'Outside contents were read'
        return old(p)
    monkeypatch.setattr(Path,'read_bytes',guarded)
    assert 'UNSAFE_PATH' in errors(packet)


def test_runtime_or_model_claim_is_rejected(packet):
    p=packet/'STATUS.json';s=json.loads(p.read_text());s['project_model_requests']=1;p.write_text(json.dumps(s),encoding='utf8')
    assert 'SCOPE_CHANGED' in errors(packet)


def test_missing_local_rights_receipt_is_rejected(packet):
    (packet/'RIGHTS_AND_SCOPE.json').unlink()
    assert 'REQUIRED_FILE_INVALID' in errors(packet)


def test_source_delta_content_hash_is_bound(packet):
    p=packet/'legal_delta/PROVISIONS.jsonl';rr=jl(p);rr[0]['content_sha256']='0'*64;writejl(p,rr)
    assert 'LAW_SOURCE_BINDING_MISMATCH' in errors(packet)


@pytest.mark.parametrize('field,value',[('variant_kind','MISSING_FACT'),('target_body','wrong'),('codepoints',1),('template_group_id','wrong'),('technical_spans_are_gold_evidence',True)])
def test_review_complete_record_binding(packet,field,value):
    alter_record(packet,lambda rr:rr[0].update({field:value}))
    assert errors(packet)

@pytest.mark.parametrize('file,field,value',[('statistics.json','runtime_ready',True),('statistics.json','independent_family_claim',True),('manifest.json','codepoint_spans_not_gold',False),('manifest.json','assistance','Human-certified')])
def test_review_all_manifest_statistics_flags(packet,file,field,value):
    p=packet/'generated'/file;d=json.loads(p.read_text(encoding='utf8'));d[field]=value;p.write_text(json.dumps(d),encoding='utf8')
    if file!='manifest.json':rebase_manifest(packet)
    assert errors(packet)

def test_review_identical_variant_not_nine_distinct_changes(spec):
    g=spec['templates'][2];g['variants'][1]['target_body']=g['variants'][0]['target_body'];g['variants'][1]['facts']=copy.deepcopy(g['variants'][0]['facts'])
    with pytest.raises(ValueError):tool.build(spec)

def test_review_missing_fact_must_remain_unknown(spec):
    g=spec['templates'][2];g['variants'][3]['facts']['funding']='chưa được xác định'
    g['variants'][3]['facts']['fixed_penalty']='chưa chốt'
    g['variants'][3]['facts']['employer_training_budget']='chưa có'
    with pytest.raises(ValueError):tool.build(spec)

def test_review_all_citations_declared_and_resolved(packet):
    s=json.loads((packet/'spec.json').read_text(encoding='utf8'));s['templates'][0]['basis_references'].append('UNKNOWN:NOT_A_SOURCE')
    (packet/'spec.json').write_text(json.dumps(s,ensure_ascii=False),encoding='utf8')
    # check may also detect old output; source resolver must specifically reject unknownID.
    assert 'CITATION_UNRESOLVED' in errors(packet)

def test_review_authored_coherence(spec):
    g2=spec['templates'][1];g3=spec['templates'][2]
    risk=g2['variants'][1]['target_body']
    assert 'làm liên tục đến lúc bàn giao' not in risk
    assert '05 phút' in risk and '30 phút liên tục' in risk and 'được tính vào giờ làm việc' in risk
    assert 'khoản chi thực tế 24.000.000 đồng' not in g3['variants'][1]['target_body']
    assert '10 tháng' in g3['variants'][0]['target_body']
    for g in [g2,g3]:
        assert 'áp dụng mục riêng của hợp đồng' not in next(x['body'] for x in g['sections'] if x['section_id']=='S03')


def test_n1_review_reserved_target_name_never_points_elsewhere(spec):
    for group in spec['templates']:
        misleading=[s for s in group['sections'] if s['section_id']=='TARGET' and group['target_section_id']!='TARGET']
        assert not misleading
