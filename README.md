# LLM review assertion trong unit test: mã nguồn và dữ liệu thực nghiệm

Repo này chứa mã nguồn và dữ liệu của bài báo *How Well Do LLMs Review Unit-Test Assertions? Evaluating ChatGPT and Gemini on Seeded Specificity and Completeness Faults* (Nhóm 8, SE113.R11, UIT).

Thực nghiệm lấy 25 test JUnit 5/Mockito (T01–T25) của hệ thống quản lý kho Smart Warehouse, cố ý làm yếu hoặc xóa assertion ở 18 test, dùng PITest kiểm chứng, rồi cho ChatGPT và Gemini review bằng prompt zero-shot (P1) và few-shot (P2). Tổng cộng có 100 lượt review, chạy ngày 12/12/2026.

## Các bước và file tương ứng

| Bước | File |
|---|---|
| 1. Test gốc, trước khi sửa | `research/original_tests/` |
| 2. Chọn 25 test ứng viên | `research/candidates_25.csv` (mapping TS-ID ở đây là đề xuất ban đầu; bản dùng chính thức nằm trong gói đầu vào) |
| 3. Thử 50 chỗ sửa, mỗi test một chỗ S và một chỗ C. PITest xác nhận 28 chỗ làm test yếu đi | `research/variants/`, `research/answer_key_validated.csv` |
| 4. Phân cặp nhãn S/C cho 25 test và áp 22 chỗ sửa | `src/test/` (bản đã sửa), `research/dataset/dataset_answer_key.csv` (đáp án) |
| 5. Đóng gói đầu vào, không kèm đáp án | `research/inputs/`, `research/prompts/` |
| 6. Kết quả 100 lượt review | `research/outputs/` (`by-run/` là cùng nội dung, tách mỗi lượt một file) |
| 7. Tính số liệu | `research/analysis/` |

Báo cáo PITest gốc: `pitest-baseline/` (test gốc, bộ mutator STRONGER), `pitest-variants-ALL/` (test gốc cùng 50 chỗ sửa thử), `pitest-dataset-ALL/` (bộ 25 test chính thức). Hai báo cáo sau dùng bộ mutator ALL, 808 mutant.

Nhãn: `S` là Specificity (assertion đủ chặt), `C` là Completeness (kiểm tra đủ kết quả). `0` là không có vấn đề, `1` là có vấn đề, `U` là không đủ thông tin để kết luận.

## Nhãn độc lập (GT2): chưa thực hiện

Đáp án trong repo (GT1) chỉ cho biết test **có bị cài lỗi hay không**. Nó không cho biết test đã thật sự đủ so với yêu cầu, ví dụ T03, T05, T06 vốn thiếu kiểm tra từ bản gốc. Muốn biết điều đó cần bộ nhãn thứ hai (GT2), do ít nhất hai người độc lập gán theo SRS và Test Specification.

Nhóm **chưa làm được GT2** vì trong thời gian môn học không tìm được người ngoài nhóm có thể gán nhãn. Nhóm không tự gán, vì đã biết chỗ cài lỗi và kết quả của ChatGPT, Gemini nên nhãn sẽ không còn độc lập. Vì vậy các chỉ số Completeness chỉ là độ chính xác so với lỗi đã cài. Hạn chế này được nêu trong Section VI-A của bài báo.

Tài liệu đã chuẩn bị nằm trong `research/gt2/`, **các phiếu còn trống**: hướng dẫn và phiếu cho hai người gán nhãn, 25 gói đọc đã đổi mã, file tổng hợp có đáp án (không đưa cho người gán nhãn).

## Phân tích bổ sung (29/12/2026)

Thư mục `research/analysis_extra/`, làm sau khi đã có kết quả, dùng lại dữ liệu ngày 12/12/2026. Chạy ở thư mục gốc của repo, `baseline.py` cần `pip install javalang`:

```bash
python research/analysis_extra/factorial.py research
python research/analysis_extra/ci.py research
python research/analysis_extra/baseline.py research src/test/java/com/lekhoi/smart_warehouse/service
python research/analysis_extra/evidence.py research
```

| File | Nội dung |
|---|---|
| `factorial.py` | Tác động riêng của lỗi S và lỗi C ở 4 test có nhãn (1,1) |
| `ci.py` | Khoảng tin cậy 95% |
| `baseline.py` | Bộ kiểm tra assertion theo luật, không dùng LLM |
| `evidence.py` | Đối chiếu dòng code mà LLM trích dẫn |
| `completeness_evidence.csv` | Kết quả đọc 38 lượt phát hiện đúng lỗi C: có nêu đúng phần bị xóa không |

