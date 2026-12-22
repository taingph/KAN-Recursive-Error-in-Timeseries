# Giai đoạn 1 — Định hình vấn đề & câu hỏi nghiên cứu

> **Ghi chú khi viết luận văn (22/12/2026).** Tài liệu này là bản ghi quyết định tại thời điểm chốt. Khi mâu thuẫn: `results_tables.md` và `handover_writing.md` được ưu tiên.
> - RQ1: mốc "Direct" được thực hiện bằng **MIMO**, không phải Direct thật (GĐ5 mục 2.4). Khung 5 kênh giữ nguyên; kênh 2 đo bằng S_h.
> - RQ2: scheduled sampling và DaD đã bỏ (GĐ5 mục 4); chỉ còn rollout loss K = 14 làm nhóm so sánh.
> - RQ3: bỏ LSTM và seasonal-naive năm (GĐ5 mục 2). "Ngân sách tham số tương đương" nghĩa là khoảng 13–15 nghìn tham số (GĐ5 mục 1).
> - Bảng pilot và kết luận 1–4 dùng cấu hình cũ (nội suy hai phía, dự báo mức, không log). **Không trích số ở đây làm kết quả**; GĐ4 mục 6.1 cho thấy con số "4–8 lần" không còn đúng.

**Trạng thái:** ĐÃ CHỐT (16/12/2026). Giai đoạn tiếp theo: Giai đoạn 2 — Tổng quan tài liệu.

## Lộ trình nghiên cứu

| # | Giai đoạn | Đầu ra |
|---|---|---|
| 1 | Định hình vấn đề & RQ | **Tài liệu này** |
| 2 | Tổng quan tài liệu | `phase2_literature_review.md` — ĐÃ CHỐT 16/12/2026 |
| 3 | Khảo sát & tiền xử lý dữ liệu | `phase3_data.md` — ĐÃ CHỐT 16/12/2026 (`src/preprocess.py`) |
| 4 | Thiết kế phương pháp | `phase4_method.md` — ĐÃ CHỐT 17/12/2026 (`src/kan_family.py`, `src/decompose.py`, `pilots/p4_pilot.py`) |
| 5 | Thiết kế thực nghiệm | `phase5_experiment_design.md` — ĐÃ CHỐT 18/12/2026 (`pilots/p5_pilot.py`) |
| 6 | Kế hoạch & rủi ro | `phase6_plan_risks.md` — ĐÃ CHỐT 18/12/2026 (`src/experiment.py`, `src/vtrain.py`, `pilots/progress6.ps1`; ~5–7 giờ máy trên GPU) |
| → | Thực nghiệm chính + phân tích | XONG 19/12/2026: 1 672 job (lô 1–6); kết quả ở `results_tables.md`; **thực nghiệm đã đóng băng** (git `3e19eb4`) |
| → | Viết luận văn | Khung 9 chương ở `phase6_plan_risks.md` mục 5.2; làm ở phiên riêng |

Nguyên tắc làm việc: chỉ chuyển giai đoạn khi hai bên đồng thuận. Mọi đóng góp đề xuất phải có bằng chứng (tài liệu + pilot) trước khi đưa vào đề cương; điều chưa kiểm chứng ghi rõ là *giả thuyết*. Không có deadline; mục tiêu ở mức luận văn thạc sĩ.

## Quyết định đã chốt

| Hạng mục | Quyết định |
|---|---|
| Đề tài | Dự báo đa bước theo chiến lược đệ quy cho chuỗi thời gian đa biến (đa biến vào – đa biến ra) về chất lượng nước thô sông Sài Gòn bằng họ mạng KAN: đo nguyên nhân sai số tích lũy, cải tiến để giảm sai số tích lũy, so sánh có kiểm soát với baseline |
| Dữ liệu | `data/raw/CLN_SG_V2.xlsx`, theo ngày, dùng 01/02/2017 – 31/12/2022 |
| Biến (PA2 — nước thô) | 13 biến: `pH_Song_SG`, `Man_song_saigon`, `NH3_song_sai_gon`, `pH_vao_nha_may`, `Doduc_vao_nha_may`, `Mn_vao_nha_may`, `Fe_vao_nha_may`, `Mau_vao_nha_may_BK`, `Mau_vao_nha_may_thuc`, `SS_vao_nha_may`, `Dodan_vao_nha_may`, `NH3_vao_nha_may`, `DO_vao_nha_may` (ĐÃ CHỐT ở GĐ3: giữ đủ 13 biến, xem `phase3_data.md`) |
| Cấu trúc bài toán | Hệ đóng: tập biến vào = tập biến ra (nội sinh). Biến ngoại sinh biết trước tương lai = đặc trưng lịch (ngày trong năm, sin/cos) — tùy chọn, quyết định qua ablation |
| Chân trời | H = 14 ngày cho đánh giá chính; rollout tới 30 bước để phân tích đường cong tích lũy |
| "Ít dữ liệu" | **Bỏ** khỏi khung đề tài; chỉ mô tả kích thước dữ liệu ở phần dữ liệu |
| Phương án bị loại | PA1 (toàn bộ 40 biến — over-engineering, lẫn biến điều khiển), PA3 (nước ra — gần nhiễu trắng) |
| Đánh giá | Rolling-origin qua nhiều năm (không dùng một lần chia); Persistence và Ridge là baseline bắt buộc |

