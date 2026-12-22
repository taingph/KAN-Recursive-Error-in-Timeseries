# Giai đoạn 6 — Kế hoạch thực hiện và rủi ro

> **Ghi chú khi viết luận văn (22/12/2026).** Tài liệu này là bản ghi quyết định tại thời điểm chốt. Khi mâu thuẫn: `results_tables.md` và `handover_writing.md` được ưu tiên.
> - Mục 1–4 là kế hoạch và benchmark **trước khi chạy**; dòng "chỉ chạy khi người dùng ra lệnh" đã qua, mọi lô đã xong.
> - Mục 5: kênh 2 đo bằng **S_h** (không phải γ_h).
> - Mục 8 là nhật ký theo thời gian. **Bảng trong lô 1–4 và cờ 2–3 dùng 5 seed**; số cuối (10 seed cho KAN-bspline và MLP) ở `results_tables.md`. Ví dụ KAN gốc h1–30 1,400 → 1,261.

**Trạng thái:** **ĐÃ CHỐT (18/12/2026).** Người dùng đồng ý mọi đề xuất (D1–D6, P1–P4; xem mục 7). Bước tiếp theo: lô 1 của thực nghiệm chính (mục 3, bước 1), chỉ chạy khi người dùng ra lệnh.

**Mã (GĐ6):**
- `src/vtrain.py`: huấn luyện S mạng cùng kiến trúc trong một tensor (`torch.func.vmap`), tương đương với S lần `fit` độc lập; self-check so với `fit` của `p5_pilot.py`.
- `src/experiment.py`: chương trình điều phối (kế hoạch 4 lô, chạy, resume, đánh giá, phân rã, ghi kết quả); `selfcheck`.
- `pilots/run_main.ps1`: khởi động hoặc chạy tiếp một lô ở chế độ chạy ngầm. `pilots/progress6.ps1`: xem tiến độ.
- `pilots/p6_report.py`: kế thừa `p5_report.py` (bảng, đường h, DM–HLN gộp fold, bootstrap hai tầng, Holm).
- `pilots/p6_bench.py`, `pilots/p6_bench.ps1`: benchmark phần cứng; số đo ở `pilots/results/p6_bench.jsonl`.
- Kết quả thử: `archive/results/smoke/` (smoke test 4 lô), `archive/results/calib/` (lô 1 thật trên 1 fold, để hiệu chỉnh thời gian).

Không mở lại quyết định nào của GĐ1–GĐ5. Có một chỗ hai mục của GĐ5 mâu thuẫn nhau (mục 2.4 dưới đây, câu hỏi P1).

---

## 1. Cấu hình máy và benchmark

### 1.1 Cấu hình đo được
| Thành phần | Giá trị |
|---|---|
| CPU | AMD Ryzen 7 5800H: 8 nhân vật lý, 16 luồng, 3,2 GHz |
| RAM | 32 GB |
| GPU | NVIDIA RTX 3050 Ti Laptop, 4 GB VRAM (khoảng 1 GB đã bị desktop dùng), driver hỗ trợ CUDA 13.5 |
| torch | Bản mặc định từ PyPI là **2.16.0+cpu (không nhận GPU)**. Bản `2.14.1+cu130` (index `download.pytorch.org/whl/cu130`) nhận GPU |
| Ổ đĩa | NVMe 512 GB; E: còn khoảng 30 GB trống. Kết quả khoảng 0,32 MB/job, tức khoảng 0,45 GB cho toàn bộ thực nghiệm, nên tốc độ ổ đĩa không phải nút cổ chai và không cần đo |
| Nguồn điện | Chế độ ngủ: không bao giờ (cả cắm sạc lẫn pin) |

### 1.2 Benchmark
Đo trên fold 2022H2 (train dài nhất), tính cả đánh giá rollout val mỗi 10 epoch như `fit`. Đơn vị: **số (mô hình × epoch) mỗi giây của cả máy**. Số càng lớn càng tốt.

**CPU: nhiều tiến trình × số luồng (KAN-bspline 1 bước):**
| Tiến trình × luồng | 1×8 | 2×8 | 3×4 (cách GĐ5) | 4×4 | 8×2 | 8×1 | 12×1 | 16×1 | 8×2, vmap 5 | 16×1, vmap 5 |
|---|---|---|---|---|---|---|---|---|---|---|
| mô hình·epoch/s | 8,7 | 12,2 | 13,9 | 15,0 | 15,3 | 14,9 | 14,8 | 15,1 | 16,1 | 15,7 |

CPU bão hòa ở khoảng **15 mô hình·epoch/s**, dù chia tiến trình và luồng theo cách nào. Gộp 5 mô hình vào một tensor trên CPU chỉ thêm khoảng 7%. Vì vậy đổi cách song song trên CPU không mang lại gì. Cách 3×4 của GĐ5 đã đạt 92% mức trần.

**GPU, gộp S mô hình vào một tensor (vmap), 1 tiến trình:**
| S | 1 | 5 | 15 | 30 | 60 |
|---|---|---|---|---|---|
| KAN 1 bước, mô hình·epoch/s | 13 | 57 | 100 | **122** | 30 (tràn VRAM) |

| Workload, S = 30 | KAN + phạt độ cong | KAN MIMO | MLP (S = 120) |
|---|---|---|---|
| mô hình·epoch/s | 121 | 158 | 1660 |

**GPU, nhiều tiến trình cùng lúc (mỗi tiến trình một group nhỏ):** 3 × (S = 5): 85; 4 × (S = 5): 91; 2 × (S = 15): 106.

**Rollout loss K = 14** (đồ thị tính toán giữ 14 bước, tốn bộ nhớ):
| Cấu hình | CPU 16×1 | CPU 8×2 | GPU S = 1 | GPU S = 2 | GPU S = 3 | GPU S ≥ 15 | 2 tiến trình GPU × S = 2 |
|---|---|---|---|---|---|---|---|
| mô hình·epoch/s | 0,79 | 0,80 | 1,4 | **2,5** | 2,0 | lỗi (hết VRAM) | thrash VRAM, phải dừng |

**GRU** (vmap không hỗ trợ `nn.GRU`): CPU 16×1 đạt 19 mô hình·epoch/s.

### 1.3 Lựa chọn (theo số đo)
1. **Mạng 1 bước và MIMO (MLP, mọi KAN, mọi đối chứng): GPU, gộp mọi seed và mọi siêu tham số dạng trọng số loss (wd, λ) của cùng một (mô hình, fold) vào một tensor, 3 tiến trình GPU chạy song song.** Nhanh hơn toàn bộ CPU khoảng 6–8 lần.
2. **Rollout loss: GPU, 2 mô hình mỗi group, chạy độc quyền GPU** (sau khi các group 1 bước xong).
3. **GRU và baseline tất định (Ridge, VAR, Persistence…): CPU, 12 tiến trình × 1 luồng**, chạy song song với GPU. Giữ lại 4 luồng cho các tiến trình cấp việc cho GPU.

Tính tương đương: Adam là phép toán theo từng phần tử, và loss gộp là tổng các loss riêng, nên gradient của các mô hình không trộn vào nhau. Weight decay coupled của Adam tương đương cộng (wd/2)·‖θ‖² vào loss, nên wd và λ được phép khác nhau giữa các mô hình trong cùng group. Dừng sớm được tính riêng cho từng mô hình. Self-check (`python src/vtrain.py <xlsx>`, 3 mô hình có wd và λ khác nhau, 120 epoch): val lệch tương đối dưới 3·10⁻⁴, epoch dừng trùng khớp, dự báo test lệch tối đa 4,5·10⁻⁴ trên thang Z. Phần lệch này là sai số làm tròn do thứ tự phép cộng khác nhau.

**Đối chiếu với pilot (lô 1 chạy thật trên fold 2022H2, `archive/results/calib/`):** Ridge h1–30 = 0,859, trùng khớp pilot C. MLP + wd 1e-2 cho 0,919 (pilot T: 0,918). KAN-bspline 5 seed cho 1,033 (pilot T, 1 seed: 1,044).

### 1.4 Ước lượng lại thời gian
Lô 1 thật trên fold 2022H2 mất **3,5 phút đồng hồ** (76 job). Các ước lượng dưới đây dựa trên benchmark và lần chạy này. Group chạy tới epoch dừng muộn nhất của các mô hình trong group, nên đã tính phần lãng phí đó.

