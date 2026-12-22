# Bảng và hình kết quả cho chương 5–7 (bước 6, 19/12/2026)

Nguồn: `results/main` (1 672 job: lô 1–6). Lệnh tái tạo:
- `python pilots/p6_decomp.py results/main --cf` → `decomp_table.csv`, `decomp_cf.csv`, `report_decomp.txt`
- `python pilots/p6_figs.py results/main` → `results/figures/f1–f3*.png`, `table_var.csv`, `table_fold.csv`
- `powershell -File pilots/p6_final.ps1` → DM/Holm, E1, MCS (`report_final_{mse,rel}.txt`)

Quy ước: dự báo đệ quy, tập `main`. Phân rã: thang Z ×100, TB ô quan sát; TB seed trong fold rồi TB 6 fold; job phân kỳ bị loại khỏi kênh 1–3 và 5 (số job phân kỳ ghi riêng). Khoảng tin cậy 95%: bootstrap seed trong fold.

## 0. Độ chính xác: bảng tổng hợp (RQ3, 6 fold)
Nguồn: `report_final_mse.txt`. RMSE theo std train, TB 13 biến, TB seed rồi TB fold. KAN-bspline và MLP: 10 seed; cấu hình học khác: 5 seed; baseline tất định: 1 lần. "sel" = siêu tham số chọn theo rollout val.

| Mô hình (đệ quy, trừ khi ghi MIMO) | h1 | h7 | h14 | h30 | h1–30 | h1–30 trung vị seed | Job phân kỳ |
|---|---|---|---|---|---|---|---|
| Ridge | 0,482 | 0,834 | 0,893 | 0,993 | 0,880 | 0,880 | 0/6 |
| MLP + wd (chọn) | 0,484 | 0,874 | 0,888 | 0,969 | 0,894 | 0,893 | 0/60 |
| KAN + phạt độ cong | 0,492 | 0,884 | 0,929 | 1,014 | 0,914 | 0,916 | 0/30 |
| GRU | 0,509 | 0,887 | 0,948 | 1,010 | 0,919 | 0,921 | 0/30 |
| VAR-OLS | 0,524 | 0,891 | 0,947 | 1,022 | 0,925 | 0,925 | 0/6 |
| KAN + L2 | 0,497 | 0,913 | 0,925 | 1,040 | 0,939 | 0,942 | 0/30 |
| KAN + L1.5 | 0,501 | 0,944 | 0,951 | 1,082 | 0,972 | 0,970 | 0/30 |
| Persistence + lịch | 0,509 | 0,965 | 0,970 | 1,041 | 0,974 | 0,974 | 0/6 |
| KAN + dropout | 0,498 | 0,933 | 0,979 | 1,149 | 0,993 | 0,990 | 0/30 |
| Persistence | 0,513 | 1,002 | 0,972 | 1,057 | 0,997 | 0,997 | 0/6 |
| SNaive15 | 0,972 | 0,978 | 0,982 | 1,057 | 1,015 | 1,015 | 0/6 |
| KAN + rollout loss | 0,521 | 1,036 | 1,096 | 1,301 | 1,106 | 1,078 | 0/30 |
| KAN-bspline-tanh | 0,515 | 1,011 | 1,109 | 1,352 | 1,115 | 1,108 | 0/30 |
| KAN-rbf | 0,514 | 1,021 | 1,098 | 1,517 | 1,156 | 1,089 | 0/30 |
| KAN-bspline (gốc) | 0,512 | 1,026 | 1,171 | 1,963 | 1,261 | 1,171 | 1/60 |
| MLP gốc (wd 1e-4) | 0,517 | 0,990 | 1,197 | 39,536 | 3,569 | 1,364 | 3/60 |
| KAN-cheb | 0,525 | 1,140 | 1,436 | 24,162 | 4,872 | 1,729 | 4/30 |
| Ridge-MIMO | 0,482 | 0,861 | 0,932 | 1,100 | 0,938 | 0,938 | 0/6 |
| KAN + phạt MIMO | 0,521 | 0,920 | 0,910 | 0,959 | 0,916 | 0,916 | 0/30 |
| MLP MIMO (wd chọn) | 0,501 | 0,923 | 0,928 | 1,021 | 0,939 | 0,939 | 0/60 |
| KAN-bspline MIMO | 0,522 | 0,958 | 0,961 | 1,026 | 0,965 | 0,960 | 0/60 |
| KAN-rbf MIMO | 0,520 | 0,982 | 0,959 | 1,042 | 0,980 | 0,979 | 0/30 |