### Câu hỏi nghiên cứu

- **RQ1 — Đo nguyên nhân** *(viết lại 16/12/2026 theo GĐ2, mục 3.1)*. Phân rã phần sai số mà KAN đệ quy mất thêm so với Direct thành năm kênh:
  1. độ lệch 1 bước (thiên lệch và phương sai, kể cả cấu trúc tương quan giữa các biến);
  2. lan truyền bậc nhất qua Jacobian theo đầu vào;
  3. độ cong của mô hình nhân với phương sai 1 bước (số hạng bậc 2, Ben Taieb & Atiya 2016);
  4. khuếch đại phương sai ước lượng qua Jacobian theo tham số (Green et al. 2025), đo bằng độ phân tán giữa các seed/bootstrap;
  5. mức rời miền dữ liệu quan sát theo độ sâu rollout (Green et al. 2026), xét cùng mật độ dữ liệu trên lưới spline.

  Đặt cạnh MLP và Ridge để xác định kênh nào đặc thù cho KAN. Đóng góp là áp dụng và mở rộng khung có sẵn sang nhiều kiến trúc, đa biến và chân trời dài; không đề xuất khung mới.
- **RQ2 — Cải tiến.** Can thiệp nhắm vào nguồn mà RQ1 chỉ ra (thứ tự chốt ở GĐ2: (1) phạt độ cong spline — ứng viên chính, giả thuyết; (2) rollout loss / scheduled sampling / DaD — nhóm so sánh; (3) chọn mô hình theo sai số rollout trên validation — quy trình bắt buộc, không phải đóng góp; regularization Jacobian/Lipschitz đã bị loại). Mỗi ứng viên phải qua kiểm tra tài liệu (GĐ2) và pilot (GĐ4) trước khi thành đóng góp.
- **RQ3 — So sánh có kiểm soát.** KAN cải tiến so với Persistence, seasonal-naive, VAR/Ridge, MLP, LSTM/GRU, KAN gốc, chiến lược Direct/MIMO — cùng tiền xử lý, ngân sách tham số tương đương, nhiều seed, kiểm định thống kê — ở những chân trời nào.

Mục tiêu (2) của định hình ban đầu đổi từ "giảm *khuếch đại* sai số" thành "giảm *sai số tích lũy*", vì pilot chưa ủng hộ giả thuyết khuếch đại.

## Bằng chứng (pilot)

Mã: `pilots/`. Kết quả: `pilots/results/`. Chạy: `uv run --no-project --with pandas --with openpyxl --with numpy --with torch python pilots/<script>.py <xlsx> pilots/results`. Theo dõi tiến độ: `pilots/progress.ps1 -Log <log> -Total <n>`.

**Dữ liệu (EDA nhanh)**
- 2191 ngày liên tục, 49 biến. Loại 9 biến hỏng (`Al_*`, `Nongdo_Jartest_Phen`, `Mau_ra`, `SS_ra`, `NH3_sau_loc`, `NH3_ra`, `Fe_ra`). Số 0 được dùng thay ô thiếu (pH = 0; tháng 1/2017 nhiều nhóm = 0).
- Liều PAC tương quan 0,70 với độ đục nước vào → biến điều khiển của người vận hành, không phải động lực tự nhiên.
- Năm 2022 dịch mức trung bình ~0,57 độ lệch chuẩn so với train, nhưng chỉ 0,9% giá trị nằm ngoài khoảng train.

