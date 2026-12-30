# Phân rã và giảm sai số tích lũy của mạng KAN trong dự báo đệ quy nhiều bước

Đồ án môn học CS2311. Học viên: Nguyễn Phú Tài, mã học viên 250101103.

Đồ án so sánh mạng Kolmogorov–Arnold (KAN) với Ridge, MLP, GRU, VAR khi dự báo đệ quy 30 ngày cho 13 chỉ tiêu nước thô sông Sài Gòn (2017–2022), đo xem sai số tích lũy qua kênh nào và kiểm tra tác dụng của phạt độ cong.

## Nội dung

| Thư mục | Nội dung |
|---|---|
| `report/` | Báo cáo: [Word](report/BaoCao_NguyenPhuTai.docx), [PDF](report/BaoCao_NguyenPhuTai.pdf) |
| `src/` | Mã nguồn: tiền xử lý, mô hình, huấn luyện |
| `analysis/` | Mã tạo bảng, kiểm định thống kê và hình từ kết quả huấn luyện |
| `results/` | Kết quả chạy |

### Mã nguồn

| File | Vai trò |
|---|---|
| `src/preprocess.py` | Làm sạch, điền thiếu nhân quả, chia 6 fold theo thời gian, chuẩn hóa |
| `src/kan_family.py` | Lớp KAN (B-spline, RBF, Chebyshev), phạt độ cong, MLP |
| `src/decompose.py` | Phân rã sai số đệ quy thành năm kênh |
| `src/forecast.py` | Dữ liệu theo fold, dự báo đệ quy và MIMO, Ridge, thước đo sai số |
| `src/training.py` | GRU, dropout cho KAN, vòng huấn luyện một mạng |
| `src/vtrain.py` | Huấn luyện nhiều mạng cùng lúc trên GPU |
| `src/experiment.py` | Chương trình chính: danh sách lần chạy, huấn luyện, đánh giá, lưu kết quả |

### Kết quả và vị trí trong báo cáo

| Trong báo cáo | File trong `results/main/` |
|---|---|
| Bảng 4.3, 4.4 | `report_final_mse.txt` |
| Bảng 4.5 | `decomp_table.csv`, `report_decomp.txt` |
| Bảng 4.6 | `report_final_mse.txt`, `report_final_rel.txt` |
| Bảng 4.7 | `runs.csv` (seed 0–4), `report_final_mse.txt` |
| Bảng 4.8 | `report_fold_seen.txt`, `report_fold_unseen.txt` |
| Mục 4.3, 4.5.1 (phép tính bổ sung) | `report_extra_tests.txt`, `table_var.csv` |
| Mục 4.5.3 (mức phi tuyến) | `report_linearity.txt` |
| Mục 4.6.2 (bỏ fold 2020H1) | `report_flag_no2020H1.txt` |
| Mục 5.4 (sai số theo đơn vị gốc) | `table_units.csv` |
| Các hình | `results/figures/` |

`runs.csv` ghi cấu hình và kết quả của từng lần chạy (1 672 lần); `run.log` là nhật ký chạy.

Ký hiệu trong các file kết quả: `rec` là dự báo đệ quy, `mimo` là dự báo cả 30 ngày cùng lúc; `KAN-bspline` là KAN gốc, `KAN+curv` là KAN có phạt độ cong, `KAN+l15` và `KAN+drop` là KAN với L1.5 và dropout; `sel` là siêu tham số được chọn trên validation; `abl = main` là thiết lập chính, các giá trị khác là ablation và phần chạy thêm.

## Chạy lại

Cần Python 3.13 và file dữ liệu đặt tại `data/raw/CLN_SG_V2.xlsx`. Dữ liệu không kèm theo bài nộp vì không được công bố.

```
pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cu130
```

Huấn luyện theo từng lô. Các lô phải chạy theo thứ tự 1, 2, 3, 4, 5, 6 vì lô 4 dùng siêu tham số chọn được từ lô 1 và 2. Nếu bị ngắt, chạy lại đúng lệnh đó để tiếp tục.

```
python src/experiment.py run --batch 1
```

Sau khi đủ sáu lô, tính độ nhạy rồi tạo lại bảng và hình:

```
python src/experiment.py sens
python analysis/run_all.py
```

Dự báo và trọng số của từng lần chạy (`results/main/jobs/`, khoảng 600 MB) không nằm trong bài nộp, nên muốn chạy `run_all.py` thì phải huấn luyện lại trước.
