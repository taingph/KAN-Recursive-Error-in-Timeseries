# Giai đoạn 4 — Thiết kế phương pháp

> **Ghi chú khi viết luận văn (22/12/2026).** Tài liệu này là bản ghi quyết định tại thời điểm chốt. Khi mâu thuẫn: `results_tables.md` và `handover_writing.md` được ưu tiên.
> - **Mọi số ở mục 4 và 6 là pilot (3 fold).** Kết quả chính thức ở `results_tables.md`.
> - "Kênh 4 là nguồn chính" (tóm tắt, 6.4, mục 7) đã thay: phần vượt chủ yếu qua **lan truyền**, EV khoảng 1/3 MSE.
> - "Phạt độ cong tác động qua kênh 4 / lợi ích đến từ hình dạng, không phải độ lớn" **không được khẳng định**: cơ chế là giảm S_h và EV; so với L2 theo nhánh B (phase6 mục 8).
> - "Probe vào phụ lục": luận văn không có phụ lục; probe không dùng.

**Trạng thái:** **ĐÃ CHỐT (17/12/2026).** Người dùng đồng ý toàn bộ đề xuất ở mục 7; quyết định ghi ở mục 7.

**Mã:**
- `src/kan_family.py`: họ KAN với ba basis B-spline, RBF, Chebyshev và phạt độ cong. Self-check đối chiếu với efficient-kan và pykan.
- `src/decompose.py`: khung đo năm kênh sai số, có self-check cho các đồng nhất thức.
- `pilots/p4_pilot.py`: pilot GĐ4, gồm Stage A (lựa chọn thiết kế) và Stage B (phân rã và phạt độ cong). Kết quả ở `pilots/results/p4*_*.csv`, log ở `log_p4*_*.txt`.

**Quy ước:** Pilot chạy trên 3/6 fold là 2020H2, 2021H1 và 2022H2, gồm cả mùa khô lẫn mùa mưa, cả chế độ đo cũ lẫn mới, và không dùng fold khó nhất là 2020H1. Đặc trưng lịch gồm mùa và pha triều. Dừng sớm và chọn λ của Ridge theo **MSE rollout 30 bước trên val**. Số liệu RMSE theo đơn vị std train của giá trị gốc, chỉ tính trên ô quan sát, trung bình 13 biến (quy ước GĐ3). Các đại lượng phân rã tính trong không gian chuẩn hóa Z ∈ [-1, 1], vì chỉ ở đó các đồng nhất thức mới cộng được chính xác.

---

## Tóm tắt (đã chốt 17/12/2026)

| # | Nội dung | Đề xuất | Bằng chứng chính |
|---|---|---|---|
| 1 | Khung đo RQ1 | Kênh 1–3 dùng **đồng nhất thức chính xác** e = ε + odd + even trên từng đường rollout, kèm phản thực tế tuyến tính hóa và phản thực tế chéo. Kênh 4: tách theo ensemble seed. Kênh 5: probe, kNN và tỷ lệ ô lưới thưa | Self-check của các đồng nhất thức; pilot B (mục 6) |
| 2 | Họ KAN | 2 lớp, nhánh nền SiLU, **8 hàm basis mỗi cạnh** cho cả ba basis. Chebyshev dùng tanh, kèm nhánh kiểm soát "B-spline trên tanh" ở GĐ5 | Khớp efficient-kan và pykan tới 1e-5; số tham số ngang MLP |
| 3 | RQ2 | Giữ phạt ∫φ″² trên **toàn bộ φ** (kiểu P-spline, công thức Bagrow 2026) làm ứng viên chính. Cơ chế (pilot): giảm phương sai giữa seed và một phần thiên lệch, bằng cách **ép φ về gần tuyến tính**. Đối chứng: L1.5 của LipKAN (đã chạy, thua) và trung bình seed; L2 thuần là tùy chọn. Đóng góp diễn đạt là "đưa KAN đệ quy về ngang Ridge và hết thua Direct", không phải "KAN thắng". Rollout loss, scheduled sampling và DaD là nhóm so sánh | Pilot B (mục 6): h1–30 giảm từ 1,090 xuống 0,984; phần vượt ở h30 giảm từ 8,6 xuống 1,7; thắng ở 3/3 fold. **Phạt đúng toàn bộ φ (mục 6.7):** λ = 1 cho h1–30 = 0,927, phần vượt ở h30 = −0,5, thắng 15/15 cặp; vẫn thua Ridge (0,890). **Mở rộng (mục 6.8):** bão hòa từ λ 3 (h1–30 ≈ 0,90; val chọn λ 10). L1.5 của LipKAN thua ở mọi λ (chọn theo val 0,967) và sụp về persistence khi λ ≥ 0,01, nên lợi ích đến từ ép φ tuyến tính, không từ thu nhỏ hệ số. Phạt độ cong cho KAN đã có (Bagrow 2026), nên chỉ cách dùng cho rollout là mới. Teutsch & Mäder 2022; Venkatraman et al. 2015 |
| 6 | Giả thuyết RQ1 (cập nhật) | **Kênh 4 (phương sai giữa các seed, khuếch đại qua rollout) là nguồn chính** của phần KAN vượt MLP. Kênh 1 và kênh 3 nhỏ. Giả thuyết "KAN có sai số 1 bước lớn hơn" của GĐ1 **bị bác bỏ** trong cấu hình mới | Mục 6.2–6.4 |
| 4 | Mức hay sai phân, L | **Sai phân, L = 15** cho cấu hình chính; L = 7 làm độ nhạy | Stage A (mục 4) |
| 5 | Tính mới | Bài COMPSAC 2026 **không** phân rã cơ chế. Chưa thấy công trình nào phân rã sai số đệ quy của KAN | Mục 5 |

---

## 1. Khung đo nguyên nhân cho RQ1

### 1.1 Thiết lập
- x_t ∈ ℝ¹³ là trạng thái đã chuẩn hóa (Z).
- s_t = (x_{t−L}, …, x_{t−1}) là cửa sổ trạng thái.
- c_t là đặc trưng lịch, biết trước.
- F(s, c) là ánh xạ 1 bước, cho ra *mức* của ngày kế tiếp. Với mục tiêu sai phân, F(s, c) = x_{t−1} + g(s, c).
- Rollout từ gốc t: x̂_{t+h} = F(ŝ_h, c_{t+h}). Trong đó ŝ_h là cửa sổ đã thay các ngày ≥ t bằng dự báo; s_h là cửa sổ thật; δ_h = ŝ_h − s_h (δ_0 = 0).

### 1.2 Kênh 1–3: phân rã chính xác trên từng đường rollout
Với mỗi gốc và mỗi h, sai số rollout e_h = F(ŝ_h) − x_h tách **đúng tuyệt đối** (không có phần dư Taylor) thành ba phần:

| Kênh | Định nghĩa | Ý nghĩa |
|---|---|---|
| 1. Độ lệch 1 bước | ε_h = F(s_h) − x_h | Sai số 1 bước tại trạng thái thật ở thời điểm t+h |
| 2. Lan truyền (phần lẻ) | odd_h = [F(s_h+δ_h) − F(s_h−δ_h)] / 2 = J(s_h)·δ_h + O(‖δ‖³) | Sai số cũ đi qua Jacobian theo đầu vào |
| 3. Độ cong (phần chẵn) | even_h = [F(s_h+δ_h) + F(s_h−δ_h) − 2F(s_h)] / 2 = ½ δ_hᵀ∇²F δ_h + O(‖δ‖⁴) | Số hạng (ii) của Ben Taieb & Atiya (2016, pt. 31): độ cong biến phương sai thành thiên lệch |

Kỳ vọng của even_h xấp xỉ ½·tr(∇²F·Σ_δ). Đây đúng là cơ chế "độ cong × phương sai 1 bước → thiên lệch" của Ben Taieb, nhưng có ba điểm mở rộng: tính được ở **mọi h** (Ben Taieb dừng ở h = 2), cho **đa biến**, và **không cần giả định δ nhỏ**. Đồng nhất thức đúng cho mọi δ, chỉ có cách diễn giải "bậc 1 / bậc 2" mới cần δ nhỏ. Vì vậy cũng ghi thêm Jδ (tính bằng `torch.func.jvp`) để đo phần bậc ≥ 3: odd − Jδ.