**Lưu ý khi đọc:**
- Cấu hình có job phân kỳ (MLP gốc, KAN-cheb) có TB h30 bị thổi phồng; đọc kèm trung vị. KAN-bspline: TB 1,261, trung vị 1,171.
- Hình `f1` vẽ **trung vị seed** (KAN gốc ở h30 khoảng 1,5), còn bảng này là **TB seed** (1,963). Ghi rõ trong chú thích hình.
- Ablation (A1–A6, A8) nằm ở phase6 mục 8, "Lô 4". Cột "chính" ở đó dùng seed 0–4 để ghép cặp (KAN gốc 1,400), nên khác bảng này.

## 1. Phân rã 5 kênh (RQ1), TB h1–30

| Cấu hình | Phân kỳ | MSE(e) | Kênh 1: MSE(ε) [CI] | Lan truyền ròng [CI] | MSE(even) | S_h TB | EV (kênh 4) | EV / MSE |
|---|---|---|---|---|---|---|---|---|
| Ridge | 0/6 | 7,69 | 2,57 | 5,13 | 0 | 0,12 | — | — |
| MLP gốc (wd 1e-4) | 3/60 | 15,22 | 2,90 [2,77; 3,11] | 12,32 [10,72; 13,85] | 0,059 | 0,18 | 4,23 | 0,21 |
| MLP + wd (chọn) | 0/60 | 8,00 | 2,57 [2,57; 2,57] | 5,43 [5,38; 5,49] | 0,003 | 0,20 | 0,17 | 0,02 |
| KAN-bspline | 1/60 | 15,47 | 2,93 [2,90; 2,96] | 12,54 [11,24; 14,59] | 0,193 | 0,27 | 6,38 | 0,35 |
| KAN-rbf | 0/30 | 14,13 | 3,03 | 11,10 [9,62; 13,05] | 0,086 | 0,28 | 4,70 | 0,32 |
| KAN-cheb | 4/30 | 23,54 | 3,14 | 20,40 [14,45; 26,62] | 0,192 | 0,42 | 10,23 | 0,40 |
| KAN-bspline-tanh | 0/30 | 12,89 | 2,95 | 9,94 [9,21; 10,72] | 0,157 | 0,26 | 3,64 | 0,27 |
| KAN + phạt độ cong | 0/30 | 8,44 | 2,62 [2,59; 2,66] | 5,82 [5,67; 5,95] | 0,057 | 0,22 | 0,97 | 0,10 |
| KAN + L2 | 0/30 | 8,98 | 2,81 [2,80; 2,82] | 6,17 [5,91; 6,49] | 0,047 | 0,24 | 0,58 | 0,07 |
| KAN + dropout | 0/30 | 10,19 | 2,81 | 7,38 [6,94; 7,79] | 0,079 | 0,25 | 1,38 | 0,13 |
| KAN + rollout loss | 0/30 | 12,29 | 3,10 | 9,19 [8,33; 10,04] | 0,078 | 0,25 | 3,47 | 0,24 |

Bảng h14 có cùng thứ hạng (`report_decomp.txt`). EV tính trên seed 0–4 cho mọi cấu hình. Lan truyền ròng và EV là hai cách cắt cùng một MSE(e), nên không cộng được với nhau.

