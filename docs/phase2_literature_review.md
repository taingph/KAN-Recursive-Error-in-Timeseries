# Giai đoạn 2 — Tổng quan tài liệu

> **Ghi chú khi viết luận văn (22/12/2026).** Tài liệu này là bản ghi quyết định tại thời điểm chốt. Khi mâu thuẫn: `results_tables.md` và `handover_writing.md` được ưu tiên.
> - Phần lớn công trình ngoài mức A mới đọc tiêu đề và tóm tắt (ký hiệu ✔, ◐). Cập nhật về các bài đã đọc thêm và về tính mới nằm ở **GĐ4 mục 5**; dùng nó cùng tài liệu này khi viết chương 2.
> - **Phạt độ cong cho KAN không mới** (Bagrow 2026; Cang et al. 2024). Ô "Không tìm thấy công trình nào phạt độ cong của KAN" ở mục 3.2 chỉ đúng với mục đích rollout.
> - Cơ chế dự đoán cho phạt độ cong (kênh 3) không được xác nhận.

**Trạng thái:** ĐÃ CHỐT (16/12/2026). Giai đoạn tiếp theo: Giai đoạn 3 — Khảo sát & tiền xử lý dữ liệu. Các bài mức B (mục 4) sẽ đọc trong GĐ4; ưu tiên bài COMPSAC 2026 để kiểm tra lại tính mới của RQ1.
v2 bổ sung: kết quả 8 truy vấn Scopus và nội dung đọc từ 7 bài mức A trong `literature/`.

Ký hiệu độ tin cậy:
- **R** = đã đọc toàn văn hoặc đọc các phần liên quan, trong `literature/`
- ✔ = đã kiểm tra tiêu đề và tóm tắt (Scopus, arXiv hoặc trang nhà xuất bản)
- ◐ = biết từ trước, chưa đối chiếu lại

## 1. Phạm vi và chiến lược tìm kiếm

### 1.1 Câu hỏi dẫn đường
- **Q-A:** KAN đã được dùng cho dự báo chuỗi thời gian như thế nào? Đã ai dùng KAN theo chiến lược đệ quy, đa biến, và đo sai số tích lũy chưa?
- **Q-B:** Sai số dự báo đệ quy được phân rã như thế nào? (nền cho RQ1)
- **Q-C:** Những can thiệp nào giảm sai số tích lũy, và đã có ai áp dụng chúng cho KAN chưa? (khoảng trống cho RQ2)
- **Q-D:** Khi nào Recursive, Direct hay MIMO thắng? (RQ3; giải thích vì sao Ridge đệ quy mạnh)
- **Q-E:** Dự báo chất lượng nước sông Sài Gòn – Đồng Nai và nước thô đã làm đến đâu?

### 1.2 Tiêu chí đưa vào / loại ra
- **Đưa vào:** dự báo nhiều bước; KAN và các biến thể; lý thuyết hoặc thực nghiệm về sai số tích lũy; chất lượng nước mặt hoặc nước thô.
- **Loại ra:** KAN cho phân loại hoặc thị giác; dự báo một bước không bàn đến nhiều bước; bài chỉ tính WQI tại cùng thời điểm (không phải dự báo).
- **Thời gian:** KAN từ 2024; chiến lược và exposure bias không giới hạn năm.

### 1.3 Nhật ký truy vấn Scopus (người dùng chạy ngày 16/12/2026)
| # | Chủ đề | Số bản ghi | Năm | Số bài giữ lại sau sàng lọc |
|---|---|---|---|---|
| S1 | KAN × chuỗi thời gian | 1163 | 2024–2027 | 3 |
| S2 | KAN × đệ quy / nhiều bước | 99 | 2024–2027 | 5 |
| S3 | KAN × nước / thủy văn | 58 | 2024–2027 | 6 |
| S4 | Chiến lược nhiều bước | 98 | 2010–2027 | 2 (đa số là bài ứng dụng so sánh chiến lược trong năng lượng) |
| S5 | Exposure bias / rollout | 234 | 1994–2027 | 7 |
| S6 | Jacobian / Lipschitz | 1166 | 1972–2027 | 1 (truy vấn quá rộng, phần lớn không liên quan) |
| S7 | Sài Gòn – Đồng Nai | 21 | 2000–2026 | 3 |
| S8 | Nước thô / nhà máy | 194 | 1997–2027 | 2 |

