---
title: "Đề cương chi tiết luận văn"
subtitle: "Bản chờ duyệt, 22/12/2026"
lang: vi
toc-title: "Mục lục"
---

# A. Thông tin chung

## A.1 Tên đề tài đề xuất

**Phương án 1 (đề xuất):** *Phân rã và giảm sai số tích lũy của mạng Kolmogorov–Arnold trong dự báo đệ quy nhiều bước chuỗi thời gian đa biến: thực nghiệm trên dữ liệu chất lượng nước thô sông Sài Gòn.*

**Phương án 2 (ngắn hơn):** *Giảm sai số tích lũy của mạng Kolmogorov–Arnold trong dự báo đệ quy chất lượng nước thô sông Sài Gòn.*

Phương án 1 nói đúng cả hai việc đã làm (đo nguyên nhân và giảm sai số), đồng thời cho biết dữ liệu nước chỉ là nơi thực nghiệm.

## A.2 Luận điểm trung tâm

> Khi dự báo nhiều ngày bằng cách đưa dự báo của ngày trước vào làm đầu vào cho ngày sau, mạng KAN không được điều chuẩn sai nhiều hơn MLP đã điều chuẩn. Phần sai thêm chủ yếu đến từ việc sai số cũ được truyền tiếp và khuếch đại, không phải từ sai số của riêng từng bước. Phạt độ cong làm giảm mạnh phần sai thêm này, nhưng không đưa KAN vượt qua hồi quy Ridge.

## A.3 Câu hỏi nghiên cứu và câu trả lời dự kiến viết

| Câu hỏi | Trả lời ngắn | Mức chắc chắn |
|---|---|---|
| **RQ1.** KAN đệ quy mất thêm sai số qua những kênh nào? | So với MLP đã chọn weight decay, chênh lệch nằm chủ yếu ở phần lan truyền (12,54 so với 5,43). Sai số một bước chỉ chiếm khoảng 5% chênh lệch. Phương sai giữa các lần huấn luyện chiếm khoảng 1/3 sai số của KAN gốc. | Cao về chiều; vừa về nguyên nhân sâu |
| **RQ2.** Can thiệp nào giảm sai số tích lũy, và qua kênh nào? | Phạt độ cong giảm RMSE từ 1,261 xuống 0,914 (TB 30 bước). Phạt làm giảm phần lan truyền, độ nhạy $S_h$ và phương sai giữa các lần huấn luyện. | Cao khi so với KAN gốc; thấp hơn khi so với L2 |
| **RQ3.** KAN cải tiến đứng ở đâu so với các mô hình khác? | Nằm cùng nhóm với Ridge, MLP, GRU và VAR; không phân biệt được ai tốt nhất. Kém Ridge một chút theo ước lượng điểm. | Vừa; phụ thuộc thước đo |

## A.4 Đóng góp được phép nêu

1. **Đóng góp về phân tích.** Một quy trình phân rã sai số đệ quy thành năm kênh, tính được ở mọi chân trời $h$ và cho dữ liệu đa biến, áp dụng lên KAN, MLP và Ridge. Quy trình này mở rộng khung của Ben Taieb và Atiya (2016) và Green và cộng sự (2025, 2026); luận văn không tự nhận là lập khung lý thuyết mới.
2. **Đóng góp về thực nghiệm.** Đánh giá phạt độ cong như một can thiệp cho *dự báo đệ quy*, có đối chứng L2, L1.5, dropout theo cạnh, trung bình nhiều mô hình và rollout loss, kèm giải thích tác động theo từng kênh.
3. **Đóng góp về dữ liệu và giao thức.** Một giao thức đánh giá chặt cho chuỗi nước thô theo ngày: 6 giai đoạn kiểm tra nối tiếp, điền ô thiếu chỉ dùng quá khứ, và đặc trưng pha triều 14,765 ngày.

**Không được nêu:** phạt độ cong cho KAN là mới. Kỹ thuật này đã có ở Cang và cộng sự (2024) và Bagrow (2026). Bản cập nhật ngày 09/12/2026 của Bagrow còn đã so phạt độ cong với L2 và AdamW trên 140 phép so sánh, nhưng cho bài toán hồi quy một bước, không có chuỗi thời gian hay dự báo đệ quy.

## A.5 Bố cục và số trang

| Phần | Nội dung | Trang dự kiến |
|---|---|---|
| Tóm tắt, Abstract | Tiếng Việt và tiếng Anh | 2 |
| Chương 1 | Mở đầu | 4 |
| Chương 2 | Tổng quan nghiên cứu | 6 |
| Chương 3 | Cơ sở lý thuyết và phương pháp | 9 |
| Chương 4 | Thiết lập và kết quả thực nghiệm | 13 |
| Chương 5 | Phân tích và thảo luận | 5 |
| Chương 6 | Kết luận và hướng phát triển | 2 |
| **Tổng nội dung** | | **41** |

Bìa, lời cam đoan, lời cảm ơn, mục lục, các danh mục và tài liệu tham khảo không tính vào 41 trang. Khung cũ 9 chương trong hồ sơ được gộp lại: dữ liệu và ba chương kết quả cũ thành Chương 4.

# B. Đề cương chi tiết

Quy ước: mỗi mục ghi **Ý chính** theo thứ tự viết, **Số liệu** kèm file nguồn, và **Hình/Bảng/CT** (công thức) sẽ có. Các con số dưới đây đã được đối chiếu với file kết quả, trừ chỗ có dấu (†) nghĩa là *mới chép từ tài liệu, sẽ tính lại trước khi viết*.

## Tóm tắt và Abstract (2 trang)

- Vấn đề, dữ liệu, phương pháp, ba kết quả chính, một giới hạn chính. Mỗi bản 250–300 từ, 5 từ khóa.
- Bắt buộc nêu hai điều bất lợi: KAN + phạt không hơn Ridge, và lợi thế so với L2 phụ thuộc cách gộp sai số giữa các biến.

## Chương 1. Mở đầu (4 trang)

