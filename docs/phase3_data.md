# Giai đoạn 3 — Khảo sát và tiền xử lý dữ liệu

> **Ghi chú khi viết luận văn (22/12/2026).** Tài liệu này là bản ghi quyết định tại thời điểm chốt. Khi mâu thuẫn: `results_tables.md` và `handover_writing.md` được ưu tiên.
> - Vẫn hiệu lực toàn bộ. Phân tích độ nhạy mốc 04/2019 đã chạy (A3, phase6 mục 8, lô 4).
> - Số RMSE ở đây là Ridge trên 11 biến, **không** so được với bảng kết quả chính (13 biến).

**Trạng thái:** ĐÃ CHỐT (16/12/2026). Giai đoạn tiếp theo: Giai đoạn 4 — Thiết kế phương pháp.

**Mã:**
- `src/preprocess.py`: quy trình tiền xử lý, tái lập được. Self-check: `uv run --no-project --with pandas --with openpyxl --with numpy python src/preprocess.py data/raw/CLN_SG_V2.xlsx`
- `pilots/phase3_evidence.py`: các thí nghiệm E1–E5 làm bằng chứng. Chỉ dùng Ridge và Persistence, chạy khoảng 2 phút nên không cần script theo dõi. Kết quả ở `pilots/results/p3_*.csv` và `log_p3.txt`.

**Quy ước số liệu:** RMSE tính theo đơn vị độ lệch chuẩn train của giá trị gốc, chỉ trên ô quan sát thật. Số liệu là trung bình trên 6 fold của mục 6 và trên 11 biến chung (bỏ DO và Mau_thuc để các phép so sánh bỏ biến dùng cùng một tập biến), trừ khi ghi khác.

---

## Tóm tắt quyết định (đã chốt)

| # | Nội dung | Đề xuất | Bằng chứng chính |
|---|---|---|---|
| 1 | Danh sách biến | **Giữ đủ 13 biến** | Mau_thuc không trùng Mau_BK (R² = 0,47 trên mức, 0,15 trên sai phân). DO vẫn dự báo được tốt hơn hai baseline. Bỏ biến nào cũng không làm 11 biến còn lại tốt hơn |
| 2 | Số 0 dùng thay ô thiếu | **Mọi giá trị 0 ở 13 biến coi là thiếu.** Cắt bỏ tháng 1/2017 | Giá trị 0 tách hẳn khỏi phân phối và xuất hiện theo khối. Tháng 1/2017 có 8/13 biến thiếu và là chế độ đo khác |
| 3a | Ngoại lai | **Chỉ loại gai đơn ngày** (k = 6, 19 ô, 0,07%). Giữ các đợt cực trị kéo dài nhiều ngày | Các đợt cực trị là sự kiện thật (lũ, xâm nhập mặn), xảy ra đồng thời ở các biến liên quan |
| 3b | Ô thiếu | **Điền nhân quả**: hồi quy cùng ngày trên 12 biến còn lại, cộng phần dư quan sát gần nhất. Ô được điền chỉ dùng làm đầu vào, không dùng làm mục tiêu | Nội suy hai phía làm rò rỉ tương lai ở 0,6–21% số gốc test |
| 3c | Chế độ đo | **Có thay đổi** ở trạm sông, mốc 01/04/2019 (suy ra từ dữ liệu). Không hiệu chỉnh; báo cáo theo fold và thêm phân tích độ nhạy ở GĐ5 | Mẫu số của giá trị đổi từ 8–12 sang gần liên tục. Các biến đo tại nhà máy ổn định |
| 4 | Mùa vụ và tính dừng | Có chu kỳ năm, **có chu kỳ triều 14,77 ngày**, và mức trung bình dịch mạnh giữa các năm | E5, bảng theo tháng, R² theo năm |
| 5 | Chuẩn hóa | **log cho 7 biến lệch phải**, sau đó min-max theo train về [-1, 1], dùng chung cho mọi mô hình. Cách đưa giá trị vào miền của từng basis để GĐ4 quyết định (Chebyshev bắt buộc cần) | log tăng số ô lưới hiệu dụng từ khoảng 2 lên 3,3 và giảm RMSE h14 của Ridge |
| 6 | Chia dữ liệu | **6 fold mở rộng, mỗi fold test nửa năm** (2020H1 đến 2022H2). Val là 12 tháng ngay trước test. Loại các mẫu có cửa sổ mục tiêu vượt qua ranh giới tập (30 ngày) | Val 12 tháng phủ đủ mùa; số fold đủ cho kiểm định cặp |
| 7 | Đặc trưng lịch | Mùa trong năm (2 hài) và **pha triều** (sin/cos, chu kỳ 14,77 ngày). Đề xuất đưa vào cấu hình chuẩn, ablation ở GĐ5 | Ridge h14 giảm từ 1,002 xuống 0,963; h30 giảm từ 1,126 xuống 1,043 |

