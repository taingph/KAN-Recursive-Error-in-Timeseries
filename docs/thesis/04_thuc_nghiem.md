# Chương 4. Thiết lập và kết quả thực nghiệm

## 4.1 Dữ liệu và tiền xử lý

### 4.1.1 Mô tả dữ liệu

Bộ dữ liệu ghi 13 chỉ tiêu chất lượng nước thô sông Sài Gòn theo ngày, từ 01/02/2017 đến 31/12/2022. Dữ liệu gồm 2 160 ngày liên tục, tổng cộng 28 080 ô giá trị. Ba chỉ tiêu được đo ở trạm trên sông; mười chỉ tiêu còn lại được đo ở đầu vào nhà máy. Bảng 4.1 liệt kê các biến. File dữ liệu không ghi đơn vị đo, nên các giá trị được nêu theo "đơn vị của bộ dữ liệu"; việc này không ảnh hưởng đến các kết quả chính vì sai số được chuẩn hóa theo từng biến.

::: {custom-style="Bang"}
Bảng 4.1. Mười ba chỉ tiêu nước thô (2017–2022, sau khi làm sạch)
:::

| Chỉ tiêu | Tên trong file | Trung vị | Độ lệch chuẩn | Số ô thiếu | Tỷ lệ thiếu (%) |
|:----|:------|----:|----:|---:|---:|
| pH sông | pH_Song_SG | 6,29 | 0,43 | 73 | 3,38 |
| Độ mặn sông | Man_song_saigon | 43,0 | 21,5 | 53 | 2,45 |
| NH~3~ sông | NH3_song_sai_gon | 0,70 | 0,40 | 100 | 4,63 |
| pH nhà máy | pH_vao_nha_may | 7,00 | 0,17 | 5 | 0,23 |
| Độ đục | Doduc_vao_nha_may | 33,9 | 18,5 | 5 | 0,23 |
| Mangan | Mn_vao_nha_may | 134,2 | 36,5 | 5 | 0,23 |
| Sắt | Fe_vao_nha_may | 0,93 | 0,31 | 8 | 0,37 |
| Màu biểu kiến | Mau_vao_nha_may_BK | 244,3 | 129,9 | 7 | 0,32 |
| Màu thực | Mau_vao_nha_may_thuc | 6,75 | 3,03 | 6 | 0,28 |
| Chất rắn lơ lửng (SS) | SS_vao_nha_may | 31,8 | 15,2 | 190 | 8,80 |
| Độ dẫn điện | Dodan_vao_nha_may | 175,0 | 91,4 | 17 | 0,79 |
| NH~3~ nhà máy | NH3_vao_nha_may | 0,27 | 0,14 | 32 | 1,48 |
| Oxy hòa tan (DO) | DO_vao_nha_may | 2,80 | 0,76 | 18 | 0,83 |

Bốn đặc điểm của dữ liệu ảnh hưởng đến thiết kế thực nghiệm:

- **Mùa.** Hai hài năm giải thích 35–47% phương sai của nhóm chỉ tiêu gắn với phù sa (độ đục, mangan, sắt, màu biểu kiến, SS), với đỉnh vào tháng 9–10. Với độ mặn và độ dẫn điện, tỷ lệ này là 13–22% và mức cao rơi vào mùa khô.
- **Triều.** Khi lấy logarit và trừ trung bình trượt 31 ngày để chỉ còn dao động ngắn hạn, chu kỳ nửa tháng triều 14,765 ngày giải thích khoảng 13% phương sai còn lại của SS và mangan, 12% của độ dẫn điện. Hai chu kỳ giả để đối chứng (14,0 và 15,5 ngày) giải thích nhiều nhất 1%. Vì vậy pha triều được đưa vào đặc trưng lịch.
- **Mức trung bình dịch theo năm.** Trong năm 2020, độ dẫn điện và độ mặn trung bình cao hơn giai đoạn trước đó hơn 1,7 độ lệch chuẩn. Trong năm 2022, pH nhà máy cao hơn 1,9 độ lệch chuẩn (Hình 4.1). Mô hình phải dự báo ở những mức mà tập huấn luyện ít gặp.
- **Thay đổi cách đo.** Khoảng tháng 4/2019, cách làm tròn của độ mặn và NH~3~ ở trạm sông thay đổi rõ rệt, cho thấy cách đo hoặc cách ghi số đã đổi. Kiểu số cũ xuất hiện trở lại trong khoảng tháng 10/2021 đến tháng 3/2022, nên dữ liệu sau mốc này cũng không hoàn toàn đồng nhất. Mốc này được suy ra từ dữ liệu; không có tài liệu xác nhận.

![](figures/h4_1.png){width=14.8cm}

::: {custom-style="Hinh"}
Hình 4.1. Ba chuỗi tiêu biểu: độ đục có mùa rõ, độ mặn có những đợt tăng cao trong mùa khô 2019–2021, pH nhà máy dịch mức dần theo thời gian.
:::

### 4.1.2 Tiền xử lý

Trước khi huấn luyện, dữ liệu đi qua bốn bước:

1. **Đánh dấu ô không hợp lệ.** Giá trị 0 được coi là thiếu vì không có ý nghĩa vật lý với các chỉ tiêu này. Gai đơn ngày, tức một giá trị nhảy mạnh rồi trở lại ngay ngày sau, bị loại. Tổng cộng có 519 ô thiếu (1,85%): 458 ô trống sẵn, 42 giá trị 0 và 19 gai.
2. **Điền ô thiếu chỉ bằng quá khứ và cùng ngày.** Mỗi biến được ước lượng bằng hồi quy theo 12 biến còn lại trong cùng ngày, cộng với phần dư quan sát được gần nhất trước đó. Hệ số hồi quy chỉ ước lượng trên tập huấn luyện. Nội suy tuyến tính hai phía chính xác hơn ở các khoảng trống ngắn, nhưng dùng giá trị tương lai: trong thử nghiệm, với cửa sổ 7 ngày, nó gây rò rỉ ở tới 21,4% số gốc kiểm tra của một giai đoạn.
3. **Biến đổi thang đo.** Bảy biến lệch phải (độ mặn, NH~3~ sông, độ đục, hai loại màu, SS, độ dẫn điện) được lấy logarit. Mọi biến được đưa về đoạn $[-1;\,1]$ theo giá trị nhỏ nhất và lớn nhất của tập huấn luyện.
4. **Loại ô đã điền khỏi phép tính sai số.** Ô được điền vẫn làm đầu vào nhưng không bao giờ làm đáp án khi đo sai số.

## 4.2 Giao thức thực nghiệm

Mô hình được đánh giá trên sáu giai đoạn kiểm tra nối tiếp, mỗi giai đoạn nửa năm, từ 2020H1 đến 2022H2 (H1 là nửa đầu năm, H2 là nửa cuối). Mỗi lượt gồm một tập huấn luyện, một tập validation và một giai đoạn kiểm tra gọi là một *fold*. Tập huấn luyện mở rộng dần, tập validation là 12 tháng ngay trước giai đoạn kiểm tra (Hình 4.2). Giữa các tập có khoảng đệm 30 ngày, để không có ngày nào vừa là đích của tập trước vừa thuộc tập sau. Số gốc huấn luyện tăng từ 655 ở fold đầu lên 1 567 ở fold cuối; tổng số gốc kiểm tra là 1 067.

![](figures/h4_2.png){width=14.5cm}

::: {custom-style="Hinh"}
Hình 4.2. Sáu fold: tập huấn luyện mở rộng dần, tập validation 12 tháng, giai đoạn kiểm tra nửa năm.
:::

*Chọn siêu tham số.* Mọi mô hình học dừng sớm và chọn siêu tham số theo cùng một tiêu chí: sai số dự báo đệ quy 30 bước trên tập validation. Sai số một bước không được dùng vì nó không phản ánh chất lượng khi chạy đệ quy. Siêu tham số được chọn riêng cho từng fold; tập kiểm tra không tham gia vào việc chọn siêu tham số của fold đó. Các quyết định thiết kế chung thì có dựa vào ba fold đã nhìn (mục 4.6.2). Mức được chọn như sau:

- KAN + phạt: $\lambda=30$ ở 2020H1 và 2022H2, $\lambda=10$ ở bốn fold còn lại.
- MLP + wd: 0,01 ở 2020H1 và 0,001 ở năm fold còn lại.
- KAN + L2: 0,03 ở 2020H1, 0,01 ở ba fold tiếp theo, 0,003 ở hai fold năm 2022.
- KAN + L1.5: 0,003 ở ba fold đầu, 0,001 ở ba fold sau. KAN + dropout: 0,5 ở bốn fold đầu, 0,3 ở hai fold sau.

Nhiều mức được chọn nằm ở biên của lưới, kể cả $\lambda=30$. Với L2, mức 0,001 đã được chạy thêm và không fold nào chọn; các biên khác chưa được mở rộng.

*Khối lượng tính toán.* Thực nghiệm gồm 1 672 lần chạy, tính cả lưới siêu tham số và ablation. Một lần chạy bị coi là *phân kỳ* nếu RMSE ở một chân trời nào đó vượt 10 lần RMSE của Persistence. Có 8 lần như vậy: 1 của KAN gốc, 3 của MLP gốc và 4 của KAN Chebyshev. Các lần này được giữ trong bảng RMSE và ghi rõ, vì phân kỳ là một hành vi thật của mô hình. Chúng bị loại khỏi phép phân rã ở cả năm kênh, nên các số ở mục 4.4 mô tả những lần chạy không phân kỳ. Trong kiểm định, mất mát của các cấu hình có lần phân kỳ được chặn ở 10 lần mất mát của Persistence, để vài giá trị cực lớn không quyết định kết quả.

*Những phần được thêm sau khi đã xem kết quả.* Gồm: seed 5–9 cho KAN gốc và MLP (300 lần chạy); mức L2 0,001 (30 lần chạy); độ nhạy $S_h$, thay cho thước đo lan truyền dự kiến ban đầu; phép kiểm tra bằng loss tương đối; phân tích mức phi tuyến ở mục 4.5.3; và phép tính lại khi bỏ độ dẫn điện ở mục 4.5.1.

::: {custom-style="Bang"}
Bảng 4.2. Cấu hình huấn luyện
:::

| Thành phần | Giá trị |
|:-----|:----------|
| Cửa sổ, đặc trưng lịch | 15 ngày; 6 đặc trưng (4 mùa, 2 pha triều) |
| Mục tiêu học | Mức thay đổi so với ngày trước, công thức (3.1) |
| Kích thước mạng đệ quy | KAN: 8 nút ẩn, 15 408 tham số. MLP: 64 nút ẩn, 13 773. GRU: 56 nút ẩn, 12 747 |
| Tối ưu | Adam [@adam] có weight decay, tốc độ học 0,003, dùng toàn bộ tập huấn luyện ở mỗi bước |
| Dừng sớm | Tối đa 4 000 epoch; kiểm tra validation mỗi 10 epoch; dừng sau 40 lần không cải thiện |
| Weight decay mặc định | $10^{-4}$ |
| Số seed mỗi fold | KAN gốc và MLP: 10. Mô hình học khác: 5. Mô hình tất định: 1 |

