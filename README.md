# KAN cho dự báo đệ quy đa bước: chất lượng nước thô sông Sài Gòn (CS2311)

Thực nghiệm **đã đóng băng** (19/12/2026, 1 672 job). Giai đoạn hiện tại: viết luận văn.

## Đọc theo thứ tự
1. [docs/handover_writing.md](docs/handover_writing.md): kết luận đã chốt, điều không được viết, việc còn thiếu.
2. [docs/results_tables.md](docs/results_tables.md): số liệu chính thức.
3. `docs/phase1…phase6`: bối cảnh và lý do thiết kế. Đây là **nhật ký quyết định**; đầu mỗi file có ghi chú phần nào đã bị thay thế.

Khi các nguồn mâu thuẫn: `results/main` > `results_tables.md` > `handover_writing.md` > phase6 mục 8 > các tài liệu giai đoạn trước.

## Cấu trúc
| Đường dẫn | Nội dung |
|---|---|
| `src/` | Mã chính: tiền xử lý, họ KAN, phân rã, huấn luyện vmap, điều phối |
| `pilots/p6_*`, `run_main.ps1`, `progress6.ps1` | Phân tích và vận hành thực nghiệm chính |
| `pilots/p4_pilot.py`, `p5_pilot.py`, `phase3_evidence.py` | Pilot GĐ3–5. **`src/experiment.py` import trực tiếp p4, p5: không di chuyển, không sửa** |
| `pilots/` còn lại, `pilots/results/` | Pilot GĐ1–5 (bằng chứng thiết kế, không phải kết quả) |
| `results/main/` | Kết quả chính (xem bảng dưới) |
| `results/figures/` | Ba hình cho chương 5–7 |
| `archive/results/` | Smoke test và lần chạy hiệu chỉnh thời gian. **Số liệu không dùng** |
| `data/`, `literature/` | Không đưa vào git |

## Báo cáo trong `results/main`
| File | Dùng khi viết? |
|---|---|
| `report_final_{mse,rel}.txt` | Có: số cuối (đăng ký trước / độ nhạy) |
| `report_fold_{seen,unseen}.txt`, `report_decomp.txt`, `table_*.csv`, `decomp_*.csv` | Có |
| `report_flag_{clip,no2020H1,rel}.txt` | Chỉ cho bảng độ nhạy (chạy trước lô 6) |
| `report_b1…b4, b2_E, xL2`, `console_*`, `run.log` | Không: báo cáo giữa chừng và log |

## Tái tạo
`results/main/jobs/` và `sens/` (khoảng 600 MB) chỉ có trên máy, không nằm trong git; cần sao lưu riêng. Các lệnh ở đầu `docs/results_tables.md`, chạy qua `uv run` với các gói như trong `pilots/p6_final.ps1`. Chạy lại `p6_flags.ps1` sẽ ghi đè báo cáo cờ bằng số của 10 seed.

`code_hash` ghi trong kết quả được tính từ `src/*.py`, `p4_pilot.py`, `p5_pilot.py`; sửa các file này làm mất đối chiếu nguồn gốc.
