# LLM review assertion trong unit test: dữ liệu và mã thực nghiệm

Repo này chứa dữ liệu và mã thực nghiệm của bài báo *How Well Do LLMs Review Unit-Test Assertions? Evaluating ChatGPT and Gemini on Seeded Specificity and Completeness Faults* (Nhóm 8, SE113.R11, UIT).

Thực nghiệm lấy 25 test JUnit 5/Mockito của hệ thống quản lý kho Smart Warehouse, cố ý làm yếu hoặc xóa assertion ở 18 test, rồi cho ChatGPT và Gemini review bằng prompt zero-shot (P1) và few-shot (P2). Tổng cộng có 100 lượt review.

## Phần nào là bản gốc, phần nào là dựng lại

Thư mục thực nghiệm ban đầu (chạy ngày 12/12/2026) đã bị xóa nhầm. Repo được phục hồi ngày 27/12/2026.

| Thành phần | Tình trạng |
|---|---|
| `results/raw/`: 100 kết quả ChatGPT, Gemini trả về | Bản gốc |
| `prompts/`: prompt P1, P2 | Bản gốc |
| `results/original-analysis/`: đáp án S/C, bảng nhãn 100 lượt, script tính số liệu và 3 bảng kết quả | Bản gốc. Riêng `log_partial.csv` chỉ ghi 28 lượt đầu |
| `backend/src/main/`: mã nguồn hệ thống | Mã của đồ án, đã gỡ các lỗi cài cho bài Lab 4 như bài báo mô tả |
| `dataset/tests-original/`: test trước khi sửa | Mã của đồ án |
| `dataset/labels.csv` | Dựng lại theo Bảng II và III của bài báo; cặp nhãn S/C đã đối chiếu, trùng đáp án gốc 25/25 |
| `dataset/tests-edited/`, `edits.json` | Dựng lại theo Bảng III của bài báo |
| `dataset/input-packages/`: 25 gói đầu vào | Dựng lại, **không trùng từng ký tự** với file đã gửi cho AI. Phần ghi chú mapping viết tay không khôi phục được nên bỏ trống |
| `backend/build.gradle.kts` (phần PITest), `scripts/` (01 đến 06) | Viết lại theo mô tả trong bài báo |
| `results/pitest/`, `pitest_validation.csv`, `parsed_labels.csv`, `metrics.md` | Kết quả chạy lại ngày 27/12/2026 |

Căn cứ để tin bản dựng lại:

- **Số dòng:** khoảng dòng mà ChatGPT và Gemini trích dẫn khớp chính xác với file dựng lại ở cả 25/25 test (`scripts/05_check_line_ranges.py`).
- **PITest:** sinh đúng 808 mutant. Số mutant bị diệt trước và sau khi sửa khớp Bảng III ở 18/18 test có sửa; 7 test không sửa giữ nguyên tập mutant.
- **Nhãn:** đáp án S/C trùng 25/25 và nhãn tách từ 100 lượt review trùng 100/100 với bảng gốc; chạy lại script gốc ra đúng 3 bảng gốc (`scripts/06_check_against_original.py`).
- **Số liệu:** các bảng X đến XX tính lại từ kết quả gốc đều khớp bài báo.

## Cách chạy review ngày 12/12/2026

Mỗi lượt là một cuộc trò chuyện tạm thời mới, gửi một file `.txt` gồm prompt và gói đầu vào của một test, kèm câu lệnh cố định:

> The attached file contains the complete review instructions followed by one input package. Follow all instructions in the file exactly and return only the required output sections A–F.

- **ChatGPT:** chatgpt.com, gói Go, bật Think, tắt cá nhân hóa. Giao diện không hiện tên phiên bản mô hình.
- **Gemini:** gemini.google.com, chế độ "Trợ giúp hằng ngày – 4 Hydrogen", cấp độ tư duy Cao.

25 test được chọn sau một vòng thử: 50 chỗ sửa ứng viên (mỗi test một chỗ S, một chỗ C) chạy qua PITest, 28 chỗ thật sự làm test yếu đi. Cặp nhãn của từng test được phân dựa trên kết quả này, trước khi chạy ChatGPT và Gemini. Dữ liệu của vòng thử không còn.

## Cấu trúc

```
backend/                  Mã Spring Boot và cấu hình PITest
dataset/tests-original/   2 lớp test gốc (100 test)
dataset/tests-edited/     2 lớp test sau khi áp 22 chỗ sửa
dataset/edits.json        Từng chỗ sửa: S = làm yếu assertion, C = xóa assertion
dataset/labels.csv        Nhãn chuẩn và mapping yêu cầu của T01–T25
dataset/requirements.json Trích đoạn SRS và Test Specification
dataset/input-packages/   25 gói đầu vào (dựng lại)
prompts/                  Prompt P1, P2
results/raw/              100 kết quả gốc
results/original-analysis/ Đáp án, bảng nhãn và số liệu gốc
results/                  Nhãn đã tách, kiểm chứng PITest, bảng số liệu
scripts/                  Các bước xử lý, đánh số theo thứ tự
```

Nhãn: `0` là không thấy vấn đề, `1` là có vấn đề, `U` là không đủ thông tin để kết luận.

## Chạy lại

Cần JDK 23 và Python 3.10 trở lên (chỉ dùng thư viện chuẩn). Không cần MySQL.

```bash
python scripts/01_apply_edits.py          # tạo tests-edited từ tests-original

cd backend                                # Windows: dùng gradlew.bat thay cho ./gradlew
./gradlew test pitest -Pdataset=original
./gradlew test pitest -Pdataset=edited
cd ..

python scripts/02_compare_pitest.py       # kiểm chứng nhãn (Bảng III)
python scripts/03_analyze_reviews.py      # tính lại Bảng X–XX
python scripts/04_build_input_packages.py # tạo lại gói đầu vào
python scripts/05_check_line_ranges.py    # đối chiếu số dòng AI đã trích
python scripts/06_check_against_original.py # đối chiếu với nhãn và số liệu gốc
```

Có thể bỏ qua bước Gradle: khi chưa có báo cáo mới, `02_compare_pitest.py` đọc báo cáo lưu trong `results/pitest/`.