| Lô | Số job (huấn luyện) | GĐ5 ước tính | GĐ6 ước tính | Cơ sở |
|---|---|---|---|---|
| 1 | 420 (+36 tất định) | 1,9 giờ | **≈ 20–30 phút** | đo trực tiếp 1 fold × 6, fold 2022H2 dài nhất |
| 2 | 390 | 5,8 giờ | ≈ 1–1,5 giờ | 6 group/fold có S = 5–15; phạt làm epoch dài hơn khoảng 1,8 lần |
| 3 | 60 | 7,0 giờ | ≈ 2,5–3 giờ | rollout loss: 15 group × S = 2 × khoảng 800 epoch × 0,8 giây/epoch; GRU chạy song song trên CPU (khoảng 30 phút) |
| 4 | 420 (+18 tất định) | 7,2 giờ | ≈ 1,5–2 giờ | A6 mini-batch chiếm khoảng 40 phút |
| **Cộng** | **≈ 1290** | **≈ 22 giờ** | **≈ 5–7 giờ** | |

Rollout loss chiếm khoảng nửa thời gian. Đòn bẩy nếu cần nhanh hơn: tính B-spline bậc 3 bằng công thức đóng (giảm bộ nhớ đồ thị, cho S lớn hơn), hoặc để CPU nhận thêm group roll14 (CPU đạt khoảng 1/3 tốc độ GPU). Chưa làm, vì 3 giờ chưa phải là vấn đề.

---

## 2. Chương trình điều phối

### 2.1 Đơn vị và định dạng
- **Job** = một lần huấn luyện (hoặc một baseline tất định) = (ablation, mô hình, chiến lược, fold, siêu tham số, seed). ID dạng chữ, ví dụ `main|KAN+curv|rec|2022H2|lam=10|s3`. File kết quả: `results/main/jobs/<sha1(id)[:16]>.npz` kèm `.pt` (trọng số).
- **Nội dung npz:** `meta` (JSON: id, lô, mô hình, fold, seed, siêu tham số, MSE rollout val, epoch dừng, giây, độ cong, **hash code** của 7 file mã, phiên bản torch, thiết bị, mã phiên, thời điểm), `P` (dự báo test, thang Z), `rmse` (h1…h30), `loss` (loss theo gốc (n, 30), dùng cho DM và bootstrap), `diverged` (quy tắc GĐ5 mục 6.4). Với lần đệ quy của Ridge, MLP và các KAN thuộc danh sách GĐ5 mục 9, thêm phân rã 5 kênh: `mse_e`, `mse_eps`, `mse_odd`, `mse_even`, `mse_jd`, `mse_elin`, `bias_*`, `eps_arr` (cho phản thực tế chéo), `knn`, `sparse_roll`, `sparse_true` tại h ∈ {1, 7, 14, 30}, và **`gamma`** (tốc độ tăng tích Jacobian γ_h, GĐ5 mục 6.3: mới viết, có self-check với AR(1)).
- Lưu trọng số giúp phân tích lại về sau (phản thực tế, kênh khác) mà không phải huấn luyện lại.
- **Group** = các job cùng kiến trúc, cùng fold, cùng ablation. wd và λ được khác nhau trong một group; p của dropout, G, L và lịch thì tách thành group riêng. Group tối đa 30 mô hình (roll14: 2).

### 2.2 Chạy, dừng, resume
- Chạy: `powershell -File pilots/run_main.ps1 -Batch <1..4>`, tiến trình chạy ngầm, độc lập với cửa sổ đang mở. Script từ chối khởi động thêm nếu lô cũ còn đang chạy. Có thể thêm `-Extra "--seeds 0-4 --cpu-workers 12 --gpu-workers 3"`.
- Mỗi job ghi file tạm rồi `os.replace`. Thao tác này nguyên tử, nên file npz là dấu "đã xong". Dừng bất kỳ lúc nào (tắt máy, `Stop-Process`): chạy lại cùng lệnh thì job đã có npz được bỏ qua, group chỉ huấn luyện các job còn thiếu.
- **Thêm seed về sau** (theo Q1 của GĐ5): `-Extra "--seeds 0-9"`. Seed 0–4 đã có nên không chạy lại.
- Lỗi: mỗi group được bọc riêng. Traceback ghi vào `errors.jsonl` và các group khác vẫn chạy tiếp. Job lỗi không có npz nên sẽ chạy lại khi resume.
- Lô 4 (ablation) tự đọc siêu tham số đã chọn từ kết quả lô 1–2 (λ, wd: giá trị có MSE rollout val trung bình qua seed nhỏ nhất, theo fold). Lô 4 báo lỗi nếu lô 1–2 chưa xong.
- Tái lập: seed khởi tạo `torch.manual_seed(seed)` giống pilot; torch được ghim `2.14.1+cu130`; mỗi kết quả mang hash của code. Tính không tất định của GPU chỉ ở mức sai số làm tròn (mục 1.3).

### 2.3 Script tiến độ
`powershell -File pilots/progress6.ps1 [-Root results\main]`. Chạy được bất kỳ lúc nào; chỉ đọc file. Ví dụ thật lấy từ smoke test sau khi tiến trình bị dừng giữa chừng:
```
Phien 20261218T174430-2912 | dot 1 | DA DUNG (tien trinh khong con) -> chay lai cung lenh de resume | pid 2912 | device cuda | code 5b85885f4ce1 | torch 2.14.1+cu130
  Dot 1: 21/34 job (62%), chi phi 61% | da chay 1.3 phut
  Dang lam: 9 group đang chờ/chạy | heartbeat 3 s truoc
  Loi: 0 trong phien nay, 0 tong (chi tiet: errors.jsonl; job loi se chay lai khi resume)
```
Script báo: số job xong trên tổng theo từng lô, lô đang chạy, thời gian đã chạy, ETA (theo chi phí ước lượng từng job ở mục 1.4, tốc độ đo trong phiên hiện tại), tiến trình còn sống hay không, heartbeat (cảnh báo nếu quá 5 phút), số lỗi và dòng lỗi cuối của 3 job lỗi gần nhất.

### 2.4 Lệch so với danh sách GĐ5 mục 9
- **KAN + phạt MIMO: chạy đủ lưới λ ∈ {3, 10, 30} (90 lần) thay cho 30 lần với "λ đã chọn ở đệ quy".** Lý do: GĐ5 mục 6.2 ghi "mốc MIMO là KAN + phạt MIMO (**λ chọn riêng theo val**)", còn mục 9 ghi "λ đã chọn ở đệ quy". Hai câu mâu thuẫn nhau. Chạy đủ lưới thì làm được cả hai cách, chỉ tốn thêm khoảng 5 phút GPU, và không phải đợi xong phần đệ quy (câu hỏi P1). Lô 2 vì vậy có 390 lần thay cho 330.
- A1, A2, A3 chạy thêm Ridge tất định (GĐ5 mục 8: "Ridge tất định chạy kèm khi rẻ"). Chi phí khoảng 0.
- Phần có điều kiện (phạt + dropout) là cờ `--conditional`, chỉ chạy khi người dùng đồng ý sau lô 2.

### 2.5 Smoke test (đã chạy, 18/12/2026)
`archive/results/smoke/`: fold 2022H2, seed 0–1, tối đa 60 epoch. Cả 4 lô, mọi loại mô hình và mọi ablation (110 job), không có lỗi.
1. **Dừng giữa chừng và resume:** đang ở lô 1 thì dừng toàn bộ tiến trình khi đã xong 21/34 job. Script tiến độ báo "DA DUNG". Chạy lại thì chỉ còn 13/34 job, **0 job cũ bị ghi lại**, và lô xong.
2. Lô 4 tự chọn λ và wd từ kết quả smoke của lô 1–2.
3. `p6_report.py` đọc kết quả: bảng theo cấu hình và theo fold, cấu hình `sel`, đường h1…h30 (`report_curves.csv`), DM–HLN gộp fold, bootstrap hai tầng, Holm trên C3–C6, và C6 so với ensemble 5 seed. Các con số của smoke test vô nghĩa (60 epoch, 2 seed, 1 fold).
4. Self-check: `python src/experiment.py selfcheck` (số job khớp mục 9, ID duy nhất, γ_h đúng với AR(1) và với ánh xạ dịch thuần, block bootstrap), `python src/vtrain.py <xlsx>` (tương đương với `fit`).

### 2.6 Chưa viết (để sang giai đoạn phân tích)
- MCS (`arch.bootstrap.MCS`, cần `--with arch`) cho bảng RQ3: khoảng 0,5 ngày.
- Bảng phân rã 5 kênh và phản thực tế chéo, đọc từ `mse_*`, `eps_arr` và trọng số `.pt`: khoảng 1 ngày.
- Hình vẽ.