## 4.3 Độ chính xác tổng thể

Bảng 4.3 cho RMSE chuẩn hóa của các mô hình; số in đậm là giá trị thấp nhất của mỗi cột. Ba nhận xét chính như sau.

::: {custom-style="Bang"}
Bảng 4.3. RMSE chuẩn hóa, trung bình 13 biến, trung bình seed và 6 fold (thấp hơn là tốt hơn)
:::

| Mô hình | $h=1$ | $h=7$ | $h=14$ | $h=30$ | TB 1–30 | Phân kỳ |
|:------|---:|---:|---:|---:|---:|---:|
| **Đệ quy** | | | | | | |
| Ridge | **0,482** | **0,834** | 0,893 | 0,993 | **0,880** | 0/6 |
| MLP + wd | 0,484 | 0,874 | **0,888** | 0,969 | 0,894 | 0/60 |
| KAN + phạt | 0,492 | 0,884 | 0,929 | 1,014 | 0,914 | 0/30 |
| GRU | 0,509 | 0,887 | 0,948 | 1,010 | 0,919 | 0/30 |
| VAR | 0,524 | 0,891 | 0,947 | 1,022 | 0,925 | 0/6 |
| KAN + L2 | 0,497 | 0,913 | 0,925 | 1,040 | 0,939 | 0/30 |
| KAN + L1.5 | 0,501 | 0,944 | 0,951 | 1,082 | 0,972 | 0/30 |
| Persistence + lịch | 0,509 | 0,965 | 0,970 | 1,041 | 0,974 | 0/6 |
| KAN + dropout | 0,498 | 0,933 | 0,979 | 1,149 | 0,993 | 0/30 |
| Persistence | 0,513 | 1,002 | 0,972 | 1,057 | 0,997 | 0/6 |
| Lặp 15 ngày | 0,972 | 0,978 | 0,982 | 1,057 | 1,015 | 0/6 |
| KAN + rollout loss | 0,521 | 1,036 | 1,096 | 1,301 | 1,106 | 0/30 |
| KAN B-spline trên $\tanh$ | 0,515 | 1,011 | 1,109 | 1,352 | 1,115 | 0/30 |
| KAN RBF | 0,514 | 1,021 | 1,098 | 1,517 | 1,156 | 0/30 |
| KAN gốc (B-spline) | 0,512 | 1,026 | 1,171 | 1,963 | 1,261 | 1/60 |
| MLP gốc | 0,517 | 0,990 | 1,197 | 39,536 | 3,569 | 3/60 |
| KAN Chebyshev | 0,525 | 1,140 | 1,436 | 24,162 | 4,872 | 4/30 |
| **MIMO** | | | | | | |
| KAN + phạt | 0,521 | 0,920 | 0,910 | **0,959** | 0,916 | 0/30 |
| Ridge | **0,482** | 0,861 | 0,932 | 1,100 | 0,938 | 0/6 |
| MLP + wd | 0,501 | 0,923 | 0,928 | 1,021 | 0,939 | 0/60 |
| MLP gốc | 0,528 | 0,946 | 0,948 | 1,047 | 0,961 | 0/60 |
| KAN gốc | 0,522 | 0,958 | 0,961 | 1,026 | 0,965 | 0/60 |
| KAN RBF | 0,520 | 0,982 | 0,959 | 1,042 | 0,980 | 0/30 |

**Thứ nhất, sai số một bước gần nhau, sai số nhiều bước thì không.** Ở $h=1$, trừ mô hình lặp 15 ngày, mọi mô hình nằm trong khoảng 0,482–0,525. Ở $h=30$, KAN gốc đã lên 1,963, gấp đôi Ridge (tính theo trung vị seed là 1,50, tức khoảng 1,5 lần). Các giá trị rất lớn của MLP gốc và Chebyshev ở $h=30$ do vài lần phân kỳ gây ra; tính theo trung vị seed, TB 1–30 của hai mô hình là 1,364 và 1,729, còn của KAN gốc là 1,171. Hình 4.3 cho thấy các đường tách nhau ngay từ tuần đầu tiên.

**Thứ hai, chạy đệ quy không phải lúc nào cũng bất lợi.** Với Ridge và MLP + wd, bản đệ quy có TB 1–30 thấp hơn bản MIMO (0,880 so với 0,938; 0,894 so với 0,939). Với KAN + phạt, hai bản gần bằng nhau (0,914 và 0,916). Các mạng chưa được điều chuẩn đủ mới thiệt nhiều khi chạy đệ quy: KAN gốc 1,261 so với 0,965, KAN RBF 1,156 so với 0,980, MLP gốc 3,569 (trung vị seed 1,364) so với 0,961.

**Thứ ba, mô hình đơn giản rất khó bị vượt.** Ridge có TB 1–30 thấp nhất. KAN + phạt kém Ridge một chút: $\Delta\mathrm{RMSE}=+0{,}026$ ở cả hai mốc, và hai khoảng tin cậy đều không chứa 0 (Bảng 4.6).

![](figures/h4_3.png){width=14cm}

