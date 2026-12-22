# Chương 2. Tổng quan nghiên cứu

## 2.1 Cách tìm và chọn tài liệu

Tài liệu được tìm bằng tám truy vấn trên Scopus ngày 16/12/2026, bổ sung bằng tìm kiếm trên arXiv và trang nhà xuất bản. Các truy vấn bao phủ năm chủ đề: KAN cho chuỗi thời gian, dự báo nhiều bước, sai lệch giữa huấn luyện và dự báo đệ quy, tính ổn định của mạng, và dự báo chất lượng nước. Hai truy vấn quan trọng nhất, KAN kết hợp chuỗi thời gian và KAN kết hợp dự báo đệ quy, cho lần lượt 1 163 và 99 bản ghi. Các bản ghi được lọc bằng từ khóa trong tiêu đề và tóm tắt, sau đó công cụ trí tuệ nhân tạo đọc tóm tắt của các bài còn lại để chọn.

Cách làm này có giới hạn. Việc sàng lọc chỉ có một lượt và không có người thứ hai kiểm tra độc lập, nên đây không phải là một tổng quan hệ thống. Các nhận định dạng "chưa tìm thấy" trong chương này chỉ có giá trị trong phạm vi các tài liệu đã khảo sát.

## 2.2 Các chiến lược dự báo nhiều bước

Ben Taieb và cộng sự [@bentaieb12] phân loại năm chiến lược dự báo nhiều bước. Ba chiến lược liên quan trực tiếp đến luận văn là:

- **Đệ quy** (recursive): huấn luyện một mô hình một bước rồi lặp lại, mỗi giá trị vừa dự báo trở thành đầu vào của bước sau.
- **Trực tiếp** (direct): huấn luyện một mô hình riêng cho mỗi chân trời. Không có sai số tích lũy, nhưng phải ước lượng nhiều mô hình và các dự báo ở những ngày khác nhau không ràng buộc nhau.
- **MIMO**: một mô hình cho ra cả vectơ dự báo, giữ được phụ thuộc giữa các ngày trong tương lai.

Hai chiến lược còn lại kết hợp các chiến lược trên: DirRec kết hợp trực tiếp với đệ quy, DIRMO kết hợp trực tiếp với MIMO.

Lựa chọn giữa các chiến lược thường được mô tả như sự đánh đổi giữa thiên lệch và phương sai. Dự báo đệ quy dùng ít tham số nên ít phương sai, nhưng thiên lệch của mô hình một bước bị lặp lại nhiều lần. Dự báo trực tiếp ngược lại. Ben Taieb và Atiya [@bentaieb16] phân tích sự đánh đổi này và kết luận rằng chiến lược đệ quy có lợi khi chuỗi ngắn và mô hình đúng dạng, còn chiến lược trực tiếp có thiên lệch nhỏ khi chuỗi đủ dài. Green và cộng sự [@stratify] so sánh các chiến lược trên 18 bộ dữ liệu và 1 080 thí nghiệm; không chiến lược nào luôn thắng.

Bài học cho luận văn là không thể mặc định dự báo đệ quy kém hơn. Muốn biết phần sai thêm do đệ quy, phải so cùng một kiến trúc ở hai chiến lược. Luận văn dùng MIMO làm mốc so sánh vì chi phí huấn luyện 30 mô hình riêng cho mỗi cấu hình là quá lớn; hệ quả của lựa chọn này được bàn ở mục 5.5.

## 2.3 Lý thuyết về sai số tích lũy

Bốn công trình tạo nền cho khung phân rã ở Chương 3.

**Ben Taieb và Atiya** [@bentaieb16] khai triển Taylor sai số của dự báo đệ quy ở chân trời hai bước. Sai số gồm ba phần: thiên lệch một bước nhân với đạo hàm bậc nhất của mô hình theo đầu vào; một phần tỷ lệ với *đạo hàm bậc hai* nhân với phương sai một bước; và phương sai ước lượng. Phần thứ hai đáng chú ý với KAN: nếu hàm của mô hình cong nhiều, nhiễu ở bước trước có thể biến thành thiên lệch ở bước sau. Phân tích dừng ở hai bước và một biến.