---

## 3. Kế hoạch thực hiện

Không có deadline. Mỗi bước có điểm kiểm tra, và chỉ đi tiếp khi hai bên đồng ý.

| # | Việc | Thời gian | Điểm kiểm tra (go/no-go) |
|---|---|---|---|
| 0 | Chốt GĐ6, cập nhật lộ trình GĐ1 | — | Người dùng trả lời P1–P4 |
| 1 | **Lô 1** (mô hình nền, RQ1, RQ3) | máy 0,5 giờ; phân tích 0,5 ngày | (a) 0 lỗi, mọi cấu hình có đủ 30 job. (b) Ridge và các baseline tất định trùng pilot C (0,880 TB 6 fold). (c) KAN-bspline và MLP nằm trong khoảng pilot ±1 độ lệch chuẩn giữa seed. (d) Số lần phân kỳ của Chebyshev được ghi nhận. Không đạt thì dừng và tìm lỗi trước khi chạy lô 2 |
| 2 | **Lô 2** (RQ2) | máy 1–1,5 giờ; phân tích 1 ngày | (a) Như 1(a). (b) λ được chọn không nằm ở biên lưới: nếu λ = 3 hoặc λ = 30 được chọn ở từ 3/6 fold trở lên thì đề xuất mở lưới (khám phá, ghi rõ). (c) **Nhánh C4**, xem mục 4, rủi ro R1. (d) Quyết định phần có điều kiện (phạt + dropout) |
| 3 | **Lô 3** (GRU, rollout loss) | máy 2,5–3 giờ | (a) Như 1(a). (b) Nếu rollout loss phân kỳ trên test ở hơn 1/5 số job thì báo cáo theo quy tắc phân kỳ, không chạy lại |
| 4 | Quyết định **thêm seed 5–9** cho 4 cấu hình lõi (Q1 của GĐ5) | máy khoảng 1 giờ nếu thêm | Thêm seed nếu khoảng tin cậy bootstrap của C4 hoặc E1 chứa 0 và độ rộng của nó lớn hơn 2 lần hiệu đang đo, tức là thêm seed có thể đổi kết luận (rủi ro R2) |
| 5 | **Lô 4** (ablation) | máy 1,5–2 giờ; phân tích 1 ngày | A3: thứ hạng chính có giữ nguyên khi chỉ dùng dữ liệu sau 04/2019 không (rủi ro R4) |
| 6 | Phân tích đầy đủ: MCS, phân rã 5 kênh, phản thực tế, hình | 3–4 ngày | Mỗi RQ có câu trả lời kèm khoảng tin cậy |
| 7 | Đọc toàn văn các bài thống kê (R5) | 2–3 ngày, **làm song song với bước 1–3**, xong trước bước 6 | Cách cài DM–HLN gộp fold, Holm và MCS khớp với bài gốc |
| 8 | Viết luận văn | 4–6 tuần | Theo khung ở mục 5 |

Tổng thời gian máy khoảng 6–7 giờ (cộng 1 giờ nếu thêm seed). Phần tốn thời gian là phân tích và viết, không phải chạy máy. Thứ tự lô giữ như GĐ5 (1 → 4). Lô 3 có thể chạy trước lô 2 nếu muốn, vì không phụ thuộc lô 2.

---

## 4. Sổ rủi ro

Xác suất và tác động: T (thấp), V (vừa), C (cao).

| # | Rủi ro | XS | TĐ | Dấu hiệu sớm | Phương án dự phòng |
|---|---|---|---|---|---|
| R1 | **L2 hoặc dropout tốt ngang phạt độ cong**, khiến đóng góp thứ hai bị hẹp lại | **C** (pilot T: L2 thắng 2/3 fold, z = −1,4) | C | Sau lô 2: d̄(C4) có dấu không ổn định giữa các fold; khoảng tin cậy bootstrap chứa 0 | **Nhánh A** (C4 có ý nghĩa sau Holm, cùng chiều ở cả hai nhóm fold): giữ đóng góp "phạt hình dạng". **Nhánh B** (không phân định được): viết lại đóng góp thứ hai thành "regularization đưa KAN đệ quy về gần Ridge; phân rã cho thấy nó tác động qua kênh nào". Trọng tâm chuyển sang RQ1 (cơ chế), vốn không phụ thuộc kết cục này. Cả hai nhánh đều báo cáo được vì C4 đã đăng ký trước. **Nhánh C** (L2 tốt hơn có ý nghĩa): báo cáo trung thực; phạt độ cong không phải đóng góp; giữ RQ1 và phân rã của L2 |
| R2 | **Phương sai giữa seed lấn át khác biệt giữa phương pháp** | V–C (độ lệch chuẩn giữa seed 0,021–0,077 mỗi fold, so với hiệu cần đo 0,011–0,015) | C | Độ rộng khoảng tin cậy bootstrap của C4 và E1 lớn hơn 2 lần |d̄| | (1) Thêm seed 5–9 cho 4 cấu hình lõi (bước 4; khoảng 1 giờ máy). (2) RQ1 vốn đã trình bày như ước lượng có khoảng tin cậy. (3) Bản thân phương sai là kết quả của RQ1 (kênh 4), nên báo cáo nó thay vì cố loại bỏ |
| R3 | **Máy bị gián đoạn khi đang chạy dài** (Windows Update, mất điện, đóng nắp, treo GPU) | V | T (nhờ resume) | `progress6.ps1` báo "DA DUNG" hoặc heartbeat quá 5 phút | Resume idempotent đã kiểm tra (mục 2.5). Mỗi lô chỉ 0,5–3 giờ. Trước lô 3: hoãn Windows Update, cắm sạc. Chế độ ngủ đã là "không bao giờ". Một group roll14 mất khoảng 10 phút, nên gián đoạn chỉ mất tối đa khoảng 10 phút công |
| R4 | **Mốc đổi chế độ đo 04/2019** làm lệch kết luận (fold 2020H1 có train hoàn toàn thuộc chế độ cũ) | V | V | Thứ hạng ở 2020H1 khác hẳn các fold khác; A3 đổi thứ hạng | Bảng theo fold luôn có; kiểm tra kết luận khi bỏ 2020H1 (GĐ5 mục 11); A3 ở lô 4. Nếu A3 đổi thứ hạng chính thì ghi là giới hạn và báo cáo riêng các fold 2021–2022. *Giả định cài đặt cần xác nhận (P2):* A3 chỉ bỏ các gốc train có cửa sổ bắt đầu trước 01/04/2019; scaler và mô hình điền vẫn fit trên toàn bộ train của fold |
| R5 | **Nợ đọc toàn văn bài thống kê** (DM 1995, HLN 1997, Quaedvlieg 2021, MCS 2011, Holm 1979, DropKAN 2024) | C (chưa đọc) | V | Hội đồng hỏi chi tiết (băng thông HAC, gộp fold, hướng một phía) | Đọc song song với lô 1–3 (bước 7). Danh sách đã có ở GĐ5 mục 13.5. Ưu tiên: HLN (công thức hiệu chỉnh đang dùng), Quaedvlieg (cơ sở cho việc gộp h1–30), Hansen et al. (tham số MCS). Người dùng tự tải bài qua Scopus bằng các query ở GĐ5 **Cập nhật 19/12:** hạ mức. Kết luận không phụ thuộc chi tiết cài DM, vì bootstrap hai tầng và MCS cho cùng kết luận. Chỉ đọc Diebold (2015, JBES) khi viết chương 4; các bài gốc chỉ cần đọc phần công thức để trích dẫn. Không trích dẫn bài chưa đọc |
| R6 | Mô hình phân kỳ (Chebyshev, rollout loss) chi phối trung bình | V | V | Cột `diverged` | Quy tắc GĐ5 mục 6.4 (TB + trung vị seed, cắt ở 10 × Persistence khi kiểm định) |
| R7 | Kết quả trên GPU khác pilot trên CPU | T | T | Lô 1 không qua điểm kiểm tra 1(b–c) | Đã đối chiếu ở `archive/results/calib` (mục 1.3); toàn bộ thực nghiệm chính chạy trên một bản torch |
| R8 | Thiết kế đã nhìn 3 fold test ở GĐ4 | Đã xảy ra | V | — | Báo cáo riêng 3 fold chưa dùng (GĐ5 mục 5) **Đã kiểm 19/12:** fold chưa dùng không cho kết quả tốt hơn fold đã dùng; C3, C5, C5b vững; C6 không vững (`results_tables.md` mục 6) |
| R9 | Ridge vẫn tốt nhất | C | T | — | Đã chấp nhận ở GĐ5: báo cáo "thu hẹp khoảng cách còn X ± Y" |
| R10 | Lỗi cài đặt trong mã mới (vmap, γ_h, A8) | T | C | Self-check, điểm kiểm tra 1(b–c) | Self-check đã qua; `calib` khớp pilot. Phép thử γ_h trên mô hình thật chưa có mốc so sánh: kiểm tra tính hợp lý ở bước 6 **Đã giải quyết 19/12:** γ_h không có thông tin, đã thay bằng S_h (có self-check AR(1), AR(2)); phản thực tế tái lập đúng e^lin đã lưu |

