"""Read-only guard for this N2 public-source/synthetic preparation packet.

No network, model, production loader, contract archive or automatic promotion.
ERROR blocks structural acceptance; PENDING requires evidence/human decisions.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
import unicodedata
from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

import yaml

EXPECTED_HOLDS = {'HOLD_RUNTIME': 16, 'ATVSLD_HOLD_REPRODUCIBILITY': 2,
    'BR011_BR015_runtime_citation': 'HOLD', 'C5': 'INCOMPLETE_FIRST_ATTEMPT',
    'C6': 'OPEN', 'X25': 'PENDING_INDEPENDENT_SIGNOFF', 'ND293_runtime': 'EXCLUDED'}
PROVISION_FIELDS = {'citation_id', 'document_id', 'document_name', 'version', 'article', 'clause',
    'point', 'parent_path', 'content', 'effective_from', 'effective_to'}
BOOKKEEPING_EXCLUSIONS = {'PACKET_MANIFEST.json', 'STATUS.json', 'EXECUTION_LOG.md', 'REVIEW_DECISIONS.csv',
    'TECHNICAL_CHECK_RECEIPT.json', 'STEP789_TECHNICAL_REVIEW.md', 'STEP789_FIX_CHECK_RECEIPT.json'}


@dataclass(frozen=True)
class Finding:
    code: str
    file: str
    row_id: str
    severity: str
    message: str


class _Invalid(Exception):
    pass


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _matches_binding(raw: bytes, binding) -> bool:
    if isinstance(binding, str):
        return _sha(raw) == binding
    if not isinstance(binding, dict) or binding.get('byte_policy') not in {'GIT_BLOB_LF_TEXT', 'EXACT_BINARY'}:
        raise ValueError('invalid digest byte policy')
    if binding['byte_policy'] == 'GIT_BLOB_LF_TEXT':
        raw = raw.replace(b'\r\n', b'\n')
    return _sha(raw) == binding['sha256']


def _unique(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError('duplicate mapping key')
        obj[k] = v
    return obj


def _json(raw: str):
    return json.loads(raw, object_pairs_hook=_unique,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError('nonfinite JSON constant')))


class _Yaml(yaml.SafeLoader):
    pass


def _yaml_mapping(loader, node):
    return _unique([(loader.construct_object(k, deep=True), loader.construct_object(v, deep=True)) for k, v in node.value])


_Yaml.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _yaml_mapping)


class _Reader:
    def __init__(self, root: Path):
        self.root = root.resolve()
        self.findings: list[Finding] = []

    def add(self, code, file, row='', message='', severity='ERROR'):
        self.findings.append(Finding(code, file, str(row), severity, message))

    def path(self, ref: str) -> Path:
        if not isinstance(ref, str) or not ref:
            raise ValueError('missing packet reference')
        rel = ref.split('#', 1)[0]
        p = Path(rel)
        if p.is_absolute() or p.drive or '..' in p.parts or '://' in rel:
            self.add('UNSAFE_REFERENCE', rel, message='Reference must remain under packet root.')
            raise _Invalid()
        target = (self.root / p).resolve()
        if not target.is_relative_to(self.root):
            self.add('UNSAFE_REFERENCE', rel, message='Resolved path escapes packet root.')
            raise _Invalid()
        return target

    def raw(self, name):
        try:
            return self.path(name).read_bytes()
        except _Invalid:
            raise
        except (OSError, ValueError, TypeError):
            self.add('INVALID_DOCUMENT', str(name), message='Required packet file cannot be read safely.')
            raise _Invalid()

    def doc(self, name, required=()):
        try:
            obj = _json(self.raw(name).decode('utf8'))
            if not isinstance(obj, dict) or not set(required) <= obj.keys():
                raise ValueError('missing object fields')
            return obj
        except _Invalid:
            raise
        except (ValueError, TypeError, UnicodeError):
            self.add('INVALID_DOCUMENT', name, message='Invalid JSON object, duplicate keys or missing fields.')
            raise _Invalid()

    def lines(self, name, required=()):
        try:
            result = []
            for line in self.raw(name).decode('utf8').splitlines():
                if not line.strip():
                    continue
                obj = _json(line)
                if not isinstance(obj, dict) or not set(required) <= obj.keys():
                    raise ValueError('invalid row')
                result.append(obj)
            return result
        except _Invalid:
            raise
        except (ValueError, TypeError, UnicodeError):
            self.add('INVALID_DOCUMENT', name, message='Invalid JSONL or missing row fields.')
            raise _Invalid()

    def table(self, name, required=()):
        try:
            reader = csv.DictReader(io.StringIO(self.raw(name).decode('utf8')), strict=True)
            fields = reader.fieldnames
            if not fields or len(set(fields)) != len(fields) or not set(required) <= set(fields):
                raise ValueError('invalid columns')
            rows = list(reader)
            if any(None in r or any(v is None for v in r.values()) for r in rows):
                raise ValueError('wrong column count')
            return rows
        except _Invalid:
            raise
        except (ValueError, TypeError, UnicodeError, csv.Error):
            self.add('INVALID_DOCUMENT', name, message='Invalid CSV header, shape or required columns.')
            raise _Invalid()

    def keyed(self, rows, key, name):
        result = {}
        for row in rows:
            value = row.get(key)
            if not isinstance(value, str) or not value:
                self.add('INVALID_ID', name, message='Required ID is empty.')
                continue
            if value in result:
                self.add('DUPLICATE_ID', name, value, 'ID occurs more than once.')
            result[value] = row
        return result


def _true(value):
    return value is True or value == 'True' or value == 'true'


def _date(value):
    if not isinstance(value, str):
        raise ValueError('date must be ISO string')
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError('noncanonical date')
    return parsed


def check_packet(root: Path) -> list[Finding]:
    r = _Reader(Path(root))
    try:
        policy = r.doc('CHECK_POLICY.json', ['risk_labels', 'clause_labels', 'rule_files', 'source_files', 'protected_files', 'baseline_data_commit', 'review_request_ids', 'payload_files'])
        status = r.doc('STATUS.json', ['holds'])
        for key, expected in EXPECTED_HOLDS.items():
            if status['holds'].get(key) != expected:
                r.add('HOLD_CHANGED', 'STATUS.json', key, 'Historical gate must not be closed by technical checks.')
        bool_fields = ['legal_acceptance', 'runtime_changed', 'new_human_signatures', 'old_test_suites_rerun', 'T1_T2_opened', 'pushed', 'merged']
        int_fields = ['new_model_requests', 'D1_scorer_runs', 'D3_runs']
        for key in bool_fields + int_fields:
            kind = bool if key in bool_fields else int
            if key not in status or type(status[key]) is not kind:
                r.add('STATE_SCHEMA_MISMATCH', 'STATUS.json', key, 'Current authorization field is mandatory and must have exact boolean/integer type.')
            elif status[key] not in (False, 0):
                r.add('UNAUTHORIZED_STATE_CHANGE', 'STATUS.json', key, 'Outside preparation scope.')
        for step in ['step34', 'step56']:
            state = status.get(step, {})
            for key in ['integration_ready', 'legal_acceptance', 'runtime_authorized']:
                if state.get(key, False) not in (False, 0):
                    r.add('UNAUTHORIZED_STATE_CHANGE', 'STATUS.json', step + '.' + key, 'Phase readiness cannot override global HOLDs or authorization.')
        phase = status.get('step789')
        if not isinstance(phase, dict):
            r.add('STATE_SCHEMA_MISMATCH', 'STATUS.json', 'step789', 'Current phase fields are required.')
            phase = {}
        for key in ['runtime_authorized', 'integration_ready', 'legal_acceptance']:
            if key not in phase or type(phase[key]) is not bool:
                r.add('STATE_SCHEMA_MISMATCH', 'STATUS.json', 'step789.' + key, 'Mandatory current phase boolean is missing/invalid.')
            elif phase[key]:
                r.add('UNAUTHORIZED_STATE_CHANGE', 'STATUS.json', 'step789.' + key, 'Preparation does not grant legal/integration/runtime approval.')
        expected_requests = policy['review_request_ids']
        if not isinstance(expected_requests, list) or not expected_requests or len(set(expected_requests)) != len(expected_requests):
            raise ValueError('invalid expected review request inventory')
        counts = {'review_requests_prepared': len(expected_requests), 'requests_sent': 0, 'new_human_reviews_received': 0, 'authorized_model_requests': 0}
        for key, expected in counts.items():
            if type(phase.get(key)) is not int or phase[key] != expected:
                r.add('PREPARATION_COUNT_MISMATCH', 'STATUS.json', key, 'Prepared/unsent/unreviewed/zero-request counts must match this local-only packet.')
        run = r.doc('RUN_AUTHORIZATION.json', ['authorized_model_requests', 'model_run_allowed'])
        if type(run['authorized_model_requests']) is not int or run['authorized_model_requests'] != 0 or run['model_run_allowed'] is not False:
            r.add('MODEL_RUN_NOT_AUTHORIZED', 'RUN_AUTHORIZATION.json', message='Mandatory run authorization must contain integer0 and booleanfalse.')

        review_manifest = r.doc('PACKET_MANIFEST.json', ['files', 'excluded_bookkeeping', 'baseline_data_content_commit'])
        review_digest = _sha(r.raw('PACKET_MANIFEST.json'))
        if phase.get('review_target_manifest_sha256') != review_digest:
            r.add('REVIEW_TARGET_MISMATCH', 'STATUS.json', 'step789.review_target_manifest_sha256',
                'Current phase must bind the current manifest; earlier receipts remain historical.')
        declared = review_manifest['files']
        expected_payload = policy['payload_files']
        if not isinstance(declared, dict) or not isinstance(expected_payload, list):
            raise ValueError('invalid payload inventory type')
        actual_payload = {p.relative_to(r.root).as_posix() for p in r.root.rglob('*') if p.is_file()
            and not any(part in {'__pycache__', '.pytest_cache'} for part in p.relative_to(r.root).parts)} - BOOKKEEPING_EXCLUSIONS
        inventory_ok = (set(review_manifest['excluded_bookkeeping']) == BOOKKEEPING_EXCLUSIONS
            and bool(expected_payload) and len(set(expected_payload)) == len(expected_payload)
            and set(declared) == set(expected_payload) == actual_payload)
        if not inventory_ok:
            r.add('MANIFEST_INVENTORY_MISMATCH', 'PACKET_MANIFEST.json', message='Payload paths must exactly match frozen policy and on-disk names minus fixed bookkeeping exclusions; unlisted content was not read.')
            return r.findings
        if review_manifest['baseline_data_content_commit'] != policy['baseline_data_commit']:
            r.add('REVIEW_TARGET_MISMATCH', 'PACKET_MANIFEST.json', message='Manifest baseline differs from frozen policy.')
        # Inventory is checked before reading any declared payload content.
        for name, digest in declared.items():
            if not _matches_binding(r.raw(name), digest):
                r.add('REVIEW_SNAPSHOT_MISMATCH', 'PACKET_MANIFEST.json', name, 'Review payload changed after target snapshot.')
        for name, binding in policy['protected_files'].items():
            if not _matches_binding(r.raw(name), binding):
                r.add('PROTECTED_BASELINE_CHANGED', name, message='Previously sealed evidence changed.')

        decisions = r.table('REVIEW_DECISIONS.csv', ['request_id', 'decision_status', 'actual_reviewer_login', 'reviewed_commit', 'reviewed_manifest_sha256', 'evidence_url',
            'target_manifest_ref', 'target_manifest_sha256', 'target_baseline_data_commit', 'delivery_status'])
        keyed_decisions = r.keyed(decisions, 'request_id', 'REVIEW_DECISIONS.csv')
        if set(keyed_decisions) != set(expected_requests) or len(decisions) != len(expected_requests):
            r.add('REVIEW_REQUEST_SET_MISMATCH', 'REVIEW_DECISIONS.csv', message='Mandatory request IDs must match complete frozen inventory, not an empty/header-only ledger.')
        for decision in decisions:
            rid = decision['request_id']
            if (decision['target_manifest_ref'] != 'PACKET_MANIFEST.json' or decision['target_manifest_sha256'] != review_digest
                    or decision['target_baseline_data_commit'] != policy['baseline_data_commit']):
                r.add('REVIEW_TARGET_MISMATCH', 'REVIEW_DECISIONS.csv', rid, 'Every request, including PENDING, must bind this exact manifest and baseline.')
            if decision['delivery_status'] != 'NOT_SENT_LOCAL_ONLY':
                r.add('PREPARATION_COUNT_MISMATCH', 'REVIEW_DECISIONS.csv', rid, 'This local packet has no delivered requests.')
            if decision['decision_status'] not in {'PENDING', 'ACCEPTED', 'CHANGES_REQUESTED'}:
                r.add('INVALID_REVIEW_STATE', 'REVIEW_DECISIONS.csv', rid, 'Unknown review status.')
            if decision['decision_status'] != 'PENDING':
                r.add('PREPARATION_COUNT_MISMATCH', 'REVIEW_DECISIONS.csv', rid, 'No new human decision exists for this unpublished snapshot.')
                if not all(decision[k] for k in ['actual_reviewer_login', 'reviewed_commit', 'reviewed_manifest_sha256', 'evidence_url']):
                    r.add('REVIEW_ACCEPTANCE_WITHOUT_EVIDENCE', 'REVIEW_DECISIONS.csv', rid, 'No actual reviewer or exact target/evidence for nonpending decision.')
                elif decision['reviewed_manifest_sha256'] != review_digest:
                    r.add('REVIEW_TARGET_MISMATCH', 'REVIEW_DECISIONS.csv', rid, 'Review refers to different payload snapshot.')
                else:
                    r.add('HUMAN_REVIEW_PROOF_UNVERIFIED', 'REVIEW_DECISIONS.csv', rid, 'Metadata cannot authenticate legal/human authority.', 'PENDING')

        sources = r.keyed(r.table('LEGAL_SOURCES.csv', ['source_id', 'sha256', 'evidence_level', 'source_evidence_ref', 'source_evidence_sha256']), 'source_id', 'LEGAL_SOURCES.csv')
        for sid, source in sources.items():
            if _sha(r.raw(source['source_evidence_ref'])) != source['source_evidence_sha256']:
                r.add('SOURCE_EVIDENCE_HASH_MISMATCH', 'LEGAL_SOURCES.csv', sid, 'Research snapshot hash is not law-byte hash.')
            if source['evidence_level'] == 'M':
                r.add('METADATA_SOURCE_ONLY', 'LEGAL_SOURCES.csv', sid, 'Full-text/locator/applicability review pending.', 'PENDING')
            elif source['evidence_level'] == 'T':
                file = policy['source_files'].get(sid)
                if not source['sha256'] or not file or _sha(r.raw(file)) != source['sha256']:
                    r.add('SOURCE_HASH_MISMATCH', 'LEGAL_SOURCES.csv', sid, 'Full-text source bytes not bound.')
            else:
                r.add('INVALID_EVIDENCE_LEVEL', 'LEGAL_SOURCES.csv', sid, 'Expected M or T.')

        manifest_name = 'corpus_candidate/manifest.yaml'
        manifest = yaml.load(r.raw(manifest_name).decode('utf8'), Loader=_Yaml)
        if not isinstance(manifest, dict) or manifest.get('release_status') != 'DRAFT':
            r.add('UNAUTHORIZED_CORPUS_PROMOTION', manifest_name, message='Candidate must remain DRAFT.')
        if not isinstance(manifest, dict) or set(manifest.get('checksums', {})) != {'provisions.jsonl', 'edges.jsonl', 'label_map.yaml'}:
            r.add('INVALID_DOCUMENT', manifest_name, message='Candidate manifest/checksums incomplete.')
            return r.findings
        for name, digest in manifest['checksums'].items():
            if _sha(r.raw('corpus_candidate/' + name)) != digest:
                r.add('CHECKSUM_MISMATCH', manifest_name, name, 'Candidate bytes differ from manifest.')
        provisions = r.lines('corpus_candidate/provisions.jsonl', PROVISION_FIELDS)
        provenance = r.lines('corpus_candidate/PROVENANCE.jsonl', ['citation_id', 'version', 'content_sha256', 'source_id', 'source_sha256', 'article_locator'])
        by_key = {}
        for p in provenance:
            key = (p['citation_id'], p['version'])
            if key in by_key:
                r.add('DUPLICATE_ID', 'corpus_candidate/PROVENANCE.jsonl', str(key), 'Duplicate citation/version binding.')
            by_key[key] = p
            if not p['article_locator']:
                r.add('CITATION_LOCATOR_MISSING', 'corpus_candidate/PROVENANCE.jsonl', p['citation_id'], 'Need exact article/part locator or explicit gap outside candidate.')
            if not p['source_sha256']:
                r.add('CITATION_SOURCE_HASH_MISSING', 'corpus_candidate/PROVENANCE.jsonl', p['citation_id'], 'Content candidate must bind source bytes.')
        node_ids = set()
        intervals = defaultdict(list)
        seen = set()
        for p in provisions:
            cid = p['citation_id']
            key = (cid, p['version'])
            if key in seen:
                r.add('DUPLICATE_ID', 'corpus_candidate/provisions.jsonl', cid, 'Duplicate citation/version.')
            seen.add(key)
            node_ids.add(cid)
            expected = p['document_id'] + ':art' + str(p['article'])
            if p['clause'] is not None:
                expected += ':cl' + str(p['clause'])
            if p['point'] is not None:
                expected += ':pt' + str(p['point'])
            if set(p) != PROVISION_FIELDS or cid != expected or p['parent_path'] != cid.split(':'):
                r.add('INVALID_CITATION_SCHEMA', 'corpus_candidate/provisions.jsonl', cid, 'Noncanonical fields, ID or parent path.')
            content = p['content']
            if not isinstance(content, str) or not content.strip() or unicodedata.normalize('NFC', content) != content:
                r.add('INVALID_CONTENT', 'corpus_candidate/provisions.jsonl', cid, 'Need NFC substantive content.')
                continue
            # This packet's whole-article extraction preserves heading/body boundaries.
            if p['clause'] is None and content.lstrip().startswith('Điều ') and len(content.strip().splitlines()) < 2:
                r.add('HEADING_USED_AS_CONTENT', 'corpus_candidate/provisions.jsonl', cid, 'Whole-article record has only its heading line; body not established.')
            prov = by_key.get(key)
            if prov is None:
                r.add('CITATION_VERSION_MISMATCH', 'corpus_candidate/provisions.jsonl', cid, 'No exact citation/version provenance.')
            else:
                if _sha(content.encode('utf8')) != prov['content_sha256']:
                    r.add('CITATION_CONTENT_HASH_MISMATCH', 'corpus_candidate/provisions.jsonl', cid, 'Content differs from sidecar.')
                source = sources.get(prov['source_id'])
                if source is None or source['evidence_level'] != 'T' or source['sha256'] != prov['source_sha256']:
                    r.add('CITATION_SOURCE_HASH_MISMATCH', 'corpus_candidate/PROVENANCE.jsonl', cid, 'Citation requires a bound full-text source, not metadata hash.')
            try:
                start = _date(p['effective_from'])
                end = _date(p['effective_to']) if p['effective_to'] is not None else date.max
                if end < start:
                    raise ValueError('inverted interval')
                intervals[cid].append((start, end))
            except (TypeError, ValueError):
                r.add('INVALID_EFFECTIVE_INTERVAL', 'corpus_candidate/provisions.jsonl', cid, 'Invalid ISO/inclusive effective interval.')
        for cid, versions in intervals.items():
            versions.sort()
            if any(b[0] <= a[1] for a, b in zip(versions, versions[1:])):
                r.add('OVERLAPPING_EFFECTIVE_INTERVAL', 'corpus_candidate/provisions.jsonl', cid, 'Same citation versions overlap, inclusive end dates.')
        if not provisions:
            r.add('EMPTY_CORPUS', 'corpus_candidate/provisions.jsonl', message='Candidate cannot be empty.')
        if r.lines('corpus_candidate/edges.jsonl'):
            r.add('UNREVIEWED_GRAPH_EDGES', 'corpus_candidate/edges.jsonl', message='No new manual edges authorized in this source packet.')
        labels = yaml.load(r.raw('corpus_candidate/label_map.yaml').decode('utf8'), Loader=_Yaml)
        if not isinstance(labels, dict) or not labels or any(k not in policy['clause_labels'] or v != {} for k, v in labels.items()):
            r.add('UNREVIEWED_RETRIEVAL_WEIGHTS', 'corpus_candidate/label_map.yaml', message='Only canonical empty-weight placeholders in this packet.')

        matrix = r.keyed(r.table('RISK_COVERAGE.csv', ['rule_id', 'risk_label', 'priority', 'candidate_citation_selectors', 'allowed_role_basis', 'review_status', 'clause_labels']), 'rule_id', 'RISK_COVERAGE.csv')
        if {x['risk_label'] for x in matrix.values()} != set(policy['risk_labels']):
            r.add('RISK_VOCABULARY_MISMATCH', 'RISK_COVERAGE.csv', message='Risk vocabulary differs from frozen check policy.')
        for q in matrix.values():
            tokens = q['clause_labels'].split(';')
            if not tokens or any(token not in policy['clause_labels'] for token in tokens):
                r.add('CLAUSE_VOCABULARY_MISMATCH', 'RISK_COVERAGE.csv', q['rule_id'], 'Clause references must be semicolon-separated exact canonical labels.')
        traces = r.table('P0_CITATION_TRACE.csv', ['matrix_rule_id', 'selector', 'source_ids', 'new_candidate_citation_ids', 'new_candidate_source_sha256', 'new_candidate_article_locator', 'missing_evidence'])
        expected = {(q['rule_id'], s) for q in matrix.values() if q['priority'] == 'P0' for s in q['candidate_citation_selectors'].split(';') if s}
        trace_keys = [(x['matrix_rule_id'], x['selector']) for x in traces]
        if set(trace_keys) != expected or len(trace_keys) != len(set(trace_keys)):
            r.add('P0_TRACE_COVERAGE_MISMATCH', 'P0_CITATION_TRACE.csv', message='Every P0 selector needs one binding or explicit missing record.')
        for t in traces:
            if not t['new_candidate_citation_ids'] and not t['missing_evidence'].strip():
                r.add('UNTRACED_P0_EVIDENCE', 'P0_CITATION_TRACE.csv', t['matrix_rule_id'], 'Neither new content binding nor explicit evidence gap.')
            if t['new_candidate_citation_ids']:
                if not t['new_candidate_source_sha256'] or not t['new_candidate_article_locator'] or not set(t['new_candidate_citation_ids'].split(';')) <= node_ids:
                    r.add('INVALID_P0_BINDING', 'P0_CITATION_TRACE.csv', t['matrix_rule_id'], 'New citation IDs need locator and source hash.')
            if not set(filter(None, t['source_ids'].split(';'))) <= sources.keys():
                r.add('UNKNOWN_SOURCE', 'P0_CITATION_TRACE.csv', t['matrix_rule_id'], 'Unregistered source ID.')

        cases = r.keyed(r.lines('rules/SYNTHETIC_REVIEW_CASES.jsonl', ['case_id', 'rule_id', 'scenario', 'synthetic', 'gold_label', 'model_executed', 'case_kind']), 'case_id', 'rules/SYNTHETIC_REVIEW_CASES.jsonl')
        questions = {}
        for name in policy['rule_files']:
            for q in r.lines(name, ['rule_id', 'source_ids', 'citation_ids', 'required_facts', 'exceptions', 'review_status', 'legal_acceptance', 'runtime_authorized', 'matrix_rule_ids', 'risk_labels']):
                if q['rule_id'] in questions:
                    r.add('DUPLICATE_ID', name, q['rule_id'], 'Duplicate question ID.')
                questions[q['rule_id']] = q
                if not set(q['source_ids']) <= sources.keys():
                    r.add('UNKNOWN_SOURCE', name, q['rule_id'], 'Question references unregistered source.')
                if not set(q['citation_ids']) <= node_ids or not q['citation_ids']:
                    r.add('UNKNOWN_CITATION', name, q['rule_id'], 'Question content citations must exist in candidate.')
                if not q['required_facts'] or not q['exceptions'] or not set(q['matrix_rule_ids']) <= matrix.keys():
                    r.add('QUESTION_CONTEXT_MISSING', name, q['rule_id'], 'Need facts, exception conditions and matrix links.')
                if q['legal_acceptance'] or q['runtime_authorized'] or q['review_status'] != 'PENDING_HUMAN_LEGAL_REVIEW':
                    r.add('UNAUTHORIZED_RULE_PROMOTION', name, q['rule_id'], 'Technical checks do not approve rules.')
                refs = [q.get(k) for k in ['positive_case_ref', 'hard_negative_ref', 'missing_fact_ref']] + q.get('exception_case_refs', [])
                if any(ref not in cases or cases[ref]['rule_id'] != q['rule_id'] for ref in refs):
                    r.add('CASE_REFERENCE_MISMATCH', name, q['rule_id'], 'Question case refs must resolve to same rule.')
                for field, kind in [('positive_case_ref', 'SYNTHETIC_POTENTIAL_POSITIVE'), ('hard_negative_ref', 'SYNTHETIC_HARD_NEGATIVE'), ('missing_fact_ref', 'SYNTHETIC_MISSING_FACT')]:
                    ref = q.get(field)
                    if ref in cases and cases[ref]['case_kind'] != kind:
                        r.add('CASE_KIND_MISMATCH', name, q['rule_id'], 'Positive/hardnegative/missing-fact references cannot substitute for one another.')
                if not q.get('exception_case_refs') or any(ref in cases and cases[ref]['case_kind'] != 'SYNTHETIC_EXCEPTION' for ref in q.get('exception_case_refs', [])):
                    r.add('CASE_KIND_MISMATCH', name, q['rule_id'], 'Exception review needs its distinct intended case.')

        rights = r.doc('SOURCE_RIGHTS_EVIDENCE.json', ['receipt_id', 'allowed_use', 'source_binding'])
        docs = r.keyed(r.table('CONTRACT_SOURCE_REGISTER.csv', ['document_id', 'family_id', 'source_locator', 'source_sha256', 'permission_receipt', 'synthetic_or_real', 'gold_promotion_allowed', 'runtime_eligible']), 'document_id', 'CONTRACT_SOURCE_REGISTER.csv')
        for did, doc in docs.items():
            if not doc['permission_receipt']:
                r.add('RIGHTS_RECEIPT_MISSING', 'CONTRACT_SOURCE_REGISTER.csv', did, 'Source cannot be used without explicit scoped receipt.')
            elif doc['permission_receipt'] != 'SOURCE_RIGHTS_EVIDENCE.json#' + rights['receipt_id']:
                r.add('RIGHTS_RECEIPT_MISMATCH', 'CONTRACT_SOURCE_REGISTER.csv', did, 'Receipt ID/path does not match.')
            if doc['synthetic_or_real'] != 'SYNTHETIC' or _true(doc['gold_promotion_allowed']) or _true(doc['runtime_eligible']):
                r.add('SOURCE_USE_OUTSIDE_SCOPE', 'CONTRACT_SOURCE_REGISTER.csv', did, 'Only local synthetic metadata/protocol preparation permitted.')
            if _sha(r.raw(doc['source_locator'])) != doc['source_sha256']:
                r.add('SOURCE_COLLECTION_HASH_MISMATCH', 'CONTRACT_SOURCE_REGISTER.csv', did, 'Collection bytes changed.')
            binding = rights['source_binding']
            if binding.get('document_id') != did or binding.get('sha256') != doc['source_sha256'] or binding.get('source_path') != doc['source_locator']:
                r.add('RIGHTS_SOURCE_BINDING_MISMATCH', 'SOURCE_RIGHTS_EVIDENCE.json', did, 'Permission scope must bind exact source.')
        if set(rights['allowed_use']) != {'LOCAL_PROTOCOL_REVIEW', 'LOCAL_CANDIDATE_INDEX_METADATA'} or rights.get('human_legal_acceptance'):
            r.add('RIGHTS_SCOPE_CHANGED', 'SOURCE_RIGHTS_EVIDENCE.json', message='Local request cannot become legal/source/model approval.')
        families = r.keyed(r.table('FAMILY_REGISTRY.csv', ['family_id', 'proposed_split', 'overlap_with_closed_sets', 'non_overlap_approval_ref']), 'family_id', 'FAMILY_REGISTRY.csv')
        index = r.keyed(r.table('GOLD_CANDIDATE_INDEX.csv', ['case_id', 'document_id', 'family_id', 'rule_id', 'source_hash', 'source_record_sha256', 'canonical_text_sha256', 'role', 'basis', 'label', 'evidence_offsets', 'confirmed_citation_ids', 'split', 'gold_eligible', 'human_reviews_completed']), 'case_id', 'GOLD_CANDIDATE_INDEX.csv')
        splits = defaultdict(set)
        if set(index) != set(cases):
            r.add('CASE_INDEX_COVERAGE_MISMATCH', 'GOLD_CANDIDATE_INDEX.csv', message='Index must contain exactly inherited vignette IDs.')
        for cid, item in index.items():
            splits[item['family_id']].add(item['split'])
            if item['split'] != policy.get('unassigned_split', 'UNASSIGNED_REVIEW_ONLY'):
                r.add('SPLIT_ASSIGNMENT_NOT_AUTHORIZED', 'GOLD_CANDIDATE_INDEX.csv', cid, 'No new data split assigned.')
            doc = docs.get(item['document_id'])
            if doc is None or item['family_id'] != doc['family_id'] or item['family_id'] not in families:
                r.add('FAMILY_SOURCE_MISMATCH', 'GOLD_CANDIDATE_INDEX.csv', cid, 'Case must inherit registered document/root family.')
            if doc and item['source_hash'] != doc['source_sha256']:
                r.add('SOURCE_COLLECTION_HASH_MISMATCH', 'GOLD_CANDIDATE_INDEX.csv', cid, 'Index source hash mismatch.')
            if doc:
                expected_locator = doc['source_locator'] + '#case_id=' + cid
                if item.get('source_record_locator') != expected_locator or item.get('canonical_text_locator') != expected_locator + '/scenario':
                    r.add('CANONICAL_TEXT_LOCATOR_MISMATCH', 'GOLD_CANDIDATE_INDEX.csv', cid, 'Record/text locator must identify this case in the bound source collection.')
            case = cases.get(cid)
            if case:
                digest = _sha(json.dumps(case, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf8'))
                if item['source_record_sha256'] != digest:
                    r.add('CASE_RECORD_HASH_MISMATCH', 'GOLD_CANDIDATE_INDEX.csv', cid, 'Canonical JSON record differs.')
                if item['canonical_text_sha256'] != _sha(case['scenario'].encode('utf8')):
                    r.add('CANONICAL_TEXT_HASH_MISMATCH', 'GOLD_CANDIDATE_INDEX.csv', cid, 'Hash must identify exact decoded scenario, not whole JSON/file.')
                if case['gold_label'] is not None or case['model_executed'] or not case['synthetic']:
                    r.add('VIGNETTE_PROMOTED', 'rules/SYNTHETIC_REVIEW_CASES.jsonl', cid, 'Inherited vignette is not accepted Gold.')
            if _true(item['gold_eligible']) and item['human_reviews_completed'] == '0':
                r.add('PROMOTION_WITHOUT_HUMAN_REVIEW', 'GOLD_CANDIDATE_INDEX.csv', cid, 'No human decisions/signoff exist.')
            if _true(item['gold_eligible']) or any(item[k] for k in ['role', 'basis', 'label']) or _json(item['evidence_offsets']) != [] or _json(item['confirmed_citation_ids']) != []:
                r.add('ANNOTATION_OUTSIDE_SCOPE', 'GOLD_CANDIDATE_INDEX.csv', cid, 'Keep provisional labels/spans/citations unassigned.')
        for fid, ss in splits.items():
            if len(ss) > 1:
                r.add('FAMILY_SPLIT_LEAK', 'GOLD_CANDIDATE_INDEX.csv', fid, 'Same family occurs in multiple splits.')
        if r.table('ANNOTATOR_DECISIONS.csv', ['decision_id', 'annotator_id', 'decision_status']):
            r.add('UNEXPECTED_HUMAN_DECISIONS', 'ANNOTATOR_DECISIONS.csv', message='No annotation decisions authorized or performed in this packet.')
        if r.table('ANNOTATION_TASKS.csv', ['annotation_task_id', 'assignment_status']):
            r.add('UNEXPECTED_ASSIGNMENTS', 'ANNOTATION_TASKS.csv', message='No task assignment made in this scope.')
        r.add('HUMAN_REVIEW_PENDING', 'STATUS.json', message='Legal review, actual rights/annotation, common pin and acceptance remain pending.', severity='PENDING')
        r.add('QUALITY_NOT_EVALUATED', 'ANNOTATION_SUPPORT.csv', message='Counts are review intentions; no new Gold/model/independence estimate.', severity='PENDING')
    except _Invalid:
        pass
    except (ValueError, TypeError, KeyError, AttributeError, OSError, yaml.YAMLError, UnicodeError):
        r.add('INVALID_DOCUMENT', 'packet', message='Invalid field types, YAML/JSON or missing required schema fields.')
    return r.findings


def check_git_scope(root: Path, base: str) -> list[Finding]:
    """Read changed filenames only; never read contract/Gold contents."""
    if not re.fullmatch(r'[0-9a-f]{40}', base):
        return [Finding('INVALID_GIT_BASE', 'git', '', 'ERROR', 'Expected immutable 40-character commit SHA.')]
    try:
        repo = Path(subprocess.check_output(['git', '-C', str(root), 'rev-parse', '--show-toplevel'], stderr=subprocess.DEVNULL).decode().strip()).resolve()
        prefix = root.resolve().relative_to(repo).as_posix() + '/'
        tracked = subprocess.check_output(['git', '-C', str(repo), 'diff', '--name-only', '--no-renames', base, '--'], stderr=subprocess.DEVNULL).decode().splitlines()
        untracked = subprocess.check_output(['git', '-C', str(repo), 'ls-files', '--others', '--exclude-standard'], stderr=subprocess.DEVNULL).decode().splitlines()
        return [Finding('CHANGE_OUTSIDE_PACKET', 'git', p, 'ERROR', 'Changed path is outside authorized research packet.') for p in tracked + untracked if not p.startswith(prefix)]
    except (OSError, ValueError, subprocess.CalledProcessError):
        return [Finding('GIT_SCOPE_UNVERIFIED', 'git', '', 'ERROR', 'Cannot verify immutable Git scope; no file content outside packet was read.')]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--git-base', help='Optional read-only changed-filename check against immutable commit.')
    parser.add_argument('--json', action='store_true', help='Emit findings JSON to stdout; never write packet files.')
    args = parser.parse_args()
    findings = check_packet(args.root)
    if args.git_base:
        findings += check_git_scope(args.root, args.git_base)
    result = {'scope': 'STRUCTURE_AND_PROVENANCE_ONLY', 'errors': sum(f.severity == 'ERROR' for f in findings),
        'pending': sum(f.severity == 'PENDING' for f in findings), 'legal_acceptance': False,
        'runtime_ready': False, 'findings': [asdict(f) for f in findings]}
    print(json.dumps(result, ensure_ascii=True, indent=2) if args.json else f"errors={result['errors']} pending={result['pending']}; legal_acceptance=false runtime_ready=false")
    return 1 if result['errors'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