**Green và cộng sự (2025)** [@green25] tách sai số kỳ vọng thành ba phần: nhiễu không thể giảm, khoảng trống do cấu trúc của mô hình, và phương sai ước lượng. Với mô hình tuyến tính, khoảng trống cấu trúc của chiến lược đệ quy và trực tiếp bằng nhau. Điều này gợi ý vì sao hồi quy tuyến tính chạy đệ quy có thể không thua dự báo trực tiếp. Thực nghiệm của họ dùng một MLP rất nhỏ, một biến và hai bước; các tác giả nêu việc đo trên kiến trúc phức tạp hơn và chân trời dài hơn là hướng còn mở.

**Green và cộng sự (2026)** [@green26] chỉ ra rằng tối ưu sai số một bước chỉ xác định được hành vi của mô hình trên dữ liệu quan sát. Hành vi trên các trạng thái *do chính mô hình sinh ra* không được dữ liệu ràng buộc. Trạng thái tự sinh càng xa dữ liệu huấn luyện, dự báo càng thiếu cơ sở.

**Somalwar và cộng sự** [@somalwar] xét hệ động lực tuyến tính. Khi mô hình đúng dạng, mô hình một bước chạy đệ quy có lợi hơn mô hình dự báo trực tiếp nhiều bước. Khi mô hình sai dạng, chẳng hạn vì chỉ quan sát được một phần trạng thái, dự báo trực tiếp có thể có thiên lệch nhỏ hơn. Cách thứ ba, huấn luyện mô hình một bước trên sai số nhiều bước, được bài báo khảo sát bằng mô phỏng. Từ đó, luận văn suy ra một dự đoán có thể kiểm tra: huấn luyện nhiều bước không chắc sẽ giúp nếu vấn đề nằm ở phương sai ước lượng.

Ngoài bốn công trình trên, Lambert và cộng sự [@lambert] khảo sát thực nghiệm sai số tích lũy của các mô hình động lực học được từ dữ liệu trong bối cảnh điều khiển và học tăng cường. Bảng 2.1 tóm tắt bốn công trình và phần luận văn bổ sung.

::: {custom-style="Bang"}
Bảng 2.1. Các công trình lý thuyết về sai số tích lũy và phần bổ sung của luận văn
:::

| Công trình | Chân trời, số biến | Mô hình | Đại lượng được tách | Luận văn bổ sung |
|:------|:-----|:-----|:-------|:-------|
| Ben Taieb, Atiya (2016) [@bentaieb16] | 2 bước, một biến | Tổng quát | Thiên lệch một bước, đạo hàm bậc nhất, độ cong, phương sai | Tính chính xác ở mọi $h$ tới 30 và cho 13 biến |
| Green và cs. (2025) [@green25] | 2 bước, một biến | Tuyến tính, MLP nhỏ | Nhiễu, khoảng trống cấu trúc, phương sai ước lượng | Đo phương sai giữa các lần huấn luyện cho KAN |
| Green và cs. (2026) [@green26] | Nhiều bước | Tổng quát | Độ lệch giữa trạng thái thật và trạng thái tự sinh | Đo mức rời miền gắn với lưới spline |
| Somalwar và cs. (2025) [@somalwar] | Nhiều bước, hệ tuyến tính | Tuyến tính | Lợi ích của huấn luyện nhiều bước | Kiểm tra huấn luyện 14 bước trên KAN |

## 2.4 Mạng KAN và ứng dụng cho chuỗi thời gian

### 2.4.1 Kiến trúc KAN

KAN lấy cảm hứng từ định lý biểu diễn Kolmogorov–Arnold: một hàm liên tục nhiều biến trên miền bị chặn có thể viết bằng tổng và hợp của các hàm một biến. Liu và cộng sự [@liu] tổng quát ý tưởng này thành mạng nhiều lớp, trong đó mỗi cạnh mang một hàm một biến học được, biểu diễn bằng B-spline cộng một nhánh nền cố định. Hai nhận xét trong bài gốc liên quan trực tiếp đến luận văn. Thứ nhất, khi lưới spline mịn dần, sai số kiểm tra giảm rồi tăng lại, tức mạng quá khớp nếu lưới quá mịn so với số mẫu. Thứ hai, spline có tính cục bộ: mỗi mẫu chỉ tác động lên vài hệ số gần nó. Hệ quả là ở vùng ít dữ liệu, hệ số được ước lượng từ rất ít mẫu. Cách điều chuẩn trong bài gốc nhằm làm mạng thưa đi, không nhằm làm hàm trơn hơn.