::: {custom-style="Hinh"}
Hình 4.3. RMSE theo chân trời dự báo. Hình dùng *trung vị* seed trong mỗi fold để các lần phân kỳ không che khuất phần còn lại, còn Bảng 4.3 dùng *trung bình* seed; vì vậy KAN gốc ở $h=30$ là 1,50 trong hình và 1,96 trong bảng.
:::

Bảng 4.4 tách kết quả theo fold. Fold 2020H1 khó nhất: tập huấn luyện ngắn nhất và là đợt độ mặn cao bất thường. Ở fold này, không mạng nơ-ron đệ quy nào hơn được Persistence (1,271); chỉ mô hình lặp 15 ngày (1,166), Ridge (1,173) và Persistence + lịch (1,247) tốt hơn. Ở năm fold còn lại, Ridge, MLP + wd, KAN + phạt và KAN + L2 đều tốt hơn Persistence.

::: {custom-style="Bang"}
Bảng 4.4. RMSE chuẩn hóa TB 1–30 theo fold (dự báo đệ quy)
:::

| Mô hình | 2020H1 | 2020H2 | 2021H1 | 2021H2 | 2022H1 | 2022H2 |
|:-----|---:|---:|---:|---:|---:|---:|
| Ridge | 1,173 | 0,950 | 0,861 | 0,748 | 0,689 | 0,859 |
| MLP + wd | 1,275 | 0,954 | 0,887 | 0,757 | 0,670 | 0,817 |
| KAN + phạt | 1,343 | 0,977 | 0,909 | 0,758 | 0,677 | 0,822 |
| GRU | 1,305 | 0,972 | 0,874 | 0,753 | 0,689 | 0,923 |
| KAN + L2 | 1,296 | 0,940 | 0,973 | 0,801 | 0,773 | 0,853 |
| Persistence | 1,271 | 1,019 | 1,067 | 0,917 | 0,794 | 0,915 |
| KAN gốc | 2,590 | 1,111 | 1,092 | 0,922 | 0,841 | 1,013 |

**Tập mô hình tin cậy.** Thủ tục MCS được chạy trên 21 cấu hình (không gồm MLP gốc). Ở TB 1–30, mười cấu hình được giữ: sáu mô hình đệ quy Ridge, MLP + wd, KAN + phạt, GRU, VAR, KAN + L2, mô hình lặp 15 ngày, và ba bản MIMO của Ridge, MLP + wd, KAN + phạt. Mọi KAN đệ quy chưa điều chuẩn đều bị loại, cùng với KAN + rollout loss, KAN + L1.5, KAN + dropout, hai bản MIMO của KAN chưa điều chuẩn, Persistence và Persistence + lịch. Dữ liệu vì vậy chưa đủ để nói ai tốt nhất trong nhóm dẫn đầu. MCS so nhiều mô hình cùng lúc nên thận trọng hơn so sánh từng cặp; do đó KAN + phạt vẫn ở trong tập dù kém Ridge khi so riêng hai mô hình. Ở $h=14$, tập giữ lại rộng hơn, 16 cấu hình, gồm cả Persistence.

Khi lặp lại với loss tương đối, 16 cấu hình được giữ, trong đó có cả Persistence. Năm cấu hình bị loại ở cả hai thước đo là KAN gốc, KAN RBF, KAN Chebyshev, KAN B-spline trên $\tanh$ và KAN + rollout loss. Đây là phần vững nhất của kết quả MCS.

**So KAN + phạt với MLP + wd cần thận trọng.** Theo Bảng 4.3, MLP + wd tốt hơn (0,894 so với 0,914). Theo thước đo (3.10), dấu đảo lại: $\Delta\mathrm{RMSE}=-0{,}029$ (−0,060; +0,002), nhưng khoảng tin cậy chứa 0 và nếu bỏ fold 2020H1 thì chênh lệch chỉ còn +0,001. Theo loss tương đối, MLP + wd tốt hơn rõ: +0,095 (+0,065; +0,130). Vì các cách tính cho câu trả lời khác nhau, luận văn không kết luận KAN + phạt hơn MLP.

## 4.4 Phân rã sai số

### 4.4.1 Phần sai thêm xuất hiện khi dùng lại dự báo

Bảng 4.5 phân rã MSE theo Chương 3. Các số được tính trên dữ liệu đã chuẩn hóa về $[-1;\,1]$ rồi nhân 100, nên không so trực tiếp được với RMSE ở Bảng 4.3. Riêng kênh 4 được tính trên seed 0–4 cho mọi mô hình học.

KAN gốc có MSE cao hơn MLP + wd 7,47 đơn vị (15,47 so với 8,00). Trong đó sai số một bước chỉ góp 0,36 đơn vị, tức 4,8%; phần còn lại, 95,2%, nằm ở lan truyền ròng. So với Ridge, tỷ lệ cũng tương tự: chênh 7,78 đơn vị, trong đó 0,36 ở sai số một bước. Nói cách khác, ở từng bước KAN gốc chỉ kém MLP + wd khoảng 14% (2,93 so với 2,57); phần lớn chênh lệch xuất hiện khi dự báo được đưa trở lại đầu vào. Đây là cách chia sai số, chưa phải bằng chứng nhân quả, vì lan truyền ròng gồm cả hậu quả cộng dồn của các sai số một bước (mục 3.3.1).

::: {custom-style="Bang"}
Bảng 4.5. Phân rã sai số đệ quy, TB 1–30 (các cột MSE nhân 100)
:::