**Cách sàng lọc:** dùng script lọc tiêu đề và tóm tắt theo từ khóa (recursive, autoregressive, rollout, error accumulation, teacher forcing, scheduled sampling…), sau đó tôi đọc tóm tắt của các bài trúng. Đây là sàng lọc một người, có máy hỗ trợ, nên không đạt chuẩn systematic review. Với luận văn thạc sĩ, mức này đủ nếu báo cáo trung thực.

**Lưu ý:** S2 có nhiều kết quả trúng giả. Chữ "recursive" thường xuất hiện trong "recursive feature elimination" hoặc "recursive least squares". S1 bắt nhầm chữ "kan" trong tiếng Thổ Nhĩ Kỳ (nghĩa là "máu").

## 2. Bản đồ công trình liên quan

### 2.1 Phân rã sai số dự báo đệ quy (nền cho RQ1)

| Công trình | Nội dung chính | Hệ quả cho luận văn |
|---|---|---|
| **Ben Taieb & Atiya, IEEE TNNLS 2016** — R (mục IV, VII) | Khai triển Taylor bậc 2 cho dự báo đệ quy ở h = 2 (pt. 27–32). Sai số gồm ba thành phần: (i) độ lệch 1 bước μ nhân với đạo hàm bậc nhất m′ của mô hình theo đầu vào; (ii) **½·(phương sai 1 bước)·m″**, tức độ cong của mô hình biến nhiễu 1 bước thành *thiên lệch*; (iii) phương sai. Kết luận: REC có lợi khi chuỗi ngắn và mô hình đúng dạng; DIR có thiên lệch nhỏ nhất khi chuỗi dài | **Quan trọng nhất.** Pilot GĐ1 chỉ đo đạo hàm bậc nhất (chuẩn Jacobian). **Thành phần độ cong (ii) chưa được đo.** KAN dùng spline nên có thể cong hơn MLP. Đây là cơ chế ứng viên mới, có cơ sở lý thuyết (mục 3.1) |
| **Green et al. 2025, *Epistemic Error Decomposition*** (arXiv 2511.11461; workshop EIML 2025, 6 trang) — R | E[MSE] = nhiễu + khoảng trống cấu trúc G + phương sai ước lượng EV. Với mô hình tuyến tính, **G_rec = G_dir** (ánh xạ hợp thành là toàn ánh). EV_rec ≈ T_h · EV_1, trong đó T_h là hệ số khuếch đại từ Jacobian của **ánh xạ tham số** (delta method). Thực nghiệm: một MLP độ rộng 2, ETTm1 đơn biến, h = 2. Tác giả tự nêu việc còn bỏ ngỏ: "estimating composition-Jacobian norms across architectures and horizons… deeper or more expressive models" | (1) Giải thích lý thuyết cho kết quả pilot "Ridge đệ quy ≈ Direct". (2) **Jacobian của họ khác Jacobian ta đã đo**: của họ theo tham số (khuếch đại phương sai ước lượng), của ta theo đầu vào (lan truyền sai số). Vì vậy kết luận "không do khuếch đại" ở GĐ1 mới chỉ đúng với nghĩa thứ hai. (3) Phần việc tác giả bỏ ngỏ chính là chỗ RQ1 có thể lấp: nhiều kiến trúc (KAN/MLP/Ridge), đa biến, h tới 14–30 |
| **Green et al. 2026, *Exposure Bias as Epistemic Underidentification*** (arXiv 2606.12990; workshop EIML@ICML 2026) — R | Định lý: tối ưu Bayes 1 bước chỉ xác định được mô hình trên miền dữ liệu quan sát được, không xác định được hành vi trên các trạng thái do chính mô hình sinh ra khi rollout. Phân rã thành: lệch teacher forcing/rollout + khoảng trống lớp hàm + khoảng trống "nguồn gốc" (provenance). Có công cụ chẩn đoán: **linear probe** phân biệt trạng thái quan sát với trạng thái sinh ra theo độ sâu rollout. Scheduled sampling cho kết quả lẫn lộn (tỷ số SS/TF từ 0,89 đến 1,07) | Probe là công cụ rẻ cho RQ1(c): kiểm tra xem KAN có rời miền quan sát nhanh hơn MLP không. Kết quả SS lẫn lộn cảnh báo không nên kỳ vọng scheduled sampling chắc chắn giúp |
| **Somalwar et al., IEEE CDC 2025** (arXiv 2504.01766) — R | Hệ tuyến tính. Mô hình đúng dạng: mô hình 1 bước tốt nhất, và loss nhiều bước **không** giúp. Sai dạng (quan sát một phần): loss nhiều bước kéo sai số về gần mức của Direct | **Dự đoán kiểm chứng được cho RQ2:** rollout loss chỉ giúp KAN nếu phần vượt đến từ sai dạng trên trạng thái tự sinh, không giúp nếu đến từ phương sai ước lượng. Giải thích Ridge: dữ liệu gần tuyến tính, nên mô hình 1 bước đúng dạng là đủ |
| Green et al. 2025, *Stratify*, DMKD 39:64 ✔ | Thống nhất không gian chiến lược; không chiến lược nào luôn thắng | Nền cho RQ3 |
| Schorfheide 2005, *VAR forecasting under misspecification*, J. Econometrics ✔ (S5) | Iterated vs direct cho VAR khi mô hình sai dạng | Nền kinh tế lượng cho baseline VAR/Ridge |
| Lambert, Pister & Calandra 2022, *Investigating compounding prediction errors in learned dynamics models* (arXiv 2203.09637) ◐ (trích từ Somalwar) | Thực nghiệm về sai số tích lũy của mạng nơ-ron | Cần đọc (mức B) |

