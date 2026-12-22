# Giai đoạn 5 — Thiết kế thực nghiệm

> **Ghi chú khi viết luận văn (22/12/2026).** Tài liệu này là bản ghi quyết định tại thời điểm chốt. Khi mâu thuẫn: `results_tables.md` và `handover_writing.md` được ưu tiên.
> - Thiết kế vẫn hiệu lực. Bổ sung sau đó: seed 5–9 cho KAN-bspline và MLP (lô 6); S_h thay γ_h; khám phá xL2; mã chính là `src/experiment.py`.
> - Mục 7.1 giả định bảng RMSE và kiểm định MSE cho cùng thứ hạng: **không còn đúng** (phase6 mục 8, cờ 2).
> - Mục 7.5 (TOST) đã bỏ. Số pilot ở mục 2–4, 7.7 (1 seed) không dùng làm kết quả.

**Trạng thái:** **ĐÃ CHỐT (18/12/2026).** Quyết định ở mục 12; danh sách lần chạy ở mục 9. Giai đoạn tiếp theo: GĐ6 — Kế hoạch và rủi ro.

**Mã (GĐ5):**
- `pilots/p5_pilot.py`: pilot khả thi. `C` chạy baseline tất định trên 6 fold; `T` huấn luyện mỗi phương pháp một lần trên một fold để đo thời gian và lưu loss theo gốc (cho DM). Có vòng huấn luyện chung `fit`, rollout loss / scheduled sampling (`k_step`), DaD (`dad`), GRU (`GRUNet`), kiểm định DM–HLN (`dm_hln`).
- `pilots/p5_report.py`: tổng hợp thời gian, RMSE, DM theo fold và gộp fold.
- `src/kan_family.py`: thêm basis `bspline_tanh` (B-spline trên tanh(x), nhánh kiểm soát cho Chebyshev); self-check có kiểm tra mới.
- `pilots/p4_pilot.py`: `fit_ridge` nhận lưới λ (`lams`), mặc định giữ nguyên; `make` nhận `KAN-bspline_tanh`.
- Kết quả: `pilots/results/p5C.csv`, `p5T_<fold>.csv`, `p5T_loss_<fold>.npz`, log `log_p5*.txt`.

**Quy ước:** như GĐ4. RMSE theo std train của giá trị gốc, chỉ trên ô quan sát, trung bình 13 biến. Phân rã tính trên thang Z.

---

## Tóm tắt (đã chốt)

| # | Hạng mục | Đề xuất | Bằng chứng |
|---|---|---|---|
| 1 | Baseline | Persistence, Persistence + lịch, seasonal-naive triều (p = 15), VAR(p) OLS, Ridge, MLP (+ weight decay), GRU. **Bỏ** seasonal-naive năm (p = 365) và LSTM | Pilot C (mục 2.2), pilot T (mục 2.3) |
| 2 | Họ KAN | B-spline, RBF, Chebyshev, **B-spline-tanh** (kiểm soát) | GĐ4 mục 2; pilot T |
| 3 | Chiến lược | Đệ quy (chính); MIMO làm mốc "Direct" cho mọi mạng; Ridge MIMO ≡ Direct | Mục 2.4 |
| 4 | Đối chứng RQ2 | L2 (qua weight decay, chọn theo val), L1.5 (LipKAN), trung bình seed; MLP + weight decay cho công bằng | Pilot T: L2 (wd 1e-2) tốt hơn phạt độ cong ở 2/3 fold, TB 0,904 so với 0,894 (mục 3) |
| 5 | Nhóm so sánh RQ2 | Rollout loss K = 14 vào thực nghiệm chính (có phân rã); bỏ scheduled sampling, DaD, thêm nhiễu; dropout theo cạnh thêm làm đối chứng | Pilot T, N (mục 4) |
| 6 | Giao thức | 6 fold, val 12 tháng, purge 30, chọn mọi siêu tham số theo MSE rollout 30 bước trên val, không refit train + val, **5 seed** (thêm seed sau nếu cần; Q1 đã chốt) | Mục 5 |
| 7 | Metric | Đường RMSE h = 1…30; mốc chính **h14 và TB h1–30** (đồng chính); phần vượt so với MIMO; thước đo 5 kênh | Mục 6 |
| 8 | Kiểm định | DM–HLN trên loss theo gốc (TB seed), gộp 6 fold; bootstrap hai tầng (seed × khối gốc) cho khoảng tin cậy; Holm cho 5 giả thuyết RQ2 × 2 chân trời; **không dùng TOST** (Q2 đã chốt): so với Ridge và MIMO chỉ báo cáo chênh lệch kèm khoảng tin cậy; RQ1 trình bày như ước lượng có khoảng tin cậy; MCS cho bảng RQ3 | Mục 7; pilot: DM phát hiện được hiệu ≈ 2,7% RMSE so với Ridge, nhưng gần như không có độ mạnh giữa các mô hình phương sai cao khi chỉ 1 seed |
| 9 | Ablation | Lịch, L = 7, mốc đo 04/2019, lưới λ, G, chế độ huấn luyện mini-batch, bỏ DO, block bootstrap kênh 4 | Mục 8 |
| 10 | Ngân sách | ≈ 1230 lần huấn luyện, ≈ 22 giờ máy (3 tiến trình song song), 4 lô | Mục 9 |

**Quyết định GĐ4 được mở lại (có bằng chứng):**
- GĐ4 mục 7 xếp "L2 thuần" là *tùy chọn*, và mục 6.8 kết luận "lợi ích đến từ ép φ tuyến tính, không phải thu nhỏ hệ số" dựa trên đối chứng L1.5. Pilot T cho thấy L2 thường (weight decay 1e-2) đạt gần như cùng mức với phạt độ cong và thắng ở 2/3 fold. Vì vậy L2 chuyển thành **đối chứng bắt buộc**, và kết luận "hình dạng, không phải độ lớn" phải **treo lại** cho đến khi C4 (mục 7.4) có kết quả.
- Không mở lại quyết định nào khác của GĐ1–GĐ4.

---

## 1. Cấu hình cố định (đầu vào từ GĐ1–GĐ4, không mở lại)

| Hạng mục | Giá trị | Nguồn |
|---|---|---|
| Dữ liệu | `CLN_SG_V2.xlsx`, 01/02/2017–31/12/2022, 13 biến PA2, hệ đóng | GĐ1, GĐ3 |
| Làm sạch | 0 → thiếu; gai đơn ngày k = 6; cắt tháng 1/2017 | GĐ3 mục 2, 3a |
| Ô thiếu | Điền nhân quả (fit trên train của fold); **mask**: ô được điền chỉ làm đầu vào, không vào loss, metric, chọn mô hình | GĐ3 mục 3b |
| Chuẩn hóa | log 7 biến lệch phải, min-max theo train về [-1, 1] | GĐ3 mục 5 |
| Chia dữ liệu | 6 fold mở rộng, test nửa năm 2020H1…2022H2, val 12 tháng liền trước, purge 30 ngày | GĐ3 mục 6 |
| Mục tiêu | Sai phân (x_t − x_{t−1}), L = 15 | GĐ4 mục 4, 7 |
| Ngoại sinh | 6 đặc trưng lịch (mùa 2 hài + pha triều 14,765 ngày) của ngày được dự báo | GĐ3 mục 7 |
| Chân trời | Rollout 30 bước; báo cáo h = 1…30 | GĐ1 |
| Chọn mô hình | Dừng sớm và mọi siêu tham số theo MSE rollout 30 bước trên val (thang Z, ô quan sát) | GĐ2 mục 3.2, GĐ4 |
| Huấn luyện mạng | Full-batch Adam, lr 3e-3, weight decay 1e-4 (trừ khi là siêu tham số), tối đa 4000 epoch, đánh giá val mỗi 10 epoch, kiên nhẫn 40 lần đánh giá | GĐ4 mục 8 |
| Kiến trúc | KAN 2 lớp, ẩn 8, 8 hàm basis mỗi cạnh (15 408 tham số); MLP ẩn 64 (13 773); GRU ẩn 56 (12 935) | GĐ4 mục 2; mục 2.3 |