---

## 5. Khung đề cương luận văn

### 5.1 Ánh xạ RQ → thực nghiệm → chương
| RQ | Câu hỏi | Thực nghiệm (lô, mục GĐ5) | Số liệu chính | Chương |
|---|---|---|---|---|
| RQ1 | KAN đệ quy mất thêm sai số qua kênh nào? | Lô 1: KAN 4 basis, MLP, Ridge, đệ quy + MIMO; lô 2: phân rã sau can thiệp; A6, A8 (lô 4) | E1 (Δ_KAN − Δ_MLP), E2 (EV), lan truyền ròng, γ_h, kNN, phản thực tế; khoảng tin cậy bootstrap | 5 |
| RQ2 | Can thiệp nào giảm sai số tích lũy, và qua kênh nào? | Lô 2 (phạt, L2, L1.5, dropout, trung bình seed, MIMO có phạt), lô 3 (rollout loss), A5 | C3–C6 (DM, Holm), E3, E4 | 6 |
| RQ3 | So với các baseline ở chân trời nào? | Lô 1 + 2 + 3: toàn bộ bảng | Đường h1…h30, MCS, bảng theo fold và theo biến | 7 |
| Độ vững | | Lô 4: A1, A2, A3, A6 | Thứ hạng có đổi không | 7 (mục cuối) |

### 5.2 Cấu trúc chương
1. **Mở đầu:** bối cảnh nước thô sông Sài Gòn; bài toán dự báo đa bước đệ quy; RQ1–RQ3; đóng góp (diễn đạt theo nhánh của R1); phạm vi.
2. **Cơ sở lý thuyết và tổng quan** (GĐ2): chiến lược đa bước (đệ quy, Direct, MIMO); phân rã sai số đệ quy (Ben Taieb & Atiya 2016; Green et al. 2025, 2026); KAN và các basis; can thiệp chống tích lũy sai số; regularization cho KAN; dự báo chất lượng nước.
3. **Dữ liệu** (GĐ3): 13 biến; làm sạch; ô thiếu và mask; mốc đổi chế độ đo 04/2019; mùa vụ và triều; chuẩn hóa; 6 fold rolling-origin.
4. **Phương pháp** (GĐ4, GĐ5): khung 5 kênh; họ KAN; phạt độ cong trên toàn bộ φ và các đối chứng; rollout loss; giao thức (chọn theo rollout val, 5 seed, mask); metric; kiểm định (DM–HLN gộp fold, bootstrap hai tầng, Holm, MCS); họ giả thuyết đăng ký trước; cài đặt (vmap, phần cứng: lấy từ mục 1).
5. **Kết quả RQ1:** khoảng cách KAN–MLP–Ridge; phần vượt so với MIMO; 5 kênh; vai trò của basis (cục bộ hay toàn cục, nhánh tanh); A6, A8.
6. **Kết quả RQ2:** C3–C6 kèm khoảng tin cậy; phân rã sau can thiệp (can thiệp tác động qua kênh nào); rollout loss; E3, E4; A5.
7. **Kết quả RQ3 và độ vững:** bảng tổng hợp, MCS, đường h; theo fold và theo biến (DO, ba biến trạm sông); A1–A3; 3 fold chưa dùng so với 3 fold đã dùng.
8. **Thảo luận:** ý nghĩa của cơ chế; khi nào nên dùng KAN đệ quy; giới hạn (một bộ dữ liệu, MIMO thay cho Direct thật, đã nhìn 3 fold, mốc 2019, chỉ GRU).
9. **Kết luận và hướng phát triển.**

Không có phụ lục (Q3 của GĐ5).

---

## 6. Quyết định đề xuất chốt ở GĐ6
| # | Hạng mục | Đề xuất | Bằng chứng |
|---|---|---|---|
| D1 | Song song | GPU + vmap cho mạng 1 bước (3 tiến trình); roll14 S = 2 độc quyền GPU; CPU 12 × 1 cho GRU và baseline tất định | Mục 1.2 |
| D2 | Phiên bản | torch 2.14.1+cu130 cho toàn bộ thực nghiệm chính | Mục 1.1 |
| D3 | Ngân sách | khoảng 5–7 giờ máy thay cho 22 giờ; giữ nguyên thiết kế GĐ5 | Mục 1.4 |
| D4 | Điều phối | `src/experiment.py` và `progress6.ps1` như mục 2 | Smoke test mục 2.5 |
| D5 | Kế hoạch | Mục 3; điểm kiểm tra sau mỗi lô | — |
| D6 | Đề cương | Mục 5 | — |

## 7. Câu hỏi đã chốt (18/12/2026)

| # | Quyết định |
|---|---|
| P1 | KAN + phạt MIMO chạy đủ lưới λ; λ chọn riêng theo val MIMO (GĐ5 mục 6.2). Lô 2 có 390 lần |
| P2 | A3 giữ cách đã cài: chỉ bỏ gốc train trước 01/04/2019; scaler và mô hình điền vẫn fit trên toàn bộ train của fold. Ghi là giới hạn của A3 |
| P3 | Giữ Q1 của GĐ5: 5 seed trước, quyết định thêm seed 5–9 ở bước 4 |
| P4 | Đồng ý khung đề cương mục 5 |
| P5 (19/12) | C4 diễn đạt theo nhánh B của R1 (mục 8, "Xử lý cờ lô 2"); phạt + dropout không chạy |

Câu hỏi gốc:
- **P1.** KAN + phạt MIMO: chạy đủ lưới λ (390 lần ở lô 2) để giải quyết mâu thuẫn giữa GĐ5 mục 6.2 và mục 9 (đề xuất), hay giữ đúng 30 lần?
- **P2.** A3: chỉ bỏ các gốc train trước 01/04/2019, scaler và mô hình điền vẫn fit trên toàn bộ train (đã cài), hay fit lại cả scaler và mô hình điền chỉ trên dữ liệu sau mốc?
- **P3.** Ngân sách giảm từ 22 giờ xuống khoảng 6 giờ. Có muốn dùng phần dư ngay từ đầu không (ví dụ 10 seed cho 4 cấu hình lõi, thêm khoảng 1 giờ), hay giữ quyết định Q1 (xem 5 seed trước)? Đề xuất: giữ Q1, vì thêm seed sau rất rẻ và runner hỗ trợ sẵn.
- **P4.** Đồng ý khung đề cương ở mục 5 không?

---

## 8. Nhật ký chạy

### Lô 1 (18/12/2026): 456/456 job, 0 lỗi. Điểm kiểm tra: ĐẠT
**Sự cố, đã sửa** (cả hai chỉ chạm vào phần điều phối, không chạm vào phần tính toán):
1. Trên Windows, `os.replace(status.json)` lỗi `PermissionError` khi `progress6.ps1` đang đọc file. Vòng chính bị sập; các worker vẫn chạy tiếp nhưng heartbeat dừng. Đã sửa: thử lại 20 lần, không bao giờ làm sập vòng chính.
2. Mỗi worker CPU (Ridge-MIMO, VAR) tự mở BLAS đa luồng, làm CPU lên 100% và bỏ đói các tiến trình GPU (GPU chỉ dùng 11%). Đây chính là hiện tượng GĐ5 đã ghi. Đã sửa: ghim `OMP/MKL/OPENBLAS_NUM_THREADS=1` trước khi nạp numpy. Sau khi sửa, CPU còn 17%, Ridge-MIMO mất 18 giây thay cho vài phút.

Đã dừng và resume một lần: 301 job đã xong được giữ nguyên. Hash code của chúng là `5b85885f4ce1`; 155 job còn lại có hash `bfc89e5e031f`. Tổng thời gian khoảng 35 phút đồng hồ, trong đó phiên sau khi sửa chỉ mất 7,5 phút.