---

## 1. Danh sách biến

**Câu hỏi:** Mau_vao_nha_may_thuc (màu thực) có trùng thông tin với Mau_vao_nha_may_BK (màu biểu kiến) không? DO_vao_nha_may có AC(1) thấp, có nên giữ không?

**Bằng chứng:**
- **Mau_thuc và Mau_BK:** tương quan mức là 0,69; tương quan sai phân là 0,38. Hồi quy Mau_thuc theo Mau_BK được R² = 0,47 (mức) và 0,15 (sai phân). Thêm độ đục, SS và Fe làm biến giải thích thì R² chỉ lên 0,49 và 0,15. Như vậy hơn một nửa phương sai và 85% biến động ngày của Mau_thuc **không** giải thích được bằng Mau_BK, nên hai biến không trùng nhau. Điều này hợp với vật lý: màu biểu kiến gồm cả phần do độ đục, màu thực đo sau lọc.
- **Nhóm thật sự gần trùng** là Độ đục, Mau_BK và SS: tương quan mức từng cặp 0,92–0,93. Hồi quy Mau_BK theo Độ đục, SS và Fe được R² = 0,89 (mức) và 0,72 (sai phân). Tôi vẫn đề xuất giữ cả ba biến, vì 28% biến động ngày của Mau_BK là thông tin riêng và cả ba đều là chỉ tiêu vận hành.
- **DO:** AC(1) theo từng năm dao động 0,32–0,65; tỷ số độ lệch chuẩn của sai phân trên độ lệch chuẩn của mức xấp xỉ 1, tức gần nhiễu trắng. Tuy vậy Ridge đệ quy vẫn hơn cả Persistence lẫn trung bình train ở mọi chân trời:

  | DO | h1 | h7 | h14 | h30 |
  |---|---|---|---|---|
  | Ridge | **0,89** | **1,04** | **1,09** | **1,11** |
  | Persistence | 1,06 | 1,27 | 1,28 | 1,31 |
  | Trung bình train | 1,16 | 1,16 | 1,17 | 1,16 |

- **Bỏ biến có giúp các biến còn lại không?** (E2, RMSE trên 11 biến chung)

  | Bộ biến | h1 | h7 | h14 | h30 |
  |---|---|---|---|---|
  | 13 biến | 0,492 | 0,915 | 1,002 | 1,126 |
  | bỏ DO | 0,476 | 0,920 | 1,009 | 1,130 |
  | bỏ Mau_thuc | 0,490 | 0,913 | 0,995 | 1,119 |
  | bỏ cả hai | 0,474 | 0,916 | 1,002 | 1,123 |

  Chênh lệch dưới 0,01 ở h14 và không nhất quán giữa các fold. Bỏ biến không làm hệ tốt hơn.

**Đề xuất:** giữ đủ 13 biến. Khi báo cáo cần có cả kết quả theo từng biến bên cạnh trung bình, vì DO gần như chỉ dự báo được đến mức "hồi về trung bình", và các biến như vậy sẽ kéo các mô hình về gần nhau.

**Phản biện tự đặt ra:** E2 dùng Ridge (tuyến tính). Với KAN, một biến nhiễu đưa ngược vào vòng hồi quy có thể gây hại nhiều hơn. Có thể kiểm tra lại bằng một lần chạy KAN có và không có DO ở pilot GĐ4 (chi phí thấp).

## 2. Giá trị 0 dùng thay ô thiếu, và tháng 1/2017

**Quy tắc đề xuất:** *mọi giá trị bằng đúng 0 ở cả 13 biến đều coi là thiếu.* Quy tắc này thay cho ngưỡng pH ≤ 3 trước đây; ngưỡng cũ chỉ bắt được đúng một ô pH = 0.

