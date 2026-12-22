# Chương 5. Phân tích và thảo luận

## 5.1 Trả lời ba câu hỏi nghiên cứu

**RQ1. KAN đệ quy mất thêm sai số qua những kênh nào?** Chủ yếu qua lan truyền. Ở từng bước, KAN gốc chỉ kém MLP + wd một chút; phần này giải thích khoảng 5% chênh lệch sai số trung bình 30 ngày. Phần còn lại sinh ra khi dự báo cũ được đưa lại vào đầu vào. Hai đại lượng khác thay đổi cùng chiều: KAN gốc nhạy hơn với sai lệch ở đầu vào, và các lần huấn luyện khác nhau cho dự báo khác nhau nhiều. Độ cong, kênh được nghi ngờ lúc đầu, có đóng góp trực tiếp rất nhỏ. Rời miền chỉ rõ ở KAN Chebyshev.

Câu trả lời này có một điều kiện quan trọng. Khi MLP cũng chỉ có weight decay mặc định, nó tích lũy sai số tương đương KAN. Điều RQ1 cho thấy vì vậy là một cơ chế chung của mạng nơ-ron nhỏ huấn luyện một bước trên ít dữ liệu; KAN là một trường hợp của cơ chế đó.

**RQ2. Phạt độ cong có giảm sai số tích lũy không?** Có, và mức giảm lớn khi so với KAN gốc: RMSE trung bình 30 ngày giảm từ 1,261 xuống 0,914. Kết quả giữ nguyên ở cả hai thước đo, ở cả hai nhóm fold và ở mọi thiết lập ablation. So với các cách điều chuẩn khác, câu trả lời yếu hơn. Phạt hơn dropout ở trung bình 30 ngày; hơn L2 và L1.5 hay không thì phụ thuộc cách gộp sai số giữa 13 biến. Phạt tác động chủ yếu qua lan truyền, kèm theo giảm độ nhạy và giảm phương sai giữa các lần huấn luyện.

**RQ3. KAN sau khi điều chuẩn đứng ở đâu?** Trong nhóm dẫn đầu, nhưng không đứng đầu. KAN + phạt, Ridge, MLP + wd, GRU và VAR chưa phân biệt được với nhau bằng MCS theo thước đo chính. Theo ước lượng điểm, Ridge tốt nhất ở trung bình 30 ngày. Trên bộ dữ liệu này, luận văn không tìm thấy lý do về độ chính xác để chọn KAN thay cho Ridge.

## 5.2 Vì sao phạt độ cong có tác dụng

Giả thuyết ban đầu cho rằng độ cong biến nhiễu thành thiên lệch, nên giảm độ cong sẽ giảm sai số. Kết quả cho thấy phạt có tác dụng nhưng không phải vì lý do đó: phần sai số đi trực tiếp qua độ cong quá nhỏ để giải thích mức cải thiện. Dữ liệu ủng hộ cách giải thích khác, gồm hai phần liên quan nhau.

*Mô hình đơn giản hơn nên ổn định hơn.* Phạt đưa các hàm trên cạnh về gần đường thẳng. Một hàm gần thẳng có ít cách khớp nhiễu, nên các lần huấn luyện cho kết quả giống nhau hơn: $\mathrm{EV}$ giảm từ 6,38 xuống 0,97.

*Mô hình bớt khuếch đại.* Độ nhạy của KAN gốc tăng theo chân trời dự báo, còn của KAN + phạt giữ gần như phẳng (Hình 4.5). Sai số cũ đi vào đầu vào vì vậy ít bị phóng to hơn.

Có hai điều dữ liệu *không* cho phép kết luận. Thứ nhất, giảm phương sai không phải toàn bộ câu chuyện: L2 giảm $\mathrm{EV}$ nhiều hơn phạt (0,58 so với 0,97) nhưng MSE tổng lại cao hơn (8,98 so với 8,44). Thứ hai, không thể nói lợi ích đến từ *hình dạng* của hàm chứ không phải từ *độ lớn* của trọng số. Để tách hai yếu tố này cần một thí nghiệm giữ một yếu tố cố định trong khi thay đổi yếu tố kia, mà luận văn chưa làm.

Phân tích bổ sung ở mục 4.5.3 đặt ra một câu hỏi thẳng thắn hơn: nếu KAN + phạt gần như tuyến tính thì còn cần KAN không? Trên bộ dữ liệu này, câu trả lời là không cần. Điều phạt độ cong làm được là cho validation quyết định mạng nên cong đến đâu, và ở đây validation chọn gần như không cong. Trên một bộ dữ liệu có quan hệ phi tuyến mạnh hơn, mức phạt được chọn có thể nhỏ hơn và mô hình có thể giữ lại phần cong có ích. Đó là một giả thuyết cần kiểm chứng, không phải kết quả của luận văn.

## 5.3 Vì sao Ridge khó bị vượt

Một mô hình tuyến tính ra đời trước KAN hơn nửa thế kỷ đạt sai số trung bình 30 ngày thấp nhất. Có ba cách giải thích hợp lý, chưa được kiểm chứng riêng.

*Dữ liệu ngắn.* Fold đầu chỉ có 655 mẫu huấn luyện cho khoảng 13–15 nghìn tham số của mỗi mạng nơ-ron. Hồi quy tuyến tính có ít tham số hơn và nghiệm duy nhất, nên không có phương sai do khởi tạo.