**Đọc bảng:**
1. **Kênh 1 nhỏ và gần như như nhau:** MSE(ε) từ 2,6 đến 3,1. KAN lớn hơn MLP + wd khoảng 14%, CI không chồng nhau, nhưng chỉ chiếm khoảng 3% phần chênh lệch MSE(e) giữa KAN và MLP + wd.
2. **Phần KAN mất thêm nằm ở lan truyền:** 12,5 so với 5,4. Phạt độ cong kéo xuống 5,8, gần ngang MLP + wd và Ridge.
3. **Kênh 3 (độ cong, phần chẵn) không đáng kể:** MSE(even) ≤ 0,2, tức dưới 2% MSE(e). Hiệu số MSE(e) − MSE(e^lin) **âm** ở mọi KAN (KAN-bspline −10, Chebyshev −130): rollout tuyến tính hóa nổ nhanh hơn rollout thật. Nghĩa là KAN sai nhiều vì **độ lợi cục bộ (Jacobian) lớn**, còn phi tuyến thực ra hãm bớt. Phạt độ cong hiệu quả nhờ giảm độ lợi (S_h) và phương sai, không phải nhờ giảm số hạng bậc hai.
4. **Kênh 4 lớn ở KAN chưa regularize:** EV chiếm khoảng 1/3 MSE của KAN gốc (MLP + wd: 2%). Mọi can thiệp đều giảm EV; L2 giảm nhiều nhất, phạt độ cong đứng thứ hai.
5. **Kênh 5:** tỷ số kNN ở h30 của KAN-bspline là 1,05 (MLP + wd 0,78, Ridge 0,69). Tỷ lệ ô lưới thưa 0,057 so với 0,043 của trạng thái thật. Rời miền chỉ rõ ở Chebyshev (kNN 1,39, ô thưa 0,13). Ridge và MLP + wd có kNN < 1 vì dự báo co về trung bình.
6. **S_h (thay γ_h):** cùng thứ hạng với lan truyền ròng, trừ MLP gốc. MLP gốc có S_h thấp nhưng lan truyền ròng lớn; lý do là 3 seed phân kỳ bị loại khỏi S_h, và EV lớn.

## 2. Phản thực tế chéo (phase5 mục 6.3)

e^lin[A ← ε_B] là sai số 1 bước của B lan truyền bậc nhất qua Jacobian của A. Ghép theo cùng fold và cùng seed (0–4), bỏ cặp có phân kỳ. Bảng dưới là MSE ×100, TB h1–30, **trung vị theo cặp** (giá trị TB bị vài cặp nổ chi phối; TB nằm trong `report_decomp.txt`).

| A / B | A với ε_A | A với ε_B | B với ε_A | B với ε_B | Số cặp |
|---|---|---|---|---|---|
| KAN-bspline / MLP + wd | 18,0 | 24,2 | 10,4 | 7,5 | 29 |
| KAN + phạt / MLP + wd | 7,5 | 7,8 | 11,5 | 7,5 | 30 |
| KAN-bspline / MLP gốc | 17,8 | 81,8 | 8,9 | 10,1 | 28 |

- Với cùng một ε, thay Jacobian của MLP + wd bằng của KAN-bspline làm sai số tăng mạnh (7,5 → 24,2 với ε của MLP; 10,4 → 18,0 với ε của KAN). Thay ε của MLP + wd bằng ε của KAN qua cùng Jacobian MLP chỉ tăng 7,5 → 10,4. Vậy **kênh lan truyền (Jacobian) là nguồn chính, khớp với bảng 1**.
- **Tương tác rất lớn:** mỗi mô hình lan truyền ε của chính nó tốt hơn ε của mô hình kia (trung vị tương tác −13 với cặp KAN/MLP + wd). Giả thuyết hợp lý, **chưa kiểm**: dừng sớm theo rollout val chọn những lần chạy có ε "khớp" với Jacobian của chính chúng. Vì vậy phân bổ "ε lớn" và "lan truyền mạnh" không cộng tính được, và luận văn chỉ nên khẳng định chiều của hiệu ứng.
- Sau khi có phạt, Jacobian của KAN lan truyền ε của MLP gần như ngang MLP (7,8 so với 7,5).