**Lý do (First Principles):** cả 13 chỉ tiêu đều là trung bình ngày của nước sông thô. pH, độ mặn, độ dẫn điện, độ đục, màu, Mn, Fe, SS và DO không thể bằng đúng 0. Riêng NH3 có thể dưới ngưỡng phát hiện, nên cần kiểm tra trên dữ liệu:
- **Giá trị 0 tách rời phân phối.** Sau khi loại, giá trị dương nhỏ nhất của mọi biến đều lớn hơn 15% trung vị của biến đó (ví dụ NH3 sông: nhỏ nhất 0,129, trung vị 0,69; NH3 nhà máy: 0,055 so với 0,27). Nếu 0 là "dưới ngưỡng phát hiện" thì phải có nhiều giá trị nằm sát ngưỡng; dữ liệu không có. Self-check trong `preprocess.py` kiểm tra điều kiện này.
- **Giá trị 0 xuất hiện theo khối hoặc giữa chuỗi bình thường:** cả tháng 1/2017 ở 6 biến; SS bằng 0 suốt tháng 2/2019 (28 ngày liền). 10 giá trị 0 của NH3 sông nằm giữa các ngày có trung vị lân cận 0,43–1,2.
- Sau 01/02/2017 còn 42 ô bằng 0: NH3 sông 10, SS 28, pH sông 1, NH3 nhà máy 1, DO 2.

**Tháng 1/2017:** đề xuất cắt bỏ, dữ liệu bắt đầu từ 01/02/2017. Có hai lý do độc lập:
1. 8/13 biến thiếu cả tháng: Mn, Fe, Mau_BK, Mau_thuc, SS, NH3 nhà máy bằng 0; Dodan và DO trống hoặc bằng 0.
2. **Chế độ đo khác:** trong tháng 1 các biến còn lại đều là số nguyên hoặc chỉ có một chữ số thập phân (một lần đo mỗi ngày, ví dụ Man = 25, 26, 27). Từ 01/02 trở đi giá trị là trung bình nhiều lần đo (ví dụ Man = 37,583 = 451/12).

## 3. Ô thiếu, ngoại lai, và chế độ đo

### 3a. Ngoại lai
**Bằng chứng:** bộ lọc Hampel (cửa sổ 15 ngày, ngưỡng 6 MAD) gắn cờ 204 ô. Phần lớn là **sự kiện thật kéo dài nhiều ngày và xảy ra đồng thời ở các biến liên quan**:
- 25–27/06/2017: Độ đục 90–119, Mau_BK 789–1019, Mn 305, cùng lúc (mưa lũ).
- 19–21/03/2019: Dodan 550–682, Man sông 109,5 cùng ngày (xâm nhập mặn).
- 06–08/04/2020: Dodan 648–878 (mùa khô hạn mặn 2020).

Loại các điểm này sẽ xóa đúng những tình huống mà dự báo cần nhất.

**Quy tắc đề xuất:** chỉ loại **gai đơn ngày**: một ô nhảy lên rồi quay lại ngay hôm sau, với cả hai bước nhảy (về hai phía, ngược dấu) lớn hơn 6 lần độ lệch chuẩn bền (1,4826·MAD) của sai phân ngày. Biến dương tính trên thang log, pH tính trên thang gốc. Kết quả là 19 ô (0,07%), gồm cả những lỗi rõ ràng: Mau_BK = 7,5 ngày 29/03/2022 (các ngày lân cận khoảng 90 trở lên); Dodan = 53 ngày 31/05/2017 (lân cận 105–113, độ mặn ổn định); Dodan = 99,935 ngày 15/08/2019 (biến này luôn là số nguyên, lân cận 192–210). Với k = 8 còn 10 ô, với k = 5 có 29 ô; k = 6 là mức trung gian.
**Chưa bắt được:** Dodan = 74 ngày 21/08/2017 (cần k ≈ 5). Nếu muốn, có thể bổ sung quy tắc "không nhất quán với biến cặp" (Dodan với Man); tôi chưa thêm để giữ quy tắc đơn giản.

### 3b. Ô thiếu
Số ô thiếu sau làm sạch là 458 NaN gốc, 42 số 0 và 19 gai, chiếm 2,2% tổng số ô. Các khoảng trống dài:
- SS: 101 ngày (23/01–03/05/2019), 37 ngày và 36 ngày.
- NH3 sông: 33, 25 và 14 ngày.
- pH sông: 19, 14 và 11 ngày.
- Man sông: 14 và 12 ngày.

Trạm sông mất dữ liệu đồng thời trong 04–17/10/2021.

**E1 — độ chính xác điền thiếu** (che ngẫu nhiên một khối quan sát dài g ngày, RMSE theo std, trung bình 13 biến):

| g (ngày) | Tuyến tính hai phía | LOCF | Hồi quy nhân quả (đề xuất) |
|---|---|---|---|
| 3 | **0,349** | 0,469 | 0,423 |
| 7 | **0,434** | 0,550 | 0,516 |
| 14 | 0,548 | 0,642 | 0,549 |
| 30 | 0,631 | 0,731 | **0,554** |
| 100 | 0,787 | 0,894 | **0,675** |