### 2.2 KAN cho chuỗi thời gian
| Công trình | Nội dung | Liên quan |
|---|---|---|
| **Liu et al., KAN, ICLR 2025** — R (mục 2.4, 2.5, 3.3) | (a) Tăng lưới làm test loss có dạng chữ U, tức **overfit theo kích thước lưới**, ngưỡng nội suy khi số tham số xấp xỉ số mẫu. (b) **Tính cục bộ của spline**: mỗi mẫu chỉ cập nhật vài hệ số gần nó (đây là lý do KAN tránh được catastrophic forgetting). (c) Regularization gốc chỉ có L1 + entropy, nhằm làm thưa, không nhằm làm trơn | Từ (a) và (b): **hệ số spline ở vùng thưa dữ liệu được ước lượng từ rất ít mẫu, nên phương sai cục bộ cao**. Rollout đi vào vùng khác với vùng quan sát (Green 2026) nên có thể rơi vào đúng các vùng này. Giả thuyết này khác với giả thuyết "trôi ra ngoài lưới" đã bị bác bỏ: ở đây trạng thái vẫn nằm *trong* lưới, nhưng ở ô thưa dữ liệu |
| Han et al. 2024/25, *Are KANs Effective for MTSF?* (KAN4TSF/RMoK/MMK, arXiv 2408.11306) — R (lướt) | Mixture-of-KAN (KAN, WavKAN, TaylorKAN, JacobiKAN). Dự báo trực tiếp T=96 → P=96…720 trên benchmark LTSF. Basis tốt nhất thay đổi theo bộ dữ liệu | Không đệ quy. Gợi ý nên thử thêm basis khác ngoài B-spline |
| Vaca-Rubio 2024; TKAN (Genet & Inzirillo 2024); T-KAN/MT-KAN (Xu 2024); TimeKAN 2025; AR-KAN 2025 ✔ | Đều dự báo trực tiếp hoặc dùng KAN như một khối kiến trúc | Không đệ quy |
| Practitioner's Guide to KAN (arXiv 2510.25781) ✔ | Tổng quan basis và regularization; dẫn LipKAN | Nguồn cho phần basis |
| **Sàng lọc S1+S2 (1262 bản ghi):** gần với bài toán đệ quy nhất là: | | |
| — *Reservoir computing meeting KAN*, Chaos 2025 ✔ | Thay lớp đầu ra của reservoir computing bằng KAN; huấn luyện kết hợp teacher forcing và free-running | Tiền lệ "KAN + huấn luyện kiểu rollout" trên hệ hỗn loạn mô phỏng |
| — *Long-Horizon Stock Forecasting Failures With Deep Sequential Models*, COMPSAC 2026 ✔ | Mô hình có KAN tốt ở 1 bước nhưng "systemic breakdown in recursive 15-day forecasting" | **Bằng chứng độc lập** cho hiện tượng pilot thấy: KAN tốt ở 1 bước, sụp khi đệ quy. Không có phân tích cơ chế |
| — *Heavy-duty gas turbine PINN + Transformer + KAN*, ESWA 2027 ✔ | Có "mixed-history recursive branch" cho mô hình thấy phản hồi từ dự báo của chính nó; có đánh giá đệ quy hữu hạn bước | Tiền lệ kiểu scheduled sampling trong mô hình lai có KAN |
| — KANTraj (TII 2026), LKAN IMU (Sensors 2026) ✔ | KAN cho quỹ đạo; có cơ chế giảm tích lũy sai số đặc thù miền ứng dụng | Ngoài phạm vi chuỗi thời gian đo đạc |
| **KANDy** (Slote, Fish & Bollt 2026, arXiv 2602.20413) — R (mục 2, mục Burgers) | KAN cho khám phá phương trình. Loss = loss đạo hàm + λ·loss rollout (tích phân RK4 trên cửa sổ ngắn). "Models trained without rollout supervision exhibited rapid error accumulation" | Tiền lệ "KAN + rollout loss", nhưng: thời gian liên tục, dữ liệu mô phỏng không nhiễu, nhận định định tính, **không so với MLP** |