**Điểm kiểm tra (mục 3, bước 1):**
- (a) Mọi cấu hình đủ 30 job; 0 lỗi.
- (b) Baseline tất định **trùng khớp pilot C** (TB 6 fold h1–30): Ridge 0,880; VAR-OLS 0,925; Ridge-MIMO 0,938; Persistence + lịch 0,974; Persistence 0,997; SNaive15 1,015.
- (c) KAN-bspline (2020H2 / 2021H1 / 2022H2: 1,106 / 1,130 / 1,033) và MLP wd 1e-4 (1,165 / 1,028 / 0,947) nằm trong khoảng của pilot T (1,091 / 1,180 / 1,044 và 1,236 / 1,073 / 0,978).
- (d) Phân kỳ (> 10 × Persistence): KAN-cheb 4/30, KAN-bspline 1/30, MLP wd 1e-4 1/30. Phần lớn ở fold 2020H1.

**Kết quả sơ bộ** (TB 6 fold, h1–30; mới là mô tả, chưa kiểm định):
| Cấu hình (đệ quy) | h1–30 | h14 | h30 |
|---|---|---|---|
| Ridge | **0,880** | 0,893 | 0,993 |
| MLP, wd chọn theo val (1e-3 ở 5/6 fold, 1e-2 ở 2020H1) | 0,896 | **0,890** | **0,975** |
| KAN-bspline-tanh | 1,115 | 1,109 | 1,352 |
| KAN-rbf | 1,156 | 1,098 | 1,517 |
| KAN-bspline | 1,400 | 1,232 | 2,507 |
| KAN-cheb | 4,872 | 1,436 | 24,2 |
| KAN-bspline MIMO | 0,967 | 0,968 | 1,021 |

Ghi nhận cho phân tích (chưa phải kết luận):
1. **MLP sau khi tinh chỉnh wd gần bằng Ridge**, còn hơn Ridge ở h14 và h30. Khoảng cách KAN–MLP của RQ1 vì vậy lớn hơn ở pilot (pilot so với MLP gốc). E1 cần báo cáo cả MLP gốc lẫn MLP có wd (như GĐ5 đã định).
2. Với MLP, wd 1e-2 và 3e-2 kéo mô hình về gần Persistence (0,998 so với 0,997): mức phạt quá mạnh. Lưới wd của KAN + L2 ở lô 2 là {3e-3, 1e-2, 3e-2}. Nếu KAN cũng bị kéo về Persistence ở wd 3e-2, cận trên của lưới vẫn có thông tin; cần xem ở điểm kiểm tra 2(b).
3. Fold 2020H1 rất bất ổn cho mạng đệ quy (KAN-bspline 3,29; MLP wd 1e-4 29,2 do 1 seed phân kỳ). Theo quy tắc mục 6.4 của GĐ5, cần thêm trung vị seed vào `p6_report.py` trước khi viết. Việc này chưa làm.
4. Thứ tự KAN đệ quy: tanh < rbf < bspline < cheb. MIMO của mọi KAN ổn định (0,97–0,98). Phần vượt do vòng phản hồi lớn, đúng như giả thuyết của RQ1.

Báo cáo đầy đủ: `results/main/report_b1.txt`.

### Lô 2 (18/12/2026): 390/390 job, 0 lỗi. Điểm kiểm tra: ĐẠT, kèm 3 cờ cần quyết định
**Vận hành:** với 3 tiến trình GPU và group 15 mô hình có phạt, VRAM chạm 3,86/4 GB và tràn khoảng 650 MB sang bộ nhớ dùng chung, làm group chậm khoảng 2–3 lần. Tôi đã dừng ở 90/390 job và chạy tiếp với `--gpu-workers 2`. Thông lượng gần như không đổi: GPU vẫn ở mức 100%, tức là lô 2 vốn nặng hơn ước tính, vì phạt làm số epoch tăng lên 1100–1900. Thời gian: khoảng 35 phút + 63 phút. Mục 1.4 đã ước tính thấp lô 2 (1–1,5 giờ; thực tế khoảng 1,6 giờ). **Bài học: từ lô 3 trở đi dùng `--gpu-workers 2` khi group có S ≥ 15.**

**Điểm kiểm tra:**
- (a) Đủ 30 job mỗi cấu hình; 0 phân kỳ ở mọi cấu hình của lô 2.
- (b) λ phạt độ cong được chọn theo fold: 30, 10, 10, 10, 10, 30. λ chạm biên ở 2/6 fold, dưới ngưỡng 3/6, nên **đạt**.
- (c) C4: xem bảng dưới.

**Kết quả** (TB 6 fold; DM gộp fold, Holm trên 10 phép thử C3–C6; khoảng tin cậy 95% bootstrap hai tầng với B = 2000, đơn vị ΔRMSE gộp):
| Cấu hình (đệ quy, chọn theo val) | h1–30 | h14 | h30 |
|---|---|---|---|
| Ridge | **0,880** | **0,893** | 0,993 |
| MLP (wd chọn) | 0,896 | 0,890 | **0,975** |
| KAN + phạt độ cong | 0,914 | 0,929 | 1,014 |
| KAN + phạt MIMO | 0,916 | 0,910 | 0,959 |
| KAN + L2 | 0,939 | 0,925 | 1,040 |
| KAN + L1.5 | 0,972 | 0,951 | 1,082 |
| KAN + dropout | 0,993 | 0,979 | 1,149 |
| KAN-bspline gốc | 1,400 | 1,232 | 2,507 |

| Phép thử | h14: p Holm, CI bootstrap | h1–30: p Holm, CI bootstrap |
|---|---|---|
| C3 phạt < gốc | 0,0001; (−0,52; −0,22) | 0,25; (−2,53; −0,41) ← phương sai bị phân kỳ của KAN gốc thổi phồng; chưa cắt ở 10 × Persistence |
| **C4 phạt < L2** | 0,93; (−0,029; 0,032) | **0,010; (−0,098; −0,026)** |
| C5 phạt < L1.5 | 0,87; (−0,069; 0,003) | <0,001; (−0,148; −0,069) |
| C5b phạt < dropout | 0,55; (−0,064; 0,005) | <0,001; (−0,116; −0,052) |
| C6 phạt so với ensemble 5 seed KAN gốc | 0,93 | 0,003 (phạt tốt hơn) |
| E3 phạt − Ridge | +0,026 (0,004; 0,056) | +0,026 (0,001; 0,052) |
| E4 đệ quy − MIMO (cùng phạt) | +0,015 (−0,020; 0,050) | −0,031 (−0,066; 0,001) |

Đọc sơ bộ: ở h1–30, phạt độ cong tốt hơn L2, L1.5 và dropout, với DM sau Holm và khoảng tin cậy bootstrap cùng chiều. Đây là **nhánh A** của R1 ở h1–30. Ở h14 thì chưa phân định được (nhánh B). KAN + phạt hết thua MIMO (E4 chứa 0) nhưng vẫn kém Ridge khoảng 0,026 RMSE (≈ 3%).

**Cờ cần người dùng quyết định trước khi phân tích:**
1. **Lưới L2 chạm biên ở 3/6 fold** (wd = 3e-2 ở 2020H1; 3e-3 ở 2022H1 và 2022H2), tức đạt ngưỡng mở lưới nếu áp cùng quy tắc 2(b) như với λ. C4 có thể thiên vị phạt độ cong vì L2 chưa được tinh chỉnh đủ. Đề xuất: chạy thêm wd ∈ {1e-3} (và 1e-1 nếu cần) cho KAN + L2 làm **kiểm tra độ nhạy, ghi là khám phá**. Khoảng 15 phút máy. Kết quả C4 đăng ký trước vẫn giữ nguyên.
2. **Bảng RMSE (TB biến) và kiểm định (MSE gộp biến) cho thứ hạng ngược nhau ở cặp phạt so với MLP chọn wd**: bảng có MLP 0,896 < phạt 0,914, nhưng DM và bootstrap h1–30 lại nghiêng về phạt (−0,032; CI −0,064 đến −0,002). GĐ5 mục 7.1 giả định hai thước đo cùng thứ hạng; giả định này không còn đúng. Cần tìm nguyên nhân trước khi viết, nhiều khả năng do vài biến hoặc vài gốc có lỗi rất lớn chi phối MSE gộp.
3. **Phần có điều kiện (phạt + dropout):** cả hai đều thắng KAN gốc. Điều kiện thứ hai (phân rã cho thấy hai phương pháp tác động qua kênh khác nhau) chưa được kiểm tra, vì bảng phân rã chưa viết (mục 2.6).