Hồi quy cùng ngày tốt hơn rõ rệt cho nhóm có biến cặp: ở g = 30, RMSE của Mau_BK là 0,28 so với 0,70 của tuyến tính; SS là 0,39 so với 0,78.

**E4 — rò rỉ của nội suy hai phía:** nội suy tuyến tính dùng giá trị *sau* ô thiếu. Tỷ lệ gốc test có ô đầu vào được điền bằng giá trị đến sau gốc:

| 2020H1 | 2020H2 | 2021H1 | 2021H2 | 2022H1 | 2022H2 |
|---|---|---|---|---|---|
| 21,4% | 6,0% | 0,6% | 7,1% | 1,1% | 16,1% |

Ảnh hưởng xuống kết quả dự báo: Ridge dùng nội suy tuyến tính đạt h14 = 0,990, dùng điền nhân quả đạt 1,002. Phần lợi 1,2% đó là **lợi thế giả**, tập trung ở 2020H1 và 2020H2 (1,357 so với 1,377; 1,068 so với 1,113).

**Đề xuất:**
1. Điền ô thiếu **nhân quả**: x̂_c(t) = hồi quy (trên thang log) của c theo 12 biến khác *cùng ngày* (các biến này cũng được điền bằng giá trị quan sát gần nhất), cộng phần dư quan sát gần nhất trước t. Hệ số hồi quy fit trên train của từng fold. Self-check xác nhận: cắt bỏ toàn bộ tương lai không làm thay đổi giá trị đã điền.
2. **Mask quan sát M**: ô được điền chỉ dùng làm *đầu vào*. Loss, metric và mọi phép chọn mô hình chỉ tính trên ô quan sát thật.

Đánh đổi: với khoảng trống ngắn 3–7 ngày, cách nhân quả kém hơn tuyến tính (0,42 so với 0,35). Đây là cái giá của việc không nhìn tương lai, và tôi cho rằng đáng trả.

### 3c. Chế độ đo có đổi theo năm không?
**Phương pháp:** biểu diễn mỗi giá trị thành phân số tối giản, xem mẫu số. Mẫu số cho biết số lần đo được lấy trung bình và độ phân giải của thiết bị.
- **Trạm sông (Man, NH3 sông) đổi chế độ khoảng 04/2019.** Mẫu số trung vị theo tháng của Man là 8–12 đến 03/2019, sau đó khoảng 1800–2400 (gần liên tục). Có thể đây là chuyển từ đo rời rạc vài lần mỗi ngày sang cảm biến tự động. NH3 sông chuyển cùng thời điểm.
- **pH sông:** mức trung bình nhảy từ 5,65–5,75 (2017–2018) lên 6,33–6,43 (2019–2022), trong khoảng 12/2018 đến 03/2019; độ lệch chuẩn trong năm giảm từ 0,52 xuống 0,10–0,20. pH sông và pH nhà máy gần như không tương quan (r từ −0,56 đến 0,26 tùy năm), nên không kiểm chứng chéo được. **Chưa xác định được** đây là thay đổi cảm biến hay thay đổi thật.
- **Các biến đo tại nhà máy ổn định qua 6 năm:** Mn có mẫu số 3, Fe 50, NH3 400, Dodan luôn là số nguyên, DO có bước 0,1–0,2, pH nhà máy có mẫu số 80.