**Phân rã MSE tuần tự (cộng chính xác):**
- **Phản thực tế tuyến tính hóa:** e^lin_h = ε_h + J(s_h)·δ^lin_h, trong đó δ^lin được dựng từ chính các e^lin trước đó. Đây là sai số *nếu mô hình chỉ lan truyền tuyến tính* các sai số 1 bước của nó.
- MSE(e_h) = MSE(ε_h) [kênh 1] + {MSE(e^lin_h) − MSE(ε_h)} [kênh 2, tích lũy] + {MSE(e_h) − MSE(e^lin_h)} [kênh 3 và bậc cao, tích lũy].
- **Giới hạn:** phân rã tuần tự phụ thuộc thứ tự (thêm lan truyền tuyến tính trước, phi tuyến sau). Thứ tự này theo đúng khai triển Taylor nên tự nhiên. Có thể báo cáo thêm phần chẵn và phần lẻ từng bước (không phụ thuộc thứ tự) làm kiểm tra chéo.

**Phản thực tế chéo** (kiểm tra trực tiếp giả thuyết dẫn đầu của GĐ1, "KAN có ε lớn hơn rồi lan truyền bình thường"): dùng ánh xạ lan truyền tuyến tính của mô hình A cho chuỗi ε của mô hình B, ký hiệu e^lin[A ← ε_B]. Nếu e^lin[KAN ← ε_MLP] ≈ e^lin[MLP ← ε_MLP] thì phần vượt nằm ở ε. Nếu e^lin[KAN ← ε_MLP] ≫ thì phần vượt nằm ở cách lan truyền.

**Cấu trúc sai số (thiên lệch so với nhiễu):** tỷ trọng thiên lệch b(A) = Σ_j (mean_gốc A_j)² / Σ_j mean_gốc A_j², tính cho e, ε và even, theo h. b ≈ 0 nghĩa là sai số kiểu nhiễu, triệt tiêu khi lấy trung bình; b lớn nghĩa là lệch hệ thống, đúng kiểu thiên lệch mà kênh 3 sinh ra.

### 1.3 Kênh 4: phương sai ước lượng (Green et al. 2025)
Với S lần huấn luyện (seed) cho các dự báo P^(s), có đồng nhất thức chính xác:
mean_s MSE(P^(s)) = MSE(P̄) + EV, với EV = mean_gốc,biến Var_s(P^(s)).
- So EV_rec(h) với EV_dir(h). Hệ số khuếch đại T_h = EV_rec(h) / EV_rec(1) là bản thực nghiệm của T_h trong Green 2025.
- **Giới hạn:** seed chỉ đo phương sai do khởi tạo và tối ưu. Green 2025 dùng phương sai do lấy mẫu dữ liệu (delta method). Đề xuất cho GĐ5: thêm block bootstrap trên mẫu train (khối 30 ngày), ít nhất cho KAN-bspline và MLP.

### 1.4 Kênh 5: rời miền dữ liệu quan sát (Green et al. 2026)
Kênh 5 không cộng vào MSE. Nó là **biến giải thích** cho kênh 3 và kênh 4. Ba thước đo, tính cho trạng thái thật s_h và trạng thái tự sinh ŝ_h tại cùng thời điểm, với h ∈ {1, 7, 14, 30}:
- **Probe tuyến tính** (đúng công cụ của Green 2026): hồi quy logistic phân biệt ŝ_h với s_h, chia đôi theo thời gian, đo AUC. *Hạn chế:* dự báo là kỳ vọng có điều kiện nên mượt hơn dữ liệu thật. Probe có thể nhận ra trạng thái tự sinh ngay cả khi mô hình hoàn hảo, vì vậy cần so **giữa các mô hình** chứ không đọc giá trị tuyệt đối.
- **Tỷ số kNN:** khoảng cách tới cửa sổ train gần nhất, lấy trung vị của tự sinh chia trung vị của thật.
- **Tỷ lệ ô lưới thưa** (đặc thù spline, nối với giả thuyết GĐ2 mục 2.2): tỷ lệ tọa độ đầu vào rơi vào ô lưới (5 ô trên [-1, 1] cộng 2 ô ngoài) mà train chiếm dưới 2%.

### 1.5 Gắn với "phần vượt so với Direct"
Phần vượt Δ(h) = MSE_rec(h) − MSE_dir(h). Pilot GĐ1 cho thấy Direct của Ridge, MLP và KAN gần nhau. Khi đó, chênh lệch Δ giữa KAN và MLP gần bằng chênh lệch MSE_rec, nên **phân rã chênh lệch MSE_rec theo kênh 1–3** sẽ trả lời "kênh nào đặc thù cho KAN". Pilot B kiểm tra giả định "Direct gần nhau" này (mục 6).

---

## 2. Kiến trúc họ KAN

Một lớp KAN: y_o = Σ_i [ w_oi·silu(x_i) + Σ_j c_oij·φ_j(x_i) ]. Mạng gồm 2 lớp, độ rộng ẩn 8. Cấu trúc giống nhau cho cả ba basis, chỉ khác φ, và **mỗi cạnh có 8 hàm basis**, nên số tham số bằng nhau giữa các basis:

| Basis | φ | Tính chất | Miền đầu vào | Tham khảo |
|---|---|---|---|---|
| B-spline | Bậc 3, lưới đều G = 5 trên [-1, 1], mở rộng 3 ô mỗi phía | Cục bộ, liên tục C² | Không cần ánh xạ (|z| ≤ 1,33 vẫn còn basis khác 0) | efficient-kan |
| RBF | Gauss, 8 tâm đều trên [-1, 1], độ rộng bằng khoảng cách tâm | Cục bộ, trơn vô hạn | Không cần ánh xạ | FastKAN (bỏ LayerNorm để cùng cấu trúc) |
| Chebyshev | T_0…T_7 của tanh(x) | Toàn cục | **Bắt buộc tanh**, vì ngoài [-1, 1] thì T_n tăng theo hàm mũ (T_3(1,33) ≈ 5,4) | ChebyKAN |

- **Số tham số** (L = 15, 195 + 6 đầu vào): KAN 15 408, MLP (64 nơ-ron ẩn) 13 773. Với L = 7: 7 920 so với 7 117. Hai họ ngang nhau mà không cần chỉnh riêng.
- **Kiểm tra chéo** (`src/kan_family.py`, self-check): lớp B-spline tự cài khớp `efficient_kan.KANLinear` (chép cùng trọng số, cùng lưới) tới 1e-5. Ma trận basis khớp `kan.spline.B_batch` của pykan tới 1e-5. Chebyshev thỏa T_n(cos θ) = cos(nθ). B-spline tái tạo đúng hàm tuyến tính khi hệ số đặt tại tâm Greville.
- **Biến gây nhiễu khi so "cục bộ với toàn cục":** tanh nén vùng biên (1 thành 0,76), nên Chebyshev khác B-spline ở *hai* chỗ, là tính toàn cục và phép ánh xạ tanh. Đề xuất cho GĐ5 thêm một nhánh kiểm soát **B-spline trên tanh(x)**. Khi đó B-spline, B-spline-tanh và Chebyshev tách được hai yếu tố. Pilot này chưa chạy nhánh kiểm soát đó.

**Phạt độ cong (RQ2, ứng viên chính):** R = trung bình theo cạnh và theo u ∈ lưới dày 101 điểm trên [-1, 1] của (∂²φ_cạnh(u)/∂u²)², tính bằng sai phân bậc 2, trên **toàn bộ** φ_cạnh(u) = w·silu(u) + Σc·B(u) (sửa 16/12/2026 theo Bagrow 2026; bản đầu bỏ sót nhánh SiLU, xem 6.7). Mất mát là MSE + λ·R.
- Với B-spline lưới đều, R là phạt ∫f″² kiểu O'Sullivan. Đây là họ hàng gần của P-spline sai phân bậc 2 trên hệ số (Eilers & Marx 1996).
- Dạng "hàm" thay cho dạng "hệ số" được chọn vì **dùng chung được cho cả ba basis**, nhờ đó so sánh công bằng.
- Self-check: R ≈ 0 khi φ tuyến tính.

---

## 3. Cải tiến cho RQ2: đặc tả

