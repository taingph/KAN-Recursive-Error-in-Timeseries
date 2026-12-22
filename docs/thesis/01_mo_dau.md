# Chương 1. Mở đầu

## 1.1 Bối cảnh và lý do chọn đề tài

Nhà máy xử lý nước lấy nước thô từ sông, và chất lượng nước sông thay đổi từng ngày. Lượng hóa chất, thời điểm rửa lọc và việc chuẩn bị ứng phó khi nước xấu đi đều phụ thuộc vào trạng thái của nguồn nước trong những ngày sắp tới. Với sông Sài Gòn, trạng thái đó chịu tác động đồng thời của mùa mưa và mùa khô, xâm nhập mặn từ hạ lưu, thủy triều và nước thải đô thị; ô nhiễm trên sông có tính mùa và tính không gian rõ rệt [@thaihoang]. Một dự báo trước vài ngày đến vài tuần, cho nhiều chỉ tiêu cùng lúc, vì vậy có ích cho công tác vận hành.

Có hai cách phổ biến để dự báo nhiều ngày. Cách thứ nhất huấn luyện mô hình cho ra trực tiếp mọi ngày trong tương lai. Cách thứ hai huấn luyện một mô hình chỉ dự báo ngày kế tiếp, rồi dùng chính kết quả vừa dự báo làm đầu vào để dự báo ngày sau nữa, và lặp lại. Cách thứ hai gọi là *dự báo đệ quy* (recursive forecasting). Nó chỉ cần một mô hình nhỏ, dự báo được xa tùy ý và giữ được quan hệ động giữa các biến từ ngày này sang ngày khác. Đổi lại, sai số của ngày trước đi vào đầu vào của ngày sau, nên sai số có thể lớn dần theo số bước. Hiện tượng này gọi là *sai số tích lũy* (compounding error).

Cùng thời gian, mạng Kolmogorov–Arnold (KAN) [@liu] được đề xuất như một lựa chọn thay cho mạng truyền thẳng nhiều lớp (MLP). Thay vì đặt hàm kích hoạt cố định ở nút, KAN đặt một hàm một biến *học được* trên mỗi cạnh của mạng. Nhiều nghiên cứu đã đưa KAN vào dự báo chuỗi thời gian [@han; @vaca] và thủy văn [@granata; @nguyen; @chen]. Các nghiên cứu mà luận văn khảo sát chủ yếu dự báo trực tiếp nhiều bước. Câu hỏi KAN hoạt động ra sao khi phải chạy đệ quy, tức khi phải dùng lại chính sai số của mình, chưa được trả lời đầy đủ.

Câu hỏi này đáng quan tâm vì linh hoạt là con dao hai lưỡi. Hàm học được trên cạnh giúp KAN khớp quan hệ phi tuyến, nhưng cũng cho mạng nhiều tự do hơn để khớp nhiễu. Khi dự báo một bước, phần khớp nhiễu đó có thể chỉ gây thiệt hại nhỏ. Khi dự báo đệ quy 30 bước, nó được đưa trở lại đầu vào 29 lần.

## 1.2 Phát biểu vấn đề

Xét một ví dụ đơn giản. Một mô hình một biến dự báo ngày mai bằng 0,9 lần hôm nay và mỗi bước mắc thêm sai số 1 đơn vị cùng chiều. Sau một bước, sai số là 1. Sau hai bước, sai số là 0,9 × 1 + 1 = 1,9. Sau nhiều bước, sai số tiến tới 1/(1 − 0,9) = 10. Nếu hệ số không phải 0,9 mà là 1,1, sai số không dừng lại mà tăng mãi. Ví dụ cho thấy sai số cuối cùng phụ thuộc hai thứ khác nhau: mỗi bước sai *thêm* bao nhiêu, và mô hình *khuếch đại* sai số cũ mạnh tới đâu. Hai mô hình có cùng sai số một bước vẫn có thể khác nhau rất xa sau 30 bước.

Hình 1.1 minh họa đường đi của sai số. Ở dự báo đệ quy, mỗi mũi tên màu cam đưa một dự báo, kèm sai số của nó, trở lại đầu vào. Ở cách nhiều đầu vào nhiều đầu ra (multi-input multi-output, MIMO), không có mũi tên nào như vậy.

![](figures/h1_1.png){width=15.5cm}

::: {custom-style="Hinh"}
Hình 1.1. Dự báo đệ quy và dự báo MIMO. Ở (a), từ ngày thứ hai trở đi đầu vào có chứa dự báo của chính mô hình.
:::

Tài liệu đã ghi nhận sai số của các mô hình có KAN tăng khi chạy đệ quy. Das và cộng sự [@das] báo cáo rằng trong dự báo giá cổ phiếu, mô hình có thành phần KAN tốt ở một bước nhưng suy sụp khi dự báo đệ quy 15 ngày; các tác giả giải thích điều này bằng tính chất của dữ liệu tài chính, không phải bằng KAN. Kang và cộng sự [@kang] dùng KAN mô phỏng dòng máu và ghi nhận sai số tương đối tăng từ 1,16% ở một bước lên 6,89% khi chạy đệ quy. Trong cùng bài, sai số của mô hình dùng MLP tăng từ 1,56% lên 8,53%, nên KAN ở đó không kém MLP. Các kết quả này cho biết sai số *có* tăng, nhưng không cho biết sai số tăng *qua đường nào*: vì mỗi bước của KAN kém hơn, vì KAN khuếch đại sai số cũ mạnh hơn, vì hàm của nó cong hơn, vì kết quả huấn luyện không ổn định, hay vì dự báo đi vào vùng mà dữ liệu huấn luyện không có. Không biết nguyên nhân thì khó chọn cách sửa.