### 1.1 Bối cảnh và lý do chọn đề tài (1 trang)
- Nhà máy nước cần biết trước chất lượng nước thô vài ngày đến vài tuần. Nước sông Sài Gòn chịu tác động của mùa mưa, xâm nhập mặn, thủy triều và nước thải.
- Muốn dự báo nhiều ngày cho nhiều chỉ tiêu, cách tự nhiên là dự báo từng ngày rồi dùng kết quả làm đầu vào cho ngày kế tiếp (dự báo đệ quy).
- KAN là kiến trúc mới (2024), được quan tâm vì hàm kích hoạt học được. Các nghiên cứu KAN cho chuỗi thời gian đã khảo sát chủ yếu dự báo trực tiếp.
- *Nguồn:* Liu và cộng sự (2025); Han và cộng sự (2024); Thai-Hoang và cộng sự (2022).

### 1.2 Phát biểu vấn đề (0,75 trang)
- Định nghĩa dự báo đệ quy và sai số tích lũy bằng lời, kèm một ví dụ số nhỏ.
- Khoảng trống: đã có quan sát rằng mô hình có KAN tốt ở bước 1 nhưng sụp khi đệ quy (Das và cộng sự, 2026, *mới đọc tóm tắt*), và một mô hình dòng máu dùng KAN có sai số đệ quy cao hơn nhiều sai số một bước (Kang và cộng sự, 2026). Trong tài liệu đã khảo sát, chưa thấy nghiên cứu nào chỉ ra phần sai thêm đi qua đường nào.
- **Hình 1.1:** sơ đồ dự báo đệ quy và dự báo nhiều đầu ra (MIMO).

### 1.3 Mục tiêu, câu hỏi và phạm vi (1 trang)
- Ba câu hỏi RQ1–RQ3 như mục A.3.
- Phạm vi: một bộ dữ liệu, 13 biến nước thô, theo ngày, 01/02/2017–31/12/2022; dự báo tới 30 ngày; KAN hai lớp cỡ nhỏ (khoảng 15 nghìn tham số).
- Ngoài phạm vi: tìm mô hình tốt nhất cho vận hành, các mạng sâu lớn (PatchTST, N-BEATS…), biến do người vận hành điều khiển.

### 1.4 Đóng góp (0,5 trang)
- Ba đóng góp ở mục A.4, viết kèm giới hạn ngay trong câu.

### 1.5 Phương pháp tiến hành và bố cục luận văn (0,75 trang)
- Trình tự: tổng quan, khảo sát dữ liệu, thử nghiệm nhỏ, chốt thiết kế, chạy chính thức (1 672 lần chạy), phân tích.
- Nói rõ: giả thuyết được chốt bằng văn bản trước khi chạy chính thức, nhưng *không* đăng ký ở một kho công khai.

## Chương 2. Tổng quan nghiên cứu (6 trang)

### 2.1 Cách tìm và chọn tài liệu (0,5 trang)
- 8 truy vấn Scopus ngày 16/12/2026; một người sàng lọc có máy hỗ trợ; đây không phải tổng quan hệ thống.
- Hai truy vấn về KAN và chuỗi thời gian cho 1 163 và 99 bản ghi. *Nguồn:* `docs/phase2_literature_review.md` mục 1.3.

### 2.2 Chiến lược dự báo nhiều bước (1 trang)
- Đệ quy, trực tiếp, MIMO: ưu và nhược điểm. Không chiến lược nào luôn thắng.
- *Nguồn:* Ben Taieb và cộng sự (2012); Ben Taieb và Atiya (2016); Green và cộng sự (2025, *Stratify*).

### 2.3 Lý thuyết về sai số tích lũy (1,25 trang)
- Ben Taieb và Atiya (2016): khai triển Taylor ở $h=2$, tách độ lệch một bước, đạo hàm bậc nhất và độ cong.
- Green và cộng sự (2025): nhiễu, khoảng trống cấu trúc và phương sai ước lượng. Với mô hình tuyến tính, khoảng trống cấu trúc của đệ quy và trực tiếp bằng nhau; điều này giúp giải thích vì sao Ridge đệ quy mạnh.
- Green và cộng sự (2026): mô hình một bước không xác định được hành vi ở trạng thái do chính nó sinh ra.
- Somalwar và cộng sự (2025): với hệ tuyến tính, loss nhiều bước chỉ có lợi khi mô hình sai dạng.
- **Bảng 2.1:** so sánh bốn công trình theo: chân trời, số biến, loại mô hình, đại lượng đo. Cột cuối: luận văn bổ sung gì.

### 2.4 Mạng KAN và ứng dụng cho chuỗi thời gian (1,25 trang)
- KAN gốc: hàm kích hoạt trên cạnh, tính cục bộ của spline, quá khớp khi lưới mịn (Liu và cộng sự, 2025).
- Các hàm cơ sở: B-spline, RBF, Chebyshev.
- KAN cho chuỗi thời gian: Vaca-Rubio và cộng sự (2024), Han và cộng sự (2024). KAN trong hệ động lực: KANDy, KAN-ODEs, reservoir computing. KAN trong thủy văn: Granata và cộng sự (2024), Nguyen và cộng sự (2025, độ mặn sông), Chen và cộng sự (2026).

### 2.5 Các cách giảm sai số tích lũy và điều chuẩn KAN (1,25 trang)
- Nhóm huấn luyện nhiều bước: Data as Demonstrator (2015), huấn luyện không teacher forcing (Sangiorgio và Dercole, 2020), Teutsch và Mäder (2022).
- Nhóm điều chuẩn KAN: L1.5 của LipKAN (2025), DropKAN (2024), phạt độ cong (Cang và cộng sự 2024; Bagrow 2026) dựa trên P-spline (Eilers và Marx, 1996).
- Trình bày thẳng kết quả của Bagrow (bản 12/2026): phạt độ cong có sai số trung vị thấp nhất ở 126/140 phép so sánh, bài toán hồi quy một bước. Luận văn hỏi câu khác: điều đó có còn đúng khi mô hình chạy đệ quy trên dữ liệu đo thật không.

### 2.6 Dự báo chất lượng nước ở khu vực và khoảng trống (0,75 trang)
- Than và cộng sự (2021): sông Đồng Nai, dữ liệu tháng. Wang và cộng sự (2025): nước thô, RNN cải tiến.
- **Khoảng trống, viết có giới hạn:** "Trong phạm vi các tài liệu đã khảo sát, chưa tìm thấy công trình nào phân rã sai số dự báo đệ quy của KAN trên dữ liệu đo thật đa biến."

## Chương 3. Cơ sở lý thuyết và phương pháp (9 trang)

