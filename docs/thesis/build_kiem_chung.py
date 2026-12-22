"""Tạo KiemChung_SoLieu_TaiLieu.docx. Chạy trong docs/thesis (sau verify_numbers.py và build.py):
uv run --no-project --with python-docx python -X utf8 build_kiem_chung.py"""
import csv, re
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from refs import R
rows = list(csv.reader(open('doi_chieu_so_lieu.csv', encoding='utf-8-sig')))[1:]; ok = sum(r[5] == 'khớp' for r in rows)
body = ''.join(open(f, encoding='utf-8').read() for f in ['01_mo_dau.md', '02_tong_quan.md', '03_phuong_phap.md', '04_thuc_nghiem.md', '05_thao_luan.md', '06_ket_luan.md'])
order = list(dict.fromkeys(k for m in re.findall(r'\[@\w+(?:;\s*@\w+)*\]', body) for k in re.findall(r'@(\w+)', m))); assert set(order) == set(R)

d = Document(); s = d.sections[0]; s.orientation = WD_ORIENT.LANDSCAPE; s.page_width, s.page_height = Cm(29.7), Cm(21)
s.left_margin = s.right_margin = Cm(1.8); s.top_margin = s.bottom_margin = Cm(1.8)
for n, z in [('Normal', 12), ('Title', 18), ('Heading 1', 15), ('Heading 2', 13), ('List Bullet', 12)]:
    x = d.styles[n]; x.font.name = 'Times New Roman'; x.font.size = Pt(z); x.font.color.rgb = RGBColor(0, 0, 0); f = x.element.get_or_add_rPr().get_or_add_rFonts()
    [f.attrib.pop(a) for a in list(f.attrib) if 'Theme' in a]; [f.set(qn('w:' + a), 'Times New Roman') for a in ('ascii', 'hAnsi', 'cs', 'eastAsia')]
d.styles['Normal'].paragraph_format.space_after = Pt(6)
def P(t, st=None):
    p = d.add_paragraph(style=st)
    for i, x in enumerate(re.split(r'\*\*', t)): p.add_run(x).bold = bool(i % 2)
def T(head, data, w, z=10):
    d.paragraphs[-1].paragraph_format.keep_with_next = True; t = d.add_table(1, len(head)); t.style = 'Table Grid'; t.autofit = False
    for g, x in zip(t._tbl.tblGrid.findall(qn('w:gridCol')), w): g.set(qn('w:w'), str(int(x * 567)))
    for i, r in enumerate([head] + data):
        cs = t.rows[0].cells if i == 0 else t.add_row().cells
        for c, x, v in zip(cs, w, r):
            c.width = Cm(x); p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(1); p.paragraph_format.space_before = Pt(1)
            for k, y in enumerate(re.split(r'\*', v) if i and data and len(head) == 5 and x > 8 else [v]): q = p.add_run(y); q.font.size = Pt(z); q.bold = i == 0; q.italic = bool(k % 2)
            if i == 0: sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), 'E7E6E6'); c._tc.get_or_add_tcPr().append(sh)
        tp = t.rows[-1]._tr.get_or_add_trPr(); tp.append(OxmlElement('w:cantSplit'))
        if i == 0: tp.append(OxmlElement('w:tblHeader'))
    d.add_paragraph()

d.add_paragraph('Kiểm chứng số liệu và tài liệu tham khảo', style='Title')
P('Đi kèm luận văn “Phân rã và giảm sai số tích lũy của mạng Kolmogorov–Arnold trong dự báo đệ quy nhiều bước chuỗi thời gian đa biến”. Ngày kiểm: 22/12/2026. File này dùng nội bộ, không nộp cùng luận văn.')
d.add_heading('1. Tóm tắt', 1)
P(f'**Số liệu:** {len(rows)} con số trong luận văn đã được máy so với file kết quả gốc hoặc tính lại từ dữ liệu; {ok} khớp, {len(rows) - ok} lệch. Bảng đầy đủ ở phần 5.', 'List Bullet')
P('**Tài liệu:** cả 44 tài liệu đều tìm thấy trên Crossref, arXiv hoặc trang nhà xuất bản. Phần lớn chỉ được đọc tóm tắt hoặc các đoạn liên quan; phần 4 ghi rõ từng bài.', 'List Bullet')
P('**Còn lại:** 6 việc cần bạn làm (phần 2) và 10 điểm chưa kiểm chứng được trọn vẹn (phần 3).', 'List Bullet')
P('“Khớp” nghĩa là số trong luận văn đúng với file kết quả. Nó không chứng minh thiết kế thí nghiệm là đúng; phần đó dựa vào các phép kiểm mã nguồn và tính lại độc lập đã làm trước đây.')