Nhiều biến thể thay B-spline bằng hàm cơ sở khác. FastKAN [@fastkan] dùng hàm Gauss xuyên tâm (radial basis function, RBF); ChebyKAN [@chebykan] dùng đa thức Chebyshev. B-spline và RBF có tính cục bộ, còn Chebyshev có tính toàn cục: thay đổi một hệ số làm thay đổi hàm trên toàn miền. Noorizadegan và cộng sự [@noor] tổng hợp các lựa chọn hàm cơ sở và cách điều chuẩn KAN.

### 2.4.2 KAN cho chuỗi thời gian và hệ động lực

Vaca-Rubio và cộng sự [@vaca] dùng KAN hai lớp dự báo lưu lượng vệ tinh; lớp ra có số nút bằng số bước cần dự báo, tức dự báo trực tiếp cả đoạn. Han và cộng sự [@han] đánh giá nhiều loại KAN trên các bộ dữ liệu chuẩn, cũng dự báo trực tiếp từ 96 bước quá khứ ra 96–720 bước tương lai, và nhận thấy hàm cơ sở tốt nhất thay đổi theo bộ dữ liệu.

Hướng gần với dự báo đệ quy hơn là học hệ động lực. KAN-ODEs [@kanodes] đặt KAN làm vế phải của phương trình vi phân. KANDy [@kandy] tìm phương trình động lực bằng KAN và ghi nhận, ở một ví dụ, rằng nếu không huấn luyện thêm trên sai số của các đoạn quỹ đạo ngắn thì sai số tích lũy nhanh. Li và cộng sự [@lirc] thay lớp ra của reservoir computing bằng KAN. Ju [@ju] kết hợp KAN với quá trình Gauss và dự báo đệ quy 15 bước trên dữ liệu mô phỏng. Point-ResKAN [@kang] mô phỏng dòng máu và báo cáo cả sai số một bước lẫn sai số đệ quy; ở đó sai số đệ quy của mô hình đối chứng dùng MLP cũng lớn hơn sai số một bước nhiều lần. Các nghiên cứu này chủ yếu dùng dữ liệu mô phỏng, trong đó nhiễu đo không phải vấn đề chính, và không phân rã nguyên nhân của phần sai thêm.

Trong lĩnh vực nước, KAN đã được dùng để dự báo lưu lượng sông [@granata], độ mặn của chính sông Sài Gòn [@nguyen] và cảnh báo sớm tình trạng thiếu oxy ở cửa sông [@chen]. Như vậy việc dùng KAN cho dữ liệu nước không còn mới; điểm luận văn quan tâm là hành vi của KAN khi chạy đệ quy.

## 2.5 Các cách giảm sai số tích lũy và điều chuẩn KAN

### 2.5.1 Thay đổi cách huấn luyện

Nhóm thứ nhất cho mô hình tiếp xúc với dự báo của chính nó khi huấn luyện. Data as Demonstrator [@venkat] chạy mô hình đệ quy trên dữ liệu huấn luyện rồi thêm các trạng thái tự sinh vào tập huấn luyện, với đích là giá trị thật kế tiếp. Sangiorgio và Dercole [@sangiorgio] so sánh mạng LSTM được huấn luyện bằng giá trị thật ở mỗi bước (teacher forcing) với mạng được huấn luyện bằng dự báo của chính nó trên các chuỗi hỗn loạn. Teutsch và Mäder [@teutsch] khảo sát có hệ thống các lịch trình chuyển dần giữa hai cách. Đại diện của nhóm này trong luận văn là *rollout loss*: tính sai số trên 14 bước đệ quy liên tiếp và lan truyền ngược qua cả 14 bước.

