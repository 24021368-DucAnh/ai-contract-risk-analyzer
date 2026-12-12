import csv
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import pytest
import yaml

TOOL = Path(__file__).resolve().parents[1] / 'tools/check_coverage_packet.py'
spec = importlib.util.spec_from_file_location('n2_coverage_checker', TOOL)
checker = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = checker
spec.loader.exec_module(checker)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write(root, name, obj):
    p = root / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf8')


def jsonl(root, name, rows):
    p = root / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows), encoding='utf8')


def table(root, name, rows, fields=None):
    p = root / name
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('w', encoding='utf8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields or list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def read_table(root, name):
    with (root / name).open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def read_lines(root, name):
    return [json.loads(s) for s in (root / name).read_text(encoding='utf8').splitlines() if s.strip()]


def sync_manifest(root):
    names = ['provisions.jsonl', 'edges.jsonl', 'label_map.yaml']
    data = {'release_status': 'DRAFT', 'corpus_version': 'fixture_draft', 'graph_version': 'fixture_empty',
            'timezone': 'Asia/Ho_Chi_Minh', 'checksums': {n: sha((root / 'corpus_candidate' / n).read_bytes()) for n in names}}
    (root / 'corpus_candidate/manifest.yaml').write_text(yaml.safe_dump(data), encoding='utf8')


BOOKKEEPING = {'PACKET_MANIFEST.json', 'STATUS.json', 'EXECUTION_LOG.md', 'REVIEW_DECISIONS.csv',
    'TECHNICAL_CHECK_RECEIPT.json', 'STEP789_TECHNICAL_REVIEW.md', 'STEP789_FIX_CHECK_RECEIPT.json'}


def retarget_requests(root):
    rr = read_table(root, 'REVIEW_DECISIONS.csv')
    h = sha((root/'PACKET_MANIFEST.json').read_bytes())
    for row in rr:
        row['target_manifest_sha256'] = h
    table(root, 'REVIEW_DECISIONS.csv', rr)
    status=json.loads((root/'STATUS.json').read_text(encoding='utf8'))
    status['step789']['review_target_manifest_sha256']=h
    write(root, 'STATUS.json', status)


@pytest.fixture
def packet(tmp_path):
    r = tmp_path / 'packet'
    r.mkdir()
    text = 'Điều 20. Loại hợp đồng\n1. Nội dung giả chỉ dùng kiểm cấu trúc, không là văn bản luật.'
    case = {'case_id': 'CASE-POS', 'rule_id': 'Q1', 'scenario': 'Tình huống giả chưa đủ facts.', 'synthetic': True,
            'gold_label': None, 'model_executed': False, 'case_kind': 'SYNTHETIC_POTENTIAL_POSITIVE'}
    cases_all = [case, dict(case, case_id='CASE-HN', case_kind='SYNTHETIC_HARD_NEGATIVE'),
        dict(case, case_id='CASE-MF', case_kind='SYNTHETIC_MISSING_FACT'), dict(case, case_id='CASE-EX', case_kind='SYNTHETIC_EXCEPTION')]
    jsonl(r, 'rules/SYNTHETIC_REVIEW_CASES.jsonl', cases_all)
    h = sha((r / 'rules/SYNTHETIC_REVIEW_CASES.jsonl').read_bytes())
    write(r, 'source_packs/metadata.json', {'scope': 'fixture_only'})
    metadata_h = sha((r / 'source_packs/metadata.json').read_bytes())
    (r / 'source_packs/source.pdf').write_bytes(b'PUBLIC_SYNTHETIC_FIXTURE_BYTES_NOT_A_LAW_PDF')
    law_h = sha((r / 'source_packs/source.pdf').read_bytes())
    write(r, 'CHECK_POLICY.json', {'version': 'n2_packet_check_v1', 'risk_labels': ['CONTRACT_TERM_TYPE'],
        'clause_labels': ['OTHER'], 'rule_files': ['rules/term_and_changes.jsonl'],
        'source_files': {'L02': 'source_packs/source.pdf'}, 'protected_files': {}, 'unassigned_split': 'UNASSIGNED_REVIEW_ONLY'})
    table(r, 'LEGAL_SOURCES.csv', [{'source_id': 'L02', 'sha256': law_h, 'evidence_level': 'T',
        'source_evidence_ref': 'source_packs/metadata.json', 'source_evidence_sha256': metadata_h, 'review_status': 'PENDING_HUMAN_LEGAL_REVIEW'}])
    provision = {'citation_id': 'BLLD2019:art20', 'document_id': 'BLLD2019', 'document_name': 'Fixture law',
        'version': 'v1', 'article': '20', 'clause': None, 'point': None, 'parent_path': ['BLLD2019', 'art20'],
        'content': text, 'effective_from': '2021-01-01', 'effective_to': None}
    jsonl(r, 'corpus_candidate/provisions.jsonl', [provision])
    jsonl(r, 'corpus_candidate/PROVENANCE.jsonl', [{'citation_id': provision['citation_id'], 'version': 'v1',
        'content_sha256': sha(text.encode()), 'source_id': 'L02', 'source_sha256': law_h,
        'article_locator': 'Fixture article20', 'review_status': 'PENDING_HUMAN_LEGAL_REVIEW', 'runtime_authorized': False}])
    (r / 'corpus_candidate/edges.jsonl').write_text('', encoding='utf8')
    (r / 'corpus_candidate/label_map.yaml').write_text('OTHER: {}\n', encoding='utf8')
    sync_manifest(r)
    table(r, 'RISK_COVERAGE.csv', [{'rule_id': 'M1', 'risk_label': 'CONTRACT_TERM_TYPE', 'priority': 'P0',
        'candidate_citation_selectors': 'BLLD2019:art20*', 'review_status': 'PENDING_HUMAN_LEGAL_REVIEW',
        'allowed_role_basis': 'EMPLOYEE:LEGAL_VIOLATION', 'source_status': 'MISSING', 'clause_labels': 'OTHER'}])
    table(r, 'P0_CITATION_TRACE.csv', [{'matrix_rule_id': 'M1', 'selector': 'BLLD2019:art20*', 'source_ids': 'L02',
        'new_candidate_citation_ids': 'BLLD2019:art20', 'new_candidate_source_sha256': law_h,
        'new_candidate_article_locator': 'Fixture article20', 'missing_evidence': 'Legal review pending', 'status': 'NEW_PUBLIC_DRAFT_CONTENT_PENDING_LEGAL'}])
    jsonl(r, 'rules/term_and_changes.jsonl', [{'rule_id': 'Q1', 'source_ids': ['L02'], 'citation_ids': ['BLLD2019:art20'],
        'required_facts': ['date'], 'exceptions': ['scope'], 'review_status': 'PENDING_HUMAN_LEGAL_REVIEW',
        'legal_acceptance': False, 'runtime_authorized': False, 'matrix_rule_ids': ['M1'], 'risk_labels': ['CONTRACT_TERM_TYPE'],
        'positive_case_ref': 'CASE-POS', 'hard_negative_ref': 'CASE-HN', 'missing_fact_ref': 'CASE-MF', 'exception_case_refs': ['CASE-EX']}])
    write(r, 'SOURCE_RIGHTS_EVIDENCE.json', {'receipt_id': 'AUTH', 'allowed_use': ['LOCAL_PROTOCOL_REVIEW', 'LOCAL_CANDIDATE_INDEX_METADATA'],
        'source_binding': {'document_id': 'DOC', 'source_path': 'rules/SYNTHETIC_REVIEW_CASES.jsonl', 'sha256': h},
        'signer': None, 'signature': None, 'human_legal_acceptance': False})
    table(r, 'CONTRACT_SOURCE_REGISTER.csv', [{'document_id': 'DOC', 'family_id': 'FAM', 'source_locator': 'rules/SYNTHETIC_REVIEW_CASES.jsonl',
        'source_sha256': h, 'permission_receipt': 'SOURCE_RIGHTS_EVIDENCE.json#AUTH', 'synthetic_or_real': 'SYNTHETIC',
        'accepted_real_contract_count': '0', 'proposed_split': 'UNASSIGNED_REVIEW_ONLY', 'gold_promotion_allowed': 'False', 'runtime_eligible': 'False'}])
    table(r, 'FAMILY_REGISTRY.csv', [{'family_id': 'FAM', 'proposed_split': 'UNASSIGNED_REVIEW_ONLY', 'overlap_with_closed_sets': 'UNKNOWN', 'non_overlap_approval_ref': ''}])
    index_prototype = {'case_id': case['case_id'], 'document_id': 'DOC', 'family_id': 'FAM', 'rule_id': 'Q1',
        'source_hash': h, 'source_record_sha256': sha(json.dumps(case, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()),
        'canonical_text_locator': 'rules/SYNTHETIC_REVIEW_CASES.jsonl#case_id=CASE-POS/scenario',
        'canonical_text_sha256': sha(case['scenario'].encode()), 'source_record_locator': 'rules/SYNTHETIC_REVIEW_CASES.jsonl#case_id=CASE-POS',
        'role': '', 'basis': '', 'label': '', 'evidence_offsets': '[]', 'confirmed_citation_ids': '[]', 'primary_clause_id': '',
        'candidate_status': 'PROVISIONAL_REVIEW_INDEX_ONLY', 'gold_eligible': 'False', 'human_reviews_completed': '0',
        'split': 'UNASSIGNED_REVIEW_ONLY', 'risk_label_candidates': 'CONTRACT_TERM_TYPE', 'case_kind': case['case_kind']}
    table(r, 'GOLD_CANDIDATE_INDEX.csv', [dict(index_prototype, case_id=c['case_id'], case_kind=c['case_kind'],
        source_record_sha256=sha(json.dumps(c, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()),
        source_record_locator='rules/SYNTHETIC_REVIEW_CASES.jsonl#case_id='+c['case_id'],
        canonical_text_locator='rules/SYNTHETIC_REVIEW_CASES.jsonl#case_id='+c['case_id']+'/scenario') for c in cases_all])
    table(r, 'ANNOTATOR_DECISIONS.csv', [], ['decision_id', 'annotator_id', 'decision_status'])
    table(r, 'ANNOTATION_TASKS.csv', [], ['annotation_task_id', 'assignment_status'])
    write(r, 'STATUS.json', {'holds': dict(checker.EXPECTED_HOLDS), 'legal_acceptance': False, 'runtime_changed': False,
        'new_human_signatures': False, 'new_model_requests': 0, 'D1_scorer_runs': 0, 'D3_runs': 0,
        'old_test_suites_rerun': False, 'T1_T2_opened': False, 'pushed': False, 'merged': False,
        'step789': {'runtime_authorized': False, 'integration_ready': False, 'legal_acceptance': False,
            'authorized_model_requests': 0, 'review_requests_prepared': 2, 'requests_sent': 0, 'new_human_reviews_received': 0}})
    write(r, 'RUN_AUTHORIZATION.json', {'authorized_model_requests': 0, 'model_run_allowed': False})
    (r/'EVALUATION_PLAN.md').write_text('# Synthetic review target\nNo model run proposed.\n', encoding='utf8')
    table(r, 'REVIEW_DECISIONS.csv', [dict(request_id=rid, decision_status='PENDING', actual_reviewer_login='',
        reviewed_commit='', reviewed_manifest_sha256='', evidence_url='', target_manifest_ref='PACKET_MANIFEST.json',
        target_manifest_sha256='', target_baseline_data_commit='0'*40, delivery_status='NOT_SENT_LOCAL_ONLY') for rid in ['R1','R2']])
    pp=json.loads((r/'CHECK_POLICY.json').read_text())
    pp['baseline_data_commit']='0'*40
    pp['review_request_ids']=['R1','R2']
    pp['payload_files']=sorted(p.relative_to(r).as_posix() for p in r.rglob('*') if p.is_file() and p.relative_to(r).as_posix() not in BOOKKEEPING)
    write(r, 'CHECK_POLICY.json', pp)
    write(r, 'PACKET_MANIFEST.json', {'baseline_data_content_commit':'0'*40,
        'files':{name:sha((r/name).read_bytes()) for name in pp['payload_files']},
        'excluded_bookkeeping':{name:'Synthetic bookkeeping exclusion' for name in BOOKKEEPING}})
    retarget_requests(r)
    return r


def codes(root):
    return {f.code for f in checker.check_packet(root) if f.severity == 'ERROR'}


def test_valid_draft_remains_pending_and_checker_does_not_mutate(packet):
    before = {str(p.relative_to(packet)): sha(p.read_bytes()) for p in packet.rglob('*') if p.is_file()}
    findings = checker.check_packet(packet)
    assert not [f for f in findings if f.severity == 'ERROR']
    assert 'HUMAN_REVIEW_PENDING' in {f.code for f in findings}
    assert before == {str(p.relative_to(packet)): sha(p.read_bytes()) for p in packet.rglob('*') if p.is_file()}


@pytest.mark.parametrize('name,key,code', [('GOLD_CANDIDATE_INDEX.csv', 'case_id', 'DUPLICATE_ID'),
    ('RISK_COVERAGE.csv', 'rule_id', 'DUPLICATE_ID'), ('LEGAL_SOURCES.csv', 'source_id', 'DUPLICATE_ID')])
def test_duplicate_ids(packet, name, key, code):
    rows = read_table(packet, name)
    table(packet, name, rows + [rows[0]])
    assert code in codes(packet)


@pytest.mark.parametrize('field,code', [('article_locator', 'CITATION_LOCATOR_MISSING'), ('source_sha256', 'CITATION_SOURCE_HASH_MISSING')])
def test_citation_needs_bound_locator_and_source_hash(packet, field, code):
    rows = read_lines(packet, 'corpus_candidate/PROVENANCE.jsonl')
    rows[0][field] = ''
    jsonl(packet, 'corpus_candidate/PROVENANCE.jsonl', rows)
    assert code in codes(packet)


def test_source_version_mismatch(packet):
    rows = read_lines(packet, 'corpus_candidate/provisions.jsonl')
    rows[0]['version'] = 'v2'
    jsonl(packet, 'corpus_candidate/provisions.jsonl', rows)
    sync_manifest(packet)
    assert 'CITATION_VERSION_MISMATCH' in codes(packet)


def test_heading_is_not_substantive_article(packet):
    rows = read_lines(packet, 'corpus_candidate/provisions.jsonl')
    rows[0]['content'] = 'Điều 20. Loại hợp đồng'
    jsonl(packet, 'corpus_candidate/provisions.jsonl', rows)
    prov = read_lines(packet, 'corpus_candidate/PROVENANCE.jsonl')
    prov[0]['content_sha256'] = sha(rows[0]['content'].encode())
    jsonl(packet, 'corpus_candidate/PROVENANCE.jsonl', prov)
    sync_manifest(packet)
    assert 'HEADING_USED_AS_CONTENT' in codes(packet)


def test_overlapping_inclusive_effective_intervals(packet):
    rows = read_lines(packet, 'corpus_candidate/provisions.jsonl')
    rows[0]['effective_to'] = '2022-01-01'
    newer = dict(rows[0], version='v2', effective_from='2022-01-01', effective_to=None)
    jsonl(packet, 'corpus_candidate/provisions.jsonl', rows + [newer])
    prov = read_lines(packet, 'corpus_candidate/PROVENANCE.jsonl')
    jsonl(packet, 'corpus_candidate/PROVENANCE.jsonl', prov + [dict(prov[0], version='v2')])
    sync_manifest(packet)
    assert 'OVERLAPPING_EFFECTIVE_INTERVAL' in codes(packet)


def test_family_never_leaks_across_splits(packet):
    rows = read_table(packet, 'GOLD_CANDIDATE_INDEX.csv')
    table(packet, 'GOLD_CANDIDATE_INDEX.csv', rows + [dict(rows[0], case_id='SECOND', split='FUTURE_HOLDOUT')])
    assert 'FAMILY_SPLIT_LEAK' in codes(packet)


def test_missing_permission_receipt_blocks_source(packet):
    rows = read_table(packet, 'CONTRACT_SOURCE_REGISTER.csv')
    rows[0]['permission_receipt'] = ''
    table(packet, 'CONTRACT_SOURCE_REGISTER.csv', rows)
    assert 'RIGHTS_RECEIPT_MISSING' in codes(packet)


def test_empty_reviewer_cannot_promote_candidate(packet):
    rows = read_table(packet, 'GOLD_CANDIDATE_INDEX.csv')
    rows[0]['gold_eligible'] = 'True'
    table(packet, 'GOLD_CANDIDATE_INDEX.csv', rows)
    assert 'PROMOTION_WITHOUT_HUMAN_REVIEW' in codes(packet)


@pytest.mark.parametrize('key', list({'HOLD_RUNTIME', 'ATVSLD_HOLD_REPRODUCIBILITY', 'BR011_BR015_runtime_citation', 'C5', 'C6', 'X25', 'ND293_runtime'}))
def test_no_hold_can_be_closed_by_checker(packet, key):
    s = json.loads((packet / 'STATUS.json').read_text())
    s['holds'][key] = 'CLOSED'
    write(packet, 'STATUS.json', s)
    assert 'HOLD_CHANGED' in codes(packet)


def test_case_record_hash_mismatch(packet):
    rows = read_table(packet, 'GOLD_CANDIDATE_INDEX.csv')
    rows[0]['source_record_sha256'] = '0' * 64
    table(packet, 'GOLD_CANDIDATE_INDEX.csv', rows)
    assert 'CASE_RECORD_HASH_MISMATCH' in codes(packet)


def test_canonical_text_hash_mismatch(packet):
    rows = read_table(packet, 'GOLD_CANDIDATE_INDEX.csv')
    rows[0]['canonical_text_sha256'] = '0' * 64
    table(packet, 'GOLD_CANDIDATE_INDEX.csv', rows)
    assert 'CANONICAL_TEXT_HASH_MISMATCH' in codes(packet)


def test_missing_explicit_p0_gap_or_binding(packet):
    rows = read_table(packet, 'P0_CITATION_TRACE.csv')
    rows[0]['new_candidate_citation_ids'] = ''
    rows[0]['missing_evidence'] = ''
    table(packet, 'P0_CITATION_TRACE.csv', rows)
    assert 'UNTRACED_P0_EVIDENCE' in codes(packet)


def test_invalid_json_is_reported_not_traceback(packet):
    (packet / 'SOURCE_RIGHTS_EVIDENCE.json').write_text('{invalid', encoding='utf8')
    assert 'INVALID_DOCUMENT' in codes(packet)


def test_duplicate_json_key_is_rejected(packet):
    (packet / 'SOURCE_RIGHTS_EVIDENCE.json').write_text('{"receipt_id":"AUTH","receipt_id":"OTHER"}', encoding='utf8')
    assert 'INVALID_DOCUMENT' in codes(packet)


def test_reference_cannot_escape_packet(packet, tmp_path):
    outsider = tmp_path / 'secret.json'
    outsider.write_text('DO_NOT_READ_OUTSIDE_PACKET', encoding='utf8')
    rows = read_table(packet, 'LEGAL_SOURCES.csv')
    rows[0]['source_evidence_ref'] = '../secret.json'
    table(packet, 'LEGAL_SOURCES.csv', rows)
    assert 'UNSAFE_REFERENCE' in codes(packet)


def test_unknown_rule_source_is_rejected(packet):
    rows = read_lines(packet, 'rules/term_and_changes.jsonl')
    rows[0]['source_ids'] = ['UNKNOWN_SOURCE']
    jsonl(packet, 'rules/term_and_changes.jsonl', rows)
    assert 'UNKNOWN_SOURCE' in codes(packet)


def test_manifest_detects_changed_bytes(packet):
    with (packet / 'corpus_candidate/provisions.jsonl').open('a') as f:
        f.write('\n')
    assert 'CHECKSUM_MISMATCH' in codes(packet)


def test_locator_cannot_point_to_different_case_with_same_text_hash(packet):
    rows = read_table(packet, 'GOLD_CANDIDATE_INDEX.csv')
    rows[0]['canonical_text_locator'] = 'rules/SYNTHETIC_REVIEW_CASES.jsonl#case_id=CASE-HN/scenario'
    table(packet, 'GOLD_CANDIDATE_INDEX.csv', rows)
    assert 'CANONICAL_TEXT_LOCATOR_MISMATCH' in codes(packet)


def test_rule_case_roles_cannot_alias_positive_as_hard_negative(packet):
    rows = read_lines(packet, 'rules/term_and_changes.jsonl')
    rows[0]['hard_negative_ref'] = 'CASE-POS'
    jsonl(packet, 'rules/term_and_changes.jsonl', rows)
    assert 'CASE_KIND_MISMATCH' in codes(packet)


def test_review_acceptance_needs_actual_reviewer_and_exact_target_evidence(packet):
    rows=read_table(packet,'REVIEW_DECISIONS.csv')
    rows[0]['decision_status']='ACCEPTED'
    table(packet,'REVIEW_DECISIONS.csv',rows)
    assert 'REVIEW_ACCEPTANCE_WITHOUT_EVIDENCE' in codes(packet)


def test_review_target_manifest_detects_payload_change(packet):
    with (packet/'RISK_COVERAGE.csv').open('a') as f:
        f.write('\n')
    assert 'REVIEW_SNAPSHOT_MISMATCH' in codes(packet)


def test_review_target_supports_explicit_git_lf_policy_across_windows_checkout(packet):
    name = 'RISK_COVERAGE.csv'
    raw = (packet/name).read_bytes()
    (packet/name).write_bytes(raw.replace(b'\n', b'\r\n'))
    manifest=json.loads((packet/'PACKET_MANIFEST.json').read_text())
    manifest['files'][name]={'sha256':sha(raw),'byte_policy':'GIT_BLOB_LF_TEXT'}
    write(packet,'PACKET_MANIFEST.json',manifest)
    retarget_requests(packet)
    assert not codes(packet)


def test_zero_model_budget_cannot_be_promoted_by_preparation(packet):
    write(packet, 'RUN_AUTHORIZATION.json', {'authorized_model_requests': 1, 'model_run_allowed': True})
    assert 'MODEL_RUN_NOT_AUTHORIZED' in codes(packet)


def test_step_readiness_flag_cannot_override_global_holds(packet):
    s = json.loads((packet/'STATUS.json').read_text())
    s['step789'] = {'integration_ready': True}
    write(packet, 'STATUS.json', s)
    assert 'UNAUTHORIZED_STATE_CHANGE' in codes(packet)


@pytest.mark.parametrize('name',['PACKET_MANIFEST.json','REVIEW_DECISIONS.csv','RUN_AUTHORIZATION.json'])
def test_final_packet_mandatory_files_cannot_be_deleted(packet,name):
    (packet/name).unlink()
    assert 'INVALID_DOCUMENT' in codes(packet)


@pytest.mark.parametrize('empty',[False,True])
def test_final_review_request_set_cannot_lose_rows(packet,empty):
    rr=read_table(packet,'REVIEW_DECISIONS.csv')
    table(packet,'REVIEW_DECISIONS.csv',[] if empty else rr[:1],list(rr[0]))
    assert 'REVIEW_REQUEST_SET_MISMATCH' in codes(packet)


@pytest.mark.parametrize('field,value',[('target_manifest_sha256','0'*64),('target_manifest_ref','OTHER.json'),('target_baseline_data_commit','f'*40)])
def test_pending_requests_need_same_exact_payload_target(packet,field,value):
    rr=read_table(packet,'REVIEW_DECISIONS.csv');rr[0][field]=value
    table(packet,'REVIEW_DECISIONS.csv',rr)
    assert 'REVIEW_TARGET_MISMATCH' in codes(packet)


@pytest.mark.parametrize('empty',[False,True])
def test_manifest_inventory_cannot_omit_payload(packet,empty):
    m=json.loads((packet/'PACKET_MANIFEST.json').read_text())
    if empty:m['files']={}
    else:m['files'].pop('EVALUATION_PLAN.md')
    write(packet,'PACKET_MANIFEST.json',m);retarget_requests(packet)
    assert 'MANIFEST_INVENTORY_MISMATCH' in codes(packet)


def test_undeclared_file_is_reported_by_name_without_reading_it(packet,monkeypatch):
    extra=packet/'unreviewed_payload.txt';extra.write_text('PRIVATE_SYNTHETIC_FIXTURE_ONLY',encoding='utf8')
    old=Path.read_bytes
    def guarded(path):
        assert path.resolve()!=extra.resolve(),'Undeclared content must not be opened'
        return old(path)
    monkeypatch.setattr(Path,'read_bytes',guarded)
    assert 'MANIFEST_INVENTORY_MISMATCH' in codes(packet)


@pytest.mark.parametrize('field',['requests_sent','new_human_reviews_received','authorized_model_requests','review_requests_prepared'])
def test_review_run_counts_cannot_launder_execution_or_signoff(packet,field):
    s=json.loads((packet/'STATUS.json').read_text());s['step789'][field]=1
    write(packet,'STATUS.json',s)
    assert 'PREPARATION_COUNT_MISMATCH' in codes(packet)


@pytest.mark.parametrize('field',['legal_acceptance','new_model_requests','old_test_suites_rerun'])
def test_current_authorization_flags_are_mandatory(packet,field):
    s=json.loads((packet/'STATUS.json').read_text());s.pop(field)
    write(packet,'STATUS.json',s)
    assert 'STATE_SCHEMA_MISMATCH' in codes(packet)


@pytest.mark.parametrize('value',[False,'0'])
def test_model_budget_requires_integer_zero_not_boolean_or_string(packet,value):
    write(packet,'RUN_AUTHORIZATION.json',{'authorized_model_requests':value,'model_run_allowed':False})
    assert 'MODEL_RUN_NOT_AUTHORIZED' in codes(packet)


@pytest.mark.parametrize('labels',['EMPLOYER_RIGHTS_OBLIGATIONS, JOB_INFO','NOT_A_CLAUSE_LABEL'])
def test_n1_review_rejects_invalid_clause_reference_tokens(packet,labels):
    n1_clause_fixture(packet, labels)
    assert 'CLAUSE_VOCABULARY_MISMATCH' in {x.code for x in checker.check_packet(packet)}


def n1_clause_fixture(packet, labels):
    policy=json.loads((packet/'CHECK_POLICY.json').read_text(encoding='utf8'))
    policy['clause_labels']=['OTHER','EMPLOYER_RIGHTS_OBLIGATIONS','JOB_INFO']
    write(packet,'CHECK_POLICY.json',policy)
    rows=read_table(packet,'RISK_COVERAGE.csv');rows[0]['clause_labels']=labels;table(packet,'RISK_COVERAGE.csv',rows)
    p=packet/'PACKET_MANIFEST.json';m=json.loads(p.read_text(encoding='utf8'))
    for name in ['CHECK_POLICY.json','RISK_COVERAGE.csv']:m['files'][name]=sha((packet/name).read_bytes())
    write(packet,'PACKET_MANIFEST.json',m);retarget_requests(packet)


def test_n1_review_accepts_semicolon_between_allowed_labels(packet):
    n1_clause_fixture(packet,'EMPLOYER_RIGHTS_OBLIGATIONS;JOB_INFO')
    assert not [x for x in checker.check_packet(packet) if x.severity=='ERROR']


def test_n1_review_rejects_stale_current_phase_target(packet):
    p=packet/'STATUS.json';status=json.loads(p.read_text(encoding='utf8'))
    status['step789']['review_target_manifest_sha256']='0'*64;write(packet,'STATUS.json',status)
    assert 'REVIEW_TARGET_MISMATCH' in {x.code for x in checker.check_packet(packet)}