d.add_heading('2. Việc cần bạn làm trước khi nộp', 1)
T(['#', 'Việc', 'Ở đâu', 'Vì sao'], [
    ['1', 'Đọc và xác nhận Lời cam đoan và đoạn khai báo dùng AI đúng với thực tế.', 'Hai trang đầu', 'Đây là lời của bạn. Đặc biệt kiểm câu “chưa được dùng để bảo vệ ở nơi khác” và câu mô tả phần việc của bạn (đặt đề tài, tiếp nhận dữ liệu từ giảng viên hướng dẫn, duyệt thiết kế và đề cương).'],
    ['2', 'Hỏi quy định của trường về việc dùng AI trong luận văn.', 'Trang Khai báo', 'AI làm phần lớn công việc. Trường có thể giới hạn mức dùng hoặc có mẫu khai báo riêng. Tôi chưa tra được quy định này.'],
    ['3', 'Xác nhận tên loại tài liệu và so với mẫu trình bày của khoa.', 'Bìa', 'Bìa đang ghi “LUẬN VĂN BÁO CÁO ĐỀ TÀI” theo lời bạn. Tôi không có mẫu của khoa.'],
    ['4', 'Hỏi giảng viên hướng dẫn: trạm sông có đổi thiết bị hoặc cách ghi số khoảng tháng 4/2019, rồi trở lại kiểu cũ trong khoảng 10/2021–3/2022 không.', 'Mục 4.1.1, 5.5', 'Hai mốc này chỉ được suy ra từ cách làm tròn của số liệu, chưa có giấy tờ xác nhận.'],
    ['5', 'Xác nhận đồng tác giả “V. H. Duong” của tài liệu số 6 có phải giảng viên hướng dẫn không.', 'Mục 2.4.2', 'Tên trùng khi bỏ dấu, nhưng chưa có bằng chứng là cùng một người. Nếu đúng, nên ghi thêm ở trang Khai báo.'],
    ['6', 'Bổ sung số trang của tài liệu Diebold 2015.', 'Tài liệu số 40', 'Crossref và OpenAlex chỉ ghi trang 1. Cần xem trang của nhà xuất bản.']], [0.8, 9, 3.8, 12.4])

d.add_heading('3. Những điểm chưa kiểm chứng được', 1)
P('Xếp theo mức có thể ảnh hưởng đến luận văn, từ cao xuống thấp.')
T(['#', 'Điểm chưa chắc', 'Nói dễ hiểu', 'Ảnh hưởng', 'Đề xuất xử lý'], [
    ['1', 'Khoảng trống nghiên cứu: “chưa tìm thấy công trình nào phân rã sai số đệ quy của KAN”', 'Không thể chứng minh là không có. Việc tìm do AI làm một lượt, không có người thứ hai kiểm.', 'Vừa. Hội đồng có thể nêu một bài mới.', 'Giữ câu chữ “trong phạm vi tài liệu đã khảo sát”. Tìm lại trên Scopus ngay trước khi bảo vệ.'],
    ['2', 'Das và cộng sự 2026 (COMPSAC): mô hình có KAN sụp khi dự báo đệ quy 15 ngày', 'Chỉ đọc được tóm tắt; bài đầy đủ phải trả phí. Tóm tắt giải thích việc này bằng tính chất dữ liệu tài chính, không phải bằng KAN; luận văn đã sửa cho đúng ý này.', 'Thấp. Bài chỉ còn là một ví dụ ở mục 1.2.', 'Tải toàn văn qua thư viện trường, kiểm câu trích ở mục 1.2. Nếu sai thì bỏ câu đó; phần còn lại không phụ thuộc.'],
    ['3', 'Phân tích “KAN + phạt gần như tuyến tính” (0,1%)', 'Phân tích này được làm sau khi đã thấy kết quả, không nằm trong kế hoạch chốt trước.', 'Vừa. Nó giải thích kết quả, không phải kiểm định chính.', 'Luận văn đã ghi rõ ở mục 4.5.3 và 5.5. Khi bảo vệ, gọi đây là phân tích bổ sung.'],
    ['4', 'Nhiều nguồn mới là bản arXiv hoặc bài workshop (Green 2025, Green 2026, Bagrow, Cang, Somalwar, KANDy…)', 'Chưa chắc đã qua bình duyệt đầy đủ, và nội dung có thể đổi ở bản sau.', 'Vừa. Khung phân rã dựa một phần vào hai bài của Green.', 'Trước khi nộp, xem các bài này đã có bản chính thức chưa và cập nhật danh mục.'],
    ['5', 'Mốc đổi cách đo 04/2019 và đoạn trở lại kiểu cũ 10/2021–3/2022', 'Cách làm tròn số thay đổi rõ ở các mốc này, nhưng không có giấy tờ xác nhận.', 'Thấp. Chỉ dùng cho một dòng ablation.', 'Hỏi giảng viên (việc 4 ở phần 2).'],
    ['6', 'Hiệu chỉnh mẫu nhỏ của Harvey, Leybourne và Newbold 1997', 'Chưa đọc được bài gốc; công thức lấy qua Coroneo và Iacone (2015).', 'Thấp. Hiệu chỉnh này không dùng trong phép gộp cho ra kết quả chính.', 'Tải bài gốc qua thư viện và so công thức với mã nguồn.'],
    ['7', 'So lớp KAN tự viết với hai thư viện efficient-kan và pykan (sai khác dưới 10⁻⁵)', 'Kết quả này chỉ có trong ghi chép cũ. Lần này chưa chạy lại vì phải tải thư viện từ mạng.', 'Thấp. Đã kiểm thay bằng SciPy: khớp tới 2×10⁻¹⁶.', 'Nếu muốn, chạy lại phép so khi cho phép tải hai thư viện.'],
    ['8', 'Wang 2025, Granata 2024, Chen 2026, Sangiorgio 2020 và một số bài khác chỉ đọc tóm tắt', 'Chỉ biết những gì tóm tắt nói.', 'Thấp. Mỗi bài chỉ được trích một câu giới thiệu.', 'Đọc thêm nếu hội đồng quan tâm. Không trích sâu hơn khi chưa đọc.'],
    ['9', 'Holm 1979 không có mã DOI', 'Bài có thật nhưng Crossref không trả về bản ghi.', 'Rất thấp.', 'Để như hiện tại.'],
    ['10', 'Phép tính lại khi bỏ độ dẫn điện (mục 4.5.1)', 'Phép này được làm sau khi đã thấy kết quả, vì độ dẫn điện bị nghi là nguyên nhân. Số được tính bằng đúng hàm kiểm định của đề tài, từ dự báo đã lưu.', 'Thấp. Luận văn dùng nó để hạn chế kết luận, không phải để tăng kết quả.', 'Khi bảo vệ, gọi đây là phân tích bổ sung. Mã: check_extra.py.']], [0.8, 6.3, 6.9, 5.2, 6.8])