Hai điểm GĐ5 chốt thêm:
- **Không refit trên train + val** sau khi chọn siêu tham số (GĐ3 mục 6, phương án c). Lý do: dừng sớm dựa trên val; refit buộc phải cố định số epoch, mà pilot cho thấy epoch tốt nhất dao động 30–2000 giữa các cấu hình. Mọi mô hình, kể cả Ridge, được đối xử như nhau.
- **λ (và mọi siêu tham số rời rạc) chọn theo fold, ở mức cấu hình:** lấy giá trị có MSE rollout val trung bình qua các seed nhỏ nhất. Không chọn theo từng seed, để tránh chọn "seed may mắn" và để kênh 4 (phương sai giữa seed) được đo trên cùng một cấu hình.

---

## 2. Baseline và mô hình so sánh

### 2.1 Danh sách đề xuất

| Mô hình | Vai trò | Chiến lược | Siêu tham số chọn theo val | Giữ / bỏ, lý do |
|---|---|---|---|---|
| Persistence | Baseline bắt buộc (GĐ1) | — | — | Giữ |
| Persistence + lịch | Dạng seasonal-naive thích nghi với mức dịch theo năm | — | — | **Giữ.** Tốt hơn Persistence ở 5/6 fold (mục 2.2) |
| Seasonal-naive triều, p = 15 | Kiểm tra trực tiếp chu kỳ 14,77 ngày | — | — | **Giữ** (chi phí 0). Kém Persistence trung bình nhưng tốt nhất nhóm naive ở 2020H1 |
| Seasonal-naive năm, p = 365 | — | — | — | **Bỏ.** Kém Persistence ở cả 6 fold (1,266 so với 0,997), vì mức trung bình dịch theo năm (GĐ3 mục 4) |
| VAR(p) OLS (VARX, sai phân) | Baseline kinh tế lượng cổ điển | Đệ quy | p ∈ {1, 2, 3, 5, 7, 10, 15} | **Giữ.** Ridge thắng ở 6/6 fold; giữ để trả lời câu hỏi "Ridge có hơn VAR thường không" |
| Ridge (VARX(15) co rút) | Baseline tuyến tính chính, mạnh nhất hiện tại | Đệ quy, MIMO | λ ∈ {1e-2 … 100} | Giữ |
| MLP | Đối chứng phi tuyến chính của RQ1 | Đệ quy, MIMO | weight decay ∈ {1e-4, 1e-3, 1e-2, 3e-2} | Giữ. MLP với wd mặc định (1e-4) vẫn được ghi riêng làm "MLP gốc" cho RQ1 |
| GRU | Baseline hồi quy (RQ3) | Đệ quy (cửa sổ L = 15, không mang trạng thái qua bước) | — | **Giữ** (mục 2.3: mạnh ngang Ridge ở 1/3 fold) |
| LSTM | — | — | — | **Đề xuất bỏ**, xem mục 2.3 |
| KAN-bspline | Mô hình gốc | Đệ quy, MIMO | — | Giữ |
| KAN-rbf | Basis cục bộ thứ hai | Đệ quy, MIMO | — | Giữ |
| KAN-cheb | Basis toàn cục (trên tanh) | Đệ quy, MIMO | — | Giữ |
| KAN-bspline-tanh | Nhánh kiểm soát: tách "toàn cục" khỏi "tanh" | Đệ quy, MIMO | — | Giữ (GĐ4 mục 2, quyết định 5) |
| KAN-bspline + phạt độ cong | Ứng viên RQ2 | Đệ quy, MIMO | λ ∈ {3, 10, 30} | Giữ (GĐ4 mục 7) |

### 2.2 Pilot C: baseline tất định trên 6 fold

`p5_pilot.py C`, khoảng 20 phút. TB 6 fold:

| Mô hình | h1 | h7 | h14 | h30 | h1–30 |
|---|---|---|---|---|---|
| **Ridge** | **0,482** | **0,834** | **0,893** | **0,993** | **0,880** |
| VAR-OLS (p chọn theo val) | 0,524 | 0,891 | 0,947 | 1,022 | 0,925 |
| Ridge-MIMO | 0,482 | 0,861 | 0,932 | 1,100 | 0,938 |
| Persistence + lịch | 0,509 | 0,965 | 0,970 | 1,041 | 0,974 |
| Persistence | 0,513 | 1,002 | 0,972 | 1,057 | 0,997 |
| SNaive15 | 0,972 | 0,978 | 0,982 | 1,057 | 1,015 |
| SNaive365 | 1,268 | 1,269 | 1,265 | 1,266 | 1,266 |

h1–30 theo fold:

| Mô hình | 2020H1 | 2020H2 | 2021H1 | 2021H2 | 2022H1 | 2022H2 |
|---|---|---|---|---|---|---|
| Persistence | 1,271 | 1,019 | 1,067 | 0,917 | 0,794 | 0,915 |
| Persistence + lịch | 1,247 | 1,004 | 1,034 | 0,885 | 0,755 | 0,919 |
| SNaive15 | **1,166** | 1,077 | 1,077 | 0,963 | 0,833 | 0,973 |
| VAR-OLS | 1,290 | 1,013 | 0,888 | 0,770 | 0,704 | 0,886 |
| Ridge | 1,173 | **0,950** | **0,861** | 0,748 | **0,689** | **0,859** |
| Ridge-MIMO | 1,383 | 1,010 | 0,917 | **0,740** | 0,709 | 0,868 |

Đọc bảng:
1. Ridge 6 fold (0,880) khớp với 3 fold của GĐ4 (0,890): mốc so sánh ổn định.
2. **VAR-OLS thua Ridge ở cả 6 fold.** p được val chọn tăng theo độ dài train (2 ở 2020H1, 15 ở 2022). Co rút là cần thiết; VAR thường chỉ là mốc tham chiếu.
3. **Ridge đệ quy thắng Ridge-MIMO** ở 5/6 fold, rõ nhất ở h30 (0,993 so với 1,100) và ở fold ngắn 2020H1. Kết luận "đệ quy tuyến tính không thua Direct" của GĐ1 vẫn đúng, nay còn mạnh hơn.
4. Seasonal-naive năm bị loại có bằng chứng. Seasonal-naive triều tốt nhất trong nhóm naive ở 2020H1 (fold hạn mặn), phù hợp với việc chu kỳ triều chi phối nhóm mặn; giữ vì không tốn chi phí.