**Pilot tuyến tính (Ridge, 40 biến và các nhóm)** — Persistence rất mạnh; ở mô hình tuyến tính, đệ quy *không* tệ hơn Direct.

**Pilot vòng 1** (`pilot_gate.py`, KAN/MLP chưa tinh chỉnh) — KAN kém ngay từ 1 bước, nên chưa kết luận được. Tỷ số h14/h1 là thước đo *sai* (bị chi phối bởi sai số h1).

**Pilot vòng 2** (`pilot_round2.py`, tinh chỉnh trên validation, 2 fold × 3 seed). RMSE (đơn vị std train), fold 2021 / 2022:

| Mô hình | Đệ quy h1 | Đệ quy h14 | Direct h14 | Đệ quy − Direct @h14 |
|---|---|---|---|---|
| Ridge | 0,48 / 0,47 | 0,88 / 0,96 | 0,89 / 0,93 | ≈0 / 0,03 |
| MLP | 0,49 / 0,48 | 0,91 / 1,00 | 0,88 / 0,98 | 0,03 / 0,02 |
| KAN (tốt nhất) | 0,55–0,56 / 0,59 | 1,00–1,13 / 1,26 | 0,88–0,89 / 1,03 | 0,12–0,24 / 0,23 |

Kết luận rút ra:
1. Sai số tích lũy của KAN đệ quy là có thật, lớn gấp 4–8 lần MLP (KAN Direct thì ngang MLP/Ridge).
2. Không phải do khuếch đại *bậc nhất*: chuẩn Jacobian theo đầu vào của KAN (1,2–1,35) không lớn hơn MLP (1,3–1,66). (Bổ sung từ GĐ2: kết luận này chưa bao trùm kênh độ cong và kênh khuếch đại phương sai ước lượng theo tham số; hai kênh này chưa được đo.) Giả thuyết dẫn đầu: sai số 1 bước của KAN lớn hơn 12–23% (và có thể khác cấu trúc), rồi lan truyền bình thường.
3. Giả thuyết "trôi ra ngoài lưới spline" bị bác bỏ cho dữ liệu này: đầu vào < 0,5% ngoài lưới; tầng ẩn 53–63% ngoài lưới nhưng thêm tanh/LayerNorm không cải thiện.
4. MSE 1 bước trên validation không dự đoán được chất lượng đệ quy → tiêu chí chọn mô hình là biến cần nghiên cứu.
5. Ridge đệ quy tốt nhất/ngang tốt nhất ở mọi chân trời → đóng góp nằm ở hiểu cơ chế và cải tiến trong họ KAN, báo cáo trung thực khoảng cách với baseline.

## Lưu ý & việc mang sang các giai đoạn sau

- **GĐ2:** kiểm tra tính mới của các ứng viên RQ2 cho KAN (rollout loss / scheduled sampling / DAgger "data as demonstrator", Jacobian/Lipschitz regularization, KAN cho time series: TKAN, KAN4TSF/RMoK, các biến thể basis). Tìm công trình về phân rã sai số dự báo đệ quy.
- **GĐ3:** chốt danh sách 13 biến (`Mau_vao_thuc` có thể trùng `Mau_vao_BK`; `DO_vao` AC(1) = 0,52); kiểm tra thay đổi chế độ đo theo năm (`Man_ra` có tỷ lệ số lẻ đổi theo năm); quy tắc xử lý số 0-thay-thiếu chuẩn hơn ngưỡng pH ≤ 3.
- **GĐ4 (bổ sung từ GĐ2):** họ KAN gồm B-spline, RBF (cục bộ), Chebyshev (toàn cục) để kiểm tra giả thuyết "cục bộ + độ cong".
- **GĐ4:** phân rã chính thức thay cho phép ước lượng tỷ lệ thô; kiểm tra cấu trúc sai số (thiên lệch) — chưa làm; kiểm tra chéo KAN tự cài với pykan/efficient-kan.
- **GĐ5:** thước đo chính = phần vượt so với Direct ở cùng độ chính xác 1 bước (không dùng tỷ số h_k/h1); rolling-origin nhiều fold; kiểm định thống kê (vd. Diebold–Mariano); ≥ 5 seed.
- Giới hạn của pilot: 2 fold, 3 seed, không kiểm định thống kê, không đặc trưng lịch, KAN tự cài.
- Ý tưởng "KAN-Rectify" từ phiên cũ đã bị loại — không đưa lại.