d.add_heading('4. Tài liệu tham khảo', 1)
P('Cột “Mức đã đọc” cho biết ý được trích dựa vào phần nào của bài. “Tóm tắt” nghĩa là không đọc phần thân bài.')
RD = {  # (ý được trích, mức đã đọc)
 'thaihoang': ('Ô nhiễm sông Sài Gòn có tính mùa và tính không gian', 'Tóm tắt'), 'liu': ('Kiến trúc KAN; quá khớp khi lưới mịn; tính cục bộ', 'Phần liên quan'), 'han': ('Đánh giá KAN trên dữ liệu chuẩn, dự báo trực tiếp', 'Đọc lướt toàn bài'), 'vaca': ('KAN dự báo lưu lượng vệ tinh, dự báo cả đoạn', 'Tóm tắt và phần thiết lập'), 'granata': ('KAN dự báo lưu lượng sông', 'Tóm tắt'), 'nguyen': ('KAN dự báo độ mặn sông Sài Gòn', 'Tóm tắt'), 'chen': ('KAN cảnh báo thiếu oxy', 'Tóm tắt'),
 'das': ('Mô hình có KAN sụp khi đệ quy 15 ngày; tác giả quy cho dữ liệu tài chính', 'Chỉ tóm tắt (đọc lại 22/12/2026)'), 'kang': ('Sai số một bước và đệ quy: 1,16% và 6,89%; MLP 1,56% và 8,53%', 'Phần kết quả và giới hạn'), 'bentaieb16': ('Phân rã sai số ở hai bước', 'Phần liên quan'), 'green25': ('Nhiễu, khoảng trống cấu trúc, phương sai', 'Toàn văn'), 'green26': ('Trạng thái tự sinh không được dữ liệu ràng buộc', 'Toàn văn'), 'cang': ('Phạt đạo hàm bậc hai cho KAN', 'Toàn văn'), 'bagrow': ('Phạt độ cong toàn hàm; 126/140 và 89', 'Các mục chính, bản v2 (12/2026)'),
 'bentaieb12': ('Năm chiến lược dự báo nhiều bước', 'Tóm tắt và mục lục (bản arXiv)'), 'stratify': ('18 bộ dữ liệu, 1 080 thí nghiệm, không chiến lược nào luôn thắng', 'Tóm tắt'), 'somalwar': ('Khi nào huấn luyện nhiều bước có lợi', 'Phần liên quan'), 'lambert': ('Khảo sát sai số tích lũy', 'Tóm tắt và phần đầu'), 'fastkan': ('KAN dùng hàm Gauss', 'Tóm tắt'), 'chebykan': ('KAN dùng đa thức Chebyshev', 'Tóm tắt'), 'noor': ('Tổng quan hàm cơ sở và điều chuẩn KAN', 'Mục 9 (bản arXiv)'), 'ju': ('KAN và quá trình Gauss, đệ quy 15 bước', 'Khoảng 2/3 bài'), 'kanodes': ('KAN trong phương trình vi phân', 'Phần liên quan'), 'kandy': ('Sai số tích lũy ở một ví dụ phương trình đạo hàm riêng', 'Phần liên quan'), 'lirc': ('Thay lớp ra của reservoir computing bằng KAN', 'Tóm tắt'),
 'venkat': ('Thêm trạng thái tự sinh vào tập huấn luyện', 'Phần thuật toán'), 'sangiorgio': ('So hai cách huấn luyện LSTM trên chuỗi hỗn loạn', 'Tóm tắt'), 'teutsch': ('Lịch trình chuyển giữa hai cách huấn luyện', 'Đến mục 4.4'), 'lipkan': ('Cận tổng quát hóa; phạt L1.5', 'Toàn văn'), 'dropkan': ('Che ngẫu nhiên đầu ra của hàm trên cạnh', 'Tóm tắt'), 'eilers': ('P-spline và liên hệ với phạt đạo hàm bậc hai', 'Tóm tắt'), 'than': ('Dự báo sông Đồng Nai theo tháng, ARIMA và mạng nơ-ron', 'Tóm tắt'), 'wang': ('Mạng hồi quy cải tiến cho nước thô', 'Tóm tắt'), 'adamw': ('Weight decay khác L2 khi dùng Adam', 'Tóm tắt'), 'adam': ('Thuật toán tối ưu', 'Tóm tắt'), 'hoerl': ('Hồi quy Ridge', 'Tóm tắt'), 'cho': ('Nguồn gốc GRU', 'Tóm tắt (tóm tắt không nêu tên GRU)'),
 'dm': ('Kiểm định Diebold–Mariano', 'Qua Diebold (2015)'), 'nw': ('Phương sai có tính tự tương quan', 'Tóm tắt'), 'hln': ('Hiệu chỉnh mẫu nhỏ', 'Chưa đọc bài gốc; qua nguồn thứ cấp'), 'diebold': ('DM so dự báo, không so mô hình', 'Các đoạn liên quan'), 'kunsch': ('Bootstrap theo khối', 'Tóm tắt'), 'holm': ('Hiệu chỉnh khi kiểm nhiều giả thuyết', 'Tóm tắt'), 'mcs': ('Tập mô hình tin cậy', 'Tóm tắt')}