### 2.3 Pilot T: các mô hình học (1 seed, 3 fold của GĐ4)

`p5_pilot.py T <fold> 0`, 3 fold chạy song song, mỗi tiến trình 4 luồng. h1–30 (RMSE) và thời gian:

| Mô hình (đệ quy) | 2020H2 | 2021H1 | 2022H2 | TB | Giây/epoch | Epoch | Giây/lần |
|---|---|---|---|---|---|---|---|
| Ridge (pilot C) | 0,950 | **0,861** | 0,859 | 0,890 | — | — | ~1 |
| MLP | 1,236 | 1,073 | 0,978 | 1,096 | 0,08 | 490 | 38 |
| MLP + wd 1e-2 | 1,016 | 1,070 | 0,918 | 1,002 | 0,03 | 497 | 12 |
| GRU | 0,971 | 0,879 | 0,934 | 0,928 | 0,41 | 787 | 329 |
| KAN-bspline | 1,091 | 1,180 | 1,044 | 1,105 | 0,57* | 500 | 283* |
| KAN-bspline-tanh | 1,078 | 1,028 | 0,958 | 1,021 | 0,35 | 520 | 180 |
| KAN + phạt độ cong λ 10 | 0,955 | 0,892 | 0,835 | **0,894** | 0,21 | 883 | 190 |
| KAN + L2 (wd 1e-2) | **0,916** | 0,982 | **0,813** | 0,904 | 0,21 | 993 | 213 |
| KAN + L2 (wd 1e-1) | 1,011 | 1,049 | 0,906 | 0,989 | 0,21 | 483 | 103 |
| KAN + rollout loss K 7 | 1,156 | 1,030 | 0,945 | 1,044 | 1,76 | 517 | 919 |
| KAN + rollout loss K 14 | 0,992 | 0,970 | 0,887 | 0,949 | 3,51 | 603 | 2189 |
| KAN + scheduled sampling K 14 | 1,007 | 1,010 | 0,897 | 0,971 | 3,04 | 597 | 1837 |
| KAN + DaD (K 14, 3 vòng) | 1,091 | 1,180 | **phân kỳ** (h30 ≈ 10³⁹) | — | 0,30 | 1847 | 556 |
| KAN + phạt λ 10 + rollout K 7 | 0,962 | 0,919 | 0,856 | 0,912 | 1,35 | 913 | 1248 |

\* Ba lần chạy đầu tiên (MLP, GRU, KAN-bspline) chạy đồng thời với pilot C (VAR dùng BLAS đa luồng), nên thời gian bị thổi phồng. Số sạch cho một epoch KAN 1 bước là khoảng 0,21 giây (các dòng phạt).

Đọc bảng (1 seed nên chỉ đọc chiều, không đọc độ lớn):
1. **GRU mạnh:** TB 0,928, ngang Ridge ở 2021H1. Phải có trong bảng RQ3. Chi phí ngang KAN (khoảng 330 giây/lần).
2. **LSTM: đề xuất bỏ.** LSTM và GRU cùng họ cổng hồi quy; GRU ít tham số hơn ở cùng độ rộng và đã cho baseline hồi quy mạnh. Thêm LSTM tăng chi phí khoảng 3 giờ mà không trả lời câu hỏi nghiên cứu nào. Nếu hội đồng hỏi, có thể chạy LSTM ở cùng giao thức sau (câu hỏi Q4).
3. **B-spline-tanh tốt hơn B-spline** ở cả 3 fold (1,021 so với 1,105), trong khi Chebyshev (cũng trên tanh) phân kỳ ở GĐ4. Như vậy tanh *tự nó* không gây phân kỳ; phần Chebyshev khác B-spline có nhiều khả năng đến từ tính toàn cục. Nhánh kiểm soát đã có tác dụng ngay ở pilot; phải giữ.
4. **Tham số ngang nhau:** KAN 15 408, MLP 13 773, GRU 12 747.

### 2.4 Direct: dùng MIMO
- "Direct" đúng nghĩa (30 mô hình riêng cho 30 chân trời) tốn gấp 30 lần cho mỗi mạng. Vai trò của Direct trong luận văn là **mốc "không có vòng phản hồi"** để đo phần vượt Δ(h) (GĐ4 mục 1.5), và MIMO đã thỏa vai trò đó: không có đầu vào nào là dự báo của chính mô hình.
- Với Ridge, MIMO trùng khớp Direct (mỗi cột đầu ra giải độc lập, `fit_ridge`), chỉ khác ở chỗ dùng chung λ.
- Với mạng nơ-ron, MIMO chia sẻ tầng ẩn giữa các chân trời, nên có thể khác Direct thật. Ghi thành giới hạn; không chạy Direct thật.

---

## 3. Đối chứng bắt buộc cho phạt độ cong (RQ2)

Mục đích: tách tác dụng **riêng của hình dạng** (ép φ về tuyến tính) khỏi (a) regularization chung theo độ lớn và (b) giảm phương sai đơn thuần.

| Đối chứng | Đặc tả | Lưới (chọn theo val) | Câu hỏi trả lời |
|---|---|---|---|
| **L2 trên toàn bộ tham số φ** | Weight decay coupled của Adam ≡ cộng (wd/2)·‖θ‖² vào loss; θ gồm hệ số spline và trọng số nhánh SiLU (cùng phạm vi với phạt độ cong) | wd ∈ {3e-3, 1e-2, 3e-2} | Có phải chỉ là "co rút độ lớn"? |
| Dropout theo cạnh (DropKAN) | Tắt ngẫu nhiên từng hàm cạnh khi học (mục 4.1) | p ∈ {0,3; 0,5} | Thêm một cách regularization chung (Q6 chốt) |
| L1.5 (LipKAN) | Như GĐ4 mục 6.8 | λ ∈ {1e-3, 3e-3} (λ ≥ 1e-2 sụp về Persistence) | Đối chứng chuẩn hệ số có trích dẫn |
| Trung bình seed | Trung bình dự báo của S seed KAN-bspline gốc; và của KAN + phạt | Không huấn luyện thêm | Phạt có đạt lợi ích của ensemble với chi phí 1 mô hình không? |
| MLP + weight decay | Cùng lưới wd như KAN + L2 | như trên | Công bằng: nếu MLP cũng được regularize thì khoảng cách KAN–MLP còn không? |

**Bằng chứng đối chứng này là cần thiết (pilot T, 1 seed, mục 2.3):** KAN + L2 (wd 1e-2) đạt TB h1–30 0,904, sát phạt độ cong (0,894), và **tốt hơn phạt độ cong ở 2/3 fold** (2020H2: 0,916 so với 0,955; 2022H2: 0,813 so với 0,835). Phạt độ cong chỉ thắng rõ ở 2021H1 (0,892 so với 0,982; DM t = −2,5). Gộp 3 fold: z = −1,4 (chưa có ý nghĩa). Kết luận GĐ4 "lợi ích đến từ hình dạng, không phải độ lớn" mới dựa trên L1.5; **với L2 thì chưa phân định được**. C4 (mục 7.4) vì vậy là phép thử quyết định cho tính riêng của phạt độ cong. MLP + wd 1e-2 cũng tốt hơn MLP gốc ở 3/3 fold (1,002 so với 1,096), nên MLP phải được tinh chỉnh wd cho công bằng.