### 2.5.2 Điều chuẩn mô hình

Nhóm thứ hai giữ nguyên cách huấn luyện một bước nhưng hạn chế độ phức tạp của mô hình. Với KAN đã có ba hướng chính:

- **Hạn chế độ lớn của trọng số.** Ngoài weight decay (L2) quen thuộc, Li và cộng sự [@lipkan] chứng minh cận tổng quát hóa cho KAN và từ đó đề xuất phạt L1.5 theo nhóm trọng số.
- **Tắt ngẫu nhiên các cạnh.** DropKAN [@dropkan] che ngẫu nhiên đầu ra của một số hàm trên cạnh khi huấn luyện, thay cho dropout thông thường trên nút.
- **Hạn chế độ cong.** Ý tưởng bắt nguồn từ P-spline: Eilers và Marx [@eilers] dùng nhiều nút lưới, đồng thời phạt sai phân của các hệ số kề nhau, và chỉ ra liên hệ với phạt tích phân bình phương đạo hàm bậc hai. Cang và cộng sự [@cang] áp dụng phạt đạo hàm bậc hai lên các đoạn spline của KAN trong bài toán thị giác. Bagrow [@bagrow] lập luận rằng nên phạt độ cong của *toàn bộ* hàm trên cạnh, kể cả nhánh nền.

Kết quả của Bagrow cần được nêu đầy đủ vì nó xác định phần nào không còn mới. Bản cập nhật tháng 12/2026 của bài báo so phạt độ cong với KAN không phạt, phạt gốc của KAN, L2 và AdamW trên 140 phép so sánh. Phạt độ cong có trung vị thấp nhất (tính theo RMSE hoặc theo sai số của ma trận Hessian) ở 126 phép, và kiểm định ghép cặp phân định được 89 trong số các khác biệt đó. Các bài toán là xấp xỉ hàm và hồi quy trên hai bộ dữ liệu bảng. Bài báo không xét chuỗi thời gian, không chạy mô hình đệ quy và không so với MLP. Luận văn vì vậy không nhận phạt độ cong là phương pháp mới, mà hỏi: lợi ích đó có còn khi mô hình chạy đệ quy trên dữ liệu đo thật không, và nếu có thì đến từ đâu.

## 2.6 Dự báo chất lượng nước và khoảng trống nghiên cứu

Trong khu vực, Than và cộng sự [@than] dự báo chất lượng nước sông Đồng Nai bằng ARIMA và các mạng nơ-ron, trên dữ liệu *theo tháng*. Về nước thô cấp cho nhà máy, Wang và cộng sự [@wang] dùng mạng hồi quy cải tiến để dự báo theo không gian và thời gian. Gần nhất về địa điểm là nghiên cứu của Nguyen và cộng sự [@nguyen], dùng mạng KAN thời gian (temporal KAN) để dự báo độ mặn sông Sài Gòn. Trong các tài liệu đã khảo sát, luận văn chưa tìm thấy nghiên cứu nào dự báo đệ quy đồng thời nhiều chỉ tiêu nước thô theo ngày cho sông Sài Gòn.

Từ các mục trên có thể rút ra ba điểm:

1. Lý thuyết về sai số tích lũy đã chỉ ra các kênh cần đo, nhưng trong các tài liệu đã khảo sát chưa có phép đo đồng thời các kênh này cho KAN trên chuỗi nhiều biến và chân trời dài.
2. Các nghiên cứu KAN cho chuỗi thời gian đã khảo sát phần lớn dự báo trực tiếp. Những nghiên cứu có chạy đệ quy báo cáo sai số tăng nhưng không tách nguyên nhân.
3. Phạt độ cong cho KAN đã được kiểm chứng ở bài toán hồi quy một bước, chưa được kiểm chứng trong dự báo đệ quy.

Khoảng trống mà luận văn nhắm tới được phát biểu như sau: *trong phạm vi các tài liệu đã khảo sát, chưa tìm thấy công trình nào phân rã sai số dự báo đệ quy của KAN trên dữ liệu đo thật đa biến.*
