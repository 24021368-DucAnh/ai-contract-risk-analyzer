"""Offline generation and exact verification. UTF-8 NFC, LF, offsets in code points."""
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import unicodedata

ROOT = Path(__file__).resolve().parent
KINDS = 'BASE POTENTIAL_RISK EXCEPTION MISSING_FACT EDGE CONFLICT'.split()
FAMILY = 'N2_SYN12_CONSERVATIVE_AUTHORING_ROOT'


def read(name):
    return (ROOT / name).read_text(encoding='utf-8').strip()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sections(profile, group):
    job, site, months, pay, hour, tasks, lead, tools, criterion, process, position = profile.split('|')
    start = int(hour)
    items = [
        ('Công việc và nơi làm việc', f'B đảm nhiệm vị trí {job.lower()} tại {site} [CS-{group}]. Nhiệm vụ chính là {tasks}. Người trực tiếp giao việc là {lead}. Khi cần làm tại cơ sở khác, hai bên ghi rõ địa điểm, thời gian, điều kiện đi lại và phần chi phí được thanh toán trước khi bắt đầu.'),
        ('Thời hạn', f'Hợp đồng có thời hạn {months} tháng từ ngày 01/01/2026 đến hết ngày ' + {'12':'31/12/2026', '18':'30/06/2027', '24':'31/12/2027'}[months] + '. Hai bên rà soát nhu cầu tiếp tục công việc trước khi hết hạn. Mọi đề nghị ký tiếp được chuyển trực tiếp cho bên kia để trao đổi về thời gian, nhiệm vụ và mức lương.'),
        ('Quy trình tại cơ sở', process),
        ('Lịch làm việc', f'B làm từ thứ Hai đến thứ Sáu, buổi sáng từ {hour} giờ đến {start+4} giờ, nghỉ một giờ rồi làm tiếp từ {start+5} giờ đến {start+9} giờ. Thứ Bảy và Chủ nhật là ngày nghỉ hằng tuần. A ghi nhận giờ thực tế phát sinh ngoài lịch riêng với giờ trong lịch và trao đổi với B trước khi bố trí làm thêm.'),
        ('Thu nhập', f'Lương theo công việc là {pay}.000.000 đồng mỗi tháng trước các khoản trích nộp. B nhận thêm khoản bổ sung cố định 500.000 đồng mỗi tháng làm đủ lịch. Khoản hoàn chi theo chứng từ được ghi riêng. Tiền làm thêm, nếu có, được thể hiện theo số giờ và loại ngày trên phiếu lương.'),
        ('Đối chiếu kết quả', f'Cuối tháng, {lead} cùng B chọn một số việc đã hoàn thành để kiểm tra {criterion}. Hai bên ghi cụ thể điểm cần chỉnh và thời gian kiểm tra lại. Nếu chưa thống nhất, B được gửi tài liệu bổ sung để bộ phận chuyên môn xem xét trước khi khóa báo cáo.'),
        ('Phương tiện làm việc', f'A bố trí {tools} tại {site}. B kiểm tra hiện trạng khi tiếp nhận, báo ngay phần hư hỏng và chuyển dụng cụ cần bảo dưỡng cho bộ phận phụ trách. A bố trí phương tiện thay thế hoặc điều chỉnh tiến độ trong lúc chờ sửa. Hai bên xác nhận việc hoàn trả bằng phiếu bàn giao.'),
        ('Nghỉ có kế hoạch', 'B đăng ký ngày nghỉ năm với người phụ trách để sắp xếp người tiếp nhận công việc. A trả lời bằng văn bản, cập nhật số ngày đã sử dụng và gửi lại lịch đã thống nhất. Trường hợp cần nghỉ đột xuất, B có thể báo trực tiếp cho đầu mối trực ca để cập nhật lịch và bổ sung giấy tờ sau.'),
        ('Hướng dẫn và nâng bậc', f'A bố trí một buổi hướng dẫn tại {site} trong giờ làm việc mỗi quý. B được thực hành với {tools} và đề xuất nội dung cần học thêm. Sáu tháng một lần, A xem xét kết quả công việc cùng kỹ năng mới để trao đổi với B về việc nâng bậc và ghi nhận mức lương nếu có điều chỉnh.'),
        ('Điều kiện làm việc', 'A hướng dẫn nhận biết sự cố tại nơi làm việc, công bố đầu mối tiếp nhận thông báo và bố trí người hỗ trợ khi có sự cố. B báo cho người phụ trách khi phát hiện điều kiện không an toàn. A tổ chức kiểm tra, khắc phục và thông báo kết quả cho những người làm cùng khu vực.'),
        ('Sổ theo dõi chế độ', 'A lập bảng theo dõi các chế độ bảo hiểm xã hội, y tế và thất nghiệp theo từng tháng. B cung cấp thông tin cần thiết để đối chiếu hồ sơ. Khi có chênh lệch về quá trình tham gia, hai bên cùng kiểm tra thông báo của cơ quan tiếp nhận và lưu phiếu đề nghị điều chỉnh.'),
        ('Sửa đổi và bàn giao', f'Đề nghị sửa đổi được lập thành văn bản để hai bên cùng xem xét. Khi kết thúc công việc, B bàn giao phần đang xử lý cho {lead}. A lập bảng kê tiền còn phải trả, xác nhận quá trình làm việc và hẹn ngày trả giấy tờ. Mỗi bên giữ một bản biên bản đối chiếu.'),
    ]
    if group != 'G5':
        items[4] = (items[4][0], items[4][1] + ' A chuyển lương vào tài khoản của B ngày 05 tháng sau và chịu phí chuyển.')
    items[0:2] = items[0:2][::1 if int(group[1:]) % 2 else -1]
    items.insert(int(position), None)
    return items