**Ghi chú cài đặt:** L2 không cần mã mới (tham số `wd` của `fit`). Thang: ‖θ‖² lúc khởi tạo khoảng 1 với KAN, MSE 1 bước khoảng 0,005–0,01, nên wd 1e-3–3e-2 là vùng phạt có tác dụng mà chưa lấn át loss (wd 1e-1 đã kém ở cả 3 fold).

---

## 4. Nhóm so sánh RQ2: rollout loss, scheduled sampling, DaD

**Đặc tả đã cài (`p5_pilot.py`):**
- *Rollout loss* (`k_step`, tf ≡ 0): unroll K bước từ cửa sổ thật của mọi gốc train, loss = TB MSE trên ô quan sát qua K bước, lan truyền ngược qua cả K bước.
- *Scheduled sampling, CL-ITF-P* (Teutsch & Mäder 2022): như trên, nhưng ở mỗi bước, với xác suất ε(epoch), đầu vào bước sau là giá trị thật thay cho dự báo (Bernoulli theo mẫu và theo bước). ε tăng tuyến tính 0 → 1 trong 1000 epoch.
- *DaD* (Venkatraman et al. 2015): F₀ huấn luyện 1 bước; 3 vòng, mỗi vòng rollout K = 14 bước từ mọi gốc train, gộp cặp (ŝ_k, x_{t+k}), huấn luyện tiếp từ trọng số cũ, chọn F_n theo rollout val. Để giới hạn chi phí, mỗi vòng chỉ thêm ngẫu nhiên |tr| cặp (bài gốc gộp tất cả).

**Pilot T (1 seed, mục 2.3):**

| Phương pháp | TB h1–30 | So KAN gốc (1,105) | So phạt độ cong (0,894) | Chi phí so với KAN 1 bước |
|---|---|---|---|---|
| Rollout loss K 14 | 0,949 | tốt hơn 3/3 fold (gộp z = −4,8) | kém hơn 3/3 fold | ~8–17× |
| Rollout loss K 7 | 1,044 | tốt hơn 2/3 | kém hơn 3/3 | ~5× |
| Scheduled sampling K 14 | 0,971 | tốt hơn 3/3 | kém hơn 3/3; kém rollout K 14 ở 3/3 | ~9× |
| DaD | — | 2/3 fold: val không cải thiện sau vòng nào nên F₀ được chọn (kết quả trùng KAN gốc); 2022H2: val cải thiện (0,078 so với 0,087) nhưng **test phân kỳ** | — | ~2,5× |
| Phạt λ 10 + rollout K 7 | 0,912 | tốt hơn 3/3 | **kém phạt đơn thuần ở 3/3** | ~6× |

Đọc kết quả:
1. **Rollout loss K = 14 giúp KAN rõ** (1,105 → 0,949), dù giả thuyết dẫn đầu của GĐ4 là kênh 4. Theo dự đoán của Somalwar et al. (2025), rollout loss chỉ giúp nếu có sai dạng trên trạng thái tự sinh. Kết quả này *không* bác bỏ giả thuyết kênh 4: rollout loss cũng có thể giảm phương sai giữa seed (dừng sớm sớm hơn, hàm mượt hơn). **Chính câu hỏi "rollout loss tác động qua kênh nào" là lý do phải đưa nó vào thực nghiệm chính và chạy phân rã sau can thiệp** (GĐ4 mục 3).
2. K = 14 tốt hơn K = 7 trên val ở 3/3 fold (và trên test). K = 30 chưa thử, tốn gấp đôi.
3. Scheduled sampling kém rollout loss thuần ở cả 3 fold (0,971 so với 0,949), mà tốn gần như nhau.
4. Kết hợp phạt độ cong với rollout loss K 7 không cộng dồn lợi ích: kém phạt đơn thuần ở 3/3 fold.
5. DaD: ở 2/3 fold không vòng nào cải thiện val; ở fold còn lại val cải thiện nhưng rollout trên test **phân kỳ**. Kết quả âm, phù hợp với cảnh báo của Green et al. (2026) rằng các phương pháp thêm trạng thái tự sinh cho kết quả lẫn lộn. Trường hợp này cũng cho thấy chọn theo rollout val **không** bảo vệ được khỏi phân kỳ trên test (xem quy tắc xử lý phân kỳ, mục 6.4).

**Đề xuất:**
| Phương pháp | Vị trí | Cấu hình |
|---|---|---|
| Rollout loss | **Thực nghiệm chính**, đủ 6 fold × 5 seed, có phân rã 5 kênh | K = 14 cố định (val chọn K 14 hơn K 7 ở 3/3 fold; không làm lưới K để giữ ngân sách) |
| Scheduled sampling CL-ITF-P | **Bỏ** (Q3 chốt 17/12/2026: luận văn không có phụ lục; pilot kém rollout loss ở 3/3 fold) | — |
| DaD | **Bỏ** (pilot âm) | — |
| Phạt độ cong + rollout loss | **Bỏ** (pilot: kém phạt đơn thuần ở 3/3 fold) | — |
| Phạt độ cong + dropout | **Có điều kiện** (người dùng đồng ý 17/12/2026): chỉ chạy nếu sau lô 2 cả hai đều thắng KAN gốc và phân rã cho thấy chúng tác động qua kênh khác nhau; khoảng 1 giờ máy | λ, p lấy từ lô 2 |

### 4.1 Pilot N: thêm nhiễu đầu vào và dropout (theo yêu cầu người dùng, 17/12/2026)

Hai kỹ thuật rẻ chưa xét ở GĐ2. `p5_pilot.py N <fold> 0 KAN+noise,KAN+drop`, 1 seed, 3 fold; kết quả `p5N_*.csv`.
- *Thêm nhiễu đầu vào* (`noisy_step`): khi học 1 bước, cộng nhiễu Gauss σ vào cửa sổ đầu vào (không vào lịch); mục tiêu vẫn là giá trị thật, nên mạng học cách sửa đầu vào sai. σ = 0,15 xấp xỉ độ lớn sai số 1 bước trên thang Z.
- *Dropout theo cạnh* (`dropkan`, kiểu DropKAN): khi học, tắt ngẫu nhiên từng hàm cạnh với xác suất p.

| Mô hình (đệ quy) | 2020H2 | 2021H1 | 2022H2 | TB h1–30 | Giây/lần |
|---|---|---|---|---|---|
| KAN-bspline (pilot T) | 1,091 | 1,180 | 1,044 | 1,105 | |
| + nhiễu σ 0,05 | 1,088 | 1,280 | 1,006 | 1,125 | ~80 |
| + nhiễu σ 0,15 | 1,072 | 1,280 | 0,990 | 1,114 | ~80 |
| + dropout p 0,1 | 1,023 | 1,236 | 1,044 | 1,101 | ~90 |
| + dropout p 0,3 | 1,029 | 0,992 | 0,942 | 0,988 | ~95 |
| + phạt độ cong λ 10 (pilot T) | 0,955 | 0,892 | 0,835 | 0,894 | |
| + L2 wd 1e-2 (pilot T) | 0,916 | 0,982 | 0,813 | 0,904 | |