### 3.1 Bài toán và ký hiệu (0,75 trang)
- Trạng thái, cửa sổ $L=15$ ngày, đặc trưng lịch, ánh xạ một bước, dự báo sai phân.
- **CT (3.1)** ánh xạ một bước; **CT (3.2)** dự báo đệ quy:

$$F(s_t,c_{t+1})=x_t+g_\theta(s_t,c_{t+1}),\qquad \hat{x}_{t+h}=F\left(\hat{s}_h,c_{t+h}\right)$$

- Quy ước chỉ số: $t$ là ngày cuối cùng có số đo; dự báo $x_{t+1},\dots,x_{t+30}$, bước đầu tiên là $h=1$. Mã nguồn lệch một ngày (gọi $t$ là ngày đầu tiên được dự báo); luận văn dùng thống nhất quy ước ở đây.

### 3.2 Mạng KAN và các hàm cơ sở (1,25 trang)
- **CT (3.3)** lớp KAN:

$$y_o=\sum_{i}\varphi_{oi}(x_i),\qquad \varphi_{oi}(u)=w_{oi}\,\mathrm{SiLU}(u)+\sum_{n=1}^{8}c_{oin}B_n(u)$$

- Hai lớp KAN ($201\to 8\to 13$), 8 hàm cơ sở trên mỗi cạnh. B-spline bậc 3 trên lưới 5 ô; RBF; Chebyshev trên $\tanh(x)$; B-spline trên $\tanh(x)$ làm nhánh kiểm soát.
- Số tham số (đã đếm lại từ mã): KAN 15 408; MLP 13 773; GRU 12 747.
- Phần tự cài khớp hai thư viện công khai efficient-kan và pykan tới $10^{-5}$ (†).
- **Hình 3.1:** một cạnh KAN trước và sau khi phạt độ cong (vẽ từ mô hình đã lưu).

### 3.3 Phân rã sai số đệ quy thành năm kênh (2,5 trang)
- Trọng tâm lý thuyết của luận văn. Trình bày theo thứ tự: trực giác, công thức, cách đọc.
- **CT (3.4)** đồng nhất thức chính xác, với $\delta_h=\hat{s}_h-s_h$:

$$e_h=\varepsilon_h+o_h+q_h$$

$$\varepsilon_h=F(s_h)-x_{t+h},\qquad o_h=\tfrac{1}{2}\left[F(s_h+\delta_h)-F(s_h-\delta_h)\right]$$

$$q_h=\tfrac{1}{2}\left[F(s_h+\delta_h)+F(s_h-\delta_h)-2F(s_h)\right]$$

- **CT (3.5)** lan truyền ròng: $P_h=\mathrm{MSE}(e_h)-\mathrm{MSE}(\varepsilon_h)$. Nói rõ đây là hiệu hai MSE, gồm cả tích chéo, nên không phải MSE của riêng $o_h$.
- **CT (3.6)** độ nhạy của cả chuỗi dự báo theo cửa sổ đầu: $S_h=\left\|\dfrac{\partial \hat{x}_{t+h}}{\partial s_t}\,v\right\|,\ \|v\|=1$.
- **CT (3.7)** phương sai giữa các lần huấn luyện: $\dfrac{1}{S}\sum_{s}\mathrm{MSE}\left(\hat{x}^{(s)}\right)=\mathrm{MSE}\left(\bar{x}\right)+\mathrm{EV}$.
- Kênh 5: tỷ số khoảng cách láng giềng gần nhất và tỷ lệ ô lưới thưa.
- Phản thực tế chéo: truyền sai số một bước của mô hình B qua Jacobian của mô hình A.
- Cảnh báo cách đọc: năm kênh **không** cộng thành 100%. Kênh 1–3 là một cách cắt sai số; kênh 4 là cách cắt khác; kênh 5 là biến giải thích.
- **Bảng 3.1:** năm kênh, công thức, câu hỏi mà mỗi kênh trả lời.

### 3.4 Phạt độ cong và các đối chứng (1,5 trang)
- **CT (3.8)** hàm mất mát và số hạng phạt trên toàn bộ $\varphi$, kể cả nhánh SiLU:

$$\mathcal{L}=\mathrm{MSE}_{\text{1 bước}}+\lambda R,\qquad R=\sum_{\ell=1}^{2}\operatorname*{mean}_{o,i,u}\left(\varphi''_{\ell,oi}(u)\right)^2$$

- Nói rõ công thức dựa trên Bagrow (2026) và truyền thống P-spline.
- Đối chứng: L2 (weight decay), L1.5, dropout theo cạnh, trung bình 5 mô hình, rollout loss 14 bước. **Bảng 3.2:** đối chứng và lưới siêu tham số.
- Kể thật diễn biến nghiên cứu: ban đầu chọn phạt độ cong vì nghi kênh 3; kết quả cho thấy kênh 3 rất nhỏ, nên lý do được thay bằng giảm độ nhạy và giảm phương sai.

### 3.5 Các mô hình so sánh (0,75 trang)
- Persistence, Persistence + lịch, lặp chu kỳ 15 ngày, VAR, Ridge, MLP, GRU; bản MIMO của Ridge, MLP và KAN.

### 3.6 Thước đo và kiểm định (2,25 trang)
- **CT (3.9)** RMSE báo cáo trong bảng: trung bình RMSE của 13 biến, chia cho độ lệch chuẩn tập huấn luyện.
- **CT (3.10)** $\Delta$RMSE trong kiểm định: gộp bình phương sai số của các biến trước rồi mới lấy căn.
- **Phải giải thích kỹ:** hai cách gộp cho hai con số khác nhau. Ví dụ phạt so với L2 (TB 30 bước): hiệu trong bảng là −0,025, còn $\Delta$RMSE là −0,061. Nếu không giải thích, người đọc sẽ tưởng số liệu mâu thuẫn.
- Diebold–Mariano với phương sai Newey–West. Hiệu chỉnh Harvey–Leybourne–Newbold chỉ áp cho kiểm định từng fold; phép gộp 6 fold dùng thống kê $z$ không hiệu chỉnh.
- Bootstrap hai tầng ($B=2000$), Holm trên 10 phép thử, Model Confidence Set ($\alpha=0{,}10$).
- Nêu lưu ý của Diebold (2015): kiểm định DM sinh ra để so *dự báo*, không phải để so *mô hình*.

## Chương 4. Thiết lập và kết quả thực nghiệm (13 trang)