| Mô hình | $\mathrm{MSE}(e)$ | Kênh 1: $\mathrm{MSE}(\varepsilon)$ | Kênh 2: $P_h$ | Kênh 2: $S_h$ | Kênh 3: $\mathrm{MSE}(q)$ | Kênh 4: $\mathrm{EV}$ | Kênh 5: tỷ số láng giềng ($h=30$) |
|:-----|---:|---:|---:|---:|---:|---:|---:|
| Ridge | 7,69 | 2,57 | 5,13 | 0,12 | 0 | – | 0,69 |
| MLP + wd | 8,00 | 2,57 | 5,43 | 0,20 | 0,003 | 0,17 | 0,78 |
| MLP gốc | 15,22 | 2,90 | 12,32 | 0,18 | 0,059 | 4,23 | 0,97 |
| KAN gốc | 15,47 | 2,93 | 12,54 | 0,27 | 0,193 | 6,38 | 1,05 |
| KAN RBF | 14,13 | 3,03 | 11,10 | 0,28 | 0,086 | 4,70 | 1,13 |
| KAN Chebyshev | 23,54 | 3,14 | 20,40 | 0,42 | 0,192 | 10,23 | 1,39 |
| KAN B-spline trên $\tanh$ | 12,89 | 2,95 | 9,94 | 0,26 | 0,157 | 3,64 | 0,99 |
| KAN + phạt | 8,44 | 2,62 | 5,82 | 0,22 | 0,057 | 0,97 | 0,79 |
| KAN + L2 | 8,98 | 2,81 | 6,17 | 0,24 | 0,047 | 0,58 | 0,88 |
| KAN + dropout | 10,19 | 2,81 | 7,38 | 0,25 | 0,079 | 1,38 | 0,94 |
| KAN + rollout loss | 12,29 | 3,10 | 9,19 | 0,25 | 0,078 | 3,47 | 0,90 |

Hình 4.4 cho thấy phần sai số một bước gần như phẳng theo $h$ ở cả ba mô hình, còn phần lan truyền của KAN gốc tăng gần như liên tục đến ngày 30.

![](figures/h4_4.png){width=15.3cm}

::: {custom-style="Hinh"}
Hình 4.4. Phân rã MSE theo chân trời dự báo. Phần xanh là sai số một bước, phần cam là lan truyền ròng. Các lần phân kỳ đã bị loại.
:::

### 4.4.2 Độ nhạy và các kênh còn lại

**Độ nhạy.** Độ nhạy của Ridge giảm từ 0,22 ở ngày đầu xuống 0,09 ở ngày 30: ảnh hưởng của một sai lệch ban đầu nhạt dần. Độ nhạy của KAN gốc giảm nhẹ rồi tăng lên 0,30, của Chebyshev tăng lên 0,36 (Hình 4.5). Hai mô hình này vượt mốc 0,26 của Persistence ở những ngày cuối, tức là khuếch đại sai lệch; bốn mô hình còn lại trong hình nằm dưới mốc. Trong sáu mô hình của Hình 4.5, mô hình có độ nhạy cao hơn cũng có RMSE TB 1–30 lớn hơn. MLP gốc là ngoại lệ đáng chú ý: $S_h$ của nó thấp (0,18) nhưng lan truyền ròng lớn. Độ nhạy vì vậy giúp giải thích sai khác giữa các KAN, chưa phải lời giải thích chung cho mọi mạng.

![](figures/h4_5.png){width=13.8cm}

::: {custom-style="Hinh"}
Hình 4.5. Độ nhạy của dự báo theo cửa sổ đầu vào, ở từng chân trời (trung vị theo seed rồi theo fold; Bảng 4.5 dùng trung bình).
:::

**Độ cong.** Ở TB 1–30, $\mathrm{MSE}(q)$ không vượt quá 1,25% MSE tổng ở bất kỳ mô hình nào: tại từng bước, phần đóng góp trực tiếp của độ cong rất nhỏ. Xét cộng dồn qua 30 bước, phi tuyến có ảnh hưởng lớn nhưng theo hướng ngược lại. MSE thật của KAN gốc *thấp hơn* MSE của chuỗi lan truyền tuyến tính 10,28 đơn vị (khoảng tin cậy 7,51 đến 13,36); với KAN + phạt, khoảng cách này là 0,47. Nghĩa là phi tuyến kìm bớt sai số, còn phần làm sai số tăng là đạo hàm bậc nhất. Giả thuyết ban đầu, rằng độ cong của KAN trực tiếp biến nhiễu thành thiên lệch, không được dữ liệu ủng hộ. Các tích chéo giữa ba kênh chưa được đo riêng.

**Phương sai giữa các lần huấn luyện.** Với KAN gốc, $\mathrm{EV}$ chiếm 35% sai số (tỷ lệ tính trong từng fold rồi lấy trung bình). Với KAN + phạt, tỷ lệ này là 10%; với MLP + wd là 2%. Cùng dữ liệu và cùng cấu hình, chỉ đổi seed đã cho các dự báo KAN gốc khác nhau đáng kể.

**Rời miền.** Ở $h=30$, chỉ Chebyshev (1,39), RBF (1,13) và KAN gốc (1,05) có tỷ số láng giềng lớn hơn 1. Tỷ lệ ô thưa cho cùng bức tranh: 4,3% với dữ liệu thật, 5,7% với KAN gốc, 12,9% với Chebyshev, 2,7% với KAN + phạt. Rời miền rõ rệt chỉ xảy ra ở Chebyshev, mô hình có sai số lớn nhất.