Đọc kết quả:
1. **Thêm nhiễu đầu vào không giúp** (TB 1,11–1,13 so với 1,105). Bỏ (Q6 chốt).
2. **Dropout p 0,3 giúp** (tốt hơn KAN gốc ở 3/3 fold) nhưng **kém phạt độ cong và L2 ở 3/3 fold**. Val chọn p 0,3 hơn p 0,1 ở 3/3 fold; p lớn hơn chưa thử. Nó là thêm một cách regularization chung, cùng vai trò đối chứng với L2.
3. Thời gian: các lần chạy này nhanh hơn ước tính ở mục 9 (khoảng 80–95 giây so với 150 giây cho KAN 1 bước), vì không chạy chung với tiến trình nặng. Ước tính ngân sách ở mục 9 vì vậy là mức thận trọng.

---

## 5. Giao thức đánh giá

1. **Fold:** 6 fold của GĐ3. Mỗi fold có khoảng 181 gốc test (2022H2: 155).
2. **Chọn mô hình:** như mục 1. Không dùng MSE 1 bước (GĐ4 mục 6.1 đã cho thấy chọn theo 1 bước kém hơn ở cả MLP và KAN; không lặp lại thí nghiệm này).
3. **Seed (ĐÃ CHỐT 17/12/2026, Q1):** **5 seed (0–4) cho mọi cấu hình.** Người dùng chọn chạy 5 seed trước, xem kết quả rồi mới quyết định có thêm seed 5–9 cho 4 cấu hình lõi hay không. Runner phải cho phép thêm seed về sau mà không chạy lại seed cũ. Phân tích ban đầu (giữ để tham khảo khi quyết định thêm seed): 10 seed cho 4 cấu hình lõi của RQ2: KAN-bspline gốc, KAN + phạt độ cong, KAN + L2, MLP + wd. Lý do: độ lệch chuẩn giữa seed của h1–30 trong GĐ4 là 0,021 (KAN + phạt λ 3–10) đến 0,077 (KAN gốc) mỗi fold, trong khi khoảng cách cần phân giải (KAN + phạt so với Ridge) chỉ khoảng 0,011–0,015. Với 5 seed, sai số chuẩn của trung bình seed mỗi fold là 0,0095, ngang hiệu cần đo; 10 seed giảm còn 0,0067. 10 seed cũng cho **hai ensemble rời nhau** gồm 5 seed, nên ước lượng được độ biến động của chính đối chứng "trung bình seed".
4. **Ô đã nội suy** không vào loss, metric hay val (mask M).
5. **Fold đã dùng cho thiết kế:** 3 fold 2020H2, 2021H1, 2022H2 đã được nhìn ở GĐ4 khi chọn mục tiêu sai phân, L, phạm vi λ. Vì vậy ngoài kết quả 6 fold, báo cáo riêng **3 fold chưa dùng (2020H1, 2021H2, 2022H1)** như một kiểm tra xác nhận. Kết luận RQ2 chỉ coi là vững nếu cùng chiều ở cả hai nhóm fold.

---

## 6. Metric

### 6.1 Độ chính xác (RQ2, RQ3)
- **Đường RMSE h = 1…30** cho mọi mô hình (hình chính).
- **Mốc chính: h14 và TB h1–30, đồng chính.** h14 là chân trời đã chốt ở GĐ1; nhưng h14 trùng gần đúng nửa chu kỳ triều, nên một mình nó thiên vị Persistence (GĐ3 mục 4). TB h1–30 không có thiên vị này.
- Phụ: h1, h7, h30.

### 6.2 Phần vượt so với Direct
Δ(h) = MSE_rec(h) − MSE_MIMO(h), **cùng kiến trúc**, thang Z, ×100; báo cáo Δ ở h14, h30, TB h1–30, và tỷ lệ Δ/MSE_MIMO. Với KAN + phạt, mốc MIMO là KAN + phạt MIMO (λ chọn riêng theo val), để Δ chỉ đo vòng phản hồi.

### 6.3 Năm kênh (RQ1) — cho Ridge, MLP (gốc và + wd), KAN-bspline, KAN-rbf, KAN-cheb, KAN-bspline-tanh, KAN + phạt, KAN + L2
| Kênh | Số chính | Số phụ |
|---|---|---|
| 1. Độ lệch 1 bước | MSE(ε_h) theo h; tỷ trọng thiên lệch b(ε) | — |
| 2 + 3. Lan truyền | **Lan truyền ròng** MSE(e) − MSE(ε) (GĐ4 quyết định 2) | Tách tuyến tính / phi tuyến (phân rã tuần tự); phần chẵn từng bước; **tốc độ tăng của tích Jacobian** γ_h = (1/h)·log trung vị_gốc ‖Φ_h v‖/‖v‖, Φ_h là tích Jacobian của ánh xạ cửa sổ dọc quỹ đạo thật, v ngẫu nhiên đơn vị (tính bằng jvp); phản thực tế chéo e^lin[A ← ε_B] cho các cặp KAN/MLP |
| 4. Phương sai ước lượng | EV(h); T_h = EV(h)/EV(1); tỷ trọng EV/MSE; MSE của trung bình seed | EV theo block bootstrap train (A8, mục 8) |
| 5. Rời miền | Tỷ số kNN; tỷ lệ ô lưới thưa | Không dùng probe AUC (GĐ4 mục 6.5: không phù hợp với dữ liệu này) |

### 6.4 Tổng hợp
- Trong một lần chạy: RMSE theo biến (13 biến), rồi TB 13 biến.
- Qua seed: TB các seed (mỗi seed là một mô hình đơn). Ensemble là một mô hình riêng.
- Qua fold: TB không trọng số 6 fold; luôn kèm bảng theo fold, và số cặp (fold, seed) thắng.
- Theo biến: bảng 13 biến cho các mô hình chính (DO và ba biến trạm sông được bình luận riêng).
- Phân rã: thang Z, TB ô quan sát.
- **Phân kỳ** (đã gặp ở Chebyshev GĐ4 và DaD pilot T): một lần chạy là phân kỳ nếu RMSE ở h nào đó > 10 lần Persistence cùng fold. Báo cáo số lần phân kỳ cho mỗi cấu hình. Số chính vẫn là TB (để phạt tính bất ổn), kèm trung vị seed cho cấu hình có phân kỳ. Kiểm định chỉ chạy cho các cấu hình trong họ xác nhận; nếu một cấu hình ở đó có phân kỳ thì ghi rõ và kiểm định trên loss đã cắt ở mức 10 × Persistence.

---

## 7. Kiểm định thống kê

### 7.1 Chuỗi loss dùng để kiểm định
ℓ_A(t, h) = TB 13 biến của bình phương sai số chuẩn hóa (thang gốc / std train) trên ô quan sát, tại gốc t. Với mô hình có nhiều seed: **TB ℓ qua seed** (loss kỳ vọng của một mô hình huấn luyện với seed ngẫu nhiên). Hai chuỗi tổng hợp được kiểm định: ℓ(t, 14) và ℓ̄(t) = TB_{h=1..30} ℓ(t, h).

Lưu ý: kiểm định trên MSE (TB biến), còn bảng báo cáo RMSE (TB của RMSE từng biến). Hai đại lượng cùng thứ hạng trong mọi pilot; ghi rõ trong luận văn.