| Can thiệp | Đặc tả | Vai trò | Pilot |
|---|---|---|---|
| **Phạt độ cong** | MSE + λ·R (mục 2), λ chọn theo MSE rollout val | Ứng viên chính, **vẫn là giả thuyết** | Pilot B: λ ∈ {0,03; 0,3}, đo trên **phần vượt so với Direct** và trên h1 (mục 6) |
| Rollout loss | Σ_{k=1}^{K} MSE(x̂_{t+k}) với lan truyền ngược qua K bước. K ∈ {3, 7, 14}; chỉ tính ô quan sát | Nhóm so sánh | Chưa chạy |
| Scheduled sampling | Theo Teutsch & Mäder (2022): mỗi bước trong cửa sổ huấn luyện K bước dùng giá trị thật với xác suất ϵ_i, Φ ~ Bernoulli(ϵ_i). Hai lịch: giảm dần (Bengio 2015) và **tăng dần CL-ITF-P** (khuyến nghị của Teutsch & Mäder: tốt nhất 4/6 bộ dữ liệu) | Nhóm so sánh | Chưa chạy |
| DaD | Venkatraman, Hebert & Bagnell (AAAI 2015, đã đọc thuật toán từ bản PDF). (1) Huấn luyện F₀ trên các cặp (s_t, x_t). (2) Với n = 1…N: rollout F_{n−1} từ mọi gốc train K bước, sinh cặp (ŝ_k, x_{t+k}) bằng cách "trỏ" trạng thái dự báo về trạng thái thật kế tiếp; gộp vào tập huấn luyện; huấn luyện F_n. (3) Chọn F_n theo MSE rollout val | Nhóm so sánh | Chưa chạy |
| Chọn mô hình theo rollout val | Dừng sớm và chọn siêu tham số theo MSE rollout 30 bước trên val | **Quy trình bắt buộc**, không tính là đóng góp | Đã dùng trong mọi pilot GĐ4; tác dụng phụ ở mục 4 |

**Dự đoán kiểm chứng được** (Somalwar et al. 2025): rollout loss, scheduled sampling và DaD chỉ giúp nếu phần vượt đến từ sai dạng trên trạng thái tự sinh, tức kênh 3 và kênh 5. Chúng không giúp nếu phần vượt đến từ kênh 4. Phân rã ở mục 1 cho phép kiểm tra dự đoán này *sau* can thiệp: kênh nào giảm.

---

## 4. Lựa chọn thiết kế mà GĐ3 để lại (Stage A)

3 fold, 2 seed, đệ quy, có lịch. RMSE trung bình trên h = 1…30 (cột "h1–30") và tại một số h:

| L | Mục tiêu | Mô hình | h1 | h7 | h14 | h30 | h1–30 |
|---|---|---|---|---|---|---|---|
| — | — | Persistence | 0,514 | 0,981 | 0,992 | 1,090 | 1,000 |
| 7 | mức | Ridge | 0,517 | 0,873 | 0,969 | 1,039 | 0,932 |
| 7 | mức | MLP | 0,580 | 0,918 | 1,003 | 1,083 | 0,971 |
| 7 | mức | KAN-bspline | 0,826 | 1,039 | 1,116 | 1,185 | 1,100 |
| 7 | sai phân | Ridge | 0,487 | 0,842 | 0,933 | 1,017 | 0,903 |
| 7 | sai phân | MLP | 0,497 | 0,896 | 1,018 | 1,134 | 0,980 |
| 7 | sai phân | KAN-bspline | 0,515 | 0,952 | 1,072 | 1,244 | 1,042 |
| 15 | mức | Ridge | 0,584 | 0,850 | 0,933 | 1,028 | 0,917 |
| 15 | mức | MLP | 0,645 | 0,912 | 0,998 | 1,101 | 0,981 |
| 15 | mức | KAN-bspline | 0,863 | 1,096 | 1,128 | 1,138 | 1,103 |
| 15 | sai phân | **Ridge** | **0,482** | **0,826** | **0,909** | **1,012** | **0,890** |
| 15 | sai phân | MLP | 0,507 | 0,925 | 1,035 | 1,247 | 1,028 |
| 15 | sai phân | KAN-bspline | 0,515 | 0,987 | 1,102 | 1,344 | 1,099 |

Đọc bảng:
1. **Ridge xác nhận GĐ3:** sai phân với L = 15 là tốt nhất ở mọi h, và thắng Persistence ở 89/90 cặp (fold, h); ngoại lệ duy nhất là một h của fold 2020H2, kém 0,009.
2. **Với mạng nơ-ron, mục tiêu mức cho h1 rất kém** (KAN 0,83–0,86, MLP 0,58–0,65). Nguyên nhân: dừng sớm theo rollout dừng ở khoảng epoch 30–160 (số epoch khi dừng là 430–620, với patience 400). Mô hình mức khi đó gần như "co về trung bình", nên h1 tệ nhưng h30 ổn. Với mục tiêu sai phân, mô hình là "Persistence + hiệu chỉnh", và **h1 của KAN ngang MLP** (0,515 so với 0,497–0,507).
3. **Đây là điểm quan trọng cho RQ1:** với mục tiêu sai phân, KAN và MLP có độ chính xác 1 bước gần bằng nhau, nhưng KAN tích lũy nhanh hơn (h30: 1,344 so với 1,247; h1–30: 1,099 so với 1,028). Như vậy có đúng điều kiện "cùng độ chính xác 1 bước" mà GĐ1 cần để đo phần vượt.
4. **Mạng nơ-ron với mục tiêu sai phân còn thua Persistence ở h30** (MLP 1,25 và KAN 1,34 so với 1,09), trong khi Ridge thì không. Tức là ở dữ liệu này, mạng phi tuyến *tự nó* tích lũy sai số nhiều hơn mô hình tuyến tính. Kết quả này phù hợp với kênh 3 (Ridge có even ≡ 0), nhưng mới là gợi ý, cần phân rã ở Stage B để kiểm chứng.
5. **L = 7 so với L = 15 ở mạng nơ-ron:** chênh lệch nhỏ (h1–30 của KAN 1,042 so với 1,099; MLP 0,980 so với 1,028), chỉ 2 seed, và L = 15 có gấp đôi tham số. Chưa đủ để kết luận.

**Đề xuất:**
- **Mục tiêu sai phân** cho mọi mô hình. Lý do: Ridge tốt nhất; mô hình mức bị dừng sớm thành mô hình co về trung bình; và sai phân cho điều kiện "cùng độ chính xác 1 bước" để đo RQ1.
- **L = 15** cho cấu hình chính, vì Ridge tốt nhất với L = 15 và cửa sổ này chứa được một chu kỳ triều. L = 7 làm phân tích độ nhạy ở GĐ5.
- **Phản biện tự đặt ra:** có thể coi L là siêu tham số chọn riêng cho từng mô hình theo rollout val. Cách đó công bằng hơn cho mạng nơ-ron, nhưng làm phân rã RQ1 khó so sánh giữa các kiến trúc (khác chiều đầu vào). Tôi nghiêng về cố định L.
- **Chưa làm:** kiểm tra lại quyết định giữ DO bằng KAN (việc mang sang từ GĐ3). Chi phí thấp, có thể thêm vào GĐ5.

---

## 5. Đọc bài mức B và kiểm tra lại tính mới

