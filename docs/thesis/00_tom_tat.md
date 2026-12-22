# Tóm tắt

Dự báo đệ quy tạo ra dự báo nhiều ngày bằng cách đưa kết quả của ngày trước trở lại làm đầu vào cho ngày sau, nên sai số có thể tích lũy. Luận văn nghiên cứu hiện tượng này ở mạng Kolmogorov–Arnold (KAN), kiến trúc có hàm kích hoạt học được trên từng cạnh, và trả lời ba câu hỏi: sai số tăng thêm qua kênh nào, phạt độ cong có làm giảm nó không, và KAN sau khi điều chuẩn đứng ở đâu so với các mô hình khác.

Sai số đệ quy được phân rã thành năm kênh: sai số một bước, lan truyền, độ cong, phương sai giữa các lần huấn luyện và mức rời miền dữ liệu. Thực nghiệm dùng 13 chỉ tiêu nước thô sông Sài Gòn đo theo ngày trong giai đoạn 2017–2022, sáu giai đoạn kiểm tra nối tiếp, chân trời đến 30 ngày và 1 672 lần chạy.

Kết quả cho thấy ba điều. Thứ nhất, khoảng 95% chênh lệch sai số bình phương trung bình (MSE) giữa KAN chưa điều chuẩn và mạng truyền thẳng nhiều lớp (MLP) đã điều chuẩn xuất hiện khi dự báo được đưa trở lại đầu vào; chênh lệch sai số một bước chỉ chiếm khoảng 5%. MLP chưa điều chuẩn cũng gặp vấn đề tương tự, nên đây không phải điểm yếu riêng của KAN. Thứ hai, phạt độ cong giảm RMSE chuẩn hóa trung bình 30 ngày của KAN từ 1,261 xuống 0,914; nếu bỏ giai đoạn khó nhất (nửa đầu năm 2020), mức giảm nhỏ hơn, từ 0,996 xuống 0,829. Ưu thế của nó so với điều chuẩn L2 phụ thuộc cách gộp sai số giữa các biến. Thứ ba, KAN có phạt trở nên gần tuyến tính, nằm trong nhóm dẫn đầu nhưng không vượt hồi quy Ridge (0,880).

Phạt độ cong cho KAN là kỹ thuật đã có; đóng góp của luận văn là đánh giá và giải thích nó trong dự báo đệ quy trên dữ liệu đo thật. Giới hạn chính là chỉ dùng một bộ dữ liệu.

**Từ khóa:** mạng Kolmogorov–Arnold; dự báo đệ quy; sai số tích lũy; phạt độ cong; chất lượng nước thô.

# Abstract

::: {custom-style="TieuDeAnh"}
Decomposing and Reducing the Compounding Error of Kolmogorov–Arnold Networks in Recursive Multi-step Forecasting of Multivariate Time Series: An Empirical Study on Raw Water Quality Data from the Saigon River
:::

Recursive forecasting produces multi-day forecasts by feeding each prediction back as input for the next day, so errors can compound. This thesis studies the effect in Kolmogorov–Arnold networks (KANs), which place learnable activation functions on network edges. It asks how the extra error arises, whether a curvature penalty reduces it, and how a regularized KAN ranks.

The recursive error is decomposed into five channels: one-step error, propagation, curvature, variance across training runs, and drift away from the training data. Experiments use 13 daily raw water quality indicators of the Saigon River from 2017 to 2022, six consecutive test periods, horizons of up to 30 days, and 1,672 runs.

There are three main findings. First, about 95% of the gap in mean squared error between an under-regularized KAN and a regularized multilayer perceptron (MLP) appears once predictions are fed back as inputs; the difference in one-step error accounts for only about 5%. An under-regularized MLP behaves similarly, so this is not specific to KANs. Second, the curvature penalty lowers the 30-day average normalized RMSE of the KAN from 1.261 to 0.914, or from 0.996 to 0.829 without the hardest period (the first half of 2020). Its advantage over L2 regularization depends on how errors are aggregated across variables. Third, the penalized KAN becomes nearly linear and joins the leading group but does not outperform ridge regression (0.880).

Curvature penalties for KANs already exist; this thesis evaluates and explains one in recursive forecasting on real data. The main limit is the single dataset.

**Keywords:** Kolmogorov–Arnold networks; recursive forecasting; compounding error; curvature penalty; raw water quality.