## 3. Hình (`results/figures/`)
- `f1_rmse_theo_h.png`: RMSE theo h của 6 mô hình đệ quy và Persistence (trung vị seed, TB fold).
- `f2_phan_ra_theo_h.png`: MSE(ε) và lan truyền ròng theo h, cho MLP + wd, KAN gốc và KAN + phạt.
- `f3_S_h.png`: S_h theo h.

## 4. Bảng theo biến và theo fold (`table_var.csv`, `table_fold.csv`)
RMSE TB h1–30, trung vị seed, TB fold. Phạt độ cong tốt nhất trong nhóm KAN đệ quy ở 9/13 biến. 4 biến còn lại phạt kém L2: 3 biến trạm sông (pH 0,39 so với 0,31; Mangan 0,98 so với 0,95; NH3 1,78 so với 1,76) và pH vào nhà máy (1,01 so với 0,98). KAN + phạt tốt hơn L2 rõ nhất ở Dodan (1,47 so với 1,72) và DO (1,05 so với 1,19); điều này khớp với cờ 2 (Dodan chi phối loss gộp). Theo fold, Ridge tốt nhất ở 2020H1 và 2021H1. Các cấu hình đã regularize nằm sát nhau ở mọi fold. KAN gốc kém nhất trong các mô hình học ở mọi fold, rõ nhất ở 2020H1 (2,08).

## 5. RQ2: họ giả thuyết đăng ký trước C3–C6 và các phép thử E (6 fold)
Nguồn: `report_final_mse.txt`. ΔRMSE = phạt − đối chứng, chuẩn hóa, TB 13 biến; âm nghĩa là phạt tốt hơn. CI 95% từ bootstrap hai tầng. p là DM–HLN gộp fold, một phía, sau Holm trên C3–C6. Loss của cấu hình có phân kỳ được cắt ở 10 × Persistence.

| Phép thử | h14: ΔRMSE (CI) | p Holm | h1–30: ΔRMSE (CI) | p Holm |
|---|---|---|---|---|
| C3 phạt − KAN gốc | **−0,237 (−0,319; −0,165)** | < 10⁻⁴ | **−0,336 (−0,449; −0,233)** | < 10⁻⁴ |
| C4 phạt − L2 | +0,002 (−0,029; +0,032) | 0,93 | **−0,061 (−0,098; −0,026)** | 0,008 |
| C5 phạt − L1.5 | −0,034 (−0,069; +0,003) | 0,87 | **−0,107 (−0,148; −0,069)** | < 10⁻⁴ |
| C5b phạt − dropout | −0,028 (−0,064; +0,005) | 0,55 | **−0,083 (−0,116; −0,052)** | < 10⁻⁴ |
| C6 phạt − ensemble 5 KAN gốc | d̄ DM −0,046 | 0,93 | **d̄ DM −0,351** | 0,002 |
| E3 phạt − Ridge (không thuộc họ) | +0,026 (+0,004; +0,056) | — | +0,026 (+0,001; +0,052) | — |
| E4 phạt đệ quy − phạt MIMO | +0,015 (−0,020; +0,050) | — | −0,031 (−0,066; +0,001) | — |
| E1 (Δ_KAN − Δ_MLP chọn wd), đơn vị ℓ | +0,72 (+0,44; +1,11) | — | +1,03 (+0,58; +1,66) | — |
| E1 so với MLP gốc | −0,18 (−0,63; +0,20) | — | −0,06 (−0,71; +0,61) | — |

C6 không có CI bootstrap vì ensemble là một dự báo duy nhất trên mỗi fold. Ensemble seed 5–9 cho cùng kết luận (p 0,0007 ở h1–30).

## 6. Kiểm tra xác nhận: 3 fold chưa dùng cho thiết kế và 3 fold đã dùng (GĐ5 mục 5)
Fold chưa dùng: 2020H1, 2021H2, 2022H1. Fold đã dùng ở GĐ4: 2020H2, 2021H1, 2022H2. Nguồn: `report_fold_{unseen,seen}.txt` (`pilots/p6_foldsplit.ps1`). Quy tắc đăng ký trước: kết luận RQ2 chỉ coi là vững nếu cùng chiều ở cả hai nhóm.