| Bài | Đã đọc đến đâu | Nội dung liên quan | Ảnh hưởng đến tính mới |
|---|---|---|---|
| **Das, Thulasiram, Jain & Thavaneswaran, COMPSAC 2026, tr. 2029–2034**, DOI 10.1109/COMPSAC69091.2026.00297 | Tóm tắt và từ khóa chỉ mục (IEEE Xplore và CSDL). **Không truy cập được toàn văn** (không mở) | Mô hình KAN-RNN-Wiener cho giá cổ phiếu: tốt ở 1 bước, "systemic breakdown" khi đệ quy 15 ngày. Tác giả quy nguyên nhân cho **tính chất thị trường** (không dừng, tương quan suy giảm, phân phối đuôi dày; từ khóa: Jarque–Bera, excess kurtosis). 17 tài liệu tham khảo, 6 trang | **Không phân rã cơ chế mô hình** (không có Jacobian, độ cong hay phương sai ước lượng), không so với MLP đệ quy. Không đe dọa RQ1. Cần đọc toàn văn để chắc chắn |
| Ju, *SVGP-KAN*, Mach. Learn.: Sci. Technol. 7(2) 025042, 2026 (mới, chưa có ở GĐ2) | Khoảng 2/3 bài | KAN kết hợp Gaussian process; rollout đệ quy 15 bước trên dữ liệu advection–diffusion mô phỏng; phương sai GP tương quan với RMSE (ρ = 0,999) | Gần với kênh 4 (theo dõi bất định tăng theo h), nhưng **không phân rã sai số**, không so với MLP, dữ liệu mô phỏng. Trích dẫn ở phần liên quan |
| Lambert, Pister & Calandra 2022 (arXiv 2203.09637) | Tóm tắt và phần đầu | Phân tích nhân tố (động lực, nhiễu, số chiều, mật độ dữ liệu) cho sai số tích lũy của MLP và ensemble trong mô hình động lực học | Định tính, không phân rã theo Jacobian, độ cong hay phương sai. Không đe dọa |
| Teutsch & Mäder, TMLR 2022 | Đến mục 4.4 | Các chiến lược teacher forcing: TF, FR, tỷ lệ hằng, giảm dần (scheduled sampling), tăng dần; CL-ITF-P tốt nhất 4/6 bộ dữ liệu | Nguồn đặc tả cho scheduled sampling (mục 3) |
| Venkatraman et al., AAAI 2015 (DaD) | Phần thuật toán (trích văn bản từ PDF) | Thuật toán DaD | Nguồn đặc tả (mục 3) |
| Noorizadegan, Wang & Ling 2025, *Practitioner's Guide* (arXiv 2510.25781), mục 9 | Mục 9 | Regularization cho KAN: L1/entropy, L2, DropKAN, làm mượt theo thời gian (AAKAN). Bài viết chỉ ghi Guo et al. [62] (Physica D 481:134689, 2025) dùng L1; ref [49] của Guide là KAN-ODEs. Cụm "ℓ1 + smoothness penalty" của Guo chỉ có trong bảng ở repo GitHub `AmirNoori68/kan-review`, **không có trong bài**. Ghi "Guo et al. [49]" ở bản nháp trước là **sai, đã sửa** | Không có phạt độ cong hệ số spline để giảm sai số đệ quy |
| **Bagrow 2026, *KANs need curvature: penalties for compositional smoothness*** (bagrow.com/pdf/bagrow2026-kans-need-v1.pdf; tìm thấy khi tra lại) | Mục 1–4, 7 | Phạt ∫(φ_e″)² trên **toàn bộ** φ_e (cả nhánh SiLU), suy từ P-spline Eilers–Marx: ‖D₂(β_e c_e)‖² + K_silu·α_e². Chứng minh phạt theo cạnh chặn trên độ cong của cả mạng. Mục tiêu: khả diễn giải; thử trên xấp xỉ hàm, Feynman, KAN quá tham số (phạt giúp ổn định huấn luyện khi G lớn). Mục 7 nêu hai tiền lệ: Cang et al. 2024 (arXiv 2411.06727, phạt độ cong chỉ phần spline) và Zheng et al. (ACM CIKM 2025, công thức không phải phạt độ cong đúng nghĩa) | **Đe dọa trực tiếp tính mới của "phạt độ cong cho KAN".** Không có chuỗi thời gian, đệ quy hay phân rã sai số, nên RQ1 và *cách dùng* phạt cho rollout vẫn mới. **Hệ quả kỹ thuật:** phạt của tôi (`src/kan_family.py`, `curvature()`) đang bỏ qua nhánh SiLU, đúng khiếm khuyết mà Bagrow chỉ ra ở Cang et al.; **Đã sửa** (mục 6.7): nay phạt toàn bộ φ |
| Cang, Liu & Shi 2024, *Can KAN Work? Exploring the Potential of KANs in Computer Vision*, arXiv 2411.06727 | Toàn văn (bản HTML v2), mục 4.5 | Phạt λΣ∫(S_i″)² trên **từng đoạn spline** (không có nhánh SiLU), cộng "Segment Deactivation": khi huấn luyện, thay ngẫu nhiên cả spline bằng đoạn thẳng nối hai đầu với xác suất p (giống dropout). Chỉ phân loại ảnh (CIFAR-10/100), một lần chạy mỗi cấu hình, cải thiện ~0,5–2 điểm accuracy | Không đe dọa RQ1/RQ2 (không chuỗi thời gian, không đệ quy, không phân rã). Đáng chú ý: Segment Deactivation cũng **đẩy φ về tuyến tính**, cùng hướng với phát hiện 6.8; có thể nhắc như bằng chứng gián tiếp, nhưng bài yếu (một seed, không kiểm định) |
| Zheng et al., *Adaptive Spline Networks in the Kolmogorov-Arnold Framework: Knot Analysis and Stability Enhancement*, ACM CIKM 2025, DOI 10.1145/3746252.3761135 | **Chỉ tóm tắt** (ACM DL; mã: github.com/IcurasLW/FR-KAN) | Chặn trên/dưới số nút của KAN B-spline; KAN ít tham số cỡ MLP; chiến lược huấn luyện ép **liên tục C²** cho spline để ổn định huấn luyện ("range expansion"). 8 bộ dữ liệu, có chuỗi thời gian (chưa rõ là dự báo 1 bước hay phân loại) | Ổn định *huấn luyện*, không phải ổn định *rollout*; không thấy đệ quy hay phân rã trong tóm tắt. Không đe dọa ở mức tóm tắt; ghi rõ khi trích |
| Rather et al. 2025 (arXiv 2511.18613), KAN vs LSTM | Trang tóm tắt | **Đã bị tác giả rút lại** (lỗi broadcast nhãn); dự báo trực tiếp | Không dùng |
| Li, Ding, Fu, Zhang, Yuan & Wang, *LipKAN*, NeurIPS 2025 | Toàn văn: mục 1–6 và định nghĩa phụ lục (người dùng tải) | Cận tổng quát hóa i.i.d. cho KAN dựa trên "độ phức tạp Lipschitz" = ‖Σ‖_Lip^L·∏‖W_i‖_σ·(Σ‖W_iᵀ‖_{2,2,1}^{2/3})^{3/2}. Đề xuất (a) lớp Lip: một hàm cố định ℓ có ‖ℓ‖_Lip ≤ 1 (tanh, sigmoid, ReLU) đặt sau phần basis của mỗi lớp; (b) phạt L1.5 = Σ‖W_iᵀ‖_{2,2,1}, tức chuẩn nhóm trên hệ số. Chỉ thử trên phân loại (MNIST, CIFAR, AG News, MIMIC-III); diễn giải thuật ngữ "variance" là phương sai ước lượng | **Không** có chuỗi thời gian, đệ quy hay phạt độ cong, nên không đe dọa RQ1 lẫn RQ2. Hai giá trị: (1) **phạt L1.5 là đối chứng "chuẩn hệ số" có trích dẫn** cho phạt độ cong, mạnh hơn L2 tự đặt; (2) lớp Lip chặn ‖J‖ mỗi bước, nên là ứng viên phụ cho kênh 2 và kênh 4. Ablation của họ: lớp Lip và L1.5 đều giảm phương sai huấn luyện, khớp với phát hiện kênh 4 |
| Koenig, Kim & Deng, *KAN-ODEs*, CMAME 2024 (arXiv 2407.04192) | Mục I–III.A và phần khái quát hóa | KAN làm hàm vế phải trong Neural ODE; huấn luyện trên **toàn quỹ đạo** qua bộ giải ODE (adjoint); đầu vào RBF chuẩn hóa về [-1, 1] bằng tanh; phạt L1 + cắt tỉa → khái quát hóa tốt hơn ngoài miền dữ liệu (định tính, bản đồ sai số gradient). Dữ liệu mô phỏng không nhiễu (Lotka–Volterra, Burgers, Schrödinger, Allen–Cahn), 1 seed | Không phân rã sai số, không có phương sai giữa seed, không nhiễu đo. Không đe dọa RQ1. Hữu ích làm **tiền lệ** cho: huấn luyện theo quỹ đạo (≈ rollout loss trong nhóm so sánh RQ2), tanh trước basis (biện minh cho Chebyshev-tanh), và quan sát "rời miền lưới RBF thì sai" (kênh 5) |