### 4.1 Dữ liệu và tiền xử lý (2,5 trang)
- 13 biến, 2 160 ngày. Ô thiếu sau làm sạch: 519/28 080 = **1,85%** (458 ô trống, 42 giá trị 0, 19 gai). Hồ sơ cũ ghi 2,2%, sai.
- Đặc điểm (†): mùa mưa và mùa khô, chu kỳ triều 14,765 ngày, đổi cách đo ở trạm sông khoảng 04/2019 (suy ra từ dữ liệu), mức trung bình dịch theo năm.
- Xử lý: coi 0 là thiếu, bỏ gai đơn ngày, điền ô thiếu chỉ bằng quá khứ và cùng ngày, log 7 biến, đưa về $[-1,1]$; ô được điền không tính vào sai số.
- **Bảng 4.1:** 13 biến, tên tiếng Việt, tên trong file, trung vị, số ô thiếu (ghi "đơn vị của bộ dữ liệu"). **Hình 4.1:** ba chuỗi tiêu biểu.

### 4.2 Giao thức thực nghiệm (1,5 trang)
- 6 fold nối tiếp (2020H1–2022H2); validation 12 tháng; khoảng đệm 30 ngày; chọn siêu tham số theo sai số dự báo 30 bước trên validation.
- 1 672 lần chạy, 5–10 seed; 8 lần phân kỳ (KAN gốc 1, MLP gốc 3, Chebyshev 4). Quy tắc xử lý phân kỳ.
- **Hình 4.2:** sơ đồ 6 fold. **Bảng 4.2:** cấu hình huấn luyện.

### 4.3 Độ chính xác tổng thể (2 trang, RQ3)
- **Bảng 4.3** (rút gọn, đầy đủ 22 dòng ở `docs/results_tables.md` mục 0):

| Mô hình (đệ quy) | h1 | h14 | h30 | TB h1–30 |
|---|---|---|---|---|
| Ridge | 0,482 | 0,893 | 0,993 | **0,880** |
| MLP + weight decay | 0,484 | 0,888 | 0,969 | 0,894 |
| KAN + phạt độ cong | 0,492 | 0,929 | 1,014 | 0,914 |
| GRU | 0,509 | 0,948 | 1,010 | 0,919 |
| VAR | 0,524 | 0,947 | 1,022 | 0,925 |
| KAN + L2 | 0,497 | 0,925 | 1,040 | 0,939 |
| Persistence | 0,513 | 0,972 | 1,057 | 0,997 |
| KAN gốc | 0,512 | 1,171 | 1,963 | 1,261 |

- **Hình 4.3:** RMSE theo $h$ (`results/figures/f1_rmse_theo_h.png`). Chú thích phải ghi hình dùng *trung vị* seed, bảng dùng *trung bình* seed.
- Model Confidence Set: ở TB 30 bước loại mọi KAN đệ quy chưa điều chuẩn và KAN + rollout loss; cả Persistence, KAN + L1.5 và KAN + dropout cũng bị loại. Ridge, GRU, KAN + phạt, VAR, MLP, KAN + L2 và bốn mô hình khác được giữ.
- Theo fold: riêng 2020H1, các mạng đã điều chuẩn không hơn Persistence (KAN + phạt 1,343; MLP 1,275; Persistence 1,271; Ridge 1,173). *Nguồn:* `results/main/report_final_mse.txt`.

### 4.4 Phân rã sai số (2,5 trang, RQ1)
- **Bảng 4.4** (MSE ×100, TB h1–30; nguồn `results/main/decomp_table.csv`):

| Mô hình | Tổng | Sai số 1 bước | Lan truyền ròng | $S_h$ | EV |
|---|---|---|---|---|---|
| Ridge | 7,69 | 2,57 | 5,13 | 0,12 | không có |
| MLP + wd | 8,00 | 2,57 | 5,43 | 0,20 | 0,17 |
| MLP gốc | 15,22 | 2,90 | 12,32 | 0,18 | 4,23 |
| KAN gốc | 15,47 | 2,93 | 12,54 | 0,27 | 6,38 |
| KAN + phạt | 8,44 | 2,62 | 5,82 | 0,22 | 0,97 |
| KAN + L2 | 8,98 | 2,81 | 6,17 | 0,24 | 0,58 |

- Sai số một bước chỉ chiếm (2,93 − 2,57)/(15,47 − 8,00) ≈ **4,8%** chênh lệch KAN gốc và MLP + wd (hồ sơ cũ ghi 3%, sai).
- Kênh độ cong dưới 2% MSE ở mọi mô hình. Rời miền chỉ rõ ở Chebyshev (tỷ số 1,39 ở h30).
- **Phát hiện phải nói thẳng:** KAN gốc và MLP gốc (cùng weight decay $10^{-4}$) không phân định được: E1 = −0,06 (−0,71; +0,61). Vậy sai số tích lũy lớn là vấn đề của *mạng chưa được điều chuẩn đủ*, chưa có bằng chứng là đặc thù của KAN.
- Phản thực tế chéo: theo trung vị, đổi Jacobian làm sai số tăng 7,5 → 24,2, đổi sai số một bước chỉ tăng 7,5 → 10,4. Theo trung bình, hai tác động gần bằng nhau (8,1 → 32,5 và 8,1 → 27,1). Chỉ dùng làm bằng chứng phụ.
- **Hình 4.4:** phân rã theo $h$; **Hình 4.5:** $S_h$ theo $h$.

### 4.5 Hiệu quả của phạt độ cong (2,5 trang, RQ2)
- **Bảng 4.5** ($\Delta$RMSE = phạt − đối chứng, âm là phạt tốt hơn; TB h1–30):

| Phép so | Theo thước đo chốt trước (CI 95%) | Theo loss tương đối từng biến (CI 95%) |
|---|---|---|
| C3 KAN gốc | −0,336 (−0,449; −0,233) | −0,379 (−0,450; −0,314) |
| C4 KAN + L2 | −0,061 (−0,098; −0,026) | +0,023 (−0,017; +0,065) |
| C5 KAN + L1.5 | −0,107 (−0,148; −0,069) | −0,005 (−0,043; +0,039) |
| C5b KAN + dropout | −0,083 (−0,116; −0,052) | −0,148 (−0,242; −0,070) |
| E3 Ridge | +0,026 (+0,001; +0,052) | +0,031 (−0,005; +0,073) |
| E4 KAN + phạt MIMO | −0,031 (−0,066; +0,001) | **+0,055 (+0,021; +0,093)** |