assert set(RD) == set(R), set(R) ^ set(RD)
def where(v): m = re.search(r'doi: (\S+?)\.?$', v); a = re.search(r'arXiv:([\d.]+\d)', v); return 'DOI, Crossref' if m else ('arXiv' if a else 'Trang nhà xuất bản hoặc hội nghị')
T(['Số', 'Tài liệu', 'Tìm thấy ở', 'Ý được trích', 'Mức đã đọc'], [[str(i + 1), R[k], where(R[k]), *RD[k]] for i, k in enumerate(order)], [1, 11.4, 3.2, 6, 4.4], 9)

d.add_heading('5. Đối chiếu từng con số với file nguồn', 1)
P('“Giá trị nguồn” là số trước khi làm tròn. Bảng do `verify_numbers.py` tạo sau lần sửa theo góp ý; bản để lọc trong Excel là `doi_chieu_so_lieu.csv`. Đường dẫn tính từ thư mục gốc của dự án.'.replace('`', ''))
P('Dòng có đuôi .npz hoặc file dữ liệu thô là số được tính lại từ lần chạy hoặc từ dữ liệu, không phải chép từ báo cáo. Ví dụ minh họa bằng số ở mục 1.2 và 3.3.1 không có file nguồn; chúng được tính tay.')
T(['Vị trí', 'Đại lượng', 'Trong luận văn', 'Giá trị nguồn', 'File nguồn', 'Kết quả'], [[('Mục ' + r[0] if r[0][0].isdigit() else r[0]), r[1].replace('NH~3~', 'NH₃').replace('$\\tanh$', 'tanh').replace('$', ''), r[2], r[3], r[4].replace('\\', '/'), r[5]] for r in rows], [2.4, 9.2, 2.9, 2.9, 7, 1.7], 8.5)
f = s.footer.paragraphs[0]; f.alignment = 1
for k, v in (('begin', 0), ('i', ' PAGE '), ('end', 0)):
    r = f.add_run(); e = OxmlElement('w:instrText' if k == 'i' else 'w:fldChar'); r._r.append(e)
    if k == 'i': e.text = v
    else: e.set(qn('w:fldCharType'), k)
d.core_properties.title = 'Kiểm chứng số liệu và tài liệu tham khảo'; d.core_properties.author = 'Nguyễn Phú Tài'
d.save('KiemChung_SoLieu_TaiLieu.docx'); print(len(rows), ok)