**Kết luận về tính mới:**
- **RQ1:** chưa thấy công trình nào phân rã sai số đệ quy của KAN (hay của MLP) thành các kênh Jacobian, độ cong, phương sai và rời miền. Gần nhất là Ben Taieb & Atiya (lý thuyết, h = 2), Green 2025 và 2026 (MLP nhỏ, đơn biến), Lambert 2022 (định tính) và Ju 2026 (theo dõi bất định). Kết luận này vẫn dựa phần lớn trên tóm tắt.
- **LipKAN và KAN-ODEs (đã đọc toàn văn):** không bài nào chạm tới phân rã sai số đệ quy. LipKAN là bài gần nhất về *regularization giảm phương sai cho KAN*, nên GĐ5 phải so phạt độ cong với L1.5 của LipKAN; nếu L1.5 tốt bằng thì đóng góp RQ2 chỉ còn là "áp dụng và giải thích bằng phân rã".
- **Phạt độ cong:** tự thân P-spline không mới (Eilers & Marx 1996), và **phạt độ cong cho KAN đã có** (Bagrow 2026; Cang et al. 2024; pykan cũng có sẵn phạt chênh lệch hệ số kề nhau). Không được nhận phạt này là đóng góp. **Đóng góp có thể bảo vệ là hẹp hơn:** dùng phạt độ cong như can thiệp cho rollout, chỉ ra bằng phân rã rằng nó tác động qua kênh 4 (phương sai giữa seed) và qua việc tuyến tính hóa φ, và so với đối chứng chuẩn hệ số (L1.5). Không nên nói là "đề xuất regularization mới".

**Truy vấn để người dùng tự tải:**
1. COMPSAC 2026: người dùng **không tải được** (2026-12). Cách còn lại: (a) email tác giả liên hệ (Thulasiram, Univ. of Manitoba) xin bản tác giả; (b) ResearchGate của Das hoặc Thulasiram; (c) yêu cầu liên thư viện qua trường. Nếu vẫn không có: luận văn trích bài này ở mức tóm tắt và **ghi rõ đã đọc tóm tắt** — chấp nhận được vì tóm tắt đã nói rõ cách quy nguyên nhân (tính chất thị trường), đủ để phân biệt với RQ1.
   Số bài IEEE Xplore 11645553, DOI `10.1109/COMPSAC69091.2026.00297`.
2. **Đã xử lý (17/12/2026):** Cang 2024 đọc toàn văn, Zheng 2025 đọc tóm tắt (xem bảng). ~~Guo et al. [49]~~ (trích nhầm). Hai bài: Cang, Liu & Shi 2024, arXiv 2411.06727; Zheng et al., *Adaptive spline networks in the Kolmogorov-Arnold framework: knot analysis and stability enhancement*, ACM CIKM 2025. Bagrow 2026 đã đọc. Truy vấn rà thêm trên Scopus: `TITLE-ABS-KEY("Kolmogorov-Arnold" AND (smooth* OR curvature OR "second derivative") AND (penalt* OR regulari*))`.
3. ~~LipKAN~~: đã có (xem bảng).
4. Chưa đọc trong vòng này: Sangiorgio & Dercole 2020, Than et al. 2021, Chaos 2025 (reservoir + KAN), Physica D 2024. Các bài này không ảnh hưởng đến tính mới của RQ1; đọc ở GĐ5 nếu cần.

---

## 6. Pilot B: phân rã và phạt độ cong

**Cấu hình:** sai phân, L = 15, có lịch. 3 fold. Mạng đệ quy chạy 5 seed, Direct MIMO 3 seed, Ridge tất định. Ngoài checkpoint chọn theo rollout val (chuẩn), mỗi mô hình gốc còn được đánh giá ở checkpoint chọn theo MSE 1 bước val (ký hiệu "@1step"). Mỗi fold chạy khoảng 45–60 phút; 3 fold chạy song song. Bảng đầy đủ ở `pilots/results/p4B_report.md`; tạo lại bằng `pilots/p4_report.py`.

### 6.1 Sai số và phần vượt so với Direct

| Mô hình | Đệ quy h1 | h7 | h14 | h30 | h1–30 | Direct h1–30 | Phần vượt h14 (Z, ×100) | Phần vượt h30 (Z, ×100) |
|---|---|---|---|---|---|---|---|---|
| Ridge | **0,482** | **0,826** | **0,909** | **1,012** | **0,890** | 0,932 | −0,64 | −1,31 |
| MLP | 0,505 | 0,925 | 1,053 | 1,295 | 1,047 | 0,962 | 1,75 | 5,62 |
| KAN-bspline | 0,513 | 0,967 | 1,075 | 1,362 | 1,090 | 0,987 | 1,57 | 8,62 |
| KAN-rbf | 0,515 | 0,993 | 1,105 | 1,537 | 1,148 | 0,989 | 3,04 | 11,73 |
| KAN-cheb | 0,524 | 1,109 | 1,508 | 39,2 (phân kỳ) | 7,55 | 1,029 | 8,96 | 56,5 |
| KAN-bspline + phạt λ = 0,03 | 0,504 | 0,929 | 1,006 | 1,221 | 1,012 | — | 0,18 | 2,82 |
| **KAN-bspline + phạt λ = 0,3** | 0,506 | 0,918 | 0,990 | 1,137 | 0,984 | — | −0,32 | 1,69 |
| MLP@1step | 0,500 | 0,919 | 1,061 | 1,355 | 1,062 | — | 1,87 | 6,68 |
| KAN-bspline@1step | 0,508 | 0,965 | 1,094 | 1,419 | 1,109 | — | 1,76 | 8,88 |

- **Giả định ở mục 1.5 đứng vững:** Direct của các kiến trúc gần nhau (h1–30 từ 0,93 đến 1,03; tại h30 từ 1,08 đến 1,12). Vì vậy so MSE đệ quy giữa các kiến trúc gần tương đương so phần vượt.
- **Khoảng cách KAN–MLP nhỏ hơn nhiều so với GĐ1.** Ở h30, phần vượt của KAN lớn gấp 1,5 lần MLP. Ở h14 hai mô hình ngang nhau; ở h7 KAN gấp khoảng 6 lần, nhưng trên trị số rất nhỏ. Con số "4–8 lần" của GĐ1 phần lớn là sản phẩm của cấu hình cũ: nội suy hai phía, dự báo mức, không log, chọn mô hình theo MSE 1 bước. RQ1 vẫn có đối tượng để đo, nhưng **hiệu ứng nhỏ hơn**, nên GĐ5 phải có kiểm định thống kê và đủ seed.
- **Chọn theo rollout tốt hơn chọn theo MSE 1 bước** ở cả hai họ mô hình (h30: MLP 1,295 so với 1,355; KAN 1,362 so với 1,419), dù h1 kém hơn một chút. Điều này củng cố việc coi đây là quy trình bắt buộc.
- **Basis:** B-spline < RBF ≪ Chebyshev (Chebyshev phân kỳ ở h30 với một số seed). GĐ2 dự đoán RBF ≈ B-spline và Chebyshev khác: một nửa đúng, vì RBF cũng kém hơn B-spline. Nhưng phần Chebyshev khác B-spline chưa tách được tính toàn cục với tác động của tanh (mục 2). Nhánh kiểm soát B-spline-tanh vì thế là bắt buộc trước khi diễn giải.

### 6.2 Kênh 1–3: phân rã trên đường rollout (Z, ×100)

| Mô hình | h | MSE(e) | Kênh 1 MSE(ε) | Kênh 2 tuyến tính | Kênh 3+ phi tuyến | even từng bước | Tỷ trọng thiên lệch e / ε |
|---|---|---|---|---|---|---|---|
| Ridge | 30 | 10,6 | 2,70 | 7,86 | 0 | 0 | 0,30 / 0,03 |
| MLP | 14 | 11,3 | 2,87 | 8,57 | −0,14 | 0,01 | 0,30 / 0,06 |
| MLP | 30 | 18,0 | 2,87 | 17,7 | −2,5 | 0,03 | 0,39 / 0,06 |
| KAN-bspline | 14 | 11,5 | 3,07 | 15,3 | −6,9 | 0,26 | 0,14 / 0,03 |
| KAN-bspline | 30 | 20,3 | 3,06 | 48,8 | −31,6 | 0,38 | 0,21 / 0,03 |
| KAN-bspline + phạt 0,3 | 30 | 13,4 | 2,90 | 14,5 | −4,0 | 0,20 | 0,21 / 0,05 |