**Kiểm chứng bổ sung (16/12/2026), theo hai gợi ý của người dùng:**
- *Gợi ý 1:* SAWACO triển khai quan trắc online (SCADA) trong giai đoạn 2019–2020. Tìm kiếm công khai xác nhận SAWACO có hệ thống quan trắc liên tục cho nước thô, gồm pH, độ đục, TOC, độ dẫn điện và độ mặn. Tuy vậy **không tìm được nguồn ghi năm lắp đặt cho điểm lấy nước sông Sài Gòn**; mốc sớm nhất tìm thấy là năm 2020, và là ở một công ty cấp nước phân phối (Tân Hòa), không phải trạm nước thô. Vì vậy gợi ý này **phù hợp về loại thay đổi** nhưng **chưa được xác nhận về thời điểm**. Mốc 04/2019 dùng trong luận văn là mốc **suy ra từ chính dữ liệu** (mẫu số của giá trị), không dựa vào nguồn bên ngoài.
- *Gợi ý 2:* pH sông có tụt lại theo mùa mưa sau năm 2019 không? Trung bình theo tháng:

  | Năm | Tháng 1–4 (khô) − tháng 8–10 (mưa) | Mức chung | Độ lệch chuẩn trong tháng (trung vị) |
  |---|---|---|---|
  | 2017 | **+1,11** (tụt sâu, xuống 4,86 vào tháng 10) | 5,9–6,2 mùa khô | 0,167 |
  | 2018 | −0,06 (thấp cả năm, 5,4–6,1, không có nhịp mùa) | khoảng 5,7 | 0,116 |
  | 2019 | +0,34 | 6,2–6,7 | 0,093 |
  | 2020 | +0,02 | 6,3–6,5 | 0,065 |
  | 2021 | +0,41 | 6,0–6,65 | 0,080 |
  | 2022 | +0,22 | 6,2–6,75 | 0,074 |

  Từ 2019 trở đi, pH sông **giữ mặt bằng mới** khoảng 6,2–6,7. Nhịp tụt vào mùa mưa (đất phèn) **vẫn còn nhưng nhỏ hơn 3–5 lần** so với 2017. Năm 2018 lại thấp suốt năm mà không có nhịp mùa, điều mà cơ chế đất phèn tự nhiên khó giải thích. Độ lệch chuẩn trong tháng giảm đều từ 0,167 xuống khoảng 0,07, đúng kiểu thay đổi khi số lần đo được lấy trung bình tăng lên. Cả hai dấu hiệu nghiêng về **thay đổi cách đo hoặc hiệu chuẩn**, trùng thời điểm với Man và NH3 sông, hơn là thay đổi thật của nước sông. Dù vậy không loại trừ được một phần thay đổi thật.

**Quyết định (chốt):**
- Coi **01/04/2019** là mốc đổi chế độ đo của nhóm trạm sông (pH sông, Man, NH3 sông). Với pH sông, sự chuyển mức diễn ra dần trong khoảng 12/2018–03/2019.
- **Không hiệu chỉnh** dữ liệu, vì không có metadata để hiệu chỉnh đúng, và hiệu chỉnh sai còn tệ hơn để nguyên. Ghi nhận đây là một nguồn dịch phân phối đã biết.
- Fold 2020H1 có train hoàn toàn thuộc chế độ cũ, nên kết quả phải báo cáo theo fold (mục 6).
- GĐ5 thêm **phân tích độ nhạy**: so kết quả của các fold 2021–2022 khi train chỉ dùng dữ liệu từ 04/2019 với khi train dùng toàn bộ. Nếu kết luận của RQ1–RQ3 không đổi, thay đổi chế độ đo không ảnh hưởng đến kết luận.

## 4. Mùa vụ và tính dừng

**Chu kỳ năm** (trung bình theo tháng, đơn vị z):
- **Nhóm phù sa và lũ** (Độ đục, Mau_BK, SS, Mn, Fe, NH3 nhà máy): thấp nhất tháng 1–4 (−0,6 đến −1,0), cao nhất tháng 9–10 (+0,8 đến +1,4), trùng với mùa mưa. Hai hài theo ngày trong năm giải thích 35–47% phương sai.
- **Nhóm mặn** (Man, Dodan): cao nhất tháng 1–4 (+0,4 đến +0,8), thấp nhất tháng 9–10. Đây là mùa khô và xâm nhập mặn. Mùa chỉ giải thích 13–22% phương sai; **khác biệt giữa các năm giải thích 33–44%**.
- **pH sông, pH nhà máy, DO:** mùa giải thích không quá 12%.

**Chu kỳ triều cường – triều kém, 14,77 ngày** (phát hiện mới, E5): sau khi trừ trung bình trượt 31 ngày, sin/cos với chu kỳ đúng nửa tháng âm lịch giải thích 12–13% phần cao tần của SS, Mn và Dodan, 9,6% của Độ đục, và 4,6–8% của Fe, Mau_BK, NH3 (sông và nhà máy) và Mau_thuc. Với chu kỳ giả 14,0 hoặc 15,5 ngày, R² gần 0 (dưới 1%). Như vậy chu kỳ này **khóa theo Mặt Trăng**, tức là tác động của thủy triều lên sông Sài Gòn tại điểm lấy nước. Hệ quả:
- **H = 14 trùng gần đúng nửa chu kỳ triều.** Persistence của Dodan có sai số 2,05 ở h7 nhưng chỉ 1,38 ở h14, vì ở h14 pha triều đã quay về gần chỗ cũ. Persistence trung bình 11 biến cũng không đơn điệu theo h (0,996 ở h7, 0,960 ở h14). Báo cáo **chỉ ở h14 sẽ thiên vị cho Persistence**. Cần báo cáo cả đường cong h = 1…30.
- Cửa sổ trễ L = 7 không chứa được một chu kỳ triều.

