::: {custom-style="TieuDePhu"}
Danh mục thuật ngữ và từ viết tắt
:::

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
| Phương sai giữa các seed (EV) | variance across seeds | Các lần huấn luyện khác nhau cho dự báo lệch nhau bao nhiêu |
| Rời miền dữ liệu | out-of-distribution drift | Dự báo đi vào vùng chưa có trong dữ liệu huấn luyện |
| Phản thực tế chéo | cross counterfactual | Ghép sai số của mô hình này với cách lan truyền của mô hình kia |
| Mạng Kolmogorov–Arnold (KAN) | Kolmogorov–Arnold network | Mạng nơ-ron có hàm học được trên từng cạnh |
| Hàm cơ sở | basis function | Các hàm mẫu được ghép lại thành hàm trên cạnh |
| B-spline; RBF; Chebyshev | B-spline; radial basis function; Chebyshev | Ba loại hàm cơ sở dùng trong luận văn |
| Mạng truyền thẳng nhiều lớp (MLP) | multilayer perceptron | Mạng nơ-ron thông thường |
| GRU | gated recurrent unit | Mạng hồi quy có cổng |
| Hồi quy Ridge | ridge regression | Hồi quy tuyến tính có phạt L2 |
| VAR | vector autoregression | Hồi quy tuyến tính nhiều biến theo quá khứ; ở đây có thêm đặc trưng lịch |
| MLP gốc; MLP + wd | default MLP; tuned MLP | MLP với weight decay mặc định; MLP có weight decay được chọn trên validation |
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
| Phân kỳ | divergence | RMSE vượt 10 lần RMSE của Persistence |
| Khoảng tin cậy (KTC) | confidence interval | Khoảng giá trị phù hợp với dữ liệu |
| Bootstrap khối | block bootstrap | Lấy mẫu lại theo đoạn ngày liên tiếp |
| Kiểm định Diebold–Mariano | Diebold–Mariano test | Kiểm tra hai dự báo có sai số khác nhau không |
| Hiệu chỉnh Holm | Holm correction | Siết ngưỡng khi kiểm nhiều giả thuyết |
| Model Confidence Set (MCS) | model confidence set | Nhóm mô hình chưa thể loại khỏi vị trí tốt nhất |
| Loss tương đối | relative loss | Bình phương sai số chia cho MSE của Persistence trên cùng biến |
| TB 1–30 | mean over horizons 1–30 | Trung bình của các chân trời từ 1 đến 30 ngày |
| Ablation | ablation study | Bỏ hoặc đổi từng thành phần để xem ảnh hưởng |

::: {custom-style="TieuDePhu"}
Danh mục ký hiệu
:::

| Ký hiệu | Ý nghĩa | Giá trị hoặc đơn vị |
|---|---|---|
| $m$ | Số biến | 13 |
| $x_t\in\mathbb{R}^m$ | Trạng thái ngày $t$ sau chuẩn hóa | $[-1;\,1]$ trên tập huấn luyện |
| $L$ | Độ dài cửa sổ đầu vào | 15 ngày (ablation: 7) |
| $s_t$ | Cửa sổ thật tại gốc $t$: $(x_{t-L+1},\dots,x_t)$ | |
| $s_h$ | Cửa sổ thật ở bước $h$: $(x_{t+h-L},\dots,x_{t+h-1})$ | $s_1$ trùng cửa sổ tại gốc |
| $\hat{s}_h$ | Cửa sổ ở bước $h$, đã chứa dự báo | |
| $c_t$ | Vectơ 6 đặc trưng lịch | 4 đặc trưng mùa, 2 pha triều |
| $h,\ H$ | Chân trời; chân trời dài nhất | $H=30$ |
| $F,\ g_\theta$ | Ánh xạ một bước; phần mạng học được | |
| $\hat{x}_{t+h}$ | Giá trị dự báo | |
| $e_h$ | Sai số dự báo đệ quy | |
| $\varepsilon_h$ | Sai số một bước (kênh 1) | |
| $\delta_h$ | Độ lệch của cửa sổ, $\hat{s}_h-s_h$ | |
| $o_h$ | Phần lẻ: lan truyền (kênh 2) |  |
| $q_h;\ e^{\mathrm{lin}}_h$ | Độ cong (kênh 3); sai số nếu chỉ lan truyền tuyến tính | |
| $J(s)$ | Jacobian $\partial F/\partial s$ | |
| $P_h$ | Lan truyền ròng | MSE ×100 |
| $S_h$ | Độ nhạy của chuỗi dự báo | mốc Persistence: khoảng 0,26 |
| $v$ | Hướng nhiễu đơn vị | $\lVert v\rVert=1$ |
| $\mathrm{EV}$ | Phương sai giữa các seed (kênh 4) | MSE ×100 |
| $K,\ \hat{x}^{(k)},\ \bar{x}$ | Số seed; dự báo của seed thứ $k$; dự báo trung bình | 10 hoặc 5; EV: 5 |
| $\varphi_{oi}$ | Hàm trên cạnh từ nút $i$ đến nút $o$ | |
| $w_{oi},\ c_{oin}$ | Trọng số nhánh SiLU; hệ số hàm cơ sở | |
| $B_n$ | Hàm cơ sở thứ $n$ | 8 hàm mỗi cạnh |
| $G$ | Số ô lưới spline | 5 (ablation: 10) |
| $\lambda,\ R$ | Hệ số phạt; số hạng phạt độ cong | $\lambda$ được chọn: 10 hoặc 30 |
| $\ell_t(h)$ | Mất mát ở gốc $t$, trung bình các biến | |
| $\sigma_j$ | Độ lệch chuẩn biến $j$ (tập huấn luyện) | |
| $d_t,\ \bar{d}$ | Chênh lệch mất mát; trung bình của nó | |
| $\alpha$ | Mức ý nghĩa | 0,05; riêng MCS 0,10 |
