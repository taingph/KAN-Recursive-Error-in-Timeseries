"""Tạo XuLyGopY_BaoVe.docx: cách xử lý 64 góp ý và 10 câu hỏi bảo vệ. Chạy trong docs/thesis (sau build.py):
uv run --no-project --with python-docx python -X utf8 build_xu_ly.py
Số trang trong TR và BH lấy từ bản dựng ngày 22/12/2026; dựng lại luận văn thì phải cập nhật."""
import re
from collections import Counter
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
TR = {'1.1': 1, '1.2': 2, '1.3': 3, '1.4': 3, '1.5': 4, '2.1': 5, '2.3': 6, '2.4.2': 8, '2.6': 10, '3.1': 11, '3.2': 12, '3.3.1': 13, '3.3.2': 14, '3.3.3': 15, '3.3.5': 16, '3.4.1': 16, '3.4.2': 17, '3.5': 18, '3.6.1': 18, '3.6.2': 19, '3.6.3': 20, '4.1.1': 21, '4.1.2': 23, '4.2': 23, '4.3': 25, '4.4.1': 28, '4.4.2': 29, '4.4.3': 31, '4.5.1': 32, '4.5.2': 34, '4.5.3': 34, '4.6.1': 35, '4.6.2': 36, '5.1': 37, '5.2': 38, '5.3': 39, '5.4': 39, '5.5': 40, '6.1': 42, '6.2': 43}
BH = {'B3.2': 17, 'B4.3': 25, 'B4.4': 27, 'B4.5': 29, 'B4.6': 32, 'B4.7': 35, 'B4.8': 36, 'H3.1': 17, 'H4.3': 27, 'H4.5': 30}
def X(t): return re.sub(r'\{([BH]?)(\d(?:\.\d)+)\}', lambda m: ({'B': 'Bảng ', 'H': 'Hình ', '': 'mục '}[m[1]] + m[2] + f' (tr. {BH[m[1] + m[2]] if m[1] else TR[m[2]]})'), t)