**Kết luận Q-A:** trong 1262 bản ghi S1+S2 và các nguồn arXiv, **không có công trình nào đo hoặc phân rã phần sai số tích lũy của KAN so với MLP khi rollout đệ quy trên dữ liệu đo đạc đa biến.** Có ba loại tiền lệ gần: (i) quan sát hiện tượng mà không phân tích (COMPSAC 2026); (ii) dùng rollout hoặc teacher forcing cho KAN trên hệ mô phỏng (KANDy, Chaos 2025); (iii) cơ chế đặc thù kiến trúc (gas turbine).

### 2.3 Can thiệp giảm sai số tích lũy
| Công trình | Can thiệp | Ghi chú |
|---|---|---|
| Venkatraman, Hebert & Bagnell, AAAI 2015 ✔ (S5, 185 trích dẫn) | Data as Demonstrator (DaD) | Nền |
| Bengio et al. 2015 ◐; Lamb/Goyal et al. 2016 ✔; Ross et al. 2011 ◐ | Scheduled sampling, Professor forcing, DAgger | Nền |
| Sangiorgio & Dercole 2020, *Robustness of LSTM for multi-step forecasting of chaotic TS*, Chaos Solitons Fractals ✔ (S5, 218 trích dẫn) | So sánh teacher forcing với huấn luyện free-running | Thực nghiệm chuỗi thời gian |
| Teutsch & Mäder 2022, *Flipped Classroom: Effective Teaching for TS Forecasting*, TMLR ✔ (S5) | Chiến lược curriculum cho teacher forcing | Có hệ thống các chiến lược |
| *Learning on predictions*, Physica D 2024 ✔ (S5) | Kết hợp huấn luyện với suy luận tự hồi quy | |
| List, Chen & Thuerey, CMAME 2025 ✔ | Huấn luyện unroll | |
| *Stability-Regularized Residual Neural ODEs: Rollout-Error Contraction…*, Mathematics 2026 ✔ (S6) | Regularization ổn định nhắm vào co rút sai số rollout | Đại diện nhóm Jacobian/ổn định |
| LipKAN, NeurIPS 2025 ✔ | Lipschitz cho KAN (nhằm tổng quát hóa) | |
| Eilers & Marx 1996, P-splines ◐ | Phạt sai phân bậc 2 của hệ số spline (≈ ∫f″²) | Nền cho phạt độ cong |