- Kết luận vững: phạt tốt hơn KAN gốc và dropout ở cả hai cách tính (TB h1–30).
- Kết luận có điều kiện: hơn L2 và L1.5 chỉ theo thước đo chốt trước. Phạt kém L2 ở độ mặn, pH và NH3 trạm sông, và pH nhà máy; tốt nhất trong nhóm KAN đệ quy ở 9/13 biến.
- So với ensemble 5 KAN gốc: "ngang hoặc hơn, với chi phí dự báo bằng 1/5". Ưu thế đến hoàn toàn từ fold 2020H1; bỏ fold này thì $p=0{,}94$.
- Rollout loss chỉ giảm từ 1,261 xuống 1,106, kém mọi cách điều chuẩn trọng số.
- **Hình 4.6** (vẽ mới từ báo cáo có sẵn): các hiệu C3–E4 kèm khoảng tin cậy, hai cách tính đặt cạnh nhau.

### 4.6 Ablation và độ vững (2 trang)
- **Bảng 4.6** (RMSE TB h1–30, seed 0–4):

| Thay đổi | KAN + phạt | KAN gốc | MLP + wd | Ridge |
|---|---|---|---|---|
| Cấu hình chính | 0,914 | 1,400 | 0,896 | 0,880 |
| Bỏ đặc trưng lịch | 0,943 | 1,237 | 0,918 | 0,925 |
| Cửa sổ $L=7$ | 0,922 | 1,129 | 0,897 | 0,889 |
| Huấn luyện mini-batch | 0,901 | 1,296 | 0,892 | không chạy |
| Lưới mịn hơn ($G=10$, 3 seed) | 0,970 | 1,562 | không chạy | không chạy |
| Chỉ dữ liệu sau 04/2019 (4 fold) | 0,792 → 1,008 | 1,000 → 1,191 | 0,784 → 1,054 | 0,789 → 0,915 |

- Phạt tốt hơn KAN gốc ở mọi dòng. Thứ hạng giữa KAN + phạt, MLP và Ridge thay đổi theo điều kiện.
- Tách nhóm fold: 3 fold đã nhìn khi thiết kế và 3 fold chưa nhìn. C3, C5, C5b vững ở cả hai nhóm; C4 chỉ có ý nghĩa ở nhóm chưa nhìn; C6 không vững.

## Chương 5. Phân tích và thảo luận (5 trang)

### 5.1 Trả lời ba câu hỏi nghiên cứu (1,25 trang)
- Ghép kết quả thành một mạch: sai số một bước gần bằng nhau; khác biệt sinh ra khi sai số chạy vòng; điều chuẩn làm giảm vòng khuếch đại đó.

### 5.2 Vì sao phạt độ cong có tác dụng (1 trang)
- Bằng chứng ủng hộ: $S_h$ giảm từ 0,27 xuống 0,22; EV giảm từ 6,38 xuống 0,97.
- Điều chưa biết: L2 giảm EV mạnh hơn (0,58) nhưng sai số tổng không thấp hơn, nên giảm phương sai không phải toàn bộ câu chuyện. Không khẳng định "do hình dạng chứ không do độ lớn".

### 5.3 Vì sao Ridge khó bị vượt (0,75 trang)
- Dữ liệu ngắn, quan hệ gần tuyến tính ở thang sai phân, mô hình co về mức ổn định. Đối chiếu Green (2025) và Somalwar (2025). Viết dưới dạng cách giải thích hợp lý, chưa kiểm chứng.

### 5.4 Ý nghĩa thực tế (0,75 trang)
- Ở 14 ngày, mô hình tốt nhất của mỗi biến hơn Persistence khoảng 1–20%; riêng pH nhà máy không hơn. *Nguồn:* `results/main/table_units.csv`.
- Khuyến nghị: dùng Ridge làm mốc bắt buộc; nếu dùng KAN đệ quy thì phải điều chuẩn.

### 5.5 Giới hạn (1,25 trang)
1. Một bộ dữ liệu, một con sông; chưa tổng quát hóa được.
2. Mốc "trực tiếp" là MIMO, không phải huấn luyện riêng cho từng chân trời.
3. Ba trong sáu fold đã được nhìn khi thiết kế; đã kiểm tra riêng.
4. Bước bỏ gai dùng giá trị ngày hôm sau và ngưỡng tính trên toàn chuỗi: một rò rỉ nhỏ, ảnh hưởng ô cuối của cửa sổ ở 9/1 067 gốc kiểm tra. Mọi mô hình dùng chung dữ liệu này.
5. Kết luận phụ thuộc cách gộp sai số giữa các biến (C4, C5, E4).
6. Ablation bootstrap (A8) đổi cùng lúc mẫu dữ liệu và khởi tạo, nên không tách được riêng phương sai do dữ liệu.
7. Mốc 04/2019 được suy ra từ dữ liệu, không có tài liệu xác nhận.
8. Không so với các mạng sâu hiện đại; giả thuyết không đăng ký công khai.

## Chương 6. Kết luận và hướng phát triển (2 trang)
- Kết luận theo RQ1–RQ3, không thêm số mới.
- Hướng phát triển: thêm bộ dữ liệu; huấn luyện trực tiếp thật; phạt có trọng số theo biến; kết hợp phạt với ensemble; kiểm chứng giả thuyết về dừng sớm.

# C. Bảng thuật ngữ

Quy tắc: lần đầu xuất hiện viết tiếng Việt kèm tiếng Anh trong ngoặc; sau đó chỉ dùng dạng ở cột đầu.

