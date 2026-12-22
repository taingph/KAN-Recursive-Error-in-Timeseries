# Bàn giao cho phiên viết luận văn (19/12/2026)

Thực nghiệm **đã đóng băng** (code: git `3e19eb4`; đóng GĐ6: `fb8bf49`). Phiên viết **không** chạy thêm thực nghiệm. Nếu thấy thiếu số, chỉ đọc lại từ `results/main` bằng các script có sẵn.

## Nguồn
| Cần gì | Ở đâu |
|---|---|
| Khung 9 chương và ánh xạ RQ → chương | `docs/phase6_plan_risks.md` mục 5 |
| Bảng số chính (độ chính xác, RQ1–3, xác nhận theo fold, độ nhạy, đơn vị gốc) | `docs/results_tables.md` |
| Ablation A1–A6, A8 (seed 0–4) | `docs/phase6_plan_risks.md` mục 8, "Lô 4" |
| Hình | `results/figures/f1_rmse_theo_h.png`, `f2_phan_ra_theo_h.png`, `f3_S_h.png` |
| Chương 2 (tổng quan) | `docs/phase2_literature_review.md` |
| Chương 3 (dữ liệu) | `docs/phase3_data.md` |
| Chương 4 (phương pháp) | `docs/phase4_method.md`, `docs/phase5_experiment_design.md`, phase6 mục 1–2 (phần cứng, vmap) |
| Bối cảnh, RQ, phạm vi | `docs/phase1_problem_definition.md` |
| Nhật ký quyết định | `docs/phase6_plan_risks.md` mục 6–8 |
| Tái tạo số liệu | `pilots/p6_final.ps1`, `p6_foldsplit.ps1`, `p6_flags.ps1`, `p6_decomp.py`, `p6_figs.py`, `p6_units.py` |

## Kết luận đã chốt (viết đúng như sau)
1. **RQ1:** KAN đệ quy sai thêm chủ yếu qua **lan truyền** (độ lợi Jacobian lớn; S_h tăng theo h) và qua **phương sai giữa seed** (EV khoảng 1/3 MSE). Sai số 1 bước chỉ lớn hơn MLP khoảng 14%. Độ cong (phần chẵn) dưới 2% MSE. Rời miền dữ liệu chỉ rõ ở Chebyshev.
2. **RQ2 (nhánh B):** dùng nguyên văn câu đóng góp ở phase6 mục 8 ("QUYẾT ĐỊNH … nhánh B").
   - C3, C5b vững qua cả tách nhóm fold lẫn đổi trọng số biến. C5 vững qua tách fold nhưng **mất ý nghĩa khi dùng loss tương đối theo biến** (`results_tables.md` mục 8); phải nói rõ.
   - C4 có ý nghĩa theo thước đo đăng ký trước, nhưng phụ thuộc cách gán trọng số biến; phạt kém L2 ở ba biến trạm sông.
   - C6: viết "ngang hoặc hơn ensemble 5 KAN gốc, với chi phí bằng 1/5", **không** viết "tốt hơn".
   - Phạt kém Ridge (E3). Phạt đệ quy ngang phạt MIMO (E4).
3. **Cơ chế của phạt độ cong:** giảm độ lợi (S_h) và EV, **không** phải giảm số hạng bậc hai. Cách diễn giải này **thay** lý do "phạt độ cong vì kênh 3" của GĐ4–5. Chương 6 phải nói rõ sự thay đổi.
4. **RQ3:** MCS luôn loại các KAN đệ quy chưa regularize và KAN + rollout loss (ở h1–30); KAN + phạt luôn nằm trong tập. Tập rộng (Ridge, MLP, GRU, VAR, KAN + phạt). Mô hình đứng đầu phụ thuộc thước đo.
5. **Không viết:**
   - "KAN + phạt tốt hơn MLP": thứ hạng phụ thuộc thước đo.
   - "lợi ích đến từ hình dạng chứ không phải độ lớn": không được khẳng định.
   - Bất cứ điều gì về ý tưởng đã loại bỏ ở GĐ1 ("KAN-Rectify", xem cuối `phase1_problem_definition.md`).

## Viết thận trọng
- **Phản thực tế chéo:** chỉ khẳng định chiều (đổi Jacobian ảnh hưởng mạnh hơn đổi ε). Tương tác lớn, không phân bổ cộng tính được. Giả thuyết về dừng sớm theo rollout val chưa được kiểm.
- **γ_h:** đã thay bằng S_h. Chỉ cần một câu giải thích lý do (phép dịch cửa sổ chi phối tích Jacobian).
- **Ablation A1–A8:** gộp vào một bảng độ vững ở chương 7. A3 trộn hai hiệu ứng (đổi chế độ đo và ít dữ liệu).
- **Kiểm định:** chi tiết cài DM–HLN (Bartlett, gộp fold như độc lập, z) mô tả đúng như code ở `pilots/p5_pilot.py:117` và `pilots/p6_report.py:45`. Không trích dẫn bài chưa đọc. Chỉ đọc Diebold (2015, JBES) trước khi viết chương 4.
- **Giới hạn** (chương 8):
  - Một bộ dữ liệu.
  - Dùng MIMO thay cho Direct thật.
  - Đã nhìn 3 fold ở GĐ4 (đã kiểm: không gây lạc quan).
  - Mốc đổi chế độ đo năm 2019.
  - Không có mô hình học sâu hiện đại (N-BEATS, PatchTST, …). Lý do: trọng tâm là cơ chế của KAN đệ quy, không phải tìm mô hình tốt nhất.
- **Ý nghĩa thực tế:** ở h14 các mô hình chỉ hơn Persistence 1–20%. Với pH thì không hơn.

## Còn thiếu và cần hỏi người dùng
- Đơn vị đo của 13 biến: **không cần** (quyết định 22/12/2026), vì dữ liệu chỉ dùng để kiểm chứng đề tài. Sai số đơn vị gốc ghi là "đơn vị của bộ dữ liệu".
- Định dạng luận văn: mẫu của trường, LaTeX hay Word, ngôn ngữ.
- Hình bổ sung nếu cần (ví dụ biểu đồ hiệu ứng C3–C6). Vẽ bằng dữ liệu `results/main/*.csv` và `report_*.txt`, không chạy lại thực nghiệm.
