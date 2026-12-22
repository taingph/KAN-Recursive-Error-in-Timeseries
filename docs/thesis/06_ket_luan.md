# Chương 6. Kết luận và hướng phát triển

## 6.1 Kết luận

Luận văn bắt đầu từ một quan sát: mạng KAN dự báo tốt ngày kế tiếp nhưng có thể sai nhiều khi dự báo được đưa trở lại đầu vào để đi xa hơn. Để tìm hiểu nguyên nhân, luận văn phân rã sai số đệ quy thành năm kênh, đo chúng trên KAN, MLP và hồi quy Ridge với 13 chỉ tiêu nước thô sông Sài Gòn, rồi đánh giá phạt độ cong cùng năm cách giảm sai số khác. Ba kết luận được rút ra trong phạm vi bộ dữ liệu này.

1. **Sai số tích lũy của KAN chưa điều chuẩn nằm chủ yếu ở lan truyền.** Khoảng 95% chênh lệch MSE so với MLP đã điều chuẩn xuất hiện khi dự báo cũ được dùng lại; chênh lệch sai số một bước chỉ chiếm khoảng 5%. Đây là cách chia sai số, chưa phải bằng chứng nhân quả. Đóng góp trực tiếp của độ cong ở từng bước không đáng kể. MLP chưa điều chuẩn gặp vấn đề tương tự, nên đây không phải điểm yếu riêng của KAN.
2. **Phạt độ cong làm giảm mạnh sai số tích lũy.** RMSE trung bình 30 ngày giảm từ 1,261 xuống 0,914. Chiều của kết quả giữ nguyên qua mọi phép kiểm tra, còn mức giảm nhỏ hơn khi bỏ nửa đầu năm 2020 (từ 0,996 xuống 0,829). Ưu thế so với L2 và L1.5 chỉ có theo thước đo chính; riêng với L2, ưu thế này đến từ một biến là độ dẫn điện. Mức phạt được chọn làm KAN trở nên gần tuyến tính.
3. **KAN sau khi điều chuẩn vào được nhóm dẫn đầu nhưng không vượt Ridge.** Với chuỗi ngắn và quan hệ gần tuyến tính như ở đây, mô hình tuyến tính có co hệ số vẫn là lựa chọn đầu tiên nên thử.

Về phương pháp, đóng góp của luận văn là một quy trình đo cho phép trả lời câu hỏi "sai số tăng qua đường nào" thay vì chỉ "sai số tăng bao nhiêu". Quy trình không phụ thuộc vào KAN và áp dụng được cho bất kỳ mô hình một bước nào. Kết quả cũng cho thấy một biện pháp cải tiến cần được so với mô hình đơn giản được điều chuẩn tốt, không chỉ với phiên bản gốc của chính nó.

## 6.2 Hướng phát triển

- **Lặp lại trên nhiều bộ dữ liệu**, nhất là các chuỗi dài hơn và có quan hệ phi tuyến rõ. Đây là cách trực tiếp nhất để biết khi nào phần cong của KAN có ích và phạt độ cong có giữ lại được phần đó không.
- **Tách tác dụng của hình dạng và độ lớn.** Có thể giữ chuẩn của trọng số cố định trong khi thay đổi mức phạt độ cong, rồi làm ngược lại.
- **Phạt khác nhau cho từng biến.** Phạt chung một mức có lợi cho độ dẫn điện nhưng bất lợi cho pH và độ mặn. Mức phạt theo biến có thể giảm sự phụ thuộc vào cách gộp sai số.
- **Thêm mốc dự báo trực tiếp thật sự**, với một mô hình cho mỗi chân trời, để đo chính xác hơn phần sai thêm do đệ quy.
- **Bổ sung thông tin bên ngoài và khoảng dự báo.** Lượng mưa, lưu lượng xả của hồ thượng nguồn và mực nước triều có thể giúp nhiều hơn việc đổi kiến trúc mạng. Khoảng dự báo và khả năng cảnh báo vượt ngưỡng là điều kiện để dùng được trong vận hành.
