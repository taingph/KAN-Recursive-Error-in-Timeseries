"""Ghép các chương Markdown -> LuanVan.docx (công thức Word gốc). Chạy trong docs/thesis:
uv run --no-project --with pypandoc_binary --with python-docx python build.py"""
import re, copy, pypandoc
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL, WD_BREAK
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from refs import R
OUT = 'LuanVan_NguyenPhuTai.docx'
rd = lambda f: open(f, encoding='utf-8').read().strip() + '\n\n'
sty = lambda s, t: f'::: {{custom-style="{s}"}}\n{t}\n:::\n\n'
order = []


def cite(m):
    o = []
    for k in re.findall(r'@(\w+)', m[0]):
        assert k in R, k
        if k not in order: order.append(k)
        o.append(order.index(k) + 1)
    return ', '.join(f'\\[{n}\\]' for n in sorted(o))


body = ''.join(rd(f) for f in ['01_mo_dau.md', '02_tong_quan.md', '03_phuong_phap.md', '04_thuc_nghiem.md', '05_thao_luan.md', '06_ket_luan.md'])
body = re.sub(r'\[@\w+(?:;\s*@\w+)*\]', cite, body)
assert set(order) == set(R), set(R) ^ set(order)
refs = '# Tài liệu tham khảo\n\n' + ''.join(sty('ThamKhao', f'\\[{i+1}\\]\t' + R[k]) for i, k in enumerate(order))
cover = ''.join(sty(s, t) for s, t in [
    ('Bia1', 'ĐẠI HỌC QUỐC GIA THÀNH PHỐ HỒ CHÍ MINH'), ('BiaDam', 'TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN'), ('BiaDam', 'KHOA KHOA HỌC MÁY TÍNH'),
    ('BiaTen', 'NGUYỄN PHÚ TÀI'), ('Bia1', 'Mã học viên: 250101103'), ('BiaLoai', 'LUẬN VĂN BÁO CÁO ĐỀ TÀI'),
    ('BiaTua', 'PHÂN RÃ VÀ GIẢM SAI SỐ TÍCH LŨY CỦA MẠNG KOLMOGOROV–ARNOLD TRONG DỰ BÁO ĐỆ QUY NHIỀU BƯỚC CHUỖI THỜI GIAN ĐA BIẾN: THỰC NGHIỆM TRÊN DỮ LIỆU CHẤT LƯỢNG NƯỚC THÔ SÔNG SÀI GÒN'),
    ('BiaNganh', 'NGÀNH KHOA HỌC MÁY TÍNH'), ('BiaDam', 'GIẢNG VIÊN HƯỚNG DẪN'), ('BiaDam', 'TS. DƯƠNG VIỆT HẰNG'), ('BiaNam', 'THÀNH PHỐ HỒ CHÍ MINH – NĂM 2026')])
toc = sty('TieuDePhu', 'Mục lục') + 'TOCMAIN\n\n' + sty('TieuDePhu', 'Danh mục bảng') + 'TOCBANG\n\n' + sty('TieuDePhu', 'Danh mục hình') + 'TOCHINH\n\n'
md = cover + rd('00_phan_dau.md') + toc + rd('00_danh_muc.md') + rd('00_tom_tat.md') + body + refs
md = re.sub(r'(?<=\d) (?=\d{3}(?!\d))', '\u00a0', md)  # khoảng trắng không ngắt giữa nhóm nghìn
md = re.sub(r'(?<![=\w])"([^"\n]+)"(?!\})', '“\\1”', md)
pypandoc.convert_text(md, 'docx', format='markdown+pipe_tables-implicit_figures-smart', outputfile=OUT, extra_args=['--resource-path=.'])

d = Document(OUT); B = d.element.body; W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
M = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'
def el(p, tag, **k):
    e = OxmlElement('w:' + tag); [e.set(qn('w:' + a), str(v)) for a, v in k.items()]; p.append(e); return e
def sid(p):
    s = p.find(f'{qn("w:pPr")}/{qn("w:pStyle")}'); return s.get(qn('w:val')) if s is not None else ''
name = {s.element.get(qn('w:styleId')): s.name for s in d.styles}
S = d.styles
for s in S:
    if s.type in (1, 2):
        rf = s.element.get_or_add_rPr().get_or_add_rFonts(); [rf.attrib.pop(a) for a in list(rf.attrib) if 'Theme' in a]
        for a in ('ascii', 'hAnsi', 'cs', 'eastAsia'): rf.set(qn('w:' + a), 'Times New Roman')
        s.font.color.rgb = RGBColor(0, 0, 0)