A, P1, B, C = 'Chấp nhận', 'Một phần', 'Bác bỏ', 'Chờ bạn'
Y = [  # mã, góp ý, quyết định, đã làm gì và lý do, vị trí
 ('GV-01, KC-37', 'Còn chỗ trống về tài trợ; hai câu về nguồn dữ liệu trái nhau.', A, 'Đã sửa câu về dữ liệu: giảng viên hướng dẫn cung cấp, học viên tiếp nhận. Đã điền theo xác nhận của bạn: không nhận tài trợ, không có xung đột lợi ích.', 'Khai báo (tr. iii)'),
 ('GV-02, GV-23', '“95% do lan truyền” bị viết như nguyên nhân, thật ra chỉ là một phép trừ.', A, 'Viết lại thành “95% chênh lệch xuất hiện khi dự báo được dùng lại”, và nói rõ đây chưa phải bằng chứng nhân quả.', 'Tóm tắt; {3.3.1}; {4.4.1}; {5.1}; {6.1}'),
 ('GV-03, KC-07', 'Bác vai trò của độ cong mạnh hơn mức phép đo cho phép.', P1, 'Giới hạn kết luận ở “đóng góp trực tiếp tại từng bước”; thêm ảnh hưởng cộng dồn từ kết quả đã lưu (phi tuyến kìm bớt sai số 10,28 đơn vị). Các tích chéo chưa đo riêng, đã ghi vào giới hạn.', '{3.3.1}; {4.4.2}; {5.5}'),
 ('GV-04', 'Độ nhạy thiếu mốc để biết cao hay thấp.', A, 'Thêm mốc của Persistence, khoảng 0,26. Nêu MLP gốc là ngoại lệ và hạ giọng cách giải thích.', '{3.3.2}; {4.4.2}; {5.2}'),
 ('GV-05', '“Vấn đề chung của mạng nơ-ron nhỏ” là nói quá, vì GRU không bị.', A, 'Thu hẹp thành “cả KAN lẫn MLP khi chưa điều chuẩn đủ” và nêu GRU là ngoại lệ. GRU chưa được phân rã, đã nói rõ.', '{4.4.3}; {5.1}'),
 ('GV-06, KC-27', 'Mức giảm 1,261 → 0,914 phụ thuộc nhiều vào nửa đầu 2020.', A, 'Ghi kèm số khi bỏ giai đoạn này (0,996 → 0,829) và số theo trung vị (1,171 → 0,916). Chỉ nói chiều của kết quả là vững.', 'Tóm tắt; {4.5.1}; {5.1}; {6.1}'),
 ('GV-07, KC-18', 'Các phương pháp không được dò tham số kỹ như nhau; nhiều mức chọn nằm ở biên.', P1, 'Liệt kê mức được chọn theo từng fold và ghi vào giới hạn. Mở rộng lưới cần chạy thí nghiệm mới nên không làm.', '{4.2}; {5.5}'),
 ('GV-08', 'Hứa 10 phép thử nhưng chỉ in 5.', A, 'Bảng 4.6 nay có đủ 5 so sánh ở cả hai mốc.', '{B4.6}'),
 ('GV-09, KC-24', 'Sáu giai đoạn không hoàn toàn độc lập.', A, 'Sửa thành “gần đúng là độc lập”, giải thích p và khoảng tin cậy đo hai đại lượng khác nhau, ghi vào giới hạn.', '{3.6.3}; {5.5}'),
 ('GV-10, KC-22', 'Giải thích sai về trọng số trong công thức (3.10).', A, 'Sửa câu và nói rõ thứ tự lấy trung bình.', '{3.6.2}'),
 ('GV-11, KC-20', '“Chưa phân biệt được với Ridge” không khớp với so sánh từng cặp.', A, 'Nói thẳng: KAN + phạt kém Ridge một chút ở cả hai mốc. Giải thích vì sao phép MCS vẫn giữ cả hai.', '{4.3}; {5.1}'),
 ('GV-12, KC-02', 'Câu “chỉ KAN mới thiệt nhiều khi chạy đệ quy” là sai.', A, 'Sửa thành “các mạng chưa được điều chuẩn đủ”; thêm dòng MLP gốc MIMO.', '{4.3}; {B4.3}'),
 ('GV-13, KC-15', 'Cách xử lý các lần phân kỳ và cách tính tỷ lệ chưa rõ.', A, 'Ghi rõ các lần phân kỳ bị loại ở cả năm kênh và tỷ lệ được tính trong từng fold.', '{4.2}; {4.4.2}'),
 ('GV-14, KC-11', 'Bảng 4.7 so khác số seed và đổi cả tốc độ học.', A, 'Ghi đúng các khác biệt; hai dòng 3 seed chỉ còn “mang tính gợi ý”; rollout loss được so trên cùng seed.', '{4.6.1}; {4.5.2}'),
 ('GV-15, KC-31', 'Hình 3.1 cho thấy hàm dốc hơn sau khi phạt nhưng bài không nói.', A, 'Nêu và giải thích: phạt chỉ hạn chế độ uốn, không hạn chế độ dốc.', '{3.4.1}; {H3.1}; {5.2}'),
 ('GV-16', 'Thiếu kích thước bản MIMO và mốc trung bình nhiều năm.', P1, 'Đã ghi số tham số. Mốc trung bình nhiều năm cần tính mới nên đưa vào giới hạn.', '{3.5}; {5.5}'),
 ('GV-17, KC-29', 'Mức cải thiện 0–20% lạc quan vì chọn mô hình tốt nhất ngay trên tập kiểm tra.', A, 'Ghi rõ đây là mức lạc quan. Không thêm bảng 13 biến để giữ độ dài.', '{5.4}'),
 ('GV-18, KC-06', 'Dùng hai bài [8], [9] làm bằng chứng KAN yếu là không đúng.', A, 'Viết lại: bài [8] quy cho dữ liệu tài chính; ở bài [9], MLP cũng tăng sai số và còn cao hơn KAN.', '{1.2}'),
 ('GV-19', 'Tổng quan có một chỗ tự mâu thuẫn và còn mỏng.', P1, 'Đã sửa chỗ mâu thuẫn và nói rõ hơn về bài [6]. Không thêm tài liệu mới, theo yêu cầu của bạn.', '{2.6}; {2.4.2}'),
 ('GV-20', 'Thiếu chi tiết để lặp lại thí nghiệm.', P1, 'Đã thêm độ rộng hàm Gauss, cách lấy L1.5 và việc phạt không xét ngoài đoạn [−1; 1]. Thư viện, phần cứng và thời gian chạy chưa đưa vào.', '{3.2}; {3.4.1}'),
 ('GV-21', 'Thiếu đơn vị đo, tên trạm.', B, 'Đề tài đã quyết định không nêu đơn vị đo. Luận văn đã nói rõ file dữ liệu không ghi đơn vị, và kết quả chính không bị ảnh hưởng vì sai số đã chuẩn hóa.', '{4.1.1}'),
 ('GV-22', 'Thuật ngữ và ký hiệu chưa nhất quán.', P1, 'Thống nhất “phương sai giữa các lần huấn luyện”; đổi ký hiệu số seed thành K. Ký hiệu x vẫn dùng cho cả hai thang đo, có chú thích bằng lời.', 'Danh mục ký hiệu (tr. xii); {3.3.3}'),
 ('GV-24', '“Không dùng giá trị tương lai” cần kèm ngoại lệ.', A, 'Nêu ngoại lệ ở bước loại gai.', '{1.4}; {5.5}'),
 ('GV-25', 'Câu hỏi 1 hỏi cả hồi quy tuyến tính nhưng chỉ trả lời so với MLP.', A, 'Thêm so sánh với Ridge: chênh 7,78 đơn vị, trong đó 0,36 ở sai số một bước.', '{4.4.1}'),
 ('GV-26', 'Suy luận từ lý thuyết hơi rộng.', A, 'Đổi thành “cùng chiều với” và nói rõ dữ liệu thật không thỏa giả định của lý thuyết.', '{5.3}; {4.5.2}'),
 ('GV-27, KC-25', 'Lỗi biên tập: tên mục 4.4.2, “training runs”, mẫu bìa.', P1, 'Đã sửa các lỗi chữ. Mẫu bìa cần bạn đối chiếu với khoa.', 'Abstract; {4.4.2}'),
 ('GV, phần C', '12 lỗi trình bày: khoảng trắng, dấu phân tách, tiêu đề bảng, Hình 4.3 khó phân biệt khi in đen trắng.', P1, 'Đã sửa dấu phân tách và dời hai bảng để bớt khoảng trắng; giải thích chữ đậm. Giữ nguyên Hình 1.1 và Hình 4.3: chú thích đã nói rõ ý còn thiếu, và Hình 4.3 đã ghi tên từng đường. Nên in màu.', '{B4.3}; {H4.3}'),
 ('KC-01', 'Ưu thế so với L2 theo thước đo chính gần như chỉ đến từ độ dẫn điện.', A, 'Đã thêm phép tính lại trên 12 biến, sau khi bạn đồng ý: ưu thế so với L2 không còn (−0,004); phạt vẫn hơn KAN gốc (−0,284) nhưng kém MLP + wd và Ridge.', '{4.5.1}; {5.1}; {5.5}; {6.1}'),
 ('KC-03', 'So với MLP + wd dùng số cũ (5 seed).', A, 'Đã thay bằng số đủ 10 seed, sau khi bạn đồng ý: −0,029 (−0,060; +0,002). Kết luận không đổi.', '{4.3}'),
 ('KC-04', 'Kiểm định một phía nhưng mô tả như hai phía.', A, 'Ghi rõ bốn so sánh một phía, một so sánh hai phía.', '{3.6.3}; {B4.6}'),
 ('KC-05', 'Theo loss tương đối, một phép kiểm định nghiêng về L2.', A, 'Nêu thêm kết quả này (z = +3,37).', '{4.5.1}'),
 ('KC-08', '“Hai mô hình gần như trùng nhau” không đúng ở mọi cột.', A, 'Chỉ rõ trùng ở đâu và khác ở đâu.', '{4.4.3}'),
 ('KC-09', 'Những phần thêm sau khi xem kết quả chưa được khai.', A, 'Thêm một đoạn liệt kê đủ.', '{4.2}; {5.5}'),
 ('KC-10', 'VAR có thêm đặc trưng lịch nhưng không nói.', A, 'Bổ sung.', '{3.5}'),
 ('KC-12', 'Mô tả sai cách tính ảnh hưởng của triều.', A, 'Sửa đúng cách tính: trừ trung bình trượt 31 ngày.', '{4.1.1}'),
 ('KC-13', 'Kiểu ghi số cũ quay lại từ 10/2021 đến 3/2022.', A, 'Đã kiểm trên dữ liệu gốc và bổ sung.', '{4.1.1}; {5.5}'),
 ('KC-14', 'Cách đặt mục tiêu học chỉ nêu mặt có lợi.', A, 'Nêu cả mặt bất lợi ở 30 ngày.', '{3.1}; {5.5}'),
 ('KC-16', 'Kết quả từng lần chạy không nằm trong kho mã như đã khai.', A, 'Sửa: kết quả được lưu riêng trên máy của học viên.', 'Khai báo (tr. iii)'),
 ('KC-17', 'Mức phi tuyến chỉ báo trên tập huấn luyện.', A, 'Thêm số trên tập kiểm tra: 57,6%; 51,9%; 2,2%; 0,6%.', '{4.5.3}'),
 ('KC-19, KC-21, KC-23, KC-26, KC-28, KC-30', 'Thiếu chi tiết: cách tính trung vị, MCS ở 14 ngày, số gốc dự báo, cửa sổ 7 ngày, ensemble 10 seed, phép ghép với MLP gốc.', A, 'Bổ sung từng chi tiết từ kết quả đã có.', '{4.5.1}; {4.3}; {3.6.2}; {4.1.2}; {4.5.2}; {4.4.3}'),
 ('KC-32', 'Bài [6] dự báo chính độ mặn sông Sài Gòn; tên một tác giả giống giảng viên hướng dẫn.', P1, 'Đã nêu bài này là công trình gần nhất về địa điểm. Việc trùng tên cần bạn xác nhận.', '{2.4.2}'),
 ('KC-33, KC-34, KC-35', 'Diễn giải quá ý ba bài [17], [23], [29].', A, 'Viết lại đúng phạm vi của từng bài.', '{2.3}; {2.4.2}; {B3.2}'),
 ('KC-36', 'Tài liệu [40] thiếu số trang.', C, 'Nguồn tra được chỉ ghi trang 1. Cần xem trang nhà xuất bản, tôi không tự đoán.', 'Tài liệu tham khảo'),
]
ids = [i for y in Y for i in re.findall(r'(?:GV|KC)-\d\d', y[0])]; want = [f'GV-{i:02d}' for i in range(1, 28)] + [f'KC-{i:02d}' for i in range(1, 38)]
assert sorted(ids) == sorted(want), (set(want) ^ set(ids), [k for k, v in Counter(ids).items() if v > 1])
N = Counter(q for y in Y for _ in re.findall(r'(?:GV|KC)-\d\d', y[0]) for q in [y[2]])