Việc nhỏ còn nợ ở `p6_report.py`: cắt loss ở 10 × Persistence cho cấu hình có phân kỳ khi kiểm định (C3), và thêm trung vị seed.

Báo cáo: `results/main/report_b2.txt`, `results/main/report_b2_E.txt`.

### Khám phá xL2 (18/12/2026; người dùng đồng ý; không đăng ký trước)
KAN + L2 với wd = 1e-3: 30 job (`--batch 5`, tag `xL2`), khoảng 8 phút. Lần chạy này cho **h1–30 = 1,190, kém mọi mức wd khác ở cả 6 fold**, nên không fold nào được val chọn wd 1e-3. Mức chọn theo fold trên lưới 4 mức trùng khớp lưới 3 mức, vì vậy **C4 không đổi**: h1–30 có d̄ = −0,167, khoảng tin cậy bootstrap (−0,098; −0,026). Biên dưới của lưới L2 vì thế không làm thiên lệch C4. Biên trên (3e-2 ở 2020H1) chưa được mở rộng; pilot T cho wd 1e-1 kém hơn ở cả 3 fold. Ghi là giới hạn nhỏ. Báo cáo: `results/main/report_xL2.txt`.

### Lô 3 (18/12/2026): 60/60 job, 0 lỗi, 0 phân kỳ. Điểm kiểm tra: ĐẠT
**Vận hành:** cả 15 group roll14 chạy tuần tự trong cùng một tiến trình GPU. VRAM tăng dần (rò hoặc phân mảnh bộ nhớ đệm), tràn 2,4 GB sang bộ nhớ dùng chung, và tiến độ đứng khoảng 25 phút. Đã sửa: pool GPU dùng `max_tasks_per_child=1`, tức mỗi group chạy trong một tiến trình mới nên VRAM được trả hết. Sau khi chạy tiếp, phần tràn còn khoảng 80 MB. Mỗi group roll14 mất 1,5–4 phút. Thời gian thực khoảng 57 phút + 24 phút, nhanh hơn ước tính 2,5–3 giờ ở mục 1.4.

**Kết quả** (TB 6 fold):
| Cấu hình | h1–30 | h14 | h30 |
|---|---|---|---|
| GRU | 0,919 | 0,948 | 1,010 |
| KAN + rollout loss K 14 | 1,106 | 1,096 | 1,301 |
| (so sánh) KAN + phạt độ cong | 0,914 | 0,929 | 1,014 |
| (so sánh) KAN-bspline gốc | 1,400 | 1,232 | 2,507 |

- Rollout loss − phạt độ cong: +0,24 RMSE, khoảng tin cậy bootstrap (0,16; 0,32). Phạt độ cong tốt hơn rõ rệt.
- Rollout loss − KAN gốc: −1,03 (−2,28; −0,17) ở h1–30. Ở h14, khoảng tin cậy chứa 0 (−0,34; 0,01).
- GRU − Ridge: +0,029 (0,011; 0,047). Ridge tốt hơn.

**Phát hiện liên quan rủi ro R2 (phương sai seed):** seed 0 của rollout loss **tái lập đúng pilot T** (0,992 / 0,970 / 0,887 ở 2020H2 / 2021H1 / 2022H2), nên mã đúng. Nhưng TB 5 seed ở các fold đó là 1,115 / 0,989 / 1,007. Seed 0 là một seed may mắn. Pilot 1 seed của GĐ5 vì vậy đã đánh giá rollout loss quá cao (0,949 so với 1,037 TB 5 seed trên cùng 3 fold). Ghi chú cho chương 6: kết luận của pilot 1 seed không đáng tin với mô hình phương sai cao; đây là bằng chứng trực tiếp cho kênh 4.

Báo cáo: `results/main/report_b3.txt`.

### Lô 4: ablation (18/12/2026): 436/436 job, 0 lỗi, 0 phân kỳ. Điểm kiểm tra: ĐẠT, kèm 1 giới hạn
Chạy với `--gpu-workers 2` và tiến trình GPU mới cho mỗi group; không có sự cố. Thời gian 74 phút. Siêu tham số lấy từ lô 1–2 theo fold: MLP wd 1e-3 (1e-2 ở 2020H1); λ = 10 (30 ở 2020H1 và 2022H2).

| Ablation | KAN + phạt (chính → abl) | KAN gốc | MLP | Ridge | Thứ hạng chính có giữ? |
|---|---|---|---|---|---|
| A1 bỏ lịch | 0,914 → 0,943 | 1,400 → 1,237 | 0,896 → 0,918 | 0,880 → 0,925 | Phạt < KAN gốc: giữ. Ridge và MLP đổi chỗ (MLP 0,918 < Ridge 0,925) |
| A2 L = 7 | 0,914 → 0,922 | 1,400 → 1,129 | 0,896 → 0,897 | 0,880 → 0,889 | Giữ nguyên hoàn toàn |
| A3 sau 04/2019 (4 fold 2021H1–2022H2) | 0,792 → 1,008 | 1,000 → 1,191 | 0,784 → 1,054 | 0,789 → 0,915 | Phạt < KAN gốc: giữ. Ridge thành tốt nhất; MLP rơi xuống dưới KAN + phạt |
| A6 mini-batch | 0,914 → 0,901 | 1,400 → 1,296 | 0,896 → 0,892 | — | Giữ nguyên |
| A5 G = 10 (3 seed) | 0,914 → 0,970 | 1,400 → 1,562 | — | — | Lưới mịn hơn làm cả hai kém đi; khoảng cách phạt − gốc tăng (0,49 → 0,59) |

**A8, kênh 4 theo dữ liệu** (độ lệch chuẩn h1–30 trong từng fold, TB 6 fold):
| | Giữa 5 mẫu block bootstrap | Giữa 5 seed |
|---|---|---|
| MLP | 0,042 | 0,012 |
| KAN gốc | 0,184 | 0,259 |
| KAN + phạt | 0,040 | 0,026 |
Phương sai do dữ liệu và phương sai do seed cùng cho một thứ tự: KAN gốc lớn hơn khoảng 4–5 lần so với MLP và KAN + phạt. Phạt độ cong làm giảm cả hai loại.

**Đọc và giới hạn:**
1. **A3 (rủi ro R4):** mọi mô hình đều kém đi nhiều (Ridge +0,13; MLP +0,27), vì train mất 2–3 năm dữ liệu. A3 trộn lẫn hai tác động, "đổi chế độ đo" và "ít dữ liệu hơn", nên không tách được. Kết luận chính của RQ2 (phạt < KAN gốc) giữ ở mọi ablation. Thứ hạng giữa MLP, Ridge và KAN + phạt **nhạy** với lượng dữ liệu (A3) và với đặc trưng lịch (A1). Ghi là giới hạn ở chương 7.
2. A1: lịch giúp Ridge và MLP, nhưng làm KAN gốc kém đi (1,237 khi bỏ lịch so với 1,400 khi có). Đây là manh mối cho kênh 5 (rời miền), cần xem lại ở chương 5.
3. A2: L = 7 làm KAN gốc tốt hơn nhiều (1,129), các mô hình khác gần như không đổi.

Báo cáo: `results/main/report_b4.txt`.

### Tổng kết thực nghiệm chính
4 lô + khám phá xL2: **1 372 job**, 0 lỗi. Thời gian máy thực khoảng **5,5 giờ**, gồm cả khoảng 1 giờ mất do 3 sự cố vận hành đã sửa (khóa `status.json`, BLAS đa luồng, VRAM tràn hoặc rò). GĐ5 ước tính 22 giờ. Việc còn lại thuộc bước 6 (phân tích): xử lý các cờ của lô 2, MCS, bảng phân rã 5 kênh và phản thực tế, cắt loss ở 10 × Persistence, trung vị seed, hình vẽ; và quyết định thêm seed 5–9 (bước 4).

### Xử lý cờ lô 2 (19/12/2026)
**Cờ 4: cắt loss và trung vị seed (đã sửa `p6_report.py`).** Cấu hình có ≥ 1 job phân kỳ (KAN-bspline, KAN-cheb, MLP đệ quy) được cắt loss ở 10 × Persistence trước khi kiểm định, theo đúng GĐ5 mục 6.4. Bảng RMSE không đổi. Bảng có thêm cột `h1-30_trungvi`. Sau khi cắt, **C3 có ý nghĩa ở cả hai chân trời**: h1–30 có d̄ = −1,91, p Holm < 10⁻⁴, khoảng tin cậy bootstrap (−0,60; −0,31). Các phép thử C4–C6 không đổi.