**Loại hàm cơ sở.** RBF, có tính cục bộ như B-spline, có sai số gần với B-spline. Nhánh kiểm soát B-spline trên $\tanh$ có MSE thấp hơn B-spline thường (12,89 so với 15,47), nên phép $\tanh$ không phải nguyên nhân khiến Chebyshev kém. Kết quả này phù hợp với việc tính toàn cục của Chebyshev gây bất lợi, dù thực nghiệm chưa chứng minh trực tiếp.

### 4.4.3 Có phải vấn đề của riêng KAN?

So với MLP + wd, KAN gốc mất thêm nhiều hơn khi chuyển từ MIMO sang đệ quy. Hiệu của hai phần mất thêm, tính bằng MSE chuẩn hóa ở TB 1–30, là +1,03 (+0,58; +1,66). Nhưng phép so này không cân bằng: MLP + wd đã được chọn weight decay, còn KAN gốc thì chưa.

Khi so với MLP gốc, có cùng weight decay $10^{-4}$, hiệu đó là −0,06 (−0,71; +0,61), tức không phân định được. Bảng 4.5 cũng cho thấy hai mô hình gần như trùng nhau ở tổng, kênh 1 và lan truyền ròng, dù KAN gốc có độ nhạy và $\mathrm{EV}$ cao hơn. Kết luận phù hợp với dữ liệu là: sai số tích lũy lớn xuất hiện ở *cả KAN lẫn MLP khi chưa được điều chuẩn đủ* trên tập dữ liệu nhỏ này. Luận văn không có bằng chứng cho thấy đó là điểm yếu riêng của KAN. Đó cũng không phải đặc điểm của mọi mạng nơ-ron: GRU chỉ dùng weight decay mặc định mà vẫn đạt 0,919 và không phân kỳ lần nào. GRU không nằm trong phép phân rã nên lý do chưa rõ.

Phản thực tế chéo cho bằng chứng phụ. Ghép sai số một bước của MLP + wd với Jacobian của KAN gốc làm MSE lan truyền tuyến tính (trung vị) tăng từ 7,5 lên 24,1. Ngược lại, giữ Jacobian của MLP và thay sai số một bước của KAN chỉ làm MSE tăng lên 10,4. Phép ghép với MLP gốc cho cùng chiều: thay Jacobian của nó bằng Jacobian của KAN gốc làm trung vị tăng từ 10,1 lên 81,7. Theo trung vị, cách lan truyền quan trọng hơn sai số một bước. Tuy nhiên theo trung bình, hai con số gần nhau hơn nhiều (32,5 và 27,1, so với mức gốc 8,1), do vài lần chạy có giá trị rất lớn. Kết quả này vì vậy không được dùng làm bằng chứng chính.

## 4.5 Hiệu quả của phạt độ cong

### 4.5.1 So với KAN gốc và các đối chứng

Bảng 4.6 cho đủ năm so sánh chốt trước ở cả hai mốc, cùng hai so sánh thăm dò ở hai dòng cuối. Hình 4.6 vẽ các khoảng tin cậy.

::: {custom-style="Bang"}
Bảng 4.6. $\Delta\mathrm{RMSE}$ của KAN + phạt so với từng đối chứng (âm: phạt tốt hơn), kèm KTC 95% và $p$ sau Holm
:::

| Đối chứng | TB 1–30, thước đo chính | $p$ | $h=14$, thước đo chính | $p$ | TB 1–30, loss tương đối |
|:----|:-----|:---|:-----|:---|:-----|
| KAN gốc | −0,336 (−0,449; −0,233) | < 0,0001 | −0,237 (−0,319; −0,165) | < 0,0001 | −0,379 (−0,450; −0,314) |
| KAN + L2 | −0,061 (−0,098; −0,026) | 0,008 | +0,002 (−0,029; +0,032) | 0,93 | +0,023 (−0,017; +0,065) |
| KAN + L1.5 | −0,107 (−0,148; −0,069) | < 0,0001 | −0,034 (−0,069; +0,003) | 0,87 | −0,005 (−0,043; +0,039) |
| KAN + dropout | −0,083 (−0,116; −0,052) | < 0,0001 | −0,028 (−0,064; +0,005) | 0,55 | −0,148 (−0,242; −0,070) |
| Ensemble 5 KAN gốc | phạt tốt hơn (không có KTC) | 0,002 | không phân định (không có KTC) | 0,93 | – |
| Ridge | +0,026 (+0,001; +0,052) | – | +0,026 (+0,004; +0,056) | – | +0,031 (−0,005; +0,073) |
| KAN + phạt MIMO | −0,031 (−0,066; +0,001) | – | +0,015 (−0,020; +0,050) | – | +0,055 (+0,021; +0,093) |

Bốn giá trị $p$ đầu là một phía, giá trị của ensemble là hai phía. Ensemble chỉ có một dự báo cho mỗi fold nên không tính được khoảng tin cậy theo seed.

![](figures/h4_6.png){width=15.3cm}

::: {custom-style="Hinh"}
Hình 4.6. $\Delta\mathrm{RMSE}$ và khoảng tin cậy 95% theo hai cách gộp sai số giữa các biến. Điểm nằm bên trái vạch 0 nghĩa là KAN + phạt tốt hơn đối chứng.
:::