rp = S['Normal'].element.get_or_add_rPr(); [rp.remove(x) for x in rp.findall(qn('w:lang'))]; el(rp, 'lang', val='vi-VN')


def st(n, size=13, bold=None, italic=None, al=None, before=0, after=6, ls=1.5, first=None, left=None, keep=None, base=None):
    s = S[n] if n in [x.name for x in S] else S.add_style(n, WD_STYLE_TYPE.PARAGRAPH); f, p = s.font, s.paragraph_format
    f.size = Pt(size); f.bold = bold; f.italic = italic; p.space_before, p.space_after, p.line_spacing = Pt(before), Pt(after), ls
    if al is not None: p.alignment = al
    if first is not None: p.first_line_indent = Cm(first)
    if left is not None: p.left_indent = Cm(left)
    if keep is not None: p.keep_with_next = keep
    p.widow_control = True; return s


J, C, L, Rr = AL.JUSTIFY, AL.CENTER, AL.LEFT, AL.RIGHT
st('Normal'); st('Body Text', al=J, first=1); st('First Paragraph', al=J, first=1); st('Compact', al=J, after=3)
st('Heading 1', 16, True, al=C, before=0, after=14, ls=1.2, keep=True).paragraph_format.page_break_before = True
st('Heading 2', 14, True, al=L, before=12, after=6, ls=1.2, keep=True); st('Heading 3', 13, True, True, L, 8, 4, 1.2, keep=True)
st('TieuDePhu', 15, True, al=C, after=12, ls=1.2, first=0, keep=True).paragraph_format.page_break_before = True
st('Bang', 12, True, al=C, before=8, after=4, ls=1.15, first=0, keep=True); st('Hinh', 12, False, True, C, 2, 10, 1.15, first=0)
st('ThamKhao', 12, al=J, after=5, ls=1.15, first=-1, left=1); st('ChuKy', 13, al=Rr, first=0); st('TieuDeAnh', 13, True, al=C, ls=1.2, after=10, first=0)
for n, z, b, bf, af in [('Bia1', 13, None, 0, 4), ('BiaDam', 14, True, 0, 4), ('BiaTen', 14, True, 70, 4), ('BiaLoai', 18, True, 70, 24), ('BiaTua', 16, True, 0, 30), ('BiaNganh', 14, True, 20, 40), ('BiaNam', 13, True, 95, 0)]:
    st(n, z, b, al=C, before=bf, after=af, ls=1.25, first=0)
for i, k in ((1, 0), (2, .6), (3, 1.2)): st(f'toc {i}', 13, i == 1, al=L, after=3, ls=1.15, left=k, first=0)
st('table of figures', 13, al=L, after=4, ls=1.15, first=0)