| Phép thử, h1–30 | Chưa dùng: ΔRMSE (CI), p Holm | Đã dùng: ΔRMSE (CI), p Holm | Cùng chiều? |
|---|---|---|---|
| C3 | −0,482 (−0,691; −0,308), < 10⁻⁴ | −0,205 (−0,292; −0,133), < 10⁻⁴ | Có, có ý nghĩa ở cả hai |
| C4 | −0,090 (−0,151; −0,032), 0,027 | −0,032 (−0,081; +0,017), 0,29 | Có, chỉ có ý nghĩa ở nhóm chưa dùng |
| C5 | −0,115 (−0,171; −0,059), 0,006 | −0,098 (−0,161; −0,044), 0,001 | Có, có ý nghĩa ở cả hai |
| C5b | −0,118 (−0,180; −0,063), < 10⁻⁴ | −0,047 (−0,083; −0,011), 0,010 | Có, có ý nghĩa ở cả hai |
| C6 (d̄ DM) | −0,738, p Holm 0,001 | +0,013, p Holm 0,76 | **Không**: chỉ đến từ nhóm chưa dùng |
| E3 phạt − Ridge | +0,038 (−0,002; +0,087) | +0,014 (−0,011; +0,040) | Có (phạt kém Ridge), không có ý nghĩa riêng từng nhóm |
| E1 (so với MLP chọn wd) | +1,73 (+0,86; +3,03) | +0,37 (+0,21; +0,60) | Có, có ý nghĩa ở cả hai |

Ở h14: C3 cùng chiều và có ý nghĩa ở cả hai nhóm. C4 ngược dấu giữa hai nhóm (+0,026 so với −0,022), không nhóm nào có ý nghĩa. C5 và C5b chỉ có ý nghĩa ở nhóm đã dùng.

**Đọc:**
- Fold chưa dùng **không** cho kết quả tốt hơn fold đã dùng; hiệu ứng ở đó còn lớn hơn, vì có 2020H1 (mặn xâm nhập). Vậy không có dấu hiệu thiết kế bị lạc quan do đã nhìn fold test.
- C3, C5, C5b ở h1–30 và E1 vững.
- C4 cùng chiều nhưng chỉ có ý nghĩa ở nhóm chưa dùng, khớp với nhánh B.
- **C6 không vững:** lợi thế của phạt so với ensemble nằm hết ở nhóm chưa dùng. Vì vậy câu "tốt ngang hoặc hơn ensemble 5 KAN gốc, với chi phí bằng 1/5" vẫn đúng ("ngang" ở nhóm đã dùng), nhưng không được viết "tốt hơn".

## 7. RQ3: Model Confidence Set (α = 0,10, T_max)
Nguồn: `report_final_{mse,rel}.txt` và `report_fold_*.txt`.

| | Bị loại ở mọi biến thể (6 fold mse/rel, chưa dùng, đã dùng; h1–30) | Luôn nằm trong tập |
|---|---|---|
| Mô hình | KAN-bspline, KAN-rbf, KAN-cheb, KAN-tanh (đệ quy), KAN + rollout loss | KAN + phạt (đệ quy) |

Mô hình đứng đầu tập thay đổi theo thước đo: Ridge (MSE gộp, 6 fold), MLP + wd (loss tương đối), Ridge-MIMO (fold chưa dùng, h14). Tập rộng: Ridge, MLP, GRU, VAR và KAN + phạt không phân biệt được. Ở h14 trên fold đã dùng, KAN + rollout loss nằm trong tập (p 0,12), nên việc loại nó chỉ vững ở h1–30.

## 8. Độ nhạy theo trọng số biến và theo fold 2020H1 (cờ 2)
Chép từ phase6 mục 8 (`report_flag_*.txt`, chạy trước lô 6). ΔRMSE và CI, âm nghĩa là phạt tốt hơn. Dòng "Phạt − MLP chọn wd" dùng MLP 5 seed; C4–C5b không bị lô 6 ảnh hưởng.