Q = [
 ('KAN có phạt gần như tuyến tính và không hơn Ridge. Vậy đóng góp của luận văn là gì?',
  'Đóng góp không phải là một mô hình tốt nhất. Luận văn đóng góp một quy trình đo xem sai số tích lũy tăng qua đường nào, và một phép đánh giá đầy đủ cho phạt độ cong trong dự báo đệ quy. Kết quả cho thấy phạt độ cong sửa được một khiếm khuyết của KAN, đưa KAN về ngang các mô hình đã tốt sẵn. Trên bộ dữ liệu này, tôi không thấy lý do về độ chính xác để chọn KAN thay Ridge. Biết điều đó cũng có ích, vì nếu chỉ so với KAN gốc thì mức giảm 27,5% sẽ trông như một tiến bộ lớn.',
  '{1.4}; {4.5.3}; {5.2}; {5.3}'),
 ('Con số 95% có chứng minh lan truyền là nguyên nhân không?',
  'Không. Đây là một phép trừ: lấy sai số khi chạy đệ quy trừ sai số khi đầu vào là số đo thật. Nó cho biết sai số xuất hiện ở đâu, chưa cho biết vì sao. Sai số một bước của những ngày trước cũng nằm trong phần lan truyền. Tôi có làm phép ghép giả định để xem thêm, nhưng kết quả khác nhau giữa trung vị và trung bình, nên chỉ coi là bằng chứng phụ.',
  '{3.3.1}; {4.4.1}; {4.4.3}; {5.5}'),
 ('Kênh độ cong gần như bằng không, vậy vì sao phạt độ cong lại hiệu quả?',
  'Vì phạt làm thay đổi cả mô hình, không chỉ kênh độ cong. Khi các hàm gần thẳng, mô hình ít khớp nhiễu hơn, các lần huấn luyện giống nhau hơn (phương sai giảm từ 6,38 xuống 0,97) và sai lệch đầu vào ít bị khuếch đại hơn. Giả thuyết ban đầu, rằng độ cong trực tiếp gây sai số, không được dữ liệu ủng hộ và luận văn nói rõ điều đó. Cách giải thích mới phù hợp với dữ liệu nhưng chưa được chứng minh.',
  '{3.4.1}; {4.4.2}; {5.2}'),
 ('Độ nhạy bao nhiêu thì gọi là khuếch đại? Vì sao MLP gốc có độ nhạy thấp mà sai số lan truyền vẫn lớn?',
  'Mốc so sánh là Persistence, khoảng 0,26. Trên mốc này là khuếch đại, dưới mốc là nhạt dần. KAN gốc lên 0,30 ở ngày 30; KAN có phạt nằm dưới mốc. MLP gốc là ngoại lệ: độ nhạy 0,18 nhưng lan truyền lớn. Độ nhạy lấy trung vị nên phản ánh trường hợp điển hình, còn lan truyền lấy trung bình nên chịu ảnh hưởng của các trường hợp rất xấu. Đó có thể là lý do, nhưng tôi chưa kiểm chứng.',
  '{3.3.2}; {B4.5}; {4.4.2}; {5.2}'),
 ('Phạt độ cong có thật sự tốt hơn L2 không? Nên tin thước đo nào?',
  'Chưa thể kết luận là hơn. Theo thước đo chính, phạt tốt hơn ở trung bình 30 ngày (−0,061), nhưng ưu thế này đến từ một biến là độ dẫn điện: bỏ biến đó, chênh lệch chỉ còn −0,004 và khoảng tin cậy chứa 0. Khi cho 13 biến trọng số gần như nhau, ưu thế cũng mất. Riêng kết luận phạt tốt hơn KAN gốc vẫn đứng vững khi bỏ độ dẫn điện (−0,284). Ở mốc 14 ngày hai cách không khác nhau rõ. Thước đo chính được chọn từ trước nên là căn cứ chính, còn thước đo kia dùng để thử độ vững. Người dùng nên chọn thước đo theo chỉ tiêu quan trọng với nhà máy.',
  '{3.6.2}; {B4.6}; {4.5.1}; {5.5}'),
 ('So sánh có công bằng không khi số mức tham số khác nhau? Vì sao không thử mức phạt lớn hơn 30?',
  'Chưa hoàn toàn ngang nhau. Mọi mô hình dùng cùng một cách chọn, là sai số 30 ngày trên tập validation, nhưng số mức được thử khác nhau và GRU không được dò. Mức 30 được chọn ở hai trong sáu giai đoạn, đúng biên trên, nên mức tốt nhất có thể còn cao hơn. Ở mức 30 mô hình đã gần tuyến tính, nên tôi đoán tăng thêm sẽ đổi ít, nhưng chưa thử. Luận văn ghi điều này là một giới hạn.',
  '{B3.2}; {4.2}; {5.5}'),
 ('Nếu bỏ nửa đầu năm 2020 thì kết quả còn đúng không?',
  'Chiều của kết quả chính vẫn đúng, độ lớn thì giảm. KAN gốc đi từ 0,996 xuống 0,829 thay vì từ 1,261 xuống 0,914. Giai đoạn này khó vì tập huấn luyện ngắn nhất và có đợt mặn cao bất thường. Có một kết luận mất đi khi bỏ giai đoạn này: phạt hơn ensemble 5 mô hình. Vì vậy luận văn chỉ nói là ngang hoặc hơn.',
  '{B4.4}; {4.5.1}; {4.5.2}; {4.6.2}'),
 ('Làm sao bảo đảm không rò rỉ dữ liệu, khi ba giai đoạn đã được nhìn trước và bước loại gai dùng ngày hôm sau?',
  'Có bốn biện pháp: ô thiếu chỉ được điền bằng quá khứ và cùng ngày, có khoảng đệm 30 ngày giữa các tập, thang đo chỉ tính từ tập huấn luyện, và tập kiểm tra không dùng để chọn siêu tham số. Có hai ngoại lệ và luận văn nêu cả hai. Bước loại gai ảnh hưởng 9 trong 1 067 gốc kiểm tra, như nhau với mọi mô hình. Ba giai đoạn đã nhìn được báo cáo tách riêng; ở ba giai đoạn chưa nhìn, hiệu quả còn lớn hơn (−0,482 so với −0,205), một phần vì nhóm này chứa nửa đầu 2020.',
  '{4.1.2}; {4.2}; {4.6.2}; {5.5}'),
 ('Ở 30 ngày, sai số cỡ một độ lệch chuẩn thì nhà máy dùng được gì?',
  'Dự báo 30 ngày chỉ nên dùng để tham khảo xu hướng. Ở 14 ngày, lợi ích rõ hơn với nhóm chỉ tiêu gắn với phù sa: sai số giảm tối đa 20% ở chất rắn lơ lửng, 16% ở màu biểu kiến, 15% ở độ đục. Đây là mức lạc quan. Với pH, giả định “như hôm nay” đã khó bị vượt. Kết quả chưa đủ để vận hành, vì chưa có khoảng dự báo, chưa thử cảnh báo vượt ngưỡng và chưa dùng số liệu thời tiết.',
  '{4.1.1}; {B4.3}; {5.4}'),
 ('AI làm phần lớn các khâu. Phần nào là của học viên, và học viên đã kiểm tra những gì?',
  'Câu này bạn phải trả lời bằng sự thật của mình; tôi không viết thay. Khung gợi ý: (1) phần bạn đã làm, theo trang Khai báo là đặt đề tài, tiếp nhận dữ liệu, duyệt thiết kế và đề cương; (2) phần bạn đã tự đọc và tự kiểm; (3) cách kiểm soát lỗi: số liệu được đối chiếu với file gốc, tài liệu được tra trên Crossref hoặc arXiv; (4) bạn chịu trách nhiệm về nội dung. Trước buổi bảo vệ, nên tự mở file kiểm chứng và dò tay vài số trong Bảng 4.3 và 4.6 để có thể nói là chính bạn đã kiểm.',
  'Lời cam đoan (tr. i); Khai báo (tr. iii); {2.1}; {3.2}'),
]