*Kết luận vững.* Phạt độ cong tốt hơn KAN gốc theo cả hai thước đo, ở cả $h=14$ lẫn TB 1–30. RMSE trong Bảng 4.3 giảm từ 1,261 xuống 0,914. *Chiều* của kết quả vững, còn *độ lớn* phụ thuộc fold 2020H1 và các seed kém: bỏ fold này, RMSE giảm từ 0,996 xuống 0,829; tính theo trung vị seed, từ 1,171 xuống 0,916. Phạt cũng tốt hơn dropout ở TB 1–30 theo cả hai thước đo.

*Kết luận có điều kiện.* Phạt hơn L2 và L1.5 ở TB 1–30 chỉ theo thước đo chính. Theo loss tương đối, khoảng tin cậy của $\Delta\mathrm{RMSE}$ chứa 0, và với L2 thì thống kê DM còn nghiêng về phía L2 ($z=+3{,}37$). Ở $h=14$, theo thước đo chính, phạt không khác L2, L1.5 và dropout một cách có ý nghĩa; theo loss tương đối, L2 còn tốt hơn phạt (+0,046; khoảng tin cậy +0,014 đến +0,082).

Khác biệt giữa hai thước đo đến từ một số ít biến. Tính theo trung vị seed, trong ba cấu hình KAN gốc, KAN + L2 và KAN + phạt, phạt tốt nhất ở 9 trong 13 biến, L2 tốt nhất ở 4 biến: pH, độ mặn và NH~3~ của trạm sông, cùng pH nhà máy. Chênh lệch lớn nhất là ở pH sông (0,39 so với 0,31). Đây là biến mà Persistence rất chính xác, nên loss tương đối phạt nặng mọi sai lệch. Ngược lại, phạt hơn L2 nhiều ở độ dẫn điện (1,47 so với 1,71), biến có sai số lớn nên chi phối thước đo chính. Để kiểm tra mức phụ thuộc này, các so sánh ở TB 1–30 được tính lại trên 12 biến còn lại, theo thước đo chính. Đây là phân tích bổ sung sau khi có kết quả. Phạt vẫn hơn KAN gốc rõ rệt (−0,284; khoảng tin cậy −0,369 đến −0,212), hơn L1.5 (−0,044; −0,076 đến −0,010) và hơn dropout (−0,057; −0,100 đến −0,020). Nhưng ưu thế so với L2 không còn: −0,004 (−0,036; +0,027). Khi đó phạt cũng kém MLP + wd (+0,026; +0,006 đến +0,050) và kém Ridge (+0,034; +0,004 đến +0,066). Ưu thế so với L2 theo thước đo chính vì vậy đến từ độ dẫn điện, không phải ưu thế đều trên mọi biến.

### 4.5.2 So với ensemble và rollout loss

*Ensemble.* Lấy trung bình dự báo của 5 KAN gốc loại được phần lớn $\mathrm{EV}$. So với ensemble này, một mô hình KAN + phạt có mất mát thấp hơn ở TB 1–30 và không khác có ý nghĩa ở $h=14$ (Bảng 4.6). Nhưng ưu thế đến hoàn toàn từ fold 2020H1; bỏ fold này thì $p=0{,}94$. Kết quả cũng phụ thuộc số thành viên: so với ensemble 10 seed, một so sánh thêm sau, phạt nhỉnh hơn ở TB 1–30 còn ensemble nhỉnh hơn ở $h=14$ ($p$ chưa hiệu chỉnh 0,017 và 0,04). Kết luận thận trọng là một mô hình có phạt *ngang hoặc hơn* ensemble 5 mô hình, với chi phí dự báo bằng một phần năm.

*Rollout loss.* Huấn luyện trên 14 bước đệ quy cho TB 1–30 là 1,106, so với 1,400 của KAN gốc trên cùng seed 0–4 (1,261 với 10 seed). Mức giảm này ít hơn mọi cách điều chuẩn trọng số đã thử. Kết quả phù hợp với dự đoán rút ra từ Somalwar và cộng sự [@somalwar]: huấn luyện nhiều bước không chắc sẽ giúp khi vấn đề nằm ở phương sai hơn là ở dạng mô hình. Đây là suy luận của luận văn, không phải kết quả của bài báo đó.

### 4.5.3 Phạt tác động qua kênh nào?

So hai dòng KAN gốc và KAN + phạt trong Bảng 4.5, MSE giảm 7,03 đơn vị. Khoảng 96% phần giảm nằm ở lan truyền ròng (từ 12,54 xuống 5,82); sai số một bước chỉ giảm từ 2,93 xuống 2,62. Độ nhạy $S_h$ giảm từ 0,27 xuống 0,22 và $\mathrm{EV}$ giảm từ 6,38 xuống 0,97.

Sau khi có kết quả, một phân tích bổ sung được làm trên các mô hình đã lưu để xem KAN + phạt đã trở thành loại hàm gì. Với mỗi mô hình, phần thay đổi $g_\theta$ được xấp xỉ bằng một hàm tuyến tính của đầu vào, khớp trên tập huấn luyện. Phần phương sai mà hàm tuyến tính *không* giải thích được đo mức phi tuyến của mô hình. Theo trung vị của 30 lần chạy, tỷ lệ này trên tập huấn luyện là 21,8% với KAN gốc, 15,7% với KAN + L2, 1,0% với MLP + wd và chỉ 0,1% với KAN + phạt. Trên tập kiểm tra, vẫn với hàm tuyến tính khớp từ tập huấn luyện, thứ tự giữ nguyên: 57,6%, 51,9%, 2,2% và 0,6%. Số hạng độ cong $R$ giảm từ 0,16 xuống dưới 0,0001.

