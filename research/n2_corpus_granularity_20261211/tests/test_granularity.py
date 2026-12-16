import copy
import hashlib
import importlib.util
import json
import shutil
import sys
from pathlib import Path

import pytest

PACKAGE = Path(__file__).resolve().parents[1]
REPO = PACKAGE.parents[1]
spec = importlib.util.spec_from_file_location('n2_granularity', PACKAGE / 'tools/granularity.py')
g = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = g
spec.loader.exec_module(g)


def source(text, citation='BLLD2019:art20', clause=None):
    row = {'citation_id': citation, 'document_id': 'BLLD2019', 'document_name': 'Fixture only',
           'version': 'FIXTURE_DRAFT', 'article': '20', 'clause': clause, 'point': None,
           'parent_path': citation.split(':'), 'content': text,
           'effective_from': '2021-01-01', 'effective_to': None}
    prov = {'citation_id': citation, 'version': row['version'],
            'content_sha256': hashlib.sha256(text.encode()).hexdigest(),
            'source_id': 'L02', 'source_sha256': '0' * 64,
            'official_url': 'https://example.invalid/fixture', 'pdf_pages_1based': [2, 3],
            'effective_from_basis': 'UNVERIFIED_FIXTURE', 'effective_to_meaning': 'UNKNOWN',
            'review_status': 'PENDING_HUMAN_LEGAL_REVIEW', 'runtime_authorized': False}
    return row, prov


def run(text, **kwargs):
    row, prov = source(text, **kwargs)
    return g.derive([row], [prov])


def by_id(result, citation):
    return next(x for x in result['units'] if x['citation_candidate'] == citation)


def test_normalization_changes_only_whitespace_with_exact_audit():
    raw = 'Nội  dung\n  dòng hai.\nĐiều khác'
    display, edits = g.normalize(raw)
    rebuilt = raw
    for edit in reversed(edits):
        assert raw[edit['start']:edit['end']].isspace()
        rebuilt = rebuilt[:edit['start']] + edit['replacement'] + rebuilt[edit['end']:]
    assert display == rebuilt == 'Nội  dung dòng hai. Điều khác'


def test_hierarchy_preserves_point_qualification_context_and_unicode_offsets():
    text = 'Điều 20. Giả\n1. Chỉ khi đủ điều kiện:\na) Nội dung\nđiểm a;\nb) Nội dung b.\n2. Khác.'
    result = run(text)
    point = by_id(result, 'BLLD2019:art20:cl1:pta')
    assert point['parent_candidate'] == 'BLLD2019:art20:cl1'
    assert len(point['context_spans']) == 2
    assert 'Chỉ khi đủ điều kiện:' in ''.join(text[s:e] for s, e in point['context_spans'])
    start, end = point['raw_span']
    assert text[start:end] == 'a) Nội dung\nđiểm a;\n'
    assert point['display_text'] == 'a) Nội dung điểm a; '
    assert not point['pdf_subunit_page_verified']


def test_vietnamese_point_order_accepts_d_stroke_and_skips_f():
    text = 'Điều 20. Giả\n1. Các điểm:\n' + '\n'.join(f'{p}) Nội dung;' for p in ['a', 'b', 'c', 'd', 'đ', 'e', 'g'])
    result = run(text)
    assert by_id(result, 'BLLD2019:art20:cl1:ptđ')['point'] == 'đ'
    assert not any(x['code'] == 'AMBIGUOUS_POINT_SEQUENCE' for x in result['review_queue'])


def test_clause_one_and_ten_are_distinct_and_inline_numbers_do_not_split():
    text = 'Điều 20. Giả\n' + '\n'.join(f'{n}. Xem khoản 1. giả định.' for n in range(1, 11))
    result = run(text)
    assert by_id(result, 'BLLD2019:art20:cl1')['clause'] == '1'
    assert by_id(result, 'BLLD2019:art20:cl10')['clause'] == '10'
    assert len(result['units']) == 11


def test_unnumbered_article_is_retained_without_invented_clause():
    result = run('Điều 20. Giả\nNội dung không đánh số.\nĐoạn tiếp.')
    assert len(result['units']) == 1
    assert result['units'][0]['clause'] is None
    assert any(x['code'] == 'UNNUMBERED_ARTICLE' for x in result['review_queue'])