**Tính dừng:** chuỗi không dừng chủ yếu theo **mức trung bình của từng năm**. R² của biến giả theo năm: pH sông 0,54, Man 0,44, pH nhà máy 0,39, Dodan 0,33. KPSS bác bỏ tính dừng ở 7 biến (p ≤ 0,01: pH sông, Man, NH3 sông, pH nhà máy, Dodan, DO; p = 0,046: Mau_thuc); ADF không bác bỏ nghiệm đơn vị ở Man (p = 0,19) và Dodan (p = 0,24).

**Mức dịch theo năm test** (trung bình |dịch| tính bằng std của dữ liệu trước năm đó):

| Năm test | Trung bình |dịch| | Biến dịch mạnh nhất | Tỷ lệ ngoài khoảng train lớn nhất |
|---|---|---|---|
| 2020 | 0,67 | Dodan +1,78; Man +1,73; pH sông +1,05 (hạn mặn 2020) | NH3 sông 4,1%, Man 3,8% |
| 2021 | 0,32 | DO −0,62; Man +0,61 | NH3 sông 1,9% |
| 2022 | 0,42 | **pH nhà máy +1,87**; Man −0,74; NH3 sông +0,61 | **pH nhà máy 17,5%** |

Con số "2022 dịch 0,57 std, chỉ 0,9% ngoài khoảng train" ở GĐ1 là trung bình trên các biến. Nó che mất việc **pH nhà máy năm 2022 có 17,5% giá trị vượt giá trị lớn nhất của train**.

**Hệ quả quan trọng cho GĐ4/GĐ5:** do mức trung bình dịch theo năm, mô hình hồi về trung bình train bị phạt nặng. Ridge dự báo *mức* thua Persistence ở cả h1 (0,492 so với 0,457) và h14 (1,002 so với 0,960). Hai thay đổi đều có lợi trong E2:
- Dự báo **sai phân** (mục tiêu Δx, mô hình dạng "Persistence + hiệu chỉnh"): h1 giảm còn 0,446, h14 còn 0,971.
- Kết hợp L = 15, sai phân và đặc trưng triều: h14 = 0,914, h30 = 1,021, **là cấu hình duy nhất thắng Persistence ở mọi chân trời**.

Đây là lựa chọn thiết kế mô hình nên để GĐ4 quyết định, nhưng chúng đến từ tính chất dữ liệu nên được ghi lại ở đây.

## 5. Chuẩn hóa (cho B-spline, RBF và Chebyshev)

**Nguyên tắc tách hai tầng:**
1. **Tầng dữ liệu**, dùng chung cho mọi mô hình kể cả Ridge, MLP và Persistence, để so sánh công bằng: log cho 7 biến lệch phải (Man, NH3 sông, Độ đục, Mau_BK, Mau_thuc, SS, Dodan; độ lệch thô 1,4–3,0, sau log còn 0,0–0,75), rồi min-max theo **ô quan sát của train** về [-1, 1].
2. **Tầng mô hình**, đặc thù cho từng basis, quyết định ở GĐ4: ánh xạ đầu vào của mỗi lớp KAN vào miền của basis.

**E3 — bằng chứng:**

| Biến | Ngoài [-1,1] ở val+test | max \|z\| không log → có log | Số ô hiệu dụng G = 5: không log → có log |
|---|---|---|---|
| Dodan | 3,2% | 2,06 → 1,30 | 2,0 → 3,3 |
| SS | 0,1% | 1,00 → 0,90 | 1,95 → 3,2 |
| Độ đục | 0,1% | 0,99 → 0,92 | 2,0 → 3,3 |
| Mau_BK | 0,1% | 0,99 → 0,98 | 2,2 → 3,5 |
| Man | 7,5% | 1,82 → 1,21 | 3,2 → 3,7 |
| NH3 sông | 4,5% | 2,19 → 1,33 | 3,5 → 3,5 |
| pH nhà máy | 3,0% | 1,25 | 3,3 |

("Số ô hiệu dụng" = exp(entropy) của phân bố train trên 5 ô lưới; tối đa là 5.)