def generate():
    profiles = read('profiles.txt').splitlines()
    specs = read('scenarios.txt').split('\n\n')
    require(len(profiles) == len(specs) == 9, 'group count')
    outputs, rows, records = {}, [], []
    for i, (profile, spec) in enumerate(zip(profiles, specs)):
        group = f'G{i+4}'
        header, *cases = spec.splitlines()
        num, label, title, question, missing = header.split('|')
        require(num == '002 005 008 009 013 014 015 019 020'.split()[i], label)
        require(len(cases) == len(set(cases)) == 6, label)
        parts = sections(profile, group)
        for j, kind in enumerate(KINDS):
            doc = f'SYN54-{len(rows)+1:04}'
            text = (f'HỢP ĐỒNG LAO ĐỘNG\nVăn bản giả lập • PROVISIONAL / AI-assisted\n'
                    f'Ngày ký 01/01/2026 tại [CS-{group}]\n'
                    f'Bên A là [ĐƠN-VỊ-{group}], trụ sở [TRỤ-SỞ-{group}], do [ĐẠI-DIỆN-{group}] ký với tư cách giám đốc.\n'
                    f'Bên B là [LAO-ĐỘNG-{group}], đã thành niên, cư trú tại [NƠI-Ở-{group}]. Hai bên thỏa thuận như sau.\n')
            spans = []
            for k, section in enumerate(parts, 1):
                heading, body = section or (title, cases[j])
                text += f'\nĐiều {k}. {heading}\n'
                spans.append(dict(article=k, heading=heading, start=len(text), end=len(text)+len(body)))
                if section is None:
                    focus = spans[-1]
                text += body + '\n'
            text += ('\nHai bên đã đọc và ký hai bản có cùng nội dung, mỗi bên giữ một bản.\n'
                     f'Đại diện A [KÝ-A-{group}]                     Người lao động B [KÝ-B-{group}]\n')
            require(len(text) >= 4000 and unicodedata.is_normalized('NFC', text), doc)
            before, after = text[:focus['start']], text[focus['end']:]
            require(text[focus['start']:focus['end']] == cases[j], doc)
            if not j:
                base, parent, origin = (before, after), doc, focus
            require(base == (before, after), doc)
            path = f'generated/documents/{doc}.txt'
            outputs[path] = text.encode()
            row = dict(document_id=doc, template_group_id=group, variant_kind=kind, family_id=FAMILY,
                       codepoints=len(text), sha256=digest(outputs[path]), file=path, risk_label=label,
                       rule_id='N2COV-'+num, parent_id=parent if j else '')
            rows.append(row)
            records.append(dict(**row, articles=spans, focus=focus, base_focus=origin, quote=cases[j],
                                base_sha256=rows[6*i]['sha256'], review_question=question,
                                unknown_fact=missing if j==3 else None, split='UNASSIGNED_REVIEW_ONLY',
                                status='PROVISIONAL_AI_ASSISTED', review='STOP' if num=='009' else 'PENDING_HUMAN_LEGAL_REVIEW',
                                runtime_authorized=False, legal_acceptance=False, gold=False))
    require(len(set(outputs.values())) == 54, 'duplicate')
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    outputs['SAMPLE_INDEX.csv'] = buf.getvalue().encode()
    outputs['generated/review_intents.jsonl'] = ''.join(json.dumps(r, ensure_ascii=False)+'\n' for r in records).encode()
    hashes = {n:digest(read(n).encode()) for n in ('profiles.txt','scenarios.txt','build.py')}
    hashes.update({n:digest(b) for n,b in outputs.items()})
    outputs['generated/manifest.json'] = (json.dumps(hashes, indent=2, sort_keys=True)+'\n').encode()
    return outputs


if __name__ == '__main__':
    require(sys.argv[1:] in (['build'], ['check']), 'use build or check')
    expected = generate()
    if sys.argv[1] == 'build':
        require(not (ROOT/'generated').exists() and not (ROOT/'SAMPLE_INDEX.csv').exists(), 'existing batch')
        for name, data in expected.items():
            path = ROOT/name
            path.parent.mkdir(exist_ok=True, parents=True)
            with path.open('xb') as f:
                f.write(data)
    actual = {p.relative_to(ROOT).as_posix() for p in (ROOT/'generated').rglob('*') if p.is_file()}
    require(actual == set(expected)-{'SAMPLE_INDEX.csv'}, 'inventory')
    for name, data in expected.items():
        require((ROOT/name).read_bytes()==data, name)
    print('PASS 54 documents, 9 groups, 45 controlled variants, exact bytes and spans')