def test_inherited_clause_does_not_fabricate_article_parent():
    result = run('2. Nội dung giả.', citation='BLLD2019:art20:cl2', clause='2')
    assert len(result['units']) == 1
    assert result['units'][0]['parent_candidate'] is None
    assert any(x['code'] == 'MISSING_ARTICLE_CONTEXT' for x in result['review_queue'])


@pytest.mark.parametrize('text,code', [
    ('Điều 20. Giả\n1. Một\n3. Ba', 'AMBIGUOUS_CLAUSE_SEQUENCE'),
    ('Điều 20. Giả\na) Mồ côi.', 'ORPHAN_POINT'),
    ('Điều 20. Giả\n1. Intro\na) A;\na) Lặp.', 'AMBIGUOUS_POINT_SEQUENCE'),
])
def test_ambiguous_numbering_falls_back_without_guessed_children(text, code):
    result = run(text)
    assert any(x['code'] == code for x in result['review_queue'])
    assert not any(x['point'] for x in result['units'])
    if code != 'AMBIGUOUS_POINT_SEQUENCE':
        assert len(result['units']) == 1


def test_unnumbered_tail_after_point_is_explicitly_held():
    result = run('Điều 20. Giả\n1. Intro\na) Nội dung.\nQuy định chung không có số.')
    assert any(x['code'] == 'UNNUMBERED_TAIL_REQUIRES_REVIEW' for x in result['review_queue'])
    assert 'Quy định chung' in by_id(result, 'BLLD2019:art20:cl1:pta')['display_text']


@pytest.mark.parametrize('field,value', [('runtime_authorized', True), ('content_sha256', 'f' * 64)])
def test_source_provenance_drift_is_rejected(field, value):
    row, prov = source('Điều 20. Giả\n1. Nội dung.')
    prov[field] = value
    with pytest.raises(ValueError):
        g.derive([row], [prov])


def test_duplicate_versioned_source_is_rejected():
    row, prov = source('Điều 20. Giả')
    with pytest.raises(ValueError):
        g.derive([row, copy.deepcopy(row)], [prov, copy.deepcopy(prov)])


def test_every_unit_keeps_parent_source_and_ineligible_gates():
    row, prov = source('Điều 20. Giả\n1. Intro\na) Chi tiết.')
    result = g.derive([row], [prov])
    for unit in result['units']:
        start, end = unit['raw_span']
        assert unit['raw_sha256'] == hashlib.sha256(row['content'][start:end].encode()).hexdigest()
        assert unit['source_version'] == row['version']
        assert unit['source_article_pdf_pages_1based'] == [2, 3]
        assert unit['inherited_effectivity']['effective_from_basis'] == 'UNVERIFIED_FIXTURE'
        assert all(unit[x] is False for x in ['runtime_authorized', 'retrieval_eligible', 'legal_acceptance', 'is_gold'])


@pytest.fixture
def prepared(tmp_path):
    repo = tmp_path / 'repo'
    package = repo / 'research/n2_corpus_granularity_20261211'
    package.mkdir(parents=True)
    for relative in g.INPUT_FILES:
        dest = repo / relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(REPO / relative, dest)
    g.write_outputs(repo, package)
    return repo, package


def test_new_generated_package_reconstructs_exactly(prepared):
    repo, package = prepared
    result = g.check(repo, package)
    assert result['errors'] == []
    assert result['sources'] == 49


@pytest.mark.parametrize('mutation', ['text', 'offset', 'gate', 'context', 'extra_file'])
def test_readonly_checker_rejects_tampered_output(prepared, mutation):
    repo, package = prepared
    p = package / 'generated/units.jsonl'
    rows = [json.loads(line) for line in p.read_text(encoding='utf8').splitlines()]
    if mutation == 'extra_file':
        (package / 'generated/unlisted.json').write_text('{}', encoding='utf8')
    else:
        if mutation == 'text': rows[0]['display_text'] += 'altered'
        if mutation == 'offset': rows[0]['raw_span'][1] -= 1
        if mutation == 'gate': rows[0]['runtime_authorized'] = True
        if mutation == 'context': rows[0]['context_spans'] = [[0, 1]]
        p.write_text('\n'.join(json.dumps(x, ensure_ascii=False) for x in rows) + '\n', encoding='utf8')
    assert g.check(repo, package)['errors']