### 7.2 So sánh cặp: Diebold–Mariano với hiệu chỉnh HLN
- d_t = ℓ_A(t) − ℓ_B(t). Phương sai dài hạn Newey–West (Bartlett) với băng thông bằng h (h = 30 cho ℓ̄), vì các gốc liền nhau chồng lấn ít nhất h − 1 ngày. Hiệu chỉnh Harvey–Leybourne–Newbold (1997), tham chiếu t_{n−1}.
- **Gộp 6 fold:** d̄ = TB có trọng số số gốc; Var(d̄) = Σ_f n_f²·Var_f / N² (các khối test không chồng lấn, coi độc lập). Báo cáo thêm DM theo từng fold.
- Với ℓ̄ (TB đường h1–30), phép thử này là trường hợp hai mô hình của kiểm định "average SPA" đa chân trời của Quaedvlieg (2021, JBES).
- Độ nhạy: băng thông 2h.

### 7.3 Độ bất định theo seed: bootstrap hai tầng
DM coi mô hình đã huấn luyện là cố định, nên bỏ qua phương sai do seed. Bổ sung khoảng tin cậy 95% cho ΔRMSE (h14 và h1–30) bằng bootstrap hai tầng, B = 2000: (1) lấy lại seed có hoàn lại, độc lập cho từng mô hình; (2) bootstrap khối vòng gốc test trong từng fold, khối 30 ngày. Khẳng định "A tốt hơn B" chỉ được viết khi cả DM (sau Holm) lẫn khoảng tin cậy bootstrap đồng ý.

### 7.4 Họ giả thuyết xác nhận và hiệu chỉnh Holm
Đăng ký trước (trước khi chạy), mỗi giả thuyết kiểm ở h14 và h1–30, Holm–Bonferroni trên toàn họ (α = 0,05):

**RQ1 — ước lượng, không đưa vào họ Holm** (lý do: mục 7.7, điểm 2):
- E1: Δ_KAN(h) − Δ_MLP(h) (phần vượt so với MIMO), khoảng tin cậy 95% bootstrap theo seed.
- E2: EV_KAN(h) − EV_MLP(h) và tỷ trọng của nó trong E1 (kênh 4 có giải thích được E1 không).

**RQ2 — họ xác nhận** (mỗi giả thuyết ở h14 và h1–30; 5 × 2 = 10 phép kiểm, Holm, α = 0,05). C7 (ngang Ridge) và C8 (không kém MIMO) đã bỏ theo Q2; thay bằng ước lượng E3, E4 bên dưới:

| # | Giả thuyết | Kiểu |
|---|---|---|
| C3 | KAN + phạt < KAN gốc | DM một phía |
| C4 | KAN + phạt < KAN + L2 | DM một phía |
| C5 | KAN + phạt < KAN + L1.5 | DM một phía |
| C5b | KAN + phạt < KAN + dropout theo cạnh | DM một phía |
| C6 | KAN + phạt (1 mô hình) so với ensemble 5 seed KAN gốc | DM hai phía |

**Ước lượng, không kiểm định:**
- E3: chênh lệch KAN + phạt − Ridge (h14, h1–30), kèm khoảng tin cậy 95% bootstrap hai tầng.
- E4: chênh lệch KAN + phạt đệ quy − KAN + phạt MIMO (cùng cách).

Rollout loss so với KAN gốc và so với phạt độ cong: báo cáo DM nhưng coi là khám phá (nhóm so sánh, không phải đóng góp).

### 7.5 Khẳng định "ngang": TOST — **BỎ (Q2, 17/12/2026)**
Người dùng quyết định không đặt mục tiêu chứng minh "ngang"; luận văn báo cáo chênh lệch cuối cùng với Ridge và với MIMO kèm khoảng tin cậy (E3, E4). Phần dưới giữ làm ghi chép phân tích ban đầu.

Đóng góp RQ2 đã chốt ở GĐ4 là "đưa KAN đệ quy về ngang Ridge và hết thua Direct". "Không có khác biệt có ý nghĩa" **không** chứng minh "ngang". Đề xuất kiểm định tương đương hai phía (TOST, Schuirmann 1987) trên chênh lệch MSE TB h1–30, gộp 6 fold, với **biên δ = 5% MSE của Ridge** (≈ 2,5% RMSE ≈ 0,022 RMSE; nhỏ hơn độ lệch chuẩn giữa seed của KAN + phạt mỗi fold, 0,021–0,026). Kết luận tương đương nếu khoảng tin cậy 90% (DM, phương sai HAC) nằm trọn trong (−δ, δ). C8 dùng cùng δ theo một phía.
- Khả thi theo pilot (mục 7.7): nửa độ rộng khoảng 90% ≈ 1,645 × 0,016 ≈ 3,3% MSE, nên TOST chỉ qua khi |d̄| ≲ 1,7% MSE. Pilot 1 seed có d̄ ≈ 0, nên khả năng qua là có thật, nhưng không chắc.
- Biên phải chốt **trước khi chạy** (câu hỏi Q2). Lý do chọn 5% MSE: nhỏ hơn mọi khoảng cách giữa các nhóm mô hình đã thấy (Ridge – Persistence 30%, KAN gốc – KAN + phạt 40%), nhưng lớn hơn độ chính xác đo được.

### 7.6 Bảng RQ3: Model Confidence Set
Với toàn bộ bảng so sánh (khoảng 20 mô hình), không kiểm từng cặp. Dùng **Model Confidence Set** (Hansen, Lunde & Nason 2011, Econometrica), α = 0,10, thống kê T_max, bootstrap khối, trên ℓ(t, 14) và ℓ̄(t), gộp 6 fold. Cài đặt có sẵn: `arch.bootstrap.MCS` (thêm `--with arch`). Kết quả đọc là "tập mô hình không phân biệt được với mô hình tốt nhất".

### 7.7 Độ mạnh kiểm định (pilot T, 1 seed)

Loss theo gốc lưu trong `p5T_loss_<fold>.npz`; `p5_report.py` tính DM–HLN theo fold và gộp 3 fold. Đơn vị: MSE chuẩn hóa (TB biến), mức khoảng 0,8–1,2.

| Cặp | Chân trời | d̄ gộp 3 fold | SE | z | Hiệu nhỏ nhất phát hiện được (≈ 2,8·SE, power 80%) |
|---|---|---|---|---|---|
| KAN + phạt − KAN gốc | h1–30 | −0,529 | 0,108 | −4,9 | 0,30 |
| KAN + phạt − Ridge | h1–30 | −0,001 | 0,022 | −0,0 | 0,061 |
| KAN + phạt − KAN + L2 | h1–30 | −0,064 | 0,045 | −1,4 | 0,126 |
| KAN gốc − MLP | h1–30 | +0,019 | 0,118 | +0,2 | 0,33 |
| Rollout K14 − KAN gốc | h1–30 | −0,413 | 0,087 | −4,8 | 0,24 |
| Ridge − Persistence | h1–30 | −0,302 | 0,064 | −4,8 | 0,18 |