- Không có log, các biến lệch phải (Dodan, SS, Độ đục, Mau_BK) chỉ dùng hiệu dụng khoảng 2 trong 5 ô lưới. Các ô còn lại của spline chỉ được ước lượng từ vài điểm cực trị, đúng vào tình huống "ô thưa dữ liệu, phương sai cục bộ cao" mà GĐ2 (mục 2.2, Liu et al.) nêu thành giả thuyết. Log làm phân bố trên lưới đều hơn.
- Ridge với log tốt hơn ở mọi chân trời: h14 1,002 so với 1,035; h7 0,915 so với 0,969.
- Giá trị ra ngoài [-1, 1] trung bình 0,3–5% theo fold (nhiều nhất ở 2020H1); max |z| ≤ 1,33 khi có log.

**Hệ quả theo từng basis (để GĐ4 kiểm tra):**
- **B-spline** (efficient-kan): lưới mở rộng thêm k ô mỗi phía. Với G = 5, k = 3 thì basis còn khác 0 đến khoảng ±2,2, đủ cho |z| ≤ 1,33. Không cần ánh xạ thêm.
- **RBF** (FastKAN): Gaussian đặt tâm trong [-1, 1], giảm mượt khi ra ngoài; |z| ≤ 1,33 vẫn còn tín hiệu. Không cần ánh xạ thêm.
- **Chebyshev:** T_n chỉ bị chặn trên [-1, 1]. Ngoài đoạn này nó tăng theo hàm mũ, ví dụ T_3(1,33) ≈ 5,4. Vì vậy **bắt buộc** phải có tanh hoặc cắt (clip) ở đầu vào mỗi lớp, như ChebyKAN gốc dùng tanh. Lưu ý: tanh nén vùng biên (z = 1 thành 0,76), làm *thay đổi* độ phân giải giữa các vùng. Đây là một biến gây nhiễu khi so sánh "cục bộ với toàn cục", cần kiểm soát ở GĐ4.
- Không dùng z-score ở tầng dữ liệu: với z-score, miền giá trị không gắn với lưới [-1, 1], và mỗi fold sẽ có số ô lưới bị bỏ trống khác nhau.

## 6. Giao thức chia dữ liệu rolling-origin

**Đề xuất:**
- **Cửa sổ mở rộng, 6 fold, mỗi fold có khối test nửa năm:** 2020H1, 2020H2, 2021H1, 2021H2, 2022H1, 2022H2.
- **Val** là 12 tháng ngay trước khối test. **Train** là toàn bộ dữ liệu từ 01/02/2017 đến trước val. Ví dụ fold 2020H1: train 02/2017–12/2018 (23 tháng), val năm 2019. Fold 2022H2: train 02/2017–06/2021, val 07/2021–06/2022.
- **Khoảng đệm (purge):** chỉ số gốc t dự báo x[t..t+h−1] từ x[t−L..t−1]. Mẫu train và mẫu val bị loại nếu cửa sổ *mục tiêu* dài 30 ngày vượt qua ranh giới của tập kế tiếp. Dùng một mức 30 cho mọi chiến lược (đệ quy, Direct, rollout loss) để tập mẫu giống hệt nhau. Không cần thêm khoảng đệm cho đầu vào: L ngày cuối của train làm lịch sử cho gốc val đầu tiên là thông tin đã biết khi dự báo thật, không phải rò rỉ.
- **Gốc test:** mọi ngày trong khối test (khoảng 181 gốc mỗi khối), miễn là còn đủ 30 ngày dữ liệu thật phía sau. Riêng 2022H2 chỉ có gốc đến 02/12/2022. Sự thật của các gốc cuối khối có thể kéo sang khối sau; điều này hợp lệ vì fold đó chưa huấn luyện trên khối sau.
- **Fit mọi thứ chỉ trên train của fold:** scaler, hệ số hồi quy dùng để điền thiếu, λ và các siêu tham số chọn trên val.

**Lý do:**
- **Val 12 tháng thay cho val nửa năm như pilot.** Pilot dùng 07–12 nên val luôn rơi vào mùa mưa, trong khi mùa vụ của nhóm phù sa và nhóm mặn chênh nhau 1,5–2 std giữa mùa khô và mùa mưa (mục 4). Chọn mô hình trên một mùa rồi test trên mùa kia làm lệch phép chọn.
- **Test nửa năm, 6 fold:** có 6 cặp so sánh, đủ cho kiểm định cặp và phân tích ổn định theo fold, đồng thời tách được mùa khô (H1) với mùa mưa (H2). Chi phí so với pilot 2 fold: theo log của pilot vòng 2, mỗi lần huấn luyện KAN khoảng 30 giây, nên 6 fold gấp 3 lần. Tôi chọn mức này thay vì 12 fold theo quý.
- **Ổn định theo fold** (Ridge base, h14): 1,38 / 1,11 / 0,94 / 0,88 / 0,72 / 0,99. Fold 2020H1 khó nhất vì hạn mặn và vì train chỉ thuộc chế độ đo cũ. Đề xuất giữ fold này và báo cáo theo fold, *không* loại.

