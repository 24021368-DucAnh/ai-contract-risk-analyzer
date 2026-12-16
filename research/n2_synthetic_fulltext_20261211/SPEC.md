# Batch 12 hợp đồng giả toàn văn — thiết kế đã được giao

Người dùng chấp thuận đợt 3 kịch bản × 4 bản, bộ tạo/kiểm biến thể và bù căn cứ thiếu, giữ PROVISIONAL/AI-assisted, HOLD, không model/push/merge/T1T2/Gold/RC02. Lựa chọn triển khai của tác giả: plaintext UTF-8 NFC/LF để có canonical text và offset chính xác; không xuất DOCX/PDF hợp đồng trong đợt này.

Ba cấu trúc: A điều chuyển/tiền lương; B nghỉ giữa ca; C cam kết đào tạo có phụ lục. Mỗi cấu trúc có bản gốc, potential-risk, exception và missing-fact. Review intent nằm sidecar, chưa là nhãn Gold. ID file opaque; nội dung không gắn POS/HN/đáp án, chỉ có nhãn giả lập/PROVISIONAL/AI-assisted giống nhau. Không claim blind evaluation vì toàn bộ đợt tự soạn đã được người phát triển nhìn thấy.

Mỗi bản ít nhất12mục hợp đồng có nội dung và4000codepoints; đây là định nghĩa hình thức của batch, không chứng nhận đủ/hợp pháp mọi điều khoản. Ba template groups gom một authoring family bảo thủ, UNASSIGNED_REVIEW_ONLY; chưa có chứng cứ độc lập với bộ cũ. Mọi bên/người/địa điểm dùng token giả, không tên/CCCD/địa chỉ/email/chữ ký thật.

Một body điều khoản/phụ lục là vùng thay đổi được phép cho mỗi nhóm. Các bản phái sinh giữ nguyên mọi ký tự ngoài vùng đó. Ghi hash bản gốc/biến thể, vùng trước/sau, boundaries từng mục và fact anchors; offsetsUnicodecodepoint0-based[start,end), không là annotation/evidence Gold. Biến thể có thể thay nhiều facts liên quan trong cùng khối; không suy đó là thử nghiệm nhân quả một biến độc lập.

Tái dùng nguồn đã có; chỉ bổ sung29cl3/4 vàND14563/64 từ PDF chính thức. Bản trang PDF dẫn xuất không giữ chữ ký số của toàn văn. Snapshot/hiệu lực và completeness sửa đổi còn pending; không sửa corpus49/default16/Dev191/reference192 hoặc nguồn bên trong gói PR36 đã chốt.

Gói mới là sibling research/n2_synthetic_fulltext_20261211; giữ nguyên toàn bộ research/n2_coverage_20261210 tại8b224be. Bộ kiểm cũ có scope khác nên không chạy lại. Không dùng/đổi status cũ thành trạng thái batch mới. Không thêm model call, không gán A/B/signoff pháp lý. Chưa push/merge/đăng ai.