Đọc bảng:
1. **Kênh 1 nhỏ và gần như như nhau giữa các mô hình.** MSE(ε) của KAN chỉ hơn MLP 6–7%. Sai số 1 bước có dạng nhiễu: tỷ trọng thiên lệch 0,03–0,06.
2. **Kênh 3 theo nghĩa của Ben Taieb (độ cong → thiên lệch) rất nhỏ.** Phần chẵn từng bước chỉ chiếm 1–2% MSE(e) ở KAN. Tỷ trọng thiên lệch của e ở KAN (0,21) còn *thấp hơn* MLP (0,39). Như vậy phần vượt của KAN **không** có dạng thiên lệch hệ thống.
3. **Với KAN, kênh 2 (tuyến tính) và kênh 3+ (phi tuyến) lớn và ngược dấu** (+48,8 và −31,6 ở h30). Nghĩa là nếu tuyến tính hóa thì sai số của KAN sẽ bùng nổ, còn tính phi tuyến (bão hòa) lại kìm nó. Phần lan truyền ròng (kênh 2 + 3) là 17,2 đối với KAN và 15,2 đối với MLP: chênh nhau ít. **Hạn chế của phân rã tuần tự:** khi hệ tuyến tính hóa gần mất ổn định, hai số hạng lớn triệt tiêu nhau và khó diễn giải; với Chebyshev hai số hạng là +1608 và −1543. Đề xuất cho GĐ5: báo cáo lan truyền ròng, MSE(e) − MSE(ε), làm số chính; tách tuyến tính/phi tuyến chỉ là số phụ; thêm tốc độ tăng hữu hạn thời gian của tích Jacobian dọc quỹ đạo (kiểu số mũ Lyapunov). Pilot GĐ1 chỉ đo chuẩn Jacobian *một bước*, không đủ để kết luận về kênh 2.

### 6.3 Phản thực tế chéo: giả thuyết "KAN có ε lớn hơn" của GĐ1

MSE(e^lin) (Z, ×100) khi dùng ánh xạ lan truyền tuyến tính của mô hình A cho chuỗi ε của mô hình B:

| Lan truyền \ ε của | KAN-bspline | MLP |
|---|---|---|
| KAN-bspline (h14 / h30) | 18,4 / 51,9 | 58,0 / 243,6 |
| MLP (h14 / h30) | 10,4 / 19,7 | 11,4 / 20,5 |

- MLP lan truyền chuỗi ε của KAN thì **không tệ hơn** lan truyền chuỗi ε của chính nó. Vậy chuỗi ε của KAN không "xấu" hơn, và giả thuyết dẫn đầu của GĐ1 **bị bác bỏ** trong cấu hình mới.
- Ánh xạ tuyến tính hóa của KAN khuếch đại mạnh những hướng mà ε của MLP có nhưng ε của chính KAN tránh được. Một cách giải thích có thể: KAN đã học được những hướng mà nó tự gây sai số. Đây mới là quan sát, chưa giải thích được. Phép so sánh này cũng chịu hạn chế ở mục 6.2: tuyến tính hóa của KAN gần mất ổn định.

### 6.4 Kênh 4: phương sai ước lượng (giữa các seed)

| Mô hình | EV h1 | EV h30 | T_30 = EV(30)/EV(1) | Tỷ trọng EV trong MSE ở h30 | MSE của trung bình seed ở h14 / h30 |
|---|---|---|---|---|---|
| MLP đệ quy | 0,15 | 5,41 | 37 | 30% | 9,44 / 12,6 |
| KAN-bspline đệ quy | 0,24 | 9,60 | 40 | **47%** | **8,20 / 10,7** |
| KAN-rbf đệ quy | 0,13 | 10,5 | 81 | 45% | 9,16 / 12,9 |
| KAN-cheb đệ quy | 0,15 | 44,5 | 307 | 65% | 11,3 / 24,3 |
| KAN-bspline + phạt 0,3 | 0,17 | 3,44 | 21 | 26% | 8,26 / 9,94 |
| MLP Direct | 0,08 | 0,30 | 3,5 | 2% | — |
| KAN-bspline Direct | 0,07 | 0,50 | 7,3 | 4% | — |

(Z, ×100. EV ở Direct chiếm dưới 5%: không có kênh khuếch đại.)

**Đây là phát hiện quan trọng nhất của pilot.**
- **Trung bình của 5 seed KAN-bspline tốt hơn trung bình của 5 seed MLP** ở h14 và h30 (10,7 so với 12,6). Toàn bộ phần KAN thua MLP (20,3 so với 18,0) **nằm ở EV** (9,6 so với 5,4).
- Nói cách khác, từng KAN riêng lẻ không lệch hơn MLP. Các KAN huấn luyện từ seed khác nhau học những hàm khác nhau ở mức đủ để rollout khuếch đại sự khác biệt lên khoảng 40 lần. Điều này khớp với giả thuyết của GĐ2, mục 2.2: tính cục bộ của spline (Liu et al.) cộng với hệ số ở ô ít dữ liệu cho phương sai cục bộ cao.
- Phạt độ cong giảm EV ở h30 từ 9,6 xuống 3,4, và giảm hệ số khuếch đại T_30 từ 40 xuống 21. Nó gần như không đổi MSE của trung bình seed ở h14. **Phạt độ cong hoạt động chủ yếu qua kênh 4**, đúng như cơ chế "liên kết các hệ số lân cận" của P-spline (GĐ2, mục 3.2, lý do thứ hai), chứ không qua kênh 3.
- **Giới hạn:** EV ở đây là phương sai do seed (khởi tạo và tối ưu), chưa phải phương sai do lấy mẫu dữ liệu như Green 2025. GĐ5 cần block bootstrap.

### 6.5 Kênh 5: rời miền

| Mô hình | Probe AUC h14 / h30 | kNN tự sinh/thật h30 | Ô thưa: thật / tự sinh h30 |
|---|---|---|---|
| Ridge | 0,82 / 0,82 | 0,66 | 0,040 / 0,008 |
| MLP | 0,90 / 0,96 | 0,91 | 0,040 / 0,021 |
| KAN-bspline | 0,76 / 0,80 | 0,99 | 0,040 / 0,041 |
| KAN-rbf | 0,82 / 0,92 | 1,13 | 0,040 / 0,069 |
| KAN-cheb | 0,80 / 0,86 | 1,47 | 0,040 / 0,132 |

- **Với B-spline, giả thuyết "rollout đi vào ô thưa" không được ủng hộ:** tỷ lệ ô thưa của trạng thái tự sinh (0,041) bằng của trạng thái thật (0,040), và khoảng cách kNN không tăng. Với RBF và Chebyshev thì có rời miền ở h30, và trùng với các trường hợp phân kỳ.
- Probe AUC của Ridge và MLP *cao hơn* KAN, dù chúng tích lũy ít hơn. Như đã cảnh báo ở mục 1.4, probe chủ yếu nhận ra trạng thái tự sinh mượt hơn trạng thái thật (kNN < 1 tức là gần dữ liệu train hơn). Vì vậy **probe không dùng được làm thước đo kênh 5 cho bài toán này**. Đề xuất cho GĐ5: dùng kNN và tỷ lệ ô thưa làm thước đo chính; nếu giữ probe thì phải so với probe trên một mô hình "hoàn hảo có nhiễu".

### 6.6 Phạt độ cong: đánh giá theo yêu cầu của GĐ2