**Phương án khác đã cân nhắc:** (a) 3 fold theo năm, quá ít cặp so sánh; (b) 12 fold theo quý, chi phí gấp đôi và mỗi fold chỉ có khoảng 60 gốc có đủ 30 ngày sự thật; (c) refit trên train + val sau khi chọn siêu tham số, phức tạp với early stopping, để GĐ5 quyết định.

## 7. Đặc trưng lịch (biến ngoại sinh biết trước)

Đề xuất 6 đặc trưng, tính cho **ngày được dự báo** (biết trước tương lai nên không phá cấu trúc hệ đóng):
- sin/cos(2π·doy/365,25) và sin/cos(4π·doy/365,25): mùa trong năm, 2 hài.
- sin/cos(2π·(t − t₀)/14,765), với t₀ = 06/01/2000 (một ngày trăng mới): pha triều cường – triều kém.

**E2:**

| Cấu hình Ridge | h1 | h7 | h14 | h30 | Số fold tốt hơn ở h14 |
|---|---|---|---|---|---|
| không lịch | **0,492** | 0,915 | 1,002 | 1,126 | — |
| + mùa | 0,507 | 0,916 | 0,977 | 1,061 | 5/6 |
| + mùa + triều | 0,501 | **0,888** | **0,963** | **1,043** | 5/6 (2020H2 kém hơn) |

Đặc trưng lịch có hại nhẹ ở h1 nhưng có lợi ngày càng rõ khi h tăng, đúng điều kỳ vọng với chân trời dài. **Đề xuất:** đưa vào cấu hình chuẩn cho mọi mô hình; ablation "có/không lịch" ở GĐ5 như GĐ1 đã định. Pha triều là đóng góp *dữ liệu* (đặc tính sông chịu ảnh hưởng triều), không phải đóng góp phương pháp.

---

## Các câu hỏi đã thống nhất (chốt 16/12/2026)
Người dùng đồng ý toàn bộ đề xuất trong bản nháp:
1. **Giữ 13 biến.**
2. **Mọi giá trị 0 → thiếu**; loại **gai đơn ngày với k = 6**; cắt bỏ tháng 1/2017.
3. **Điền thiếu nhân quả** và **mask mục tiêu**: ô được điền chỉ làm đầu vào.
4. **Chế độ đo ở trạm sông:** không hiệu chỉnh. Mốc thay đổi và căn cứ ở mục 3c.
5. **Tầng dữ liệu:** log cho 7 biến, rồi min-max theo train về [-1, 1]. Cách đưa giá trị vào miền của từng basis để GĐ4 quyết định.
6. **6 fold nửa năm, val 12 tháng, purge 30 ngày.**
7. **Đặc trưng lịch** (mùa + pha triều) nằm trong cấu hình chuẩn, ablation ở GĐ5. Chuyển sang GĐ4: (a) dự báo sai phân, (b) L ≥ 15, (c) báo cáo đường cong h = 1…30.

## Việc mang sang giai đoạn sau
- **GĐ4:** mục tiêu dạng sai phân và cửa sổ L (7 so với 15) vào không gian thiết kế. Ánh xạ miền cho Chebyshev (tanh hay clip) và kiểm soát ảnh hưởng của nó lên so sánh cục bộ/toàn cục. Kiểm tra lại quyết định giữ DO bằng một lần chạy KAN. Hiện các pilot `pilot_gate.py` và `pilot_round2.py` vẫn dùng `load()` cũ (nội suy hai phía, không log, không mask). Pilot mới của GĐ4 nên dùng `src/preprocess.py`.
- **GĐ5:** phân tích độ nhạy với mốc đổi chế độ đo 04/2019 (mục 3c); metric chỉ tính trên ô quan sát; báo cáo theo fold và theo biến; đường cong h = 1…30. Persistence là baseline đặc biệt mạnh do mức trung bình dịch giữa các năm. Cân nhắc thêm baseline "Persistence + mùa" hoặc seasonal-naive.
- **Giới hạn:** mọi bằng chứng ở đây dựa trên Ridge (tuyến tính). Pha triều dùng chu kỳ trung bình, sai lệch thật của ngày trăng mới khoảng ±0,5 ngày. Chưa có metadata của trạm đo.