# --- công thức: gom các dòng display + số thứ tự vào bảng 2 cột không viền
WT = 8788  # 21 - 3,5 - 2 = 15,5 cm
for p in [x for x in B.iter(qn('w:p')) if name.get(sid(x)) == 'SoCT']:
    num = ''.join(t.text for t in p.iter(qn('w:t'))); eqs = []; q = p.getprevious()
    while q is not None and q.tag == qn('w:p') and q.find(M + 'oMathPara') is not None: eqs.insert(0, q); q = q.getprevious()
    assert eqs, num
    t = d.add_table(1, 2); T = t._tbl; p.addprevious(T); t.autofit = False
    for g, w in zip(T.tblGrid.findall(qn('w:gridCol')), (WT - 900, 900)): g.set(qn('w:w'), str(w))
    c1, c2 = t.rows[0].cells; c1.width, c2.width = (WT - 900) * 635, 900 * 635
    T.set('eq', '1'); pr = T.tblPr
    for x in pr.findall(qn('w:tblStyle')) + pr.findall(qn('w:tblBorders')): pr.remove(x)
    b = OxmlElement('w:tblBorders'); [el(b, x, val='nil') for x in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV')]; pr.find(qn('w:tblLayout')).addprevious(b)
    nxt = p.getnext()
    if nxt is not None and nxt.tag == qn('w:p') and ''.join(y.text or '' for y in nxt.iter(qn('w:t'))).strip()[:1].islower():
        from docx.text.paragraph import Paragraph; Paragraph(nxt, d).paragraph_format.first_line_indent = Cm(0)
    for e in eqs: c1._tc.append(e); [e.remove(x) for x in e.findall(qn('w:pPr'))]
    c1._tc.remove(c1._tc.findall(qn('w:p'))[0]); c2.paragraphs[0].add_run(num); c2.paragraphs[0].alignment = Rr
    [pr.remove(x) for x in pr.findall(qn('w:tblLook'))]; el(pr, 'tblLook', val='0000', firstRow=0, lastRow=0, firstColumn=0, lastColumn=0, noHBand=1, noVBand=1)  # kiểu bảng mặc định kẻ viền dưới hàng đầu
    for c in (c1, c2):
        c.vertical_alignment = 1
        for x in c.paragraphs: x.paragraph_format.first_line_indent = Cm(0); x.paragraph_format.space_before = x.paragraph_format.space_after = Pt(4); x.paragraph_format.line_spacing = 1.1
    p.getparent().remove(p)

# --- bảng số liệu
txt = lambda c: ''.join(x.text or '' for x in c._tc.iter() if x.tag in (qn('w:t'), M + 't'))
for tb in d.tables:
    T = tb._tbl
    if T.get('eq'): del T.attrib['eq']; continue
    rows = [[txt(c) for c in r.cells] for r in tb.rows]; n = len(rows[0]); z = 10.5 if n >= 7 else 11
    lo = [max(max((len(w) for w in re.split(r'[\s]+', r[j])), default=1) for r in rows) * (112 if n >= 7 else 122) + 190 for j in range(n)]
    if n >= 7: lo = [min(x, 1500) for x in lo]
    want = [min(max(len(r[j]) for r in rows), 90) for j in range(n)]
    if rows[0][0] == 'Ký hiệu': w = [1500, 4688, 2600]
    elif rows[0][0] == 'Tên gọi': w = [1900, 4688, 2200]
    elif rows[0][0] == 'Đối chứng' and n == 4: w = [1900, 2900, 1200, 2788]
    else: rest = max(WT - sum(lo), 0); w = [a + rest * b / sum(want) for a, b in zip(lo, want)]; k = WT / sum(w); w = [int(x * k) for x in w]
    pr = T.tblPr; [pr.remove(x) for t in ('tblW', 'tblLayout', 'tblBorders', 'jc') for x in pr.findall(qn('w:' + t))]; tb.autofit = False
    lay = pr.find(qn('w:tblLayout')); tw = OxmlElement('w:tblW'); tw.set(qn('w:w'), str(sum(w))); tw.set(qn('w:type'), 'dxa'); lay.addprevious(tw)
    jc = OxmlElement('w:jc'); jc.set(qn('w:val'), 'center'); tw.addnext(jc)
    b = OxmlElement('w:tblBorders'); [el(b, s, val='single', sz=4, space=0, color='808080') for s in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV')]; lay.addprevious(b)
    for g, x in zip(T.tblGrid.findall(qn('w:gridCol')), w): g.set(qn('w:w'), str(x))
    long = len(rows) > 24
    for i, r in enumerate(tb.rows):
        tp = r._tr.get_or_add_trPr(); tp.insert(0, OxmlElement('w:cantSplit')) if tp.find(qn('w:cantSplit')) is None else None
        group = n > 2 and i > 0 and rows[i][0] and not any(rows[i][1:])
        for j, (c, x) in enumerate(zip(r.cells, w)):
            c.width = x * 635; c.vertical_alignment = 1
            if i == 0 or group: el(c._tc.get_or_add_tcPr(), 'shd', val='clear', color='auto', fill='E7E6E6' if i == 0 else 'F5F5F5')
            for p in c.paragraphs:
                f = p.paragraph_format; f.first_line_indent = Cm(0); f.space_before = f.space_after = Pt(2); f.line_spacing = 1.0; f.keep_with_next = (not long and i < len(rows) - 1) or None
                if p.alignment is None: p.alignment = L
                if p._p.find(M + 'oMath') is not None and not p.runs: p.add_run('\u200b')  # tránh Word căn giữa công thức đứng một mình
                if i == 0: p.alignment = C
                for q in p.runs: q.font.size = Pt(z); q.font.bold = True if i == 0 else q.font.bold
                for m in p._p.iter(M + 'r'):  # cỡ chữ công thức trong bảng
                    rr = m.find(qn('w:rPr'))
                    if rr is None: rr = OxmlElement('w:rPr'); m.insert(1 if m.find(M + 'rPr') is not None else 0, rr)
                    if rr.find(qn('w:sz')) is None: el(rr, 'sz', val=int(z * 2))
    nx = T.getnext()
    if nx is not None and nx.tag == qn('w:p'):
        e = OxmlElement('w:p'); pp = el(e, 'pPr'); el(pp, 'spacing', before=0, after=0, line=160, lineRule='exact'); T.addnext(e)

# --- hình
PS = d.paragraphs
for a, p in enumerate(PS):
    if p._p.findall('.//' + qn('w:drawing')):
        p.alignment = C; f = p.paragraph_format; f.first_line_indent = Cm(0); f.keep_with_next = True; f.line_spacing = 1.0; f.space_before = Pt(8)
        cap = PS[a + 1].text; assert cap.startswith('Hình'), cap
        for x in p._p.iter('{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}docPr'): x.set('descr', cap)


# --- mục lục
def field(p, code):
    [p._p.remove(r._r) for r in list(p.runs)]; p.paragraph_format.first_line_indent = Cm(0)
    for k, v in (('begin', 0), ('i', code), ('separate', 0), ('t', 'Bấm chuột phải, chọn Update Field để cập nhật'), ('end', 0)):
        r = p.add_run(v if k == 't' else '')
        if k == 'i': x = el(r._r, 'instrText'); x.text = v; x.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        elif k != 't': el(r._r, 'fldChar', fldCharType=k)
SEP = __import__('winreg').QueryValueEx(__import__('winreg').OpenKey(__import__('winreg').HKEY_CURRENT_USER, r'Control Panel\International'), 'sList')[0]
for p in d.paragraphs:
    if p.text in ('TOCMAIN', 'TOCBANG', 'TOCHINH'): field(p, {'TOCMAIN': ' TOC \\o "1-3" \\h \\z \\u ', 'TOCBANG': f' TOC \\h \\z \\t "Bang{SEP}1" ', 'TOCHINH': f' TOC \\h \\z \\t "Hinh{SEP}1" '}[p.text])

for p in d.paragraphs:
    if p.style.name == 'ThamKhao':  # số thứ tự rồi tab, thụt treo
        r = p.runs[0]; m = re.match(r'(\[\d+\])\s+(.*)', r.text, re.S); r.text = m[1] + '\t' + m[2]

# --- phần (section): bìa không số; phần đầu i, ii; nội dung 1, 2
sec = B.find(qn('w:sectPr'))
def setup(s, fmt=None, start=None, border=False):
    for x in list(s): s.remove(x) if x.tag in [qn('w:' + t) for t in ('pgSz', 'pgMar', 'pgNumType', 'pgBorders', 'type')] else None
    el(s, 'type', val='nextPage'); el(s, 'pgSz', w=11906, h=16838); el(s, 'pgMar', top=1701, right=1134, bottom=1701, left=1984, header=720, footer=720, gutter=0)
    if border: b = el(s, 'pgBorders', offsetFrom='text'); [el(b, x, val='double', sz=6, space=10, color='000000') for x in ('top', 'left', 'bottom', 'right')]
    if fmt: el(s, 'pgNumType', fmt=fmt, start=start)
ps = [x for x in B if x.tag == qn('w:p')]; first = lambda n, t: next(x for x in ps if name.get(sid(x)) == n and ''.join(y.text or '' for y in x.iter(qn('w:t'))).startswith(t))
def endsec(before, **k):
    p = OxmlElement('w:p'); pp = el(p, 'pPr'); el(pp, 'spacing', before=0, after=0, line=20, lineRule='exact'); s = el(pp, 'sectPr'); setup(s, **k); before.addprevious(p)
def nobreak(x): el(x.find(qn('w:pPr')), 'pageBreakBefore', val=0); pp = x.find(qn('w:pPr')); b = pp[-1]; pp.remove(b); pp.insert(1, b)
a, b = first('TieuDePhu', 'Lời cam đoan'), first('heading 1' if 'heading 1' in name.values() else 'Heading 1', 'Chương 1')
endsec(a, border=True); endsec(b, fmt='lowerRoman', start=1); setup(sec, fmt='decimal', start=1); nobreak(a); nobreak(b)
d.save(OUT); d = Document(OUT)
for i, s in enumerate(d.sections):
    s.footer.is_linked_to_previous = False; p = s.footer.paragraphs[0]; p.alignment = C; p.paragraph_format.first_line_indent = Cm(0)
    if i:
        for k, v in (('begin', 0), ('i', ' PAGE '), ('end', 0)):
            r = p.add_run()
            if k == 'i': x = el(r._r, 'instrText'); x.text = v
            else: el(r._r, 'fldChar', fldCharType=k)
cp = d.core_properties; cp.title = 'Phân rã và giảm sai số tích lũy của mạng Kolmogorov–Arnold trong dự báo đệ quy nhiều bước chuỗi thời gian đa biến'; cp.author = 'Nguyễn Phú Tài'; cp.language = 'vi-VN'
d.save(OUT); print('ok', len(order), 'refs', len(d.tables), 'tables')