Hệ quả cho thiết kế:
1. **So với Ridge, DM đủ mạnh để thấy hiệu khoảng 3% RMSE** (6 fold: SE ≈ 0,022/√2 ≈ 0,016 MSE, hiệu nhỏ nhất ≈ 0,043 MSE ≈ 5% MSE ≈ 2,7% RMSE). Khoảng cách KAN + phạt – Ridge của GĐ4 (khoảng 1,7%) nằm dưới ngưỡng này. Vì vậy câu "ngang Ridge" **chỉ** kết luận được bằng TOST, không bằng việc DM không có ý nghĩa (mục 7.5).
2. **So sánh giữa các mô hình phương sai cao (KAN gốc, MLP gốc) với 1 seed gần như không có độ mạnh:** SE 0,11–0,12 là do phương sai giữa seed, không phải do số gốc. Lấy TB loss qua 10 seed giảm phần này khoảng √10 lần. Từ đó: **RQ1 (khoảng cách KAN–MLP) được trình bày như bài toán ước lượng có khoảng tin cậy bootstrap theo seed**, không như một phép thử p-value; C1 và C2 nằm ngoài họ Holm (mục 7.4).
3. KAN + phạt so với KAN + L2: hiệu thật có thể chỉ cỡ 0,05 MSE, dưới ngưỡng 0,126 của 1 seed × 3 fold. Với 10 seed × 6 fold, ngưỡng ước khoảng 0,06–0,09. C4 có thể kết thúc "không phân định được"; khi đó báo cáo trung thực là phạt độ cong và L2 tương đương trên dữ liệu này.

---

## 8. Ablation và phân tích độ nhạy (ĐÃ CHỐT 18/12/2026)
Mô hình: MLP (mức wd đã chọn), KAN gốc, KAN + phạt độ cong (λ đã chọn); Ridge tất định chạy kèm khi rẻ. Siêu tham số lấy từ thực nghiệm chính theo fold, trừ A5 là chính lưới cần khảo sát.

| # | Nội dung | Thiết lập | Mô hình | Fold × seed | Mục đích |
|---|---|---|---|---|---|
| A1 | Có / không lịch | bỏ 6 đặc trưng lịch | MLP, KAN gốc, KAN + phạt (+ Ridge) | 6 × 5 | Nghiên cứu: quyết định GĐ1 về đặc trưng lịch |
| A2 | L = 7 | cửa sổ 7 ngày | như A1 | 6 × 5 | Độ vững |
| A3 | **Mốc đổi chế độ đo 01/04/2019** | train chỉ dùng dữ liệu từ 01/04/2019; fold 2021H2, 2022H1, 2022H2 (train sau mốc ≥ 15 tháng); 2021H1 (9 tháng) báo cáo kèm, gắn cờ | như A1 | 4 × 5 | Độ vững (rủi ro dữ liệu, GĐ3) |
| A5 | Lưới spline mịn hơn | G = 10 (chính: 5) | KAN gốc, KAN + phạt | 6 × 3 | Nghiên cứu phụ: phạt độ cong có quan trọng hơn khi lưới mịn không |
| A6 | Chế độ huấn luyện | mini-batch 64, lr 1e-3 (GĐ4 mục 8) | MLP, KAN gốc, KAN + phạt | 6 × 3 | Độ vững của kết luận RQ1 |
| A8 | Kênh 4 theo dữ liệu | block bootstrap train (khối 30 ngày), B = 5, 1 seed mỗi mẫu | MLP, KAN gốc, KAN + phạt | 6 × 5 | Nghiên cứu: phương sai do dữ liệu có bị rollout khuếch đại như phương sai do seed không (Green 2025) |

Bỏ: A4 đường λ (dùng lại GĐ4 mục 6.7–6.8, ghi rõ 3 fold); A7 bỏ DO (giữ 13 biến theo GĐ3).
A3 trả lời câu hỏi của GĐ3: nếu thứ hạng chính không đổi khi bỏ dữ liệu chế độ cũ, mốc đổi chế độ đo không ảnh hưởng kết luận. Báo cáo thêm RMSE riêng của pH sông, Man, NH3 sông.

---

## 9. Danh sách lần chạy và ngân sách (ĐÃ CHỐT 18/12/2026)

**Đơn giá** (3 tiến trình song song × 4 luồng; từ pilot T, N và GĐ4): MLP 0,5 phút; GRU 5,5; KAN-bspline / bspline-tanh 2,5; KAN-rbf / cheb 0,5; KAN + phạt 4; KAN + L2 3,3; KAN + L1.5 2,5; dropout 2,5; rollout loss K 14 là 37 phút. MIMO: MLP 0,1; KAN 1; KAN + phạt 2,5. Giờ máy = giờ-tiến trình / 3. Ước tính thận trọng (pilot N chạy nhanh hơn khoảng 40%).

Mục đích: **NC** = cần trực tiếp cho một RQ; **ĐV** = kiểm tra độ vững của kết luận chính; **PT** = chủ yếu để trả lời câu hỏi chắc chắn sẽ bị hỏi.

### Lô 1 — mô hình nền, RQ1 và RQ3 (≈ 1,9 giờ máy, 420 lần)
| Việc | Lưới | Số lần | Giờ máy | Mục đích |
|---|---|---|---|---|
| Persistence | — | tất định | ~0 | NC (mức sàn bắt buộc) |
| Persistence + lịch; SNaive15 | — | tất định | ~0 | PT |
| Ridge đệ quy + MIMO | λ × 5 | tất định | 0,1 | NC |
| VAR(p) OLS | p ∈ {1,2,3,5,7,10,15} | tất định | 0,1 | PT |
| MLP đệ quy (gồm MLP gốc) | wd ∈ {1e-4, 1e-3, 1e-2, 3e-2} | 120 | 0,3 | NC |
| KAN-bspline đệ quy | — | 30 | 0,4 | NC |
| KAN-rbf đệ quy | — | 30 | 0,1 | NC |
| KAN-cheb đệ quy | — | 30 | 0,1 | NC |
| KAN-bspline-tanh đệ quy | — | 30 | 0,4 | NC (giải thích Chebyshev) |
| MLP MIMO | wd × 4 (chọn riêng) | 120 | 0,1 | NC (phần vượt) |
| KAN-bspline, KAN-rbf MIMO | — | 60 | 0,25 | NC (phần vượt). Không chạy MIMO cho Chebyshev (phân kỳ khi đệ quy) và bspline-tanh |

### Lô 2 — RQ2 (≈ 5,8 giờ máy, 330 lần)
| Việc | Lưới | Số lần | Giờ máy | Mục đích |
|---|---|---|---|---|
| KAN + phạt độ cong | λ ∈ {3, 10, 30} | 90 | 2,1 | NC (lưới bao quanh λ tốt nhất của GĐ4) |
| KAN + L2 | wd ∈ {3e-3, 1e-2, 3e-2} | 90 | 1,7 | NC (cùng số mức với phạt độ cong) |
| KAN + L1.5 (LipKAN) | λ ∈ {1e-3, 3e-3} | 60 | 0,8 | NC |
| KAN + dropout theo cạnh | p ∈ {0,3; 0,5} | 60 | 0,8 | NC |
| KAN + phạt độ cong MIMO | λ đã chọn ở đệ quy | 30 | 0,4 | NC (phạt giảm đúng phần do nối tiếp?) |
| Trung bình 5 seed: KAN gốc, KAN + phạt, MLP | — | 0 | 0 | NC |
| *Có điều kiện:* phạt độ cong + dropout | λ, p đã chọn | 30 | ~1 | NC; chỉ chạy nếu sau lô 2 cả hai đều thắng KAN gốc và phân rã cho thấy cơ chế khác nhau |

