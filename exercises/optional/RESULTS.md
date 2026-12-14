# Số liệu thử nghiệm tùy chọn

## Thứ tự prefix trên llama.cpp

[Số liệu từng request](llama_results.csv) được tạo bằng [llama_exp.py](llama_exp.py) với `llama-server` b13070, Qwen3-1.7B Q4_K_M, CPU 8 luồng, 1 slot và `cache_prompt=true`. Mỗi layout chạy 10 request có cùng dãy mã đơn; prompt dài khoảng 1,800 token. `reused` là số token prompt được dùng lại. Một request được tính là hit khi dùng lại trên 90% prompt.

| Layout | Hit | Token dùng lại ở hit thường | Trung vị thời gian request 2–10 |
|---|---:|---:|---:|
| Prefix ổn định trước | 9/10 | 1,775/1,797 | 365 ms |
| Order ID trước | 2/10 | 1,797/1,798 ở hai mã lặp | 7,142 ms |

`wall_ms` đo từ lúc gửi request đến khi nhận xong một token (`n_predict=1`), nên chỉ xấp xỉ TTFT. Request thứ hai của layout ổn định mất 2,408 ms dù dùng lại 99% prompt. Lần chạy trước cũng có một request chậm tương tự; [script chẩn đoán](llama_diag.py) chưa xác định được nguyên nhân. Các số thời gian chỉ mô tả máy thử nghiệm này.

Chạy lại từ thư mục `exercises/`:

```bash
python optional/llama_exp.py <duong-dan-llama-server> <duong-dan-model.gguf>
```

## Bẫy semantic cache

[CSV từng cặp](embedding_results.csv) lưu **32 dòng**: 16 cặp với embedding offline và 16 cặp với `gemini-embedding-001`, gồm nhãn `same_answer`, điểm cosine và kết quả entity guard. [ex05_real.py](ex05_real.py) tạo lại CSV offline bằng `--offline-only`; khi có kết nối Gemini và `GEMINI_API_KEY`, chạy không có cờ để ghi cả hai loại điểm. Số liệu Gemini đã được chạy lại và đối chiếu với `ANSWERS.md`; tập 16 cặp vẫn chỉ là minh họa, không đủ để khẳng định ngưỡng an toàn trên dữ liệu thật.

```bash
python optional/ex05_real.py --offline-only
python optional/ex05_real.py  # cần GEMINI_API_KEY và kết nối API
```