## Cách chọn nhãn

Mô tả này khớp với Section III-C của bài báo. Cả hai bước đều xong trước khi chạy ChatGPT và Gemini.

1. **Thử 50 chỗ sửa** (mỗi test một chỗ S, một chỗ C) bằng PITest. 28 chỗ được xác nhận là làm test yếu đi (14 S, 14 C), 22 chỗ bị loại.
2. **Phân cặp nhãn**, chỉ dùng chỗ sửa đã được xác nhận cho nhãn 1:
   - (1,1): T02, T19, T22, T25.
   - (1,0): T03, T04, T06, T08, T12, T14, T16. Ở T03, hai chỗ sửa nằm trên cùng một câu lệnh nên chỉ dùng chỗ S.
   - (0,1): T01, T09, T10, T15, T18, T21, T24.
   - (0,0), giữ nguyên để đối chứng: T05, T07, T11, T13, T17, T20, T23. T11 và T17 không có chỗ sửa nào được xác nhận. Năm test còn lại có một chỗ được xác nhận nhưng nhóm chủ động không áp, để cân bằng số lượng giữa các nhóm.

Nhóm tự chọn cách phân này, không chọn ngẫu nhiên. Đây là một nguồn selection bias, đã nêu trong Section VI của bài báo.

## Cách chạy review

Mỗi lượt là một cuộc trò chuyện tạm thời mới, gửi một file `.txt` gồm prompt và gói đầu vào của một test, kèm câu lệnh cố định:

> The attached file contains the complete review instructions followed by one input package. Follow all instructions in the file exactly and return only the required output sections A–F.

- **ChatGPT:** chatgpt.com, gói Go, bật Think, tắt cá nhân hóa. Giao diện không hiện tên phiên bản mô hình.
- **Gemini:** gemini.google.com, chế độ "Trợ giúp hằng ngày – 4 Hydrogen", cấp độ tư duy Cao.

## Chạy lại

Cần JDK 23 (đặt `JAVA_HOME` trỏ tới JDK 23) và Python 3. Không cần MySQL.

Kiểm tra nhãn từ báo cáo PITest có sẵn (chạy ở thư mục gốc của repo):

```bash
python research/scripts/validate_dataset.py research/pitest-variants-ALL/mutations.xml research/pitest-dataset-ALL/mutations.xml research/dataset/dataset_answer_key.json check.json
```

Chạy lại test và PITest cho bộ test đã sửa, báo cáo nằm ở `build/reports/pitest/`:

```bash
./gradlew test pitest        # Windows: gradlew.bat test pitest
```

Muốn chạy với test gốc, chép 2 file trong `research/original_tests/` đè lên `src/test/java/com/lekhoi/smart_warehouse/service/`.

Tính lại số liệu, kết quả ghi vào `research/analysis/`:

```bash
cd research
cp outputs/labels_vs_answer_key.csv .     # Windows: copy outputs\labels_vs_answer_key.csv .
python analysis/metrics.py
```

## Nguồn gốc dữ liệu

Bản đầu tiên của repo (27/12/2026) có một số file dựng lại, vì lúc đó nhóm bị mất thư mục làm việc: gói đầu vào, test đã sửa, script và cấu hình PITest. Sau đó nhóm tìm lại được thư mục gốc và thay các file dựng lại bằng file gốc. Số liệu trong bài báo được tính từ dữ liệu gốc ngày 12/12/2026, không dùng file dựng lại.

Những phần vẫn không có trong repo:

- 50 file đã tải lên (prompt ghép với gói đầu vào) không được lưu riêng, nhưng hai phần tạo nên chúng đều có ở đây;
- kết quả các lượt chạy thử với cấu hình mặc định, đã loại bỏ;
- phiên bản chính xác của ChatGPT và Gemini, vì giao diện web không hiển thị.

## Khác gì so với thư mục làm việc ban đầu

Mã nguồn, test, script, gói đầu vào và kết quả là file gốc ngày 12/12/2026. Khi đưa lên repo, nhóm chỉ:

- bỏ file cấu hình chứa mật khẩu (`application-local.properties`), thay bằng file mẫu `.example`;
- bỏ các test không thuộc hai lớp dùng trong thực nghiệm, prompt của lần thử trước, tài liệu các bài lab và file build;
- thêm README này và thư mục `outputs/by-run/`.

Mã trong `src/main/` đã được gỡ các lỗi cài cho bài Lab 4, như bài báo mô tả. Ngày 27/12/2026, nhóm chạy lại test và PITest trên cả bản gốc lẫn bản đã sửa: kết quả trùng với đáp án đã lưu ở 25/25 test.