| Dạng dùng trong luận văn | Tiếng Anh | Nghĩa dễ hiểu |
|---|---|---|
| Chuỗi thời gian đa biến | multivariate time series | Nhiều đại lượng cùng được đo theo thời gian |
| Dự báo đệ quy | recursive forecasting | Dự báo từng ngày, lấy kết quả làm đầu vào cho ngày sau |
| Dự báo trực tiếp | direct forecasting | Mỗi khoảng cách ngày có một mô hình riêng |
| MIMO | multi-input multi-output | Một mô hình cho ra cả 30 ngày cùng lúc |
| Chân trời dự báo ($h$) | forecast horizon | Dự báo trước bao nhiêu ngày |
| Gốc dự báo | forecast origin | Ngày bắt đầu dự báo |
| Sai số tích lũy | compounding error | Phần sai tăng dần do dùng lại dự báo cũ |
| Sai số một bước | one-step error | Sai số khi đầu vào là dữ liệu thật |
| Lan truyền | propagation | Sai số cũ đi qua mô hình thành sai số mới |
| Lan truyền ròng | net propagation | MSE tổng trừ MSE một bước |
| Độ nhạy $S_h$ | rollout sensitivity | Đầu vào lệch một chút thì dự báo ngày $h$ lệch bao nhiêu |
| Jacobian | Jacobian | Ma trận đạo hàm bậc nhất của đầu ra theo đầu vào |
| Độ cong | curvature | Mức uốn của hàm, đo bằng đạo hàm bậc hai |
| Phương sai ước lượng (EV) | estimation variance | Các lần huấn luyện khác nhau cho dự báo lệch nhau bao nhiêu |
| Rời miền dữ liệu | out-of-distribution drift | Dự báo đi vào vùng chưa có trong dữ liệu huấn luyện |
| Phản thực tế chéo | cross counterfactual | Ghép sai số của mô hình này với cách lan truyền của mô hình kia |
| Mạng Kolmogorov–Arnold (KAN) | Kolmogorov–Arnold network | Mạng nơ-ron có hàm học được trên từng cạnh |
| Hàm cơ sở | basis function | Các "viên gạch" ghép thành hàm trên cạnh |
| B-spline; RBF; Chebyshev | B-spline; radial basis function; Chebyshev | Ba loại hàm cơ sở dùng trong luận văn |
| Mạng truyền thẳng nhiều lớp (MLP) | multilayer perceptron | Mạng nơ-ron thông thường |
| GRU | gated recurrent unit | Mạng hồi quy có cổng |
| Hồi quy Ridge | ridge regression | Hồi quy tuyến tính có phạt L2 |
| VAR | vector autoregression | Hồi quy tuyến tính nhiều biến theo quá khứ |
| Persistence | persistence | Giả định ngày mai giống hôm nay |
| Điều chuẩn | regularization | Ràng buộc để mô hình không học quá mức |
| Phạt độ cong | curvature penalty | Điều chuẩn làm hàm trên cạnh bớt uốn |
| Weight decay (L2) | weight decay | Điều chuẩn làm trọng số nhỏ lại |
| Phạt L1.5 | L1.5 regularization | Điều chuẩn theo nhóm trọng số, của LipKAN |
| Dropout theo cạnh | edge dropout (DropKAN) | Tắt ngẫu nhiên một số cạnh khi học |
| Rollout loss | rollout loss | Huấn luyện trên sai số của cả chuỗi nhiều bước |
| KAN gốc | unregularized KAN | KAN B-spline, weight decay mặc định $10^{-4}$ |
| Seed | random seed | Số khởi tạo; mỗi seed là một lần huấn luyện độc lập |
| Ensemble | ensemble | Lấy trung bình dự báo của nhiều mô hình |
| Fold | fold | Một lượt chia huấn luyện, validation và kiểm tra |
| Validation | validation set | Dữ liệu để chọn siêu tham số, tách khỏi tập kiểm tra |
| Khoảng đệm | purge | Đoạn bỏ trống để tránh rò rỉ giữa các tập |
| Rò rỉ dữ liệu | data leakage | Vô tình dùng thông tin tương lai |
| Phân kỳ | divergence | Dự báo tăng vượt 10 lần sai số Persistence |
| Khoảng tin cậy (CI) | confidence interval | Khoảng giá trị phù hợp với dữ liệu |
| Bootstrap khối | block bootstrap | Lấy mẫu lại theo đoạn ngày liên tiếp |
| Kiểm định Diebold–Mariano | Diebold–Mariano test | Kiểm tra hai dự báo có sai số khác nhau không |
| Hiệu chỉnh Holm | Holm correction | Siết ngưỡng khi kiểm nhiều giả thuyết |
| Model Confidence Set (MCS) | model confidence set | Nhóm mô hình chưa thể loại khỏi vị trí tốt nhất |
| Ablation | ablation study | Bỏ hoặc đổi từng thành phần để xem ảnh hưởng |

**Tên biến:** pH sông (`pH_Song_SG`), độ mặn sông (`Man_song_saigon`), NH3 sông (`NH3_song_sai_gon`), pH nhà máy, độ đục (`Doduc`), mangan (`Mn`), sắt (`Fe`), màu biểu kiến (`Mau_BK`), màu thực (`Mau_thuc`), chất rắn lơ lửng (`SS`), độ dẫn điện (`Dodan`), NH3 nhà máy, oxy hòa tan (`DO`). Lưu ý `Man` là *độ mặn*, không phải mangan.

# D. Bảng ký hiệu