Như vậy, ở mức $\lambda$ được chọn trên validation, KAN + phạt gần như là một mô hình tuyến tính. Điều này giải thích một cách tự nhiên vì sao nó gần Ridge, và là điểm cần nhớ khi đọc mọi kết quả về phạt độ cong trong luận văn. L2 thì khác: nó giảm mạnh $\mathrm{EV}$ mà vẫn giữ mô hình phi tuyến.

## 4.6 Ablation và độ vững

### 4.6.1 Thay đổi thiết lập

Bảng 4.7 thay đổi từng thành phần của thiết lập. Siêu tham số giữ ở mức đã chọn cho cấu hình chính, không chọn lại. Riêng dòng mini-batch (64 mẫu mỗi bước) còn giảm tốc độ học xuống 0,001. Dòng cấu hình chính chỉ dùng seed 0–4, nên KAN gốc là 1,400 thay vì 1,261 (10 seed) như ở Bảng 4.3. Chênh lệch này cho thấy KAN gốc phụ thuộc seed rất nhiều; vì vậy hai dòng chỉ có 3 seed chỉ mang tính gợi ý.

::: {custom-style="Bang"}
Bảng 4.7. Ablation: RMSE chuẩn hóa TB 1–30
:::

| Thiết lập | KAN + phạt | KAN gốc | MLP + wd | Ridge |
|:-------|---:|---:|---:|---:|
| Cấu hình chính (seed 0–4) | 0,914 | 1,400 | 0,896 | 0,880 |
| Bỏ đặc trưng lịch | 0,943 | 1,237 | 0,918 | 0,925 |
| Cửa sổ 7 ngày | 0,922 | 1,129 | 0,897 | 0,889 |
| Huấn luyện mini-batch (3 seed) | 0,901 | 1,296 | 0,892 | – |
| Lưới spline $G=10$ (3 seed) | 0,970 | 1,562 | – | – |
| Lấy lại mẫu tập huấn luyện | 0,982 | 1,383 | 0,957 | – |
| *Bốn fold có đủ dữ liệu sau 04/2019:* | | | | |
| – cấu hình chính | 0,792 | 1,000 | 0,784 | 0,789 |
| – chỉ huấn luyện từ 04/2019 | 1,008 | 1,191 | 1,054 | 0,915 |

Có bốn điểm rút ra từ bảng:

- **Phạt độ cong tốt hơn KAN gốc ở mọi dòng.** Chiều của kết luận chính ở RQ2 không phụ thuộc một thiết lập cụ thể.
- **Đặc trưng lịch có ích** cho Ridge, MLP và KAN + phạt (sai số tăng 0,02–0,05 khi bỏ). KAN gốc thì ngược lại: bớt đầu vào lại tốt hơn, và cửa sổ 7 ngày tốt hơn 15 ngày. Điều này phù hợp với hiện tượng quá khớp.
- **Lưới mịn hơn có vẻ làm KAN kém đi** (3 seed), cùng chiều với nhận xét của Liu và cộng sự [@liu] về quá khớp khi tăng lưới.
- **Dữ liệu cũ vẫn có ích dù cách đo đã đổi.** Bỏ dữ liệu trước 04/2019 làm mọi mô hình kém đi, và Ridge chịu ảnh hưởng ít nhất.

Vị trí tốt nhất đổi giữa Ridge và MLP + wd tùy dòng; KAN + phạt không đứng đầu ở dòng nào có đủ ba mô hình.

### 4.6.2 Fold đã nhìn và chưa nhìn khi thiết kế

Ba fold 2020H2, 2021H1 và 2022H2 đã được dùng ở bước thử nghiệm nhỏ để chọn thiết kế, nên kết quả trên chúng có thể lạc quan. Bảng 4.8 tách kết quả theo hai nhóm fold.

::: {custom-style="Bang"}
Bảng 4.8. $\Delta\mathrm{RMSE}$ của KAN + phạt theo nhóm fold, TB 1–30, thước đo chính
:::

| Đối chứng | Ba fold chưa nhìn (KTC 95%) | Ba fold đã nhìn (KTC 95%) |
|:-----|:-------|:-------|
| KAN gốc | −0,482 (−0,691; −0,308) | −0,205 (−0,292; −0,133) |
| KAN + L2 | −0,090 (−0,151; −0,032) | −0,032 (−0,081; +0,017) |
| KAN + L1.5 | −0,115 (−0,171; −0,059) | −0,098 (−0,161; −0,044) |
| KAN + dropout | −0,118 (−0,180; −0,063) | −0,047 (−0,083; −0,011) |
| Ridge | +0,038 (−0,002; +0,087) | +0,014 (−0,011; +0,040) |

Phạt tốt hơn KAN gốc, L1.5 và dropout ở cả hai nhóm. So với L2, ưu thế chỉ có ý nghĩa ở nhóm chưa nhìn. Không có dấu hiệu cho thấy kết quả chính do thiết kế theo các fold đã nhìn: hiệu quả ở nhóm chưa nhìn còn lớn hơn, một phần vì nhóm này chứa fold 2020H1. Bỏ riêng fold 2020H1 khỏi toàn bộ phân tích, phạt vẫn hơn KAN gốc (−0,234; khoảng tin cậy −0,334 đến −0,151, tính với 5 seed của KAN gốc) và hơn L2 ở TB 1–30 (−0,046; khoảng tin cậy −0,085 đến −0,015), còn khoảng cách với Ridge thu lại còn +0,010 (−0,007; +0,027).
