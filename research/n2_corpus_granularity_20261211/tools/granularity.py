"""Lossless, non-runtime structural preview of frozen public DRAFT records."""

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

PREFIX = 'research/n2_coverage_20261210/corpus_candidate/'
INPUT_FILES = {
    PREFIX + 'provisions.jsonl': '8757514bae2d8582b7500115a892cb4451c3acb98dda01ef8425a292e3af5c22',
    PREFIX + 'PROVENANCE.jsonl': '49c8a3420e451635192f692403df32d09b971ac9cddc9194b374cebdb3fc4abf',
    PREFIX + 'manifest.yaml': '88d59e8b922bcd27e933e4a17fee3eee41b39ff2dca6bd8baa450c7440998675',
}
PUBLISHED_INPUT_COMMIT = '8ff3087529231f901003e8a1b3c99d97594c4bc0'
POINT_ORDER = 'abcdđeghiklmnopqrstuvxy'
CLAUSE = re.compile(r'(?m)^(\d+)\. ')
POINT = re.compile(r'(?m)^([a-zđ])\) ')
LINE_JOIN = re.compile(r'[ \t]*\n[ \t]*')
HOLDS = {
    'HOLD_RUNTIME': 16,
    'ATVSLD': '2_HOLD_REPRODUCIBILITY_STOP',
    'BR011_BR015': 'CITATION_HOLD',
    'C5': 'INCOMPLETE_FIRST_ATTEMPT',
    'C6': 'OPEN',
    'X25': 'PENDING_INDEPENDENT_SIGNOFF',
    'ND293': 'EXCLUDED_FROM_RUNTIME',
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode('utf8')


def jsonlines(rows):
    return ''.join(json.dumps(row, ensure_ascii=False, sort_keys=True) + '\n' for row in rows).encode('utf8')


def normalize(text):
    """Display flattening only; no claim that a newline is a legal paragraph break."""
    edits = [{'start': m.start(), 'end': m.end(), 'replacement': ' '} for m in LINE_JOIN.finditer(text)]
    return LINE_JOIN.sub(' ', text), edits


def identifier(citation, version):
    return citation + '@' + sha(version.encode())[:12]


def _derive_one(row, prov):
    units, queue = [], []
    text = row['content']
    citation, version = row['citation_id'], row['version']
    expected_id = row['document_id'] + ':art' + row['article']
    if row['clause'] is not None:
        expected_id += ':cl' + row['clause']
    if row['point'] is not None:
        expected_id += ':pt' + row['point']
    if citation != expected_id or not text or prov.get('runtime_authorized') is not False:
        raise ValueError('invalid source addressing or authorization')
    if prov['content_sha256'] != sha(text.encode()):
        raise ValueError('source content/provenance mismatch')

    def pending(code, target=citation, detail='Structural/legal review required; not runtime data.'):
        queue.append({'source_citation': citation, 'source_version': version,
                      'citation_candidate': target, 'code': code, 'detail': detail,
                      'status': 'PENDING_REVIEW', 'runtime_authorized': False})

    def add(target, kind, start, end, clause=None, point=None, parent=None, context=None):
        raw = text[start:end]
        display, edits = normalize(raw)
        unit = {
            'unit_id': identifier(target, version), 'citation_candidate': target,
            'kind': kind, 'clause': clause, 'point': point,
            'parent_candidate': parent,
            'parent_unit_id': identifier(parent, version) if parent else None,
            'source_citation': citation, 'source_version': version,
            'source_content_sha256': prov['content_sha256'],
            'source_id': prov['source_id'], 'source_pdf_sha256': prov['source_sha256'],
            'source_official_url': prov['official_url'],
            'source_article_pdf_pages_1based': prov['pdf_pages_1based'],
            'pdf_subunit_page_verified': False,
            'raw_span': [start, end], 'raw_sha256': sha(raw.encode()),
            'offset_unit': 'UNICODE_CODE_POINTS_HALF_OPEN_IN_SOURCE_CONTENT',
            'display_text': display, 'display_sha256': sha(display.encode()),
            'normalization_edits': edits,
            'normalization_offset_origin': 'RELATIVE_TO_RAW_SPAN_START',
            'context_spans': context or [],
            'context_policy': 'REVIEW_WITH_ANCESTOR_INTRODUCTIONS_AND_FULL_SOURCE',
            'inherited_effectivity': {key: row.get(key) for key in ['effective_from', 'effective_to']},
            'status': 'PROVISIONAL_AI_ASSISTED', 'runtime_authorized': False,
            'retrieval_eligible': False, 'legal_acceptance': False, 'is_gold': False,
        }
        for key in ['effective_from_basis', 'effective_to_meaning', 'review_status']:
            unit['inherited_effectivity'][key] = prov.get(key, 'UNKNOWN_INHERITED')
        units.append(unit)

    add(citation, 'INHERITED_CLAUSE' if row['clause'] else 'ARTICLE', 0, len(text),
        clause=row['clause'], point=row['point'])
    pending('LEGAL_AND_EFFECTIVITY_REVIEW_PENDING', detail='Inherited evidence only; no new source/effectivity audit performed.')
    if '\n' in text:
        pending('DISPLAY_LINE_JOINS_NOT_PARAGRAPH_ADJUDICATION', detail='Only whitespace is flattened; raw offsets and full source remain authoritative for review.')
    if row['clause'] is not None:
        pending('MISSING_ARTICLE_CONTEXT', detail='Standalone inherited clause retained; no missing parent/article or sibling clause fabricated.')
        return units, queue
    lines = text.splitlines()
    if not lines or not re.fullmatch(r'Điều ' + re.escape(row['article']) + r'\..+', lines[0]):
        pending('ARTICLE_HEADING_MISMATCH')
        return units, queue
    if re.search(r'(?m)^[ \t]+(?:\d+[.)]|[a-zđ][.)])(?:[ \t]+|$)|^\d+\)(?:[ \t]+|$)|^[a-zđ]\.(?:[ \t]+|$)', text):
        pending('AMBIGUOUS_LAYOUT_MARKER', detail='Indented or noncanonical enumeration cannot be assigned statutory levels automatically.')
        return units, queue
    # Quoted, multiline enumerations may be quotations rather than statutory hierarchy.
    if (text.count('“') != text.count('”') or text.count('«') != text.count('»') or text.count(chr(34)) % 2
            or any('\n' in match.group() for match in re.finditer(r'“[^”]*”|«[^»]*»|"[^\"]*"', text))):
        pending('MULTILINE_QUOTATION_AMBIGUOUS')
        return units, queue
    clauses = list(CLAUSE.finditer(text))
    points = list(POINT.finditer(text))
    if not clauses:
        pending('ORPHAN_POINT' if points else 'UNNUMBERED_ARTICLE')
        return units, queue
    if [int(m[1]) for m in clauses] != list(range(1, len(clauses) + 1)):
        pending('AMBIGUOUS_CLAUSE_SEQUENCE')
        return units, queue
    if points and points[0].start() < clauses[0].start():
        pending('ORPHAN_POINT')
        return units, queue
    heading_context = [[0, clauses[0].start()]]
    for index, match in enumerate(clauses):
        start = match.start()
        end = clauses[index + 1].start() if index + 1 < len(clauses) else len(text)
        number = match[1]
        target = citation + ':cl' + number
        add(target, 'CLAUSE', start, end, clause=number, parent=citation, context=heading_context)
        children = [p for p in points if start <= p.start() < end]
        if not children:
            if re.search(r':\s*\n[\s\S]*;\s*\n', text[start:end]):
                pending('UNNUMBERED_LIST_REQUIRES_REVIEW', target,
                        'Colon-led multiline semicolon list has no point markers. Retain the clause; do not invent point letters.')
            continue
        labels = [m[1] for m in children]
        if (labels[0] != 'a' or len(set(labels)) != len(labels)
                or any(p not in POINT_ORDER for p in labels)
                or [POINT_ORDER.index(p) for p in labels] != list(range(len(labels)))):
            pending('AMBIGUOUS_POINT_SEQUENCE', target)
            continue
        context = heading_context + [[start, children[0].start()]]
        for child_index, child in enumerate(children):
            child_end = children[child_index + 1].start() if child_index + 1 < len(children) else end
            child_target = target + ':pt' + child[1]
            add(child_target, 'POINT', child.start(), child_end, clause=number,
                point=child[1], parent=target, context=context)
            raw = text[child.start():child_end]
            if re.search(r'[.;:][ \t]*\n[ \t]*(?=[A-ZĐÀ-Ỹ])|\n[ \t]*\n[ \t]*(?=\S)', raw):
                pending('UNNUMBERED_TAIL_REQUIRES_REVIEW', child_target,
                        'A subsequent unnumbered sentence/paragraph may belong to a broader scope. Span is a candidate, not adjudicated.')
    return units, queue


def derive(rows, provenance):
    if not rows:
        raise ValueError('empty source inventory')
    keyed = {(p['citation_id'], p['version']): p for p in provenance}
    keys = [(r['citation_id'], r['version']) for r in rows]
    if len(set(keys)) != len(keys) or len(keyed) != len(provenance) or set(keys) != set(keyed):
        raise ValueError('duplicate or unmatched versioned source')
    units, queue = [], []

    for row in rows:
        group, pending = _derive_one(row, keyed[row["citation_id"], row["version"]])
        units.extend(group)
        queue.extend(pending)
    if len({unit['unit_id'] for unit in units}) != len(units):
        raise ValueError('derived ID collision')
    return {'units': units, 'review_queue': queue,
            'stats': {'sources': len(rows), 'units_by_kind': dict(Counter(u['kind'] for u in units)),
                      'units': len(units), 'pending_records': len(queue),
                      'pending_by_code': dict(Counter(q['code'] for q in queue)),
                      'new_law_sources': 0, 'new_gold': 0, 'model_calls': 0,
                      'runtime_authorized_units': 0}}


def source_files(repo):
    raw = {}
    for name, digest in INPUT_FILES.items():
        content = (repo / name).read_bytes()
        if sha(content) != digest:
            raise ValueError('pinned input mismatch: ' + name)
        raw[name] = content
    rows = [json.loads(line) for line in raw[PREFIX + 'provisions.jsonl'].decode('utf8').splitlines()]
    prov = [json.loads(line) for line in raw[PREFIX + 'PROVENANCE.jsonl'].decode('utf8').splitlines()]
    if len(rows) != 49:
        raise ValueError('unexpected source inventory size')
    return rows, prov


def payload(repo):
    rows, prov = source_files(repo)
    result = derive(rows, prov)
    inputs = {'published_input_commit': PUBLISHED_INPUT_COMMIT, 'files_sha256': INPUT_FILES,
              'source_count': 49, 'scope': 'EXISTING_PUBLIC_DRAFT_ONLY_NO_PDF_REEXTRACTION'}
    outputs = {'units.jsonl': jsonlines(result['units']), 'review_queue.jsonl': jsonlines(result['review_queue'])}
    manifest = {'schema': 'N2_STRUCTURAL_PREVIEW_V1_NOT_RUNTIME_CORPUS',
                'status': 'PROVISIONAL_AI_ASSISTED', 'runtime_authorized': False,
                'legal_acceptance': False, 'retrieval_eligible': False,
                'holds': HOLDS, 'stats': result['stats'],
                'generator_sha256': sha(Path(__file__).read_bytes()),
                'inputs_sha256': sha(encoded(inputs)),
                'files_sha256': {name: sha(raw) for name, raw in outputs.items()}}
    outputs['manifest.json'] = encoded(manifest)
    return encoded(inputs), outputs, result['stats']


def write_outputs(repo, package):
    inputs, outputs, stats = payload(repo)
    target = package / 'generated'
    if target.exists() or (package / 'INPUTS.json').exists():
        raise FileExistsError('refuse to overwrite existing evidence')
    target.mkdir(parents=True)
    (package / 'INPUTS.json').write_bytes(inputs)
    for name, raw in outputs.items():
        (target / name).write_bytes(raw)
    return stats


def check(repo, package):
    errors = []
    stats = {}
    try:
        inputs, expected, stats = payload(repo)
        if (package / 'INPUTS.json').read_bytes() != inputs:
            errors.append('INPUT_DESCRIPTOR_MISMATCH')
        actual = {p.relative_to(package / 'generated').as_posix()
                  for p in (package / 'generated').rglob('*') if p.is_file()}
        if actual != set(expected):
            errors.append('GENERATED_INVENTORY_MISMATCH')
        for name, raw in expected.items():
            if (package / 'generated' / name).read_bytes() != raw:
                errors.append('RECONSTRUCTION_MISMATCH:' + name)
    except (OSError, ValueError, KeyError, TypeError) as error:
        errors.append(type(error).__name__ + ':' + str(error))
    return {'errors': errors, **stats, 'scope': 'LOCAL_STRUCTURAL_TECHNICAL_ONLY', 'holds': HOLDS,
            'verification_boundary': {
                'source_files': sorted(INPUT_FILES),
                'package_descriptors': ['INPUTS.json'],
                'generated_files': ['manifest.json', 'review_queue.jsonl', 'units.jsonl'],
                'uncovered_package_files': ['CHECK_RECEIPT.json', 'README.md', 'OTHER_FILES_OUTSIDE_GENERATED'],
                'generator_bytes_bound_by_generated_manifest': True,
            }}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Create once; default is readonly check.')
    args = parser.parse_args()
    package = Path(__file__).resolve().parents[1]
    repo = package.parents[1]
    result = write_outputs(repo, package) if args.write else check(repo, package)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(bool(result.get('errors')))


if __name__ == '__main__':
    raise SystemExit(main())