### 2.4 Chất lượng nước (bối cảnh ứng dụng)
| Công trình | Nội dung | Liên quan |
|---|---|---|
| **Than, Ly & Van Tat 2021, J. Hydrology 596:126099** ✔ (S7, 63 trích dẫn) | Sông Đồng Nai: ARIMA, NAR, LSTM, LSTM-MA dự báo chất lượng nước **theo tháng**, k = 12 và 24 | **Tiền lệ khu vực gần nhất có dự báo chuỗi thời gian.** Khác luận văn: dữ liệu tháng, đơn biến từng chỉ tiêu, không phân tích sai số tích lũy |
| Thuy, Mai & Tra 2025, AER 47(2) ✔ (S7) | Sông Sài Gòn: XGB/GBM/SVR dự đoán WQI **từ 8 chỉ tiêu cùng thời điểm** (2015–2019) | Không phải dự báo, chỉ là bối cảnh |
| Nguyen T.T. et al. 2026, Environ. Res. (Dầu Tiếng) ✔; Thuy et al. 2026 (nội suy độ mặn Nhà Bè) ✔; Nguyen H.D. et al. 2021 (MIKE-11) ✔; Thuy et al. 2024 (sự cố nước thải, trạm bơm Hòa Phú) ✔ | Đánh giá, mô phỏng thủy lực, nội suy | Bối cảnh: nguồn nước thô Hòa Phú, rủi ro ô nhiễm |
| *Spatio-temporal prediction for raw water quality of drinking water source by improved RNN*, JWPE 2025 ✔ (S8, 44 trích dẫn) | Dự báo chất lượng nước thô cho nguồn cấp nước uống | Bài ứng dụng gần nhất về "nước thô" |
| KAN × nước (S3): Granata et al. 2024 J. Hydrol. (lưu lượng, KAN vs Transformer, 86 trích dẫn); KTDO 2026 J. Hydrol. (cảnh báo thiếu oxy cửa sông, 1–7 ngày); TKAN độ mặn sông, RIVF 2025; LSTM-eKAN sông Qinjiang 2025; Saravani 2025 ES&T; Sánchez-Gendriz 2025 ✔ | KAN đã phổ biến trong thủy văn và chất lượng nước từ 2024 | "KAN cho chất lượng nước" không còn mới |

**Kết luận Q-E:** chưa có bài nào dự báo đa biến, đệ quy, theo ngày cho nước thô đầu vào nhà máy trên sông Sài Gòn. Đây là điểm mới về dữ liệu và ứng dụng, chỉ nên nêu ở phần bối cảnh.

## 3. Khoảng trống nghiên cứu, kiểm chứng theo từng ứng viên

### 3.1 Phát hiện làm thay đổi cách đặt RQ1: ba kênh gây sai số tích lũy
Theo khai triển của Ben Taieb & Atiya (pt. 31), sai số đệ quy ở bước h nhận đóng góp từ ba kênh:
1. **Độ lệch 1 bước** (μ, gồm thiên lệch và phương sai 1 bước).
2. **Lan truyền bậc nhất** qua Jacobian theo đầu vào m′. Pilot GĐ1 đã đo kênh này: KAN không lớn hơn MLP.
3. **Độ cong** m″ nhân với phương sai 1 bước: kênh này biến nhiễu thành thiên lệch tích lũy. **Chưa đo.**

Thêm hai lăng kính bổ sung:
4. **Khuếch đại phương sai ước lượng** qua Jacobian theo tham số (Green 2025): đo bằng độ phân tán giữa các seed hoặc các mẫu bootstrap.
5. **Rời miền quan sát** (Green 2026): đo bằng probe theo độ sâu rollout. Kết hợp với tính cục bộ của spline (Liu et al.): KAN ở vùng thưa dữ liệu có phương sai cục bộ cao.