| Ký hiệu | Ý nghĩa | Giá trị hoặc đơn vị |
|---|---|---|
| $m$ | Số biến | 13 |
| $x_t\in\mathbb{R}^m$ | Trạng thái ngày $t$ sau chuẩn hóa | $[-1,1]$ trên tập huấn luyện |
| $L$ | Độ dài cửa sổ đầu vào | 15 ngày (ablation: 7) |
| $s_t$ | Cửa sổ thật tại gốc $t$: $(x_{t-L+1},\dots,x_t)$ | |
| $s_h$ | Cửa sổ thật ở bước $h$: $(x_{t+h-L},\dots,x_{t+h-1})$ | $s_1$ trùng cửa sổ tại gốc |
| $\hat{s}_h$ | Cửa sổ ở bước $h$, đã chứa dự báo | |
| $c_t$ | Vectơ 6 đặc trưng lịch | mùa 2 hài, pha triều 14,765 ngày |
| $h,\ H$ | Chân trời; chân trời dài nhất | $H=30$; mốc chính 14 và TB 1–30 |
| $F,\ g_\theta$ | Ánh xạ một bước; phần mạng học được | |
| $\hat{x}_{t+h}$ | Giá trị dự báo | |
| $e_h$ | Sai số dự báo đệ quy | |
| $\varepsilon_h$ | Sai số một bước (kênh 1) | |
| $\delta_h$ | Độ lệch của cửa sổ, $\hat{s}_h-s_h$ | |
| $o_h$ | Phần lẻ: lan truyền (kênh 2) | mã nguồn: `odd` |
| $q_h$ | Phần chẵn: độ cong (kênh 3) | mã nguồn: `even` |
| $J(s)$ | Jacobian $\partial F/\partial s$ | |
| $e^{\mathrm{lin}}_h$ | Sai số nếu chỉ lan truyền tuyến tính | |
| $P_h$ | Lan truyền ròng | MSE ×100 |
| $S_h$ | Độ nhạy của chuỗi dự báo | |
| $v$ | Hướng nhiễu đơn vị | $\lVert v\rVert=1$ |
| $\mathrm{EV}$ | Phương sai giữa các seed (kênh 4) | MSE ×100 |
| $S,\ \hat{x}^{(s)},\ \bar{x}$ | Số seed; dự báo của seed $s$; dự báo trung bình | 5 hoặc 10 seed |
| $\varphi_{oi}$ | Hàm trên cạnh từ nút $i$ đến nút $o$ | |
| $w_{oi},\ c_{oin}$ | Trọng số nhánh SiLU; hệ số hàm cơ sở | |
| $B_n$ | Hàm cơ sở thứ $n$ | 8 hàm mỗi cạnh |
| $G$ | Số ô lưới spline | 5 (ablation: 10) |
| $\lambda,\ R$ | Hệ số phạt; số hạng phạt độ cong | $\lambda$ được chọn: 10 hoặc 30 |
| $\ell_t(h)$ | Mất mát ở gốc $t$, TB các biến có quan sát | |
| $d_t,\ \bar{d}$ | Chênh lệch mất mát; trung bình của nó | |
| $B$ | Số lần bootstrap (khi viết $B=2000$) | phân biệt với $B_n$ |
| $\alpha$ | Mức ý nghĩa | 0,05; riêng MCS 0,10 |

Hai chỗ dễ nhầm đã xử lý: $S$ (số seed) và $S_h$ (độ nhạy) luôn đi kèm chỉ số khi là độ nhạy; $\varepsilon$ chỉ dùng cho sai số một bước.

# E. Tài liệu tham khảo và mức đã kiểm tra

Đã xác nhận tồn tại qua Crossref, arXiv hoặc trang tạp chí ngày 22/12/2026. Cột "Đã đọc" quyết định được trích tới đâu.

| Tài liệu | Dùng cho ý | Đã đọc |
|---|---|---|
| Ben Taieb, Atiya. IEEE TNNLS 27(1):62–76, 2016 | Phân rã sai số ở $h=2$ | Phần liên quan, có PDF |
| Ben Taieb và cs. Expert Syst. Appl. 39(8):7067–7083, 2012 | Phân loại chiến lược | Chỉ thông tin xuất bản |
| Green và cs. arXiv 2511.11461, 2025 (workshop) | Nhiễu, cấu trúc, phương sai | Toàn văn |
| Green và cs. arXiv 2606.12990, 2026 (workshop) | Rời miền khi dự báo đệ quy | Toàn văn |
| Green và cs. *Stratify*, DMKD 39:64, 2025 | Không chiến lược nào luôn thắng | Tóm tắt |
| Somalwar và cs. arXiv 2504.01766, 2025 | Khi nào loss nhiều bước có lợi | Phần liên quan |
| Liu và cs. *KAN*, ICLR 2025 (arXiv 2404.19756) | Kiến trúc KAN | Phần liên quan |
| Han và cs. arXiv 2408.11306, 2024 | KAN cho chuỗi thời gian | Đọc lướt |
| Vaca-Rubio và cs. IEEE Globecom Workshops, 2024 | KAN cho chuỗi thời gian | Tóm tắt |
| Slote và cs. *KANDy*, arXiv 2602.20413, 2026 | Rollout loss với KAN | Phần liên quan |
| Koenig và cs. *KAN-ODEs*, CMAME 432:117397, 2024 | KAN cho hệ động lực | Phần liên quan |
| Li và cs. Chaos 35(10):103120, 2025 | Reservoir computing + KAN | Tóm tắt |
| Bagrow. *KANs need curvature*, arXiv 2605.02190, 2026 | Phạt độ cong cho KAN | Bản v1 các mục chính; bản v2 (09/12/2026) phần mở đầu và các đoạn liên quan |
| Cang và cs. arXiv 2411.06727, 2024 | Phạt độ cong cho KAN | Toàn văn |
| Li và cs. *Generalization bounds for KANs…* (LipKAN), NeurIPS 2025 | Phạt L1.5 | Toàn văn |
| Altarabichi. *DropKAN*, arXiv 2407.13044, 2024 | Dropout theo cạnh | Tóm tắt |
| Noorizadegan và cs. Comput. Sci. Rev. 62:100991, 2026 | Tổng quan KAN | Mục 9 (bản arXiv) |
| Eilers, Marx. Statistical Science 11(2):89–121, 1996 | P-spline | Chỉ thông tin xuất bản |
| Venkatraman và cs. AAAI, 2015 | Data as Demonstrator | Phần thuật toán |
| Sangiorgio, Dercole. Chaos Solitons Fractals 139:110045, 2020 | Teacher forcing | Tóm tắt |
| Teutsch, Mäder. TMLR, 2022 | Teacher forcing | Đến mục 4.4 |
| Lambert và cs. arXiv 2203.09637, 2022 | Sai số tích lũy | Tóm tắt và phần đầu |
| Ju. Mach. Learn.: Sci. Technol. 7(2):025042, 2026 | KAN + Gaussian process | Khoảng 2/3 |
| Das và cs. COMPSAC 2026, 2029–2034 | KAN sụp khi đệ quy | **Chỉ tóm tắt; không lấy được toàn văn** |
| Kang và cs. *Point-ResKAN*, arXiv 2611.39467, 2026 | Sai số một bước và đệ quy của KAN trong mô phỏng dòng máu | Phần kết quả đệ quy và giới hạn |
| Granata và cs. J. Hydrology 645:132175, 2024 | KAN trong thủy văn | Tóm tắt |
| Nguyen và cs. RIVF, 605–610, 2025 | KAN cho độ mặn sông | Tóm tắt |
| Chen và cs. J. Hydrology 680:136431, 2026 | KAN cảnh báo thiếu oxy | Tóm tắt |
| Than và cs. J. Hydrology 596:126099, 2021 | Dự báo sông Đồng Nai | Tóm tắt |
| Wang và cs. J. Water Process Eng. 71:107164, 2025 | Dự báo nước thô | Tóm tắt |
| Thai-Hoang và cs. J. Water and Health 20:491–504, 2022 | Bối cảnh sông Sài Gòn | Tóm tắt (qua kết quả tìm kiếm) |
| Diebold, Mariano. JBES 13(3):253–263, 1995 | Kiểm định DM | Qua Diebold (2015) |
| Diebold. JBES 33(1), 2015 | Giả định và cách dùng DM | Các đoạn liên quan |
| Harvey và cs. Int. J. Forecasting 13(2):281–291, 1997 | Hiệu chỉnh mẫu nhỏ | **Chưa đọc được** |
| Newey, West. Econometrica 55(3):703, 1987 | Phương sai dài hạn | Chỉ thông tin xuất bản |
| Holm. Scand. J. Stat. 6(2):65–70, 1979 | Kiểm nhiều giả thuyết | Tóm tắt |
| Hansen và cs. Econometrica 79(2):453–497, 2011 | Model Confidence Set | Tóm tắt |
| Quaedvlieg. JBES 39(1):40–53, 2021 | So sánh nhiều chân trời | Tóm tắt |