**Cờ 2: bảng RMSE và kiểm định cho thứ hạng ngược nhau. Đã tìm ra nguyên nhân: trọng số giữa các biến.** Loss của DM (ℓ = TB biến của e² trên thang std train) bị **một biến chi phối: `Dodan_vao_nha_may`** (độ dẫn điện, mặn xâm nhập). MSE của biến này là 4,9–7,2 lần std², gấp 5–70 lần các biến khác, và phần lớn rơi vào fold 2020H1. RMSE theo từng biến (TB fold, seed, h):

| Biến | KAN + phạt | KAN + L2 | MLP (wd chọn) |
|---|---|---|---|
| Dodan (nhà máy) | **1,490** | 1,762 | 1,708 |
| DO (nhà máy) | **1,070** | 1,200 | 1,075 |
| 5 biến nhà máy khác (Fe, SS, NH3, Màu thực, Mn) | tốt hơn L2 | kém nhất | **tốt nhất** |
| pH sông | 0,421 | 0,320 | **0,303** |
| Man sông | 1,050 | **0,975** | 0,995 |
| NH3 sông | 1,811 | **1,788** | 1,821 |

Phạt thắng L2 ở 7/13 biến (9/13 nếu bỏ 2020H1) và thắng MLP ở 4/13 biến. Phạt kém rõ nhất ở **ba biến trạm sông**, đúng ba biến có mốc đổi chế độ đo năm 2019 (GĐ3). Bảng RMSE xếp MLP trên phạt vì mỗi biến có trọng số 1/13; MSE gộp lại xếp phạt trên vì Dodan nặng ký hơn hẳn.

**Độ nhạy của các phép thử đăng ký trước** (`pilots/p6_flags.ps1`; khoảng tin cậy bootstrap của ΔRMSE, âm = phạt tốt hơn):
| Phép thử | Đăng ký trước (MSE gộp, có cắt) | Bỏ fold 2020H1 | Loss tương đối theo biến (e²_v / MSE Persistence_v) |
|---|---|---|---|
| C4 phạt so với L2, h1–30 | **−0,061 (−0,098; −0,026)**, p Holm 0,008 | **−0,046 (−0,085; −0,015)**, p Holm 0,016 | +0,023 (−0,017; 0,065), không ý nghĩa |
| C4, h14 | 0,002 (−0,029; 0,032) | **−0,033 (−0,062; −0,005)**, p Holm 0,033 | **+0,046 (0,014; 0,082): L2 tốt hơn** |
| C5 phạt so với L1.5, h1–30 | **−0,107** | **−0,096** | −0,005 (−0,043; 0,039) |
| C5b phạt so với dropout, h1–30 | **−0,083** | **−0,046** | **−0,148** |
| C6 so với ensemble KAN gốc, h1–30 | phạt tốt hơn (p Holm 0,002) | ngang (p 0,94) | phạt tốt hơn |
| Phạt − Ridge, h1–30 | +0,026 (0,001; 0,052) | +0,010 (−0,007; 0,027) | +0,031 (−0,005; 0,073) |
| Phạt − MLP chọn wd, h1–30 | −0,032 (−0,064; −0,002) | −0,002 (−0,019; 0,019) | **+0,093 (0,061; 0,130)** |

Đọc:
1. **C3 (phạt < KAN gốc) và C5b (phạt < dropout) vững với cả ba cách.**
2. **C4 vững khi bỏ 2020H1** (còn có ý nghĩa thêm ở h14), **nhưng không vững khi đổi trọng số biến.** Loss tương đối dồn trọng số vào các biến mà Persistence đã rất tốt (pH sông), và ở đó L2 và MLP hơn phạt. Kết luận trung thực là: "phạt độ cong tốt hơn L2 theo thước đo đăng ký trước và ở phần lớn biến nhà máy; kém hơn ở ba biến trạm sông. Lợi thế phụ thuộc vào cách tổng hợp giữa các biến." Đây là một dạng của **nhánh B** của R1.
3. So với MLP chọn wd: thứ hạng hoàn toàn phụ thuộc thước đo. Không viết "KAN + phạt tốt hơn MLP".
4. Loss tương đối theo biến là phép thử khám phá, không đăng ký trước. Chỉ dùng làm độ nhạy, không thay số chính.

**Cờ 3: phạt + dropout (có điều kiện) → đề xuất KHÔNG chạy.** Điều kiện của GĐ5 là "phân rã cho thấy hai phương pháp tác động qua kênh khác nhau". Phân rã (TB fold, cấu hình chọn theo val, ×100, thang Z):

| h = 14 | MSE e | Kênh 1 (ε) | Lan truyền ròng | Kênh 3 (even) | EV (kênh 4) | EV/MSE | kNN (kênh 5) |
|---|---|---|---|---|---|---|---|
| KAN gốc | 14,3 | 2,98 | 11,3 | 0,24 | 4,68 | 0,33 | 0,96 |
| KAN + phạt | 8,5 | 2,63 | 5,9 | 0,06 | 0,89 | 0,10 | 0,83 |
| KAN + dropout | 9,5 | 2,82 | 6,7 | 0,09 | 1,13 | 0,12 | 0,90 |
| KAN + L2 | 8,3 | 2,82 | 5,5 | 0,05 | 0,38 | 0,05 | 0,89 |
| MLP (wd chọn) | 7,8 | 2,57 | 5,2 | 0,00 | 0,15 | 0,02 | 0,82 |

Phạt và dropout tác động qua **cùng các kênh**: giảm lan truyền ròng, giảm EV và giảm độ cong theo cùng một mẫu, chỉ khác mức độ. Điều kiện không thỏa nên không chạy phần này. Ghi nhận thêm: cả phạt lẫn L2 đều kéo EV về gần mức của MLP, ủng hộ giả thuyết kênh 4 của RQ1. **γ_h gần 0 ở mọi mô hình** (−0,017 đến 0,003). Với L = 15 và h ≤ 30, ánh xạ dịch cửa sổ chi phối tích Jacobian, nên chỉ số này có thể không có thông tin. Cần xem lại định nghĩa ở bước phân tích, ví dụ chỉ lấy khối Jacobian của đầu ra.

Báo cáo: `results/main/report_flag_{clip,no2020H1,rel}.txt`.

**QUYẾT ĐỊNH (19/12/2026, người dùng đồng ý): C4 diễn đạt theo nhánh B.** Đóng góp thứ hai của luận văn (chương 1 và 6) viết là: *"Phạt độ cong trên toàn bộ φ làm giảm mạnh sai số tích lũy của KAN đệ quy (C3), tốt hơn L1.5 và dropout theo cạnh (C5, C5b), và đưa KAN về mức của MIMO cùng kiến trúc (E4), nhưng vẫn kém Ridge (E3). So với L2 thường, phạt độ cong tốt hơn theo thước đo đăng ký trước và ở phần lớn biến đo tại nhà máy, nhưng kém hơn ở ba biến trạm sông. Lợi thế này phụ thuộc vào cách tổng hợp sai số giữa các biến. Phân rã cho thấy cả hai cách tác động chủ yếu qua kênh 4 (phương sai ước lượng) và qua lan truyền."* Kết luận của GĐ4 "lợi ích đến từ hình dạng, không phải độ lớn" **không** được khẳng định. Chương 6 báo cáo cả ba cách tính ở bảng độ nhạy ở trên. Chương 7 thảo luận ba biến trạm sông cùng với mốc đổi chế độ đo năm 2019.

### Ba việc sau nhánh B (19/12/2026; người dùng đồng ý cả ba)
**1. Lô 6: seed 5–9 chỉ cho KAN-bspline và MLP** (đệ quy + MIMO, MLP đủ 4 mức wd; 300 job, 10,7 phút, 0 lỗi).

Bằng chứng cho lựa chọn (tách độ bất định bootstrap thành phần do seed và phần do gốc test): seed chỉ chiếm 20–30% độ bất định ở C4 và ở phạt − Ridge, nên thêm seed chỉ giảm SE khoảng 11%. Ngược lại, seed chiếm 75–78% ở KAN gốc − MLP gốc. Vì vậy **không** thêm seed cho KAN + phạt và KAN + L2; đây là thay đổi so với "4 cấu hình lõi" của GĐ5.