**RQ1 viết lại (đã chốt 16/12/2026, đã cập nhật vào tài liệu GĐ1):** "Phân rã phần sai số đệ quy vượt so với Direct của KAN thành các kênh (1)–(5), đặt cạnh MLP và Ridge, nhằm xác định kênh nào đặc thù cho KAN." Đóng góp nằm ở chỗ *áp dụng và mở rộng* khung Ben Taieb–Green sang nhiều kiến trúc, đa biến và chân trời dài. Điều này cũng chính là việc Green et al. 2025 nêu là còn bỏ ngỏ. Không tự đặt ra khung mới.

### 3.2 Bảng kiểm chứng ứng viên RQ2
| Ứng viên | Đã có trong tài liệu? | Có cơ chế phù hợp với bằng chứng? | Đánh giá |
|---|---|---|---|
| **Phạt độ cong spline (P-spline, sai phân bậc 2)** | P-spline là kinh điển. KAN gốc chỉ có L1/entropy; LipKAN nhắm Lipschitz (bậc nhất). **Không tìm thấy công trình nào phạt độ cong của KAN để giảm sai số đệ quy** (S1, S2, S6) | **Có, hai lý do:** kênh (3) độ cong theo Ben Taieb; và tính cục bộ của spline cộng với overfit theo lưới (Liu et al.) cho thấy P-spline liên kết các hệ số lân cận, giảm phương sai ở ô thưa dữ liệu | **Ứng viên mạnh nhất.** Vẫn là *giả thuyết* cho đến khi pilot GĐ4 kiểm tra được: (a) độ cong của KAN có lớn hơn MLP không; (b) phạt độ cong có giảm phần vượt so với Direct ở cùng độ chính xác 1 bước không |
| **Rollout loss / scheduled sampling / DaD** | Kỹ thuật chung đã cũ (2011–2025). Với KAN: KANDy (mô phỏng, thời gian liên tục) và Chaos 2025 (reservoir + KAN) | Somalwar cho một dự đoán: chỉ giúp khi mô hình sai dạng trên trạng thái tự sinh. Green 2026: kết quả SS lẫn lộn | **Không mới về phương pháp.** Giữ làm nhóm can thiệp chuẩn để so sánh, đồng thời kiểm tra dự đoán của Somalwar trên KAN. Đây là đóng góp thực nghiệm |
| **Chọn mô hình theo rollout trên validation** | Có (multi-horizon, Ben Taieb 2014) | Có (pilot: MSE 1 bước không dự đoán được chất lượng đệ quy) | **Quy trình bắt buộc ở GĐ5**, không phải đóng góp |
| **Regularization Jacobian/Lipschitz** | Có (neural ODE 2026, LipKAN 2025) | **Không:** kênh (2) không phải nơi KAN thua | **Loại khỏi RQ2.** Có thể giữ làm đối chứng âm |

## 4. Danh sách bài báo cần tải tiếp (mức B)

Đã tải đủ mức A (7 bài trong `literature/`).

