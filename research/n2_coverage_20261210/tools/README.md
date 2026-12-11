# Bộ kiểm gói nghiên cứu N2

`check_coverage_packet.py --root research/n2_coverage_20261210 --json` chỉ đọc gói này, không ghi file, không gọi network/model/production loader. Có thể thêm`--git-base 6aef6d8e67f514b2bcf758440519670bae005c8f` để đối chiếu tên file thay đổi ngoài gói, không đọc nội dung hợp đồng/Gold. Không quét archive, không mởT1/T2.

ERROR trả exit1; PENDING có thể cùngexit0 khi cấu trúc đúng nhưng còn thiếu nguồn/phê duyệt. `legal_acceptance=false` và`runtime_ready=false` luôn giữ. Thiếu nguồn M hoặc phần luật đã nêu gap không bị che bằngAPPROVED; pending không là lỗi luật đã được giải quyết. Checker xác minh metadata/hash/schema, không đọc hiểu giấy phép, xác thực người ký, kiểm nội dung luật hay kết luận legal completeness.

Chạy duy nhất test mới bằng môi trườngPython/pytest/PyYAML hiện có, không cài thêm: `python -B -m pytest -c research/n2_coverage_20261210/tests/pytest.ini --noconftest -o addopts='' -p no:cacheprovider -p no:asyncio -q research/n2_coverage_20261210/tests/test_coverage_packet.py`. Fixtures đều giả và nằmtmp; không copy bộ thật. Không thay bằng lệnh chạy toànsuite sảnphẩm.

CHECK_POLICY là cấu hình của đúng packet/phạm vi này, không là giấy phép hay chữ ký. Whole-article records giữ heading/body ở các dòng riêng theo định dạng trích đã chọn; chặn record chỉcó heading không chứng minh nhữngrecord cònlại đãđúngpháplý. Quyền chỉmetadata/protocol; không chấp nhận gánnhãn/Gitlink/runtime mới trongscope này. Schema tươnglai cóhumanannotation/source khác cầnđềxuất vàtest riêng, không tựnới guard đểpass.

Manifest review ghim payload gồm công cụ/tests/docs/data côngkhai; loại trừ trạngthái/log/receipt/decision bookkeeping đểtránh selfhash. Tấtcả phần loại trừ được liệt kê; checker vẫn kiểm cácHOLD, source permissions và decision-state riêng. Reviewer phải ghi chínhmanifestSHA đãxem; một receipt cũ không áp sangpayload mới.

Sau review: ba thành phần cuối bắt buộc làPACKET_MANIFEST, REVIEW_DECISIONS vàRUN_AUTHORIZATION. Request IDs phải đủ theopolicy (8ởgói này), cảPENDING cũngràng buộc targethash/ref/baseline. Inventory phải khớp policy, manifest và tên file thực trước khi đọc payload; chỉbỏqua cácpathbookkeeping cốđịnh và thưmục cache sinh bởi côngcụ đãnêu trongmanifest. Trạngthái hiệnhành bắtbuộc cóđúngkiểu; sốđếmchuẩnbị/chưagửi/chưanhậnreview/ngânsách0đượcđốichiếu, khôngmặcđịnhtrường thiếu làfalse.