Kết quả với 10 seed:
- **E1 (Δ_KAN − Δ_MLP, Δ = MSE đệ quy − MSE MIMO, đơn vị ℓ):**
  - So với MLP gốc (wd 1e-4): h1–30 −0,06, khoảng tin cậy (−0,71; +0,61); h14 −0,18, khoảng tin cậy (−0,63; +0,20). Không phân định được, vì MLP gốc cũng rất bất ổn (1 seed phân kỳ, phải cắt loss).
  - So với MLP chọn wd: **h1–30 +1,03 (+0,58; +1,66), h14 +0,72 (+0,44; +1,11).** KAN mất thêm do vòng phản hồi nhiều hơn rõ rệt so với một MLP được tinh chỉnh.
  - Kết luận RQ1: khoảng cách KAN–MLP chủ yếu nằm ở chỗ MLP dễ ổn định bằng weight decay. Mức "tự nhiên" của hai họ khi chưa tinh chỉnh không khác nhau phân định được.
- **C6 (ensemble đăng ký trước = seed 0–4):** không đổi; ở h1–30 phạt tốt hơn, p Holm 0,002. Ensemble rời thứ hai (seed 5–9) cho cùng kết luận (p 0,0007 ở h1–30, không ý nghĩa ở h14). So với ensemble 10 seed thì không còn phân định được (p chưa hiệu chỉnh 0,017 ở h1–30; ở h14 thì ensemble nhỉnh hơn với p 0,04). Diễn đạt: "một KAN có phạt tốt ngang hoặc hơn một ensemble 5 KAN gốc, với chi phí bằng 1/5".
- C3 (so với KAN gốc 10 seed, có cắt loss): vẫn có ý nghĩa ở cả h14 và h1–30. C4, C5, C5b không đổi, vì các cấu hình này không được thêm seed.

**2. S_h thay cho γ_h** (`rollout_sens` trong `src/experiment.py`; self-check: AR(1) cho |a|^h, AR(2) khớp ma trận đồng hành). S_h = trung vị theo gốc của ‖∂x̂_{t+h}/∂s_t · v‖, ‖v‖ = 1, đo qua chính rollout của mô hình. Đã tính cho 1 124 job đệ quy không phân kỳ, lưu ở `results/main/sens/<fid>.npy`, tính lại từ trọng số đã lưu chứ không huấn luyện lại. Lệnh: `python src/experiment.py sens`.

| Cấu hình (đệ quy) | S_1 | S_7 | S_14 | S_30 | CV giữa seed ở h30 |
|---|---|---|---|---|---|
| Ridge | 0,224 | 0,144 | 0,112 | **0,088** | — |
| MLP gốc | 0,226 | 0,170 | 0,158 | 0,183 | 0,21 |
| MLP chọn wd | 0,231 | 0,181 | 0,185 | 0,196 | 0,03 |
| KAN-bspline | 0,247 | 0,235 | 0,243 | 0,301 | 0,13 |
| KAN-rbf | 0,252 | 0,254 | 0,265 | 0,295 | 0,22 |
| KAN-cheb | 0,255 | 0,266 | 0,297 | **0,362** | 0,60 |
| KAN-bspline-tanh | 0,245 | 0,237 | 0,243 | 0,268 | 0,13 |
| KAN + phạt | 0,233 | 0,206 | 0,212 | 0,234 | 0,08 |
| KAN + L2 | 0,248 | 0,232 | 0,232 | 0,244 | 0,03 |
| KAN + dropout | 0,249 | 0,237 | 0,241 | 0,259 | 0,08 |
| KAN + rollout loss | 0,251 | 0,233 | 0,234 | 0,267 | 0,07 |

S_h phân biệt rõ các họ: Ridge co nhiễu (0,22 → 0,09), MLP gần trung tính, KAN khuếch đại (0,25 → 0,30; Chebyshev 0,36). Phạt độ cong giảm độ khuếch đại nhiều nhất trong các can thiệp. Bảng chỉ gồm job không phân kỳ, nên mức khuếch đại thật của KAN gốc còn bị đánh giá thấp. γ_h (theo quỹ đạo thật) giữ trong file nhưng không dùng: nó gần 0 ở mọi mô hình. Ghi chú cho chương 5: kênh 2 cần được đo bằng S_h, không bằng γ_h.

**3. MCS cho bảng RQ3** (`p6_report.py --mcs`, dùng `arch`; α = 0,10, T_max, bootstrap dừng khối 30; nối 6 fold; khoảng 1 000–1 065 gốc).

| | Loss đăng ký trước (MSE gộp, có cắt) | Loss tương đối theo biến (độ nhạy) |
|---|---|---|
| h14, trong MCS | Ridge (tốt nhất), Ridge-MIMO, MLP, KAN + L2, KAN + phạt MIMO, MLP MIMO, **KAN + phạt**, L1.5, KAN MIMO, dropout, GRU, VAR, các baseline naive | MLP (tốt nhất), KAN + phạt MIMO, L2, Persistence, Ridge, …, **KAN + phạt**, dropout |
| h14, bị loại | KAN-rbf, KAN-tanh, rollout loss, KAN-cheb (KAN-bspline sát ngưỡng, p 0,051) | KAN-rbf, KAN-bspline, KAN-tanh, KAN-cheb, rollout loss, VAR, GRU |
| h1–30, trong MCS | Ridge (tốt nhất), GRU, **KAN + phạt**, VAR, Ridge-MIMO, MLP, KAN + phạt MIMO, SNaive15, MLP MIMO, KAN + L2 | Gần như mọi mô hình trừ các KAN gốc đệ quy và rollout loss |
| h1–30, bị loại | KAN MIMO gốc, dropout, L1.5, Persistence (+ lịch), mọi KAN gốc đệ quy, rollout loss | KAN-rbf, KAN-bspline, KAN-tanh, KAN-cheb, rollout loss |

Kết luận RQ3 vững với cả hai cách tính: **mọi KAN đệ quy không regularize, và cả KAN + rollout loss, nằm ngoài tập mô hình tốt nhất; KAN + phạt độ cong nằm trong tập.** Tập này rộng: không phân biệt được Ridge, MLP, GRU và KAN + phạt. Mô hình đứng đầu thì phụ thuộc thước đo: Ridge với MSE gộp, MLP với loss tương đối.

Báo cáo: `results/main/report_final_{mse,rel}.txt`; script `pilots/p6_final.ps1`.

### Bước 6: phân tích (19/12/2026)
Chi tiết trong `docs/results_tables.md`. Script: `pilots/p6_decomp.py` (self-check: tái lập e^lin đã lưu) và `pilots/p6_figs.py`.
- **RQ1:** KAN mất thêm sai số chủ yếu qua **lan truyền**: lan truyền ròng 12,5 so với 5,4 của MLP + wd, trong khi MSE(ε) chỉ là 2,93 so với 2,57.
  - Phần chẵn (độ cong) dưới 2% MSE(e). MSE(e) − MSE(e^lin) âm, nghĩa là cơ chế là độ lợi Jacobian lớn chứ không phải số hạng bậc hai.
  - EV chiếm khoảng 1/3 MSE của KAN gốc.
  - Rời miền chỉ rõ ở Chebyshev.
- **Phản thực tế chéo:** đổi Jacobian làm sai số tăng nhiều hơn đổi ε, cùng chiều với kết luận trên; nhưng tương tác lớn, nên không phân bổ cộng tính được.
- **Cơ chế của phạt độ cong:** giảm S_h và EV. Điều này viết lại cách diễn giải "phạt độ cong vì kênh 3" của GĐ4–5 và cần ghi rõ ở chương 6.

### Đóng GĐ6 (19/12/2026)
**QUYẾT ĐỊNH (người dùng đồng ý): đóng băng thực nghiệm.** Không thêm mô hình, seed, kiểm định hay ablation. Bản chụp code và tài liệu: git `3e19eb4`, repo cục bộ. code_hash `edc29471841f` trùng với lô 6; 5 phiên bản code của lô 1–5 không còn lưu lại.

Việc cuối của bước 6:
- Kiểm tra xác nhận theo nhóm fold (`results_tables.md` mục 6): C3, C5, C5b và E1 vững; C4 cùng chiều; **C6 không vững** (chỉ có ý nghĩa ở nhóm fold chưa dùng). Diễn đạt C6: "ngang hoặc hơn", không viết "tốt hơn".
- Bảng sai số theo đơn vị gốc (mục 9): đơn vị đo của từng biến **chưa được ghi**, cần bổ sung ở chương 3. *(22/12: bỏ yêu cầu này; luận văn không nêu đơn vị đo.)*
- Mọi bảng cho chương 4–8 gom ở `docs/results_tables.md`.

Việc còn lại: viết luận văn ở phiên riêng; đọc Diebold 2015 khi viết chương 4.