| Phép thử | Đăng ký trước | Bỏ 2020H1 | Loss tương đối theo biến |
|---|---|---|---|
| C4, h1–30 | −0,061 (−0,098; −0,026) | −0,046 (−0,085; −0,015) | +0,023 (−0,017; +0,065) |
| C4, h14 | +0,002 (−0,029; +0,032) | −0,033 (−0,062; −0,005) | **+0,046 (+0,014; +0,082): L2 tốt hơn** |
| C5, h1–30 | −0,107 | −0,096 | −0,005 (−0,043; +0,039) |
| C5b, h1–30 | −0,083 | −0,046 | −0,148 |
| Phạt − MLP chọn wd, h1–30 | −0,032 (−0,064; −0,002) | −0,002 (−0,019; +0,019) | **+0,093 (+0,061; +0,130)** |

Không viết "KAN + phạt tốt hơn MLP": thứ hạng giữa hai mô hình phụ thuộc thước đo.

## 9. Sai số theo đơn vị gốc (`table_units.csv`, `pilots/p6_units.py`)
MAE ở h14, đơn vị gốc của dữ liệu (đơn vị đo từng biến chưa được ghi trong tài liệu dữ liệu; **cần bổ sung khi viết chương 3**). Trung vị seed, TB fold. Bảng đầy đủ có thêm RMSE và TB h1–30.

| Biến | Persistence | Ridge | MLP + wd | GRU | KAN gốc | KAN + phạt | KAN + L2 | Trung vị quan sát |
|---|---|---|---|---|---|---|---|---|
| pH sông | 0,116 | 0,175 | 0,116 | 0,231 | 0,198 | 0,149 | 0,115 | 6,38 |
| Man sông | 10,0 | 10,4 | 10,3 | 10,4 | 11,4 | 10,3 | 9,9 | 51,8 |
| NH3 sông | 0,423 | 0,368 | 0,380 | 0,364 | 0,414 | 0,377 | 0,374 | 0,81 |
| pH nhà máy | 0,096 | 0,097 | 0,103 | 0,123 | 0,115 | 0,101 | 0,098 | 7,07 |
| Độ đục | 9,56 | 9,40 | 8,14 | 9,41 | 10,90 | 8,97 | 9,05 | 35,9 |
| Mn | 20,9 | 20,8 | 18,1 | 27,2 | 32,4 | 21,8 | 21,4 | 140,7 |
| Fe | 0,191 | 0,181 | 0,180 | 0,184 | 0,217 | 0,190 | 0,186 | 0,94 |
| Màu (BK) | 66,1 | 59,0 | 55,3 | 65,6 | 84,7 | 62,7 | 62,5 | 251,1 |
| Màu thực | 1,92 | 1,79 | 1,69 | 1,71 | 2,58 | 1,82 | 1,82 | 6,42 |
| SS | 9,25 | 7,40 | 7,87 | 8,21 | 11,89 | 8,46 | 8,95 | 33,0 |
| Độ dẫn (Dodan) | 44,1 | 41,2 | 43,5 | 49,6 | 55,3 | 44,4 | 45,5 | 196,8 |
| NH3 nhà máy | 0,108 | 0,096 | 0,094 | 0,096 | 0,117 | 0,102 | 0,100 | 0,26 |
| DO | 0,695 | 0,638 | 0,629 | 0,620 | 0,713 | 0,604 | 0,654 | 2,62 |

Ý nghĩa thực tế ở h14:
- Trừ hai biến pH (dưới 2%), MAE của mô hình tốt nhất bằng 13–45% mức trung vị của biến, đa số khoảng 20–25%.
- Mô hình tốt nhất cho mỗi biến chỉ hơn Persistence 1–20%, đa số 7–16%. Cao nhất là SS (20%), thấp nhất là pH sông và Man sông (khoảng 1%); pH nhà máy không hơn.
- Với pH, không mô hình nào tốt hơn Persistence rõ rệt: ở pH nhà máy, Persistence là tốt nhất. Đây là điều cần nói rõ ở chương thảo luận: dự báo 14 ngày cho vận hành chỉ cải thiện vừa phải so với giả định "giữ nguyên".
