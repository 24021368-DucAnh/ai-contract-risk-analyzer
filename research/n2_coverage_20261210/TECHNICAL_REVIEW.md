# Review kỹ thuật của gói bước1–2

ReviewAI độc lập trêna175ead so vớiData34dea22:0Critical,3Important,2Minor; không là review/phê duyệt con người/pháp lý. Một lượt sửa của tác giả đã xử lý:

- Important: thêm ND2832026art43/44 vào selector và missing-selector, ghi rõ document đã có nhưng phần điều thiếu.
- Important: bổ sung thỏa ước lao động tập thể/nội quy/quy chế trong facts liên quan; mọi facts chưa thu thập ởbước1–2, thiếu thìUNKNOWN, không suyNO_RISK.
- Important: gắn v04 category support cho cả6nhãn; D2 có20DISCIPLINE và40DEPOSIT tuples theo aggregate đã lưu. Không chấm lại, không coi làcurrentGold hoặccaseBR011 đã phân xử; D2/family/role-pair được ghi rõ.
- Minor: nối Điều5 vào nhãn bảo vệ như research addition và giữ frozen hint nguyên; ghi rõC5 là0mixed_OTHER/20raw first-attempt items trênselectedsubset.
- Phát hiện riêng của tác giả: nguồnGit linkLF khác checkoutCRLF ở4file; đã ghi hashGitblob và hashcheckout riêng, nội dung khác biệt duy nhấtEOL.

Các check đích trước sửa phát hiện3vấn đềImportant; sau sửa đều đạt, nguồnGit hashes và2Minor cũng kiểm. Không dispatchlại reviewer; đây là kiểm sửa của tác giả, không gán lời reviewer cho revision chưa xem. Xem STRUCTURE_CHECK_RECEIPT.json. Không chạy lại test/model/scorer/audit cũ.

Các quyết định do xung đột môi trường/phạm vi đã ghi trong EXECUTION_LOG: tạo sparseworktree mới doGitD: không còn; không cài dependencies/chạy suite cũ cho hồ sơmetadata-only. Đổi lại không có bằng chứng runtime/model mới và không xác minh được local-only history của checkout cũ. MọiHOLD giữ nguyên.