d = Document(); s = d.sections[0]; s.orientation = WD_ORIENT.LANDSCAPE; s.page_width, s.page_height = Cm(29.7), Cm(21)
s.left_margin = s.right_margin = Cm(1.8); s.top_margin = s.bottom_margin = Cm(1.8)
for n, z in [('Normal', 12), ('Title', 18), ('Heading 1', 15), ('Heading 2', 13), ('List Bullet', 12)]:
    x = d.styles[n]; x.font.name = 'Times New Roman'; x.font.size = Pt(z); x.font.color.rgb = RGBColor(0, 0, 0); f = x.element.get_or_add_rPr().get_or_add_rFonts()
    [f.attrib.pop(a) for a in list(f.attrib) if 'Theme' in a]; [f.set(qn('w:' + a), 'Times New Roman') for a in ('ascii', 'hAnsi', 'cs', 'eastAsia')]
d.styles['Normal'].paragraph_format.space_after = Pt(6)
def P(t, st=None, keep=False):
    p = d.add_paragraph(style=st); p.paragraph_format.keep_with_next = keep; p.paragraph_format.keep_together = True
    for i, x in enumerate(re.split(r'\*\*', X(t))): p.add_run(x).bold = bool(i % 2)
def T(head, data, w, z=10):
    t = d.add_table(1, len(head)); t.style = 'Table Grid'; t.autofit = False
    for g, x in zip(t._tbl.tblGrid.findall(qn('w:gridCol')), w): g.set(qn('w:w'), str(int(x * 567)))
    for i, r in enumerate([head] + data):
        cs = t.rows[0].cells if i == 0 else t.add_row().cells
        for c, x, v in zip(cs, w, r):
            c.width = Cm(x); p = c.paragraphs[0]; p.paragraph_format.space_after = p.paragraph_format.space_before = Pt(1); q = p.add_run(X(v)); q.font.size = Pt(z); q.bold = i == 0
            if i == 0: sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), 'E7E6E6'); c._tc.get_or_add_tcPr().append(sh)
        tp = t.rows[-1]._tr.get_or_add_trPr(); tp.append(OxmlElement('w:cantSplit'))
        if i == 0: tp.append(OxmlElement('w:tblHeader'))