Luận văn đặt vấn đề như sau: *đo xem sai số tích lũy của KAN đi qua những kênh nào, dùng kết quả đo để đánh giá các cách giảm sai số, và kiểm tra xem KAN sau khi sửa đứng ở đâu so với những mô hình đơn giản hơn.*

## 1.3 Mục tiêu, câu hỏi nghiên cứu và phạm vi

Luận văn trả lời ba câu hỏi nghiên cứu (research question, RQ):

- **RQ1 (nguyên nhân).** Khi dự báo đệ quy, KAN mất thêm sai số qua những kênh nào so với MLP và hồi quy tuyến tính?
- **RQ2 (can thiệp).** Phạt độ cong của các hàm trên cạnh có làm giảm sai số tích lũy không, có hơn các cách điều chuẩn khác không, và tác động qua kênh nào?
- **RQ3 (vị trí).** KAN sau khi được điều chuẩn đứng ở đâu so với Ridge, VAR, MLP, GRU và các mốc đơn giản?

*Phạm vi.* Thực nghiệm dùng một bộ dữ liệu: 13 chỉ tiêu nước thô sông Sài Gòn, đo theo ngày từ 01/02/2017 đến 31/12/2022. Chân trời dự báo dài nhất là 30 ngày. Các mô hình KAN có hai lớp và khoảng 15 nghìn tham số, cùng cỡ với MLP và GRU đem so sánh. Dữ liệu nước đóng vai trò nơi kiểm chứng; câu hỏi chính là về phương pháp dự báo.

*Ngoài phạm vi.* Luận văn không tìm mô hình tốt nhất cho vận hành nhà máy, không so với các mạng sâu cỡ lớn, và không xét các biến do người vận hành điều khiển.

## 1.4 Đóng góp của luận văn

1. **Về phân tích.** Luận văn áp dụng một quy trình phân rã sai số đệ quy thành năm kênh, tính được ở mọi chân trời và cho dữ liệu nhiều biến, lên KAN, MLP và Ridge trong cùng một thiết lập. Quy trình mở rộng khung của Ben Taieb và Atiya [@bentaieb16] và của Green và cộng sự [@green25; @green26]; luận văn không đề xuất một khung lý thuyết mới.
2. **Về thực nghiệm.** Luận văn đánh giá phạt độ cong, một kỹ thuật đã có cho KAN [@cang; @bagrow], trong bối cảnh *dự báo đệ quy*. Kỹ thuật này được so với năm đối chứng (L2, L1.5, dropout theo cạnh, trung bình nhiều mô hình và huấn luyện trên sai số nhiều bước), kèm giải thích theo từng kênh. Kết quả gồm cả phần bất lợi: mức phạt được chọn làm KAN trở nên gần tuyến tính, và mô hình thu được không vượt Ridge.
3. **Về dữ liệu và giao thức.** Luận văn xây dựng một giao thức đánh giá cho chuỗi nước thô theo ngày: sáu giai đoạn kiểm tra nối tiếp, ô thiếu được điền mà không dùng giá trị tương lai (riêng bước loại gai có một ngoại lệ, nêu ở mục 5.5), đặc trưng pha triều có chu kỳ 14,765 ngày, và kiểm định thống kê có tính đến tự tương quan và việc so sánh nhiều lần.

## 1.5 Phương pháp tiến hành và bố cục

Nghiên cứu đi qua sáu bước: khảo sát tài liệu; khảo sát dữ liệu và chốt cách tiền xử lý; thử nghiệm nhỏ trên ba giai đoạn kiểm tra để chọn thiết kế; chốt giả thuyết và cách kiểm định bằng văn bản; chạy thực nghiệm chính gồm 1 672 lần chạy; và phân tích. Giả thuyết được chốt *trước khi* chạy thực nghiệm chính nhưng chỉ nằm trong tài liệu nội bộ, không đăng ký ở một kho công khai. Những phần được thêm sau khi đã xem kết quả được liệt kê ở mục 4.2. Vì ba trong sáu giai đoạn kiểm tra đã được nhìn thấy ở bước thử nghiệm nhỏ, kết quả của hai nhóm giai đoạn được báo cáo tách riêng ở mục 4.6.

Phần còn lại gồm năm chương. Chương 2 tổng quan các chiến lược dự báo nhiều bước, lý thuyết về sai số tích lũy và mạng KAN. Chương 3 trình bày bài toán, khung phân rã năm kênh, phạt độ cong và cách kiểm định. Chương 4 mô tả dữ liệu, thiết lập và kết quả. Chương 5 trả lời ba câu hỏi nghiên cứu, bàn về ý nghĩa thực tế và các giới hạn. Chương 6 kết luận và nêu hướng phát triển.