| Ưu tiên | Bài | Lý do |
|---|---|---|
| B1 | Sangiorgio & Dercole 2020, Chaos Solitons Fractals, DOI 10.1016/j.chaos.2020.110045 | Teacher forcing vs free-running cho chuỗi thời gian |
| B1 | Teutsch & Mäder 2022, *Flipped Classroom*, TMLR | Hệ thống hóa các chiến lược teacher forcing |
| B1 | Venkatraman et al. 2015, *Improving multi-step prediction of learned TS models*, AAAI | DaD gốc |
| B1 | *A Study on Long-Horizon Stock Forecasting Failures With Deep Sequential Models*, COMPSAC 2026, DOI 10.1109/COMPSAC69091.2026.00297 | Bằng chứng độc lập về KAN sụp khi đệ quy |
| B1 | Than, Ly & Van Tat 2021, J. Hydrology, DOI 10.1016/j.jhydrol.2021.126099 | Tiền lệ dự báo chất lượng nước sông Đồng Nai |
| B2 | *Reservoir computing meeting KAN*, Chaos 2025, DOI 10.1063/5.0289577 | KAN + teacher forcing/free-running |
| B2 | *Learning on predictions*, Physica D 2024, DOI 10.1016/j.physd.2024.134371 | |
| B2 | Eilers & Marx 1996, Statistical Science | Nền P-spline |
| B2 | LipKAN, NeurIPS 2025 (OpenReview b387eWFV3V) | Regularization cho KAN |
| B2 | Lambert, Pister & Calandra 2022 (arXiv 2203.09637) | Sai số tích lũy trong mô hình động lực học |
| B2 | *Spatio-temporal … raw water quality … improved RNN*, JWPE 2025, DOI 10.1016/j.jwpe.2025.107164 | Ứng dụng nước thô |
| B3 | Granata et al. 2024 J. Hydrol.; KTDO 2026 J. Hydrol.; TKAN độ mặn RIVF 2025 | KAN trong thủy văn |
| B3 | Schorfheide 2005; Bengio 2015; Ross 2011 | Trích dẫn nền |

## 5. Câu hỏi cần thống nhất trước khi chốt GĐ2
1. ~~Loại regularization Jacobian/Lipschitz khỏi RQ2?~~ **ĐÃ CHỐT (16/12/2026):** loại khỏi danh sách cải tiến. Có thể giữ làm đối chứng âm trong ablation.
2. ~~Viết lại RQ1 theo năm kênh?~~ **ĐÃ CHỐT (16/12/2026):** đồng ý. RQ1 trong `phase1_problem_definition.md` đã được cập nhật.
3. ~~Xếp hạng ứng viên RQ2?~~ **ĐÃ CHỐT (16/12/2026):** (1) phạt độ cong spline là ứng viên chính, vẫn là *giả thuyết* cho đến khi có pilot GĐ4; (2) rollout loss / scheduled sampling / DaD là nhóm can thiệp chuẩn để so sánh, đồng thời kiểm tra dự đoán của Somalwar; (3) chọn mô hình theo rollout là quy trình bắt buộc ở GĐ5.
4. ~~Phạm vi họ KAN?~~ **ĐÃ CHỐT (16/12/2026):** B-spline (chính) + RBF (cục bộ) + Chebyshev (toàn cục). Mục đích: kiểm tra giả thuyết "cục bộ + độ cong". Dự đoán: nếu giả thuyết đúng thì RBF ≈ B-spline và Chebyshev khác; nếu cả ba như nhau thì bác bỏ vai trò của tính cục bộ. Câu hỏi cũ: Mục 3.1 cho thêm lý do để thêm basis: nếu giả thuyết "cục bộ + độ cong" đúng thì basis toàn cục (Chebyshev) sẽ thể hiện khác với basis cục bộ (B-spline, RBF).
5. ~~Đọc mức B trước khi chốt?~~ **ĐÃ CHỐT (16/12/2026):** chốt GĐ2 với mức A; đọc mức B trong GĐ4. Rủi ro còn lại: bài COMPSAC 2026 có thể có phân tích cơ chế sâu hơn tóm tắt, cần kiểm tra sớm ở GĐ4.

## 6. Giới hạn
- Các bài Green 2025 và 2026 là bài workshop (chưa qua bình duyệt đầy đủ như bài hội nghị chính). Trích dẫn được, nhưng không nên dựa toàn bộ khung lý thuyết vào chúng; Ben Taieb & Atiya 2016 (TNNLS) là chỗ dựa chính.
- Chưa đọc toàn văn các bài từ Scopus ngoài mức A. Nhận định "chưa có ai làm" dựa trên tiêu đề và tóm tắt.
- S6 quá rộng (1166 bản ghi, phần lớn về điều khiển và tối ưu). Nếu cần chắc hơn, có thể chạy lại một truy vấn hẹp: `TITLE-ABS-KEY(("Kolmogorov-Arnold") AND (smooth* OR curvature OR "second derivative" OR penalt*))`.