| Tiêu chí (GĐ2, mục 3.2) | Kết quả | Kết luận |
|---|---|---|
| (a) Độ cong của KAN có lớn hơn MLP không? | Phần chẵn từng bước của KAN gấp khoảng 10 lần MLP (0,38 so với 0,03 ở h30), nhưng chỉ chiếm 2% MSE | Lớn hơn, nhưng **không phải nguồn chính** |
| (b) Phạt độ cong có giảm *phần vượt so với Direct* ở cùng độ chính xác 1 bước không? | h1 gần như giữ nguyên (0,513 → 0,506). Phần vượt ở h30 giảm từ 8,62 xuống 1,69 (×100, Z); h1–30 giảm từ 1,090 xuống 0,984. Tốt hơn ở **3/3 fold** (h1–30: 1,106 → 1,046; 1,130 → 1,016; 1,033 → 0,890) và ở **14/15 cặp (fold, seed)** | **Có**, ở mức pilot |
| Cơ chế | Giảm EV (kênh 4) và giảm lan truyền tuyến tính hóa. Kênh 1 và kênh 3 thay đổi ít | Cơ chế **khác** với giả thuyết ban đầu (kênh 3) |
| So với các baseline | KAN có phạt (0,984) tốt hơn MLP (1,047), nhưng **vẫn thua Ridge** (0,890) | Báo cáo trung thực |

**Phản biện tự đặt ra:**
1. **Đây có thể chỉ là regularization chung.** Một phạt L2 trên hệ số spline, hoặc weight decay mạnh hơn, có thể cho kết quả tương tự. Pilot chưa có đối chứng này, nên **chưa được nói "độ cong" là then chốt**. Đối chứng bắt buộc cho GĐ5: phạt L2 trên hệ số với λ chọn cùng cách; và MLP với weight decay chọn theo rollout val, để công bằng.
2. **Trung bình nhiều seed là đối thủ trực tiếp của kênh 4.** Trung bình 5 KAN không phạt cho MSE 10,7 ở h30, tốt hơn *một* KAN có phạt (13,4). Nếu đóng góp RQ2 là "giảm phương sai ước lượng", phải so với trung bình seed ở cùng ngân sách tính toán. Đóng góp có thể bảo vệ: phạt độ cong đạt phần lớn lợi ích của ensemble với chi phí của một mô hình, và có thể kết hợp với ensemble (trung bình seed của mô hình có phạt: 9,94).
3. λ mới chỉ thử 2 mức, chưa chọn theo val. λ = 0,3 gần như "là phẳng" các hàm basis (R giảm từ 0,18 xuống 0,003), tức KAN có phạt tiến gần một mạng *nền SiLU cộng hàm gần tuyến tính*. Cần kiểm tra xem lợi ích có đến từ việc KAN bị đẩy về gần MLP/tuyến tính không. Nếu đúng vậy thì thông điệp là "càng gần tuyến tính càng tốt", nhất quán với việc Ridge thắng.

### 6.7 Chạy lại với phạt đúng toàn bộ φ (stage P, 2026-12)

**Lý do.** Phạt ở mục 6.6 chỉ tính phần basis; trọng số nhánh SiLU w_oi gánh được độ cong mà không bị phạt. Đây đúng là khiếm khuyết Bagrow 2026 (mục 7) chỉ ra ở Cang et al. 2024. `KANLayer.curvature()` nay phạt φ_oi(u) = w_oi·silu(u) + Σ c_oin·B_n(u). Self-check có thêm kiểm tra nhánh SiLU bị phạt. Chạy `p4_pilot.py ... P <fold> 15 1 0.1 0.3 1` (KAN-bspline, 5 seed, 3 fold, khoảng 25–50 phút mỗi fold); so sánh bằng `pilots/p4P_compare.py`, kết quả ở `pilots/results/p4P_report.txt`. Các mô hình khác lấy từ pilot B (mã không đổi). Thang R mới khác thang cũ, nên λ hai bản không so trực tiếp được.

| Mô hình (đệ quy) | h1 | h14 | h30 | h1–30 | Vượt Direct h30 (Z ×100) | EV h30 | MSE(TB seed) h30 | Thắng KAN gốc (fold, seed) |
|---|---|---|---|---|---|---|---|---|
| Ridge | 0,482 | 0,909 | 1,012 | **0,890** | −1,13 | — | — | — |
| MLP | 0,505 | 1,053 | 1,295 | 1,047 | 6,33 | 5,41 | 12,61 | — |
| KAN-bspline | 0,513 | 1,075 | 1,362 | 1,090 | 8,62 | 9,60 | 10,71 | — |
| + phạt cũ λ 0,3 | 0,506 | 0,990 | 1,137 | 0,984 | 1,69 | 3,44 | 9,94 | 14/15 |
| + phạt φ đủ λ 0,1 | 0,506 | 1,008 | 1,187 | 1,006 | 2,36 | 3,48 | 10,57 | 12/15 |
| + phạt φ đủ λ 0,3 | 0,498 | 0,959 | 1,069 | 0,948 | −0,03 | 2,33 | 9,33 | 15/15 |
| + phạt φ đủ λ 1 | **0,489** | 0,939 | 1,044 | 0,927 | −0,51 | 1,87 | 9,30 | 15/15 |

h1–30 theo fold (λ = 1 / KAN gốc / Ridge): 2020H2 0,993 / 1,106 / 0,950; 2021H1 0,943 / 1,130 / 0,861; 2022H2 **0,846** / 1,033 / 0,859. Rollout val cũng chọn λ = 1 ở cả 3 fold (ví dụ 2020H2: 0,154 → 0,110), nên chọn λ theo val nhất quán với kết quả test.

**Đọc kết quả:**
1. Phạt đúng mạnh hơn phạt cũ ở mọi h. Với λ ≥ 0,3, **phần vượt so với Direct biến mất**: rollout của KAN có phạt không còn thua Direct cùng kiến trúc. EV ở h30 giảm khoảng 5 lần (9,6 → 1,9); MSE của trung bình seed cũng giảm (10,7 → 9,3). Phạt vì vậy giảm cả phương sai lẫn một phần thiên lệch, không chỉ phương sai như kết luận ở 6.6.
2. h1 cũng tốt hơn (0,513 → 0,489), nên lợi ích không phải đánh đổi độ chính xác 1 bước.
3. **Vẫn thua Ridge** ở 2/3 fold; thắng Ridge nhẹ ở 2022H2. Phản biện 3 của mục 6.6 mạnh hơn: R ở λ = 1 chỉ còn 0,0006, tức mọi φ gần tuyến tính. Mô hình tốt dần **khi tiến về tuyến tính**, và Ridge tuyến tính là tốt nhất. Đây là giả thuyết chính cần kiểm tra ở GĐ5: KAN có phạt có còn phi tuyến có ích không, hay chỉ là một Ridge kém hơn.
4. λ tốt nhất nằm ở **biên lưới thử**; cần thử λ ∈ {3, 10, 30} để thấy điểm gãy. **Đã chạy, xem 6.8.**
5. Vẫn chưa có đối chứng L1.5 (LipKAN) hay L2 trên hệ số, nên vẫn **chưa được nói "độ cong" là then chốt**. **L1.5 đã chạy, xem 6.8; L2 vẫn chưa.**

### 6.8 Mở rộng λ và đối chứng L1.5 của LipKAN (stage P tiếp, 2026-12)

**Thiết lập.** Cùng cấu hình 6.7 (KAN-bspline, đệ quy, 5 seed, 3 fold). (a) Phạt độ cong toàn bộ φ, λ ∈ {3, 10, 30}: `p4_pilot.py ... P <fold> 15 1 curvature c 3 10 30`, ghi `p4Pc_*`. (b) Phạt L1.5 = Σ_lớp Σ_o ‖W_o‖_F, λ ∈ {0,001; 0,003; 0,01; 0,03}: `... P <fold> 15 1 l15 L ...`, ghi `p4PL_*`. **Hai giả định của ta khi cài L1.5:** LipKAN không ghi rõ chiều chuyển vị của ‖Wᵀ‖_{2,2,1}; ta nhóm theo nơ-ron ra, tương tự ‖Wᵀ‖_{2,1} của Bartlett et al. 2017; và gộp trọng số nhánh SiLU vào nhóm cho khớp với phạt độ cong (LipKAN chỉ phạt hệ số basis). Thang: lúc khởi tạo L1.5 ≈ 13 còn R ≈ 0,14, nên lưới L1.5 tương ứng vùng λ_curv khoảng 0,1–3. Thời gian 1,5–2,7 giờ mỗi fold (6 tiến trình song song). Báo cáo đầy đủ: `pilots/results/p4P_report.txt`.