### Lô 3 — đối thủ tốn thời gian (≈ 7,0 giờ máy, 60 lần)
| Việc | Lưới | Số lần | Giờ máy | Mục đích |
|---|---|---|---|---|
| GRU đệ quy | — | 30 | 0,9 | NC (RQ3) + PT |
| KAN + rollout loss | K = 14 | 30 (5 seed) | 6,1 | NC (phương pháp chuẩn; kênh nào nó tác động) |

### Lô 4 — ablation (≈ 7,2 giờ máy, 420 lần)
| Việc | Số lần | Giờ máy |
|---|---|---|
| A1 bỏ lịch | 90 | 1,2 |
| A2 L = 7 | 90 | 0,8 |
| A3 sau 01/04/2019 | 60 | 0,8 |
| A6 mini-batch | 54 | 2,2 |
| A5 G = 10 | 36 | 1,0 |
| A8 block bootstrap B = 5 | 90 | 1,2 |

### Tổng
| Lô | Số lần | Giờ máy |
|---|---|---|
| 1 | 420 | 1,9 |
| 2 | 330 | 5,8 |
| 3 | 60 | 7,0 |
| 4 | 420 | 7,2 |
| **Cộng** | **≈ 1230** | **≈ 22** (+1 nếu chạy phần có điều kiện; thực tế có thể 14–16) |

- Phân rã 5 kênh chạy cho mọi lần đệ quy của: Ridge, MLP (gốc và wd đã chọn), KAN-bspline, rbf, cheb, bspline-tanh, KAN + phạt, KAN + L2, KAN + dropout, KAN + rollout loss.
- Lưu trữ: dự báo test mỗi lần chạy (≈ 280 KB), tổng ≈ 0,35 GB; cần cho DM, MCS, bootstrap mà không phải chạy lại.
- Đòn bẩy tốc độ (không đổi thiết kế, chưa đo): cài B-spline bậc 3 lưới đều bằng công thức đóng thay cho đệ quy Cox–de Boor.

---

## 11. Rủi ro

| Rủi ro | Hệ quả | Cách xử lý |
|---|---|---|
| Ridge vẫn tốt nhất | Đóng góp RQ2 viết là "thu hẹp khoảng cách còn X ± Y" (theo Q2) | RQ1 không phụ thuộc vào điều này |
| L2 hoặc dropout tốt bằng phạt độ cong (pilot gợi ý L2 có thể) | Đóng góp RQ2 thu về "regularization chung, giải thích bằng phân rã" | C4, C5b đăng ký trước, kết quả nào cũng báo cáo được; RQ1 vẫn đứng |
| Thiết kế đã nhìn 3 fold test ở GĐ4 | Lạc quan quá mức | Báo cáo riêng 3 fold chưa dùng (mục 5) |
| Đa so sánh | p-value vô nghĩa | Họ xác nhận đăng ký trước (mục 7.4); còn lại là khám phá, dùng MCS |
| Rollout loss chiếm ~28% ngân sách | Lô 3 kéo dài | Chạy lô 3 sau cùng trong các lô chính; có thể dừng giữa chừng |
| Phân kỳ (Chebyshev, DaD đã gặp) | Trung bình bị chi phối | Quy tắc mục 6.4 |
| Không tất định của torch đa luồng | Không tái lập chính xác | Cố định seed, ghi phiên bản torch; báo cáo theo phân phối seed |
| Fold 2020H1 cực trị | Chi phối TB | Luôn có bảng theo fold; kiểm tra kết luận khi bỏ 2020H1 |

---

## 12. Quyết định đã chốt (17–18/12/2026)

| # | Câu hỏi | Quyết định |
|---|---|---|
| Q1 | Số seed | 5 seed cho mọi cấu hình; xem kết quả rồi mới quyết định thêm seed |
| Q2 | Khẳng định "ngang Ridge", "không kém MIMO" | Không dùng TOST; chỉ báo cáo chênh lệch kèm khoảng tin cậy |
| Q3 | Nhóm so sánh RQ2 | Chỉ rollout loss K 14 (5 seed); bỏ scheduled sampling, DaD, thêm nhiễu, phạt + rollout; không có phụ lục |
| Q4 | Baseline hồi quy | Chỉ GRU |
| Q5 | Danh sách lần chạy | Theo mục 9 (người dùng đồng ý 18/12/2026) |
| Q6 | Kỹ thuật bổ sung | Bỏ thêm nhiễu; dropout theo cạnh vào làm đối chứng; phạt + dropout có điều kiện |

## 13. Ghi chú chuyển sang GĐ6

1. **Mã cần viết trước khi chạy** (ước 1–2 ngày): một runner duy nhất (gợi ý `src/experiment.py`), mỗi lần chạy là một dòng cấu hình (mô hình, chiến lược, fold, seed, siêu tham số), **chạy tiếp được khi gián đoạn**, cho phép thêm seed về sau (Q1), lưu dự báo test và điểm val. Dùng lại `fit`, `k_step`, `GRUNet`, `dropkan`, `dm_hln` của `p5_pilot.py`; phân rã từ `src/decompose.py`. Cần thêm: tốc độ tăng tích Jacobian (mục 6.3), bootstrap hai tầng, block bootstrap train (A8), MCS (`arch`), Holm, mini-batch (A6).
2. **Thứ tự lô:** như mục 9 (lô 1 → 4). Mỗi lô cho ra kết quả dùng được; có thể dừng hoặc đổi hướng giữa các lô.
3. **Đăng ký trước:** họ giả thuyết (mục 7.4), lưới siêu tham số và quy tắc chọn đã chốt trong tài liệu này. Mọi thay đổi sau đó ghi là khám phá.
4. **Rủi ro cho GĐ6:** C4 (phạt độ cong so với L2) có thể không phân định được. Kế hoạch viết cần có nhánh cho cả hai kết cục.
5. **Tài liệu cần đọc** (thống kê; chưa đọc toàn văn trong dự án, mới dùng ở mức phương pháp chuẩn):
   - Diebold & Mariano 1995, *Comparing predictive accuracy*, JBES 13(3).
   - Harvey, Leybourne & Newbold 1997, *Testing the equality of prediction mean squared errors*, IJF 13(2).
   - Quaedvlieg 2021, *Multi-horizon forecast comparison*, JBES 39(1).
   - Hansen, Lunde & Nason 2011, *The model confidence set*, Econometrica 79(2).
   - Holm 1979, *A simple sequentially rejective multiple test procedure*, Scand. J. Stat. 6(2).
   - Altarabichi et al. 2024, *DropKAN* (arXiv) — nguồn cho dropout theo cạnh.
   - Truy vấn Scopus: `TITLE-ABS-KEY("Diebold-Mariano" AND ("multi-horizon" OR "multiple horizons"))`; `TITLE-ABS-KEY("model confidence set" AND forecast*)`.
6. **Đã có từ GĐ5:** `bspline_tanh` trong `src/kan_family.py` (self-check qua); `fit_ridge(lams=…)` trong `pilots/p4_pilot.py`; `noisy_step`, `dropkan` trong `pilots/p5_pilot.py`.