*Quan hệ gần tuyến tính.* Mục tiêu học là mức thay đổi trong một ngày của những chuỗi có tự tương quan cao. Phần thay đổi dự báo được có vẻ nhỏ và đơn giản. Việc validation chọn mức phạt làm KAN gần tuyến tính, và việc MLP + wd cũng gần tuyến tính, phù hợp với cách giải thích này.

*Động lực co về mức ổn định.* Độ nhạy của Ridge giảm dần theo chân trời, nên sai số cũ tự tắt. Về lý thuyết, Green và cộng sự [@green25] chỉ ra rằng với mô hình tuyến tính, dự báo đệ quy không chịu thêm khoảng trống cấu trúc so với dự báo trực tiếp. Somalwar và cộng sự [@somalwar] cho thấy với hệ tuyến tính, huấn luyện một bước là đủ khi mô hình đúng dạng. Kết quả Ridge đệ quy tốt hơn Ridge MIMO (0,880 so với 0,938) phù hợp với cả hai.

Từ đó có một bài học về phương pháp. Nếu luận văn chỉ so KAN + phạt với KAN gốc, mức giảm 27,5% RMSE sẽ trông như một tiến bộ lớn. Khi có thêm Ridge và MLP được điều chuẩn cẩn thận, cùng kết quả đó cho thấy phạt độ cong chủ yếu *sửa một khiếm khuyết*, đưa KAN về ngang những mô hình đã tốt sẵn.

## 5.4 Ý nghĩa thực tế

Các con số chuẩn hóa cần được đổi lại thành ý nghĩa vận hành. Ở chân trời 14 ngày, sai số tuyệt đối trung bình của mô hình tốt nhất cho mỗi biến thấp hơn Persistence từ 0% đến 20%. Mức cải thiện cao nhất ở chất rắn lơ lửng (20%, từ 9,25 xuống 7,40), màu biểu kiến (16%) và độ đục (15%). Với pH sông và độ mặn sông, mức cải thiện chỉ khoảng 1%; với pH nhà máy, không mô hình nào hơn Persistence.

Từ đó có ba gợi ý cho người muốn dùng kết quả này:

1. **Bắt đầu bằng Ridge và Persistence.** Hai mô hình này rẻ, không phụ thuộc seed và là mốc bắt buộc. Một mô hình phức tạp hơn chỉ đáng dùng nếu vượt được cả hai trên nhiều giai đoạn kiểm tra.
2. **Nếu dùng mạng nơ-ron theo cách đệ quy, phải điều chuẩn và phải chọn siêu tham số theo sai số nhiều bước.** Các mô hình có sai số một bước chênh nhau vài phần trăm lại có sai số 30 ngày chênh nhau gấp đôi.
3. **Kỳ vọng vừa phải.** Lợi ích rõ nhất nằm ở nhóm chỉ tiêu gắn với phù sa và mùa lũ. Với pH, giả định "giữ nguyên như hôm nay" đã khó bị vượt.

Kết quả chưa đủ để đưa vào vận hành. Luận văn chưa đánh giá khả năng báo trước các đợt vượt ngưỡng, chưa cho khoảng dự báo và chưa dùng thông tin khí tượng, là những thứ người vận hành cần.

## 5.5 Giới hạn

1. **Một bộ dữ liệu.** Mọi kết luận rút ra từ một con sông, một nhà máy và sáu năm. Nhận định "mạng gần tuyến tính là tốt nhất" có thể không đúng ở nơi khác.
2. **Mốc so sánh cho dự báo đệ quy là MIMO**, không phải các mô hình huấn luyện riêng cho từng chân trời. MIMO chia sẻ tham số giữa các chân trời, nên phần sai thêm do đệ quy có thể khác nếu dùng mốc trực tiếp.
3. **Ba trong sáu fold đã được nhìn khi thiết kế.** Mục 4.6.2 cho thấy kết luận chính không đến từ các fold này, nhưng riêng ưu thế so với L2 không có ý nghĩa ở nhóm đã nhìn.
4. **Kết luận phụ thuộc cách gộp sai số giữa các biến.** Ưu thế so với L2 và L1.5 mất đi theo loss tương đối; bản đệ quy của KAN + phạt còn kém bản MIMO theo thước đo này. Lựa chọn thước đo nên đi theo mục đích sử dụng, chẳng hạn chỉ tiêu nào quan trọng với nhà máy.
5. **Bước loại gai có rò rỉ nhỏ.** Quy tắc phát hiện gai nhìn vào giá trị ngày hôm sau và dùng ngưỡng tính trên toàn chuỗi. Khi vận hành thật, thông tin này chưa có. Ảnh hưởng nằm ở ngày cuối cửa sổ của 9 trong 1 067 gốc kiểm tra. Mọi mô hình dùng chung dữ liệu này nên phép so sánh vẫn công bằng.
6. **Phương sai do dữ liệu chưa được tách riêng.** Kênh 4 chỉ đo sự ngẫu nhiên do khởi tạo. Ablation lấy lại mẫu tập huấn luyện thay đổi cả mẫu dữ liệu lẫn khởi tạo, nên không tách được hai nguồn.
7. **Phân tích mức phi tuyến được làm sau khi có kết quả** và dùng xấp xỉ tuyến tính trên đầu vào. Nó mô tả mô hình đã huấn luyện, không phải một kiểm định đã chốt trước.
8. **Phạm vi so sánh và chốt giả thuyết.** Luận văn không so với các mạng sâu hiện đại cho chuỗi thời gian. Giả thuyết được chốt trong tài liệu nội bộ, không đăng ký công khai. Mốc đổi cách đo 04/2019 được suy ra từ dữ liệu và chưa được đơn vị quan trắc xác nhận.