d.add_paragraph('Xử lý góp ý và chuẩn bị bảo vệ', style='Title')
P('Ngày lập: 22/12/2026. File dùng nội bộ, không nộp cùng luận văn. Hai người đánh giá là hai sub-agent AI làm việc độc lập: một đóng vai giảng viên hướng dẫn (mã GV), một kiểm chứng số liệu và nguồn (mã KC). Đây không phải ý kiến của giảng viên thật.')
d.add_heading('1. Kết quả xử lý', 1)
P(f'Có 27 góp ý GV và 37 góp ý KC, tổng 64: **{N[A]} chấp nhận, {N[P1]} chấp nhận một phần, {N[B]} bác bỏ, {N[C]} chờ bạn**. Các góp ý trùng nhau được gộp thành một dòng. Số trang là số in ở chân trang của bản đã sửa.', keep=True)
T(['Mã', 'Góp ý', 'Quyết định', 'Đã làm gì, vì sao', 'Vị trí'], [list(y) for y in Y], [2.4, 7, 2.2, 9.2, 5.2])
h = d.add_heading('2. Mười câu hỏi bảo vệ', 1); h.paragraph_format.page_break_before = True
P('Câu trả lời viết ở ngôi “tôi” để bạn luyện nói. Nên đọc lại mục được dẫn trước khi dùng.')
for i, (q, a, v) in enumerate(Q, 1): d.add_heading(f'{i}. {q}', 2); P(a, keep=True); P('**Xem:** ' + v)
f = s.footer.paragraphs[0]; f.alignment = 1
for k in ('begin', 'i', 'end'):
    r = f.add_run(); e = OxmlElement('w:instrText' if k == 'i' else 'w:fldChar'); r._r.append(e)
    if k == 'i': e.text = ' PAGE '
    else: e.set(qn('w:fldCharType'), k)
d.core_properties.title = 'Xử lý góp ý và chuẩn bị bảo vệ'; d.core_properties.author = 'Nguyễn Phú Tài'
d.save('XuLyGopY_BaoVe.docx'); print(dict(N), len(ids))