def test_pinned_source_change_is_rejected(prepared):
    repo, package = prepared
    with (repo / next(iter(g.INPUT_FILES))).open('ab') as stream:
        stream.write(b'\n')
    assert g.check(repo, package)['errors']


def test_generator_refuses_to_overwrite_existing_evidence(prepared):
    repo, package = prepared
    before = (package / 'generated/manifest.json').read_bytes()
    with pytest.raises(FileExistsError):
        g.write_outputs(repo, package)
    assert (package / 'generated/manifest.json').read_bytes() == before



def test_missing_intermediate_point_is_not_silently_valid():
    result = run('Điều 20. Giả\n1. Intro\na) A;\nc) Bị thiếu b.')
    assert any(x['code'] == 'AMBIGUOUS_POINT_SEQUENCE' for x in result['review_queue'])
    assert not any(x['point'] for x in result['units'])


@pytest.mark.parametrize('quoted', ['“Trích\n1. Không là khoản thật.”', '“Trích\n1. Chưa đóng dấu trích', '"Trích\n1. Chưa đóng dấu trích'])
def test_multiline_or_unclosed_quote_cannot_create_statutory_children(quoted):
    result = run('Điều 20. Giả\n' + quoted)
    assert len(result['units']) == 1
    assert any(x['code'] == 'MULTILINE_QUOTATION_AMBIGUOUS' for x in result['review_queue'])



def test_unnumbered_list_in_clause_gets_specific_queue_entry():
    result = run('Điều 20. Giả\n1. Một.\n2. Các trường hợp:\nTrường hợp A;\nTrường hợp B.')
    assert any(q['code'] == 'UNNUMBERED_LIST_REQUIRES_REVIEW' and q['citation_candidate'] == 'BLLD2019:art20:cl2' for q in result['review_queue'])
    assert not any(u['point'] for u in result['units'])


@pytest.mark.parametrize('text', [
    'Điều 20. Giả\n1. First\n 2. Second',
    'Điều 20. Giả\n1. Intro\na) First;\n b) Second.',
    'Điều 20. Giả\n1. First\n2) Second',
])
def test_ambiguous_layout_marker_cannot_silently_merge_numbered_items(text):
    result = run(text)
    assert len(result['units']) == 1
    assert any(q['code'] == 'AMBIGUOUS_LAYOUT_MARKER' for q in result['review_queue'])


def test_multiline_guillemet_quote_does_not_create_legal_clause():
    result = run('Điều 20. Giả\n«Quote\n1. Quoted item.»')
    assert len(result['units']) == 1
    assert any(q['code'] == 'MULTILINE_QUOTATION_AMBIGUOUS' for q in result['review_queue'])


@pytest.mark.parametrize('tail', ['a) Part.\n  Common tail.', 'a) Item\n\nGeneral rule.'])
def test_unindented_and_blank_line_tail_markers_are_held(tail):
    result = run('Điều 20. Giả\n1. Intro\n' + tail)
    assert any(q['code'] == 'UNNUMBERED_TAIL_REQUIRES_REVIEW' for q in result['review_queue'])


def test_checker_explicitly_reports_its_integrity_boundary(prepared):
    repo, package = prepared
    (package / 'CHECK_RECEIPT.json').write_text('{"fake_receipt": true}', encoding='utf8')
    (package / 'README.md').write_text('outside generated inventory', encoding='utf8')
    result = g.check(repo, package)
    assert result['errors'] == []
    assert result['verification_boundary']['uncovered_package_files'] == ['CHECK_RECEIPT.json', 'README.md', 'OTHER_FILES_OUTSIDE_GENERATED']
    assert result['verification_boundary']['generated_files'] == ['manifest.json', 'review_queue.jsonl', 'units.jsonl']


def test_real_article42_clause2_unnumbered_list_is_explicit():
    rows, prov = g.source_files(REPO)
    result = g.derive(rows, prov)
    assert any(q['code'] == 'UNNUMBERED_LIST_REQUIRES_REVIEW' and q['citation_candidate'] == 'BLLD2019:art42:cl2' for q in result['review_queue'])