| Mô hình (đệ quy) | h1 | h14 | h30 | h1–30 | Vượt Direct h30 | EV h30 | MSE(TB seed) h30 | R | Thắng KAN gốc |
|---|---|---|---|---|---|---|---|---|---|
| Ridge | 0,482 | 0,909 | 1,012 | **0,890** | −1,13 | — | — | — | — |
| KAN-bspline | 0,513 | 1,075 | 1,362 | 1,090 | 8,62 | 9,60 | 10,71 | 0,176 | — |
| + độ cong λ 1 | 0,489 | 0,939 | 1,044 | 0,927 | −0,51 | 1,87 | 9,30 | 6e-4 | 15/15 |
| + độ cong λ 3 | 0,483 | 0,915 | 1,010 | 0,901 | −1,29 | 1,25 | 9,15 | 1e-4 | 15/15 |
| + độ cong λ 10 | 0,483 | 0,919 | 1,017 | 0,905 | −0,98 | 1,32 | 9,39 | 1e-5 | 15/15 |
| + độ cong λ 30 | 0,483 | 0,920 | 1,016 | 0,905 | −1,00 | 1,38 | 9,31 | 2e-6 | 15/15 |
| + L1.5 λ 0,001 | 0,498 | 0,983 | 1,207 | 0,990 | 3,42 | 4,78 | 10,33 | 0,125 | 14/15 |
| + L1.5 λ 0,003 | 0,510 | 0,976 | 1,092 | 0,984 | 0,44 | 1,50 | 10,63 | 0,030 | 13/15 |
| + L1.5 λ 0,01 | 0,514 | 0,992 | 1,091 | 1,001 | 0,38 | 0,01 | 12,06 | 3e-5 | 12/15 |
| + L1.5 λ 0,03 | 0,514 | 0,993 | 1,092 | 1,001 | 0,38 | 0,00 | 12,06 | 4e-6 | 12/15 |

h1–30 theo fold, **λ chọn theo rollout val** (độ cong → λ 10 ở cả 3 fold, 2022H2 hòa với λ 30; L1.5 → 0,003 / 0,003 / 0,001):

| Fold | Độ cong (λ val) | L1.5 (λ val) | KAN gốc | Ridge |
|---|---|---|---|---|
| 2020H2 | 0,981 | 0,990 | 1,106 | **0,950** |
| 2021H1 | 0,908 | 1,052 | 1,130 | **0,861** |
| 2022H2 | **0,826** | 0,859 | 1,033 | 0,859 |
| TB | 0,905 | 0,967 | 1,090 | **0,890** |

**Đọc kết quả:**
1. **Phạt độ cong bão hòa từ λ ≈ 3.** h1–30 ở khoảng 0,90 với λ 3–30; R giảm tiếp 50 lần nhưng sai số không đổi. Điểm gãy không xuất hiện trong lưới: tăng λ không làm hỏng mô hình. Cách hiểu (giả thuyết): khi R ≈ 0, mọi φ gần như tuyến tính trên [−1, 1], nên KAN đã thành mô hình gần tuyến tính; λ lớn hơn không còn gì để ép. Lưu ý R chỉ đo trên [−1, 1], ngoài khoảng đó nhánh SiLU và đoạn spline mở rộng vẫn có thể cong.
2. **L1.5 thua phạt độ cong ở mọi λ và ở 3/3 fold khi chọn λ theo val** (TB 0,967 so với 0,905). L1.5 tốt nhất (0,984) còn kém phạt độ cong λ 0,3 (0,948).
3. **L1.5 có hai chế độ, không có vùng giữa tốt.** λ ≤ 0,003: còn phi tuyến (R 0,03–0,12) và EV giảm, nhưng thiên lệch không giảm (MSE TB seed 10,3–10,6 so với 10,7). λ ≥ 0,01: mô hình **sụp về persistence**: đầu ra sai phân ≈ 0, EV = 0, mọi seed như nhau, và h1–30 trùng persistence theo từng fold (1,020 / 1,066 / 0,917 so với persistence 1,019 / 1,067 / 0,915). Nguyên nhân: chuẩn nhóm kéo cả một nơ-ron ra về 0, kể cả phần tuyến tính có ích; còn phạt độ cong để nguyên phần tuyến tính.
4. Kết luận cho RQ2: **trên pilot này, lợi ích đến từ việc ép φ về dạng tuyến tính, không phải từ việc thu nhỏ hệ số.** Đây là bằng chứng ủng hộ "độ cong" (hình dạng) hơn "chuẩn" (độ lớn), ở mức 3 fold × 5 seed. Chưa có L2 thuần trên hệ số; nhưng Adam đã có weight_decay 1e-4 ở mọi mô hình.
5. Phản biện chính vẫn đứng, và mạnh hơn: KAN tốt nhất là KAN **gần tuyến tính**, và Ridge vẫn tốt hơn ở TB (0,890 so với 0,905) và 2/3 fold; KAN chỉ thắng ở 2022H2 (0,826 so với 0,859). Chênh lệch giờ nhỏ (khoảng 1,7%). Câu hỏi GĐ5: phần dư phi tuyến nhỏ còn lại có ích ở chế độ nào (fold 2022H2?), hay chỉ là nhiễu.

---

## 7. Quyết định chốt GĐ4 (người dùng đồng ý toàn bộ đề xuất, 17/12/2026)

1. **Trọng tâm RQ1:** giữ khung 5 kênh nguyên vẹn; *giả thuyết dẫn đầu* trong đề cương là **kênh 4** (phương sai ước lượng khuếch đại qua rollout); ghi rõ kênh 3 đã đo và nhỏ.
2. **Khung đo:** lan truyền ròng là số chính; tách tuyến tính/phi tuyến là số phụ; thêm tốc độ tăng của tích Jacobian; probe chỉ vào phụ lục.
3. **RQ2:** phạt độ cong trên toàn bộ φ là ứng viên chính. Đối chứng bắt buộc: L1.5 (LipKAN) và trung bình seed; L2 thuần tùy chọn. Đóng góp diễn đạt là "đưa KAN đệ quy về ngang Ridge và hết thua Direct", **không** phải "KAN thắng". λ chọn theo rollout val trong lưới có λ ≥ 3 (mục 6.8).
4. **Cấu hình chính:** mục tiêu sai phân, L = 15; L = 7 làm độ nhạy.
5. **Chebyshev:** giữ, kèm nhánh kiểm soát B-spline trên tanh ở GĐ5.
6. **Nhóm so sánh RQ2** (rollout loss, scheduled sampling, DaD): pilot ở **GĐ5**, vì là phương pháp chuẩn, không phải đóng góp. (Câu này mục 7 cũ chưa nêu nghiêng rõ; ghi theo cách đặt câu hỏi — người dùng có thể đổi.)
7. **Tài liệu:** COMPSAC 2026 trích ở mức tóm tắt (hoặc xin bản tác giả nếu được); Cang 2024 và Zheng 2025 đã xử lý (mục 5).

**Việc mang sang GĐ5:** chạy đủ 6 fold; nhóm so sánh RQ2; nhánh B-spline-tanh; tùy chọn L2 thuần; chạy lại phân rã kênh 1–5 và phản thực tế với phạt toàn bộ φ (bảng 6.2–6.5 vẫn dùng phạt cũ); kiểm tra lại có giữ biến DO hay không (từ GĐ3); kiểm tra KAN có phạt còn phi tuyến có ích ở chế độ nào (vd. fold 2022H2).

## 8. Giới hạn của pilot GĐ4
- 3/6 fold, 5 seed (đệ quy) và 3 seed (Direct), không có kiểm định thống kê. λ chưa được tinh chỉnh. Mọi mạng dùng một cấu hình cố định: 8 nơ-ron ẩn cho KAN, 64 cho MLP, lr 3e-3, weight decay 1e-4, full-batch.
- Dừng sớm theo rollout làm mọi mạng có checkpoint tốt nhất ở epoch khoảng 30–270, tức gần trạng thái khởi tạo. Kết luận có thể khác với chế độ huấn luyện khác (mini-batch, lr nhỏ hơn). Ở GĐ5 nên thử ít nhất một chế độ khác.
- Phân rã tính trên thang Z; RMSE tính trên thang gốc. Thứ hạng giữa các mô hình giống nhau ở cả hai thang.