- **Không dùng:** Rather và cộng sự (arXiv 2511.18613), vì tác giả đã rút bài do lỗi mã.
- Bài mới đọc tóm tắt chỉ được trích cho ý có trong tóm tắt. Bài "chỉ thông tin xuất bản" hoặc "chưa đọc được" phải đọc trước khi viết mục tương ứng; nếu không đọc được thì chỉ nêu tên phương pháp kèm nguồn gốc và ghi vào danh sách điểm chưa kiểm chứng.
- Bài của Kang và cộng sự có so sai số một bước với sai số đệ quy của mô hình KAN và MLP (trên dữ liệu mô phỏng dòng máu). Các đoạn đã đọc không phân rã nguyên nhân, nên câu về khoảng trống vẫn giữ được. Sẽ đọc trọn bài trước khi viết Chương 2.

# F. Những chỗ hồ sơ cũ sai hoặc viết quá mức

Phát hiện khi tính lại từ dữ liệu và đọc lại mã nguồn. Luận văn sẽ dùng bản sửa ở cột phải.

| # | Hồ sơ cũ viết | Bản sửa dùng trong luận văn |
|---|---|---|
| 1 | Sai số một bước chiếm khoảng 3% chênh lệch KAN–MLP | Khoảng 5% (4,8%) |
| 2 | Ô thiếu chiếm 2,2% | 1,85% (519/28 080) |
| 3 | GRU có 12 935 tham số | 12 747 |
| 4 | "Mangan" trong nhóm biến trạm sông mà phạt kém L2 | Là **độ mặn** (`Man`); nhầm tên |
| 5 | Kiểm định gộp gọi là "DM–HLN" | Phép gộp không có hiệu chỉnh HLN. Thử thêm hiệu chỉnh: kết luận ở TB h1–30 không đổi |
| 6 | Phạt đệ quy "ngang" phạt MIMO | Chỉ đúng với thước đo chính; theo loss tương đối thì kém (+0,055) |
| 7 | Phản thực tế chéo cho thấy Jacobian là nguồn chính | Chỉ đúng theo trung vị; dùng làm bằng chứng phụ |
| 8 | Sai số tích lũy là vấn đề riêng của KAN | KAN gốc và MLP gốc không phân định được; vấn đề nằm ở thiếu điều chuẩn |
| 9 | "Đăng ký trước" | "Giả thuyết chốt trước khi chạy": chỉ có trong tài liệu nội bộ |
| 10 | Bỏ gai không gây rò rỉ (không nhắc tới) | Có rò rỉ nhỏ; ghi vào giới hạn |
| 11 | A8 đo "phương sai do dữ liệu" | Đo gộp dữ liệu và khởi tạo |

# G. Thông tin còn thiếu và việc kiểm chứng còn lại

**Cần bạn cung cấp:** tên trường, khoa, chuyên ngành; họ tên và mã học viên; giảng viên hướng dẫn; mẫu trình bày của trường (nếu có); nguồn và quyền sử dụng bộ dữ liệu `CLN_SG_V2.xlsx`. Nếu chưa có, bản Word ghi [CẦN BỔ SUNG].

**Tôi sẽ làm trước khi viết từng chương:**

- Tính lại các số khảo sát dữ liệu có dấu (†): mùa, triều, tính dừng, đổi cách đo.
- Tính lại độc lập Model Confidence Set.
- Đọc phần còn thiếu của các bài ở mục E, ưu tiên Bagrow bản 12/2026, Diebold (2015) và Harvey và cộng sự (1997).
- Lập file đối chiếu: mỗi con số trong luận văn trỏ về một file kết quả.

**Đã tính lại độc lập và khớp:** số lần chạy và số lần phân kỳ, bảng RMSE (18 cấu hình), siêu tham số được chọn, kiểm định C3–C6 và E3, phần ablation. Khoảng tin cậy và E1 được chạy lại với hạt giống ngẫu nhiên khác bằng chính mã của dự án, cho kết quả gần như trùng.

# H. Quyết định cần duyệt

| # | Câu hỏi | Đề xuất |
|---|---|---|
| 1 | Tên đề tài | Phương án 1 ở mục A.1 |
| 2 | Bố cục 6 chương, 41 trang | Đồng ý |
| 3 | Viết kết luận theo bản sửa ở mục F, dù yếu hơn bản cũ | Đồng ý. Hội đồng dễ bắt lỗi nhất ở điểm 6 và 8 |
| 4 | Vai trò của phạt độ cong | Trình bày là "đánh giá và giải thích một kỹ thuật đã có trong bối cảnh mới", không phải "đề xuất phương pháp mới" |
| 5 | Kết quả ensemble của KAN + phạt mà tôi tính thêm lúc kiểm tra (0,866) | Không đưa vào, vì không có trong kế hoạch chốt trước |
| 6 | Định dạng | A4, Times New Roman 13, giãn dòng 1,5, lề trái 3,5 cm, các lề khác 2–3 cm, trích dẫn IEEE; thay bằng mẫu của trường nếu có |
| 7 | Khai báo dùng AI trong nghiên cứu và viết luận văn | Có một đoạn khai báo ở phần đầu. Bạn cần kiểm tra quy định của trường trước khi nộp |
