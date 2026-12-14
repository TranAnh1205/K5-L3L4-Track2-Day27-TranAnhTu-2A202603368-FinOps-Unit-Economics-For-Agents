# Bài làm Ngày 27 · FinOps

Họ tên: Trần Anh Tú
Mã sinh viên: 2A202603368

> Trả lời ngắn gọn, dẫn số liệu bạn chạy được. Câu hỏi đầy đủ nằm trong README của từng bài.

## Bài 1 · Unit economics

1. Mỗi call, Haiku tốn $0.0005 và Sonnet tốn $0.0100, nên Haiku rẻ hơn **20 lần**. Mỗi resolved ticket, Haiku tốn $0.6486 và Sonnet tốn $0.1652, nên Haiku đắt hơn **khoảng 3.9 lần**. Với B (Haiku): 100 ticket tốn 100 × (4 × $0.0005 + $0.002) = $0.40 cho model và tool, cộng 30 ticket phải escalate × $1.50 = $45. Tổng $45.40 chia 70 ticket resolved ra $0.6486. Term escalation sang người chiếm khoảng **99%** cost của B.
2. Gọi h là chi phí escalation mỗi ticket. Hoà khi (3.2 + 8h)/92 = (0.4 + 30h)/70, giải ra **h ≈ $0.085**. Escalation rẻ hơn mức này thì Haiku thắng. Với giả định $1.50 thì Sonnet thắng rõ.
3. "Requests served" và "per token" chỉ đo đầu vào, không đo kết quả. Model rẻ trông tiết kiệm trên dashboard, nhưng nếu giải quyết ít ticket hơn thì phần escalate, retry và làm lại mới là chi phí thật. Chỉ số đúng là cost trên một đơn vị giá trị giao được (một resolved ticket).

| Cấu hình trên 100 ticket | Phí model | Phí tool | Phí chuyển người | Tổng | Agent giải quyết | Cost/resolved |
|---|---:|---:|---:|---:|---:|---:|
| A · Sonnet | $3.00 | $0.20 | $12.00 | $15.20 | 92 | $0.1652 |
| B · Haiku | $0.20 | $0.20 | $45.00 | $45.40 | 70 | $0.6486 |

## Bài 2 · Visibility & attribution

1. Trong **mẫu 10 log prod ngày 01/12/2026**, acme đứng đầu phần đã gán tenant: $0.1320, chiếm 40.8% spend prod (lawfirm $0.1160, startup_x $0.0487). Nhóm `(untagged)` là $0.0270 (8.3%) và có thể đổi thứ hạng: nếu toàn bộ nhóm này thuộc lawfirm thì lawfirm lên $0.143 và vượt acme. Mẫu này chưa đủ để kết luận tenant nào tốn nhất **cả tháng**; cần đối soát khoản chưa gán và lấy đủ log trong tháng. [Báo cáo showback](showback.md).
2. Luật ở gateway: lấy `user_id` từ phiên xác thực hoặc service account, `feature` từ route và `model` từ model thực tế do router chọn; suy ra `tenant` từ API key hoặc `team_id` khi có nguồn tin cậy. Kiểm tra trước khi gọi provider, kể cả retry/fallback. Với prod, chỉ từ chối khi vẫn thiếu một trong ba tag bắt buộc sau bước bổ sung, để không phát sinh spend không truy vết được; request hợp lệ được tự điền tag nên không bị chặn nhầm. Tenant chưa rõ được ghi `tenant:unassigned` để đối soát riêng, không giả là một tenant đã biết. Ở dev thì cảnh báo.
3. Bắt đầu bằng **showback** vì còn 5.8% spend prod thiếu tag bắt buộc (và 8.3% không rõ tenant), tính tiền ngay có thể tính sai. Rủi ro: showback không có hậu quả tài chính nên tenant ít có động lực sửa tag, `untagged_share` có thể không giảm. Cần đặt mục tiêu và deadline để chuyển sang chargeback.

## Bài 3 · Routing & cascade theo Pareto

1. Gate 90% chọn **ngưỡng 0.6**: giải quyết 905/1,000 ticket, cost $1.8048437/905 = $0.001994 mỗi resolved ticket. Baseline 100% Sonnet giải quyết 983/1,000 ticket, cost $8.046994/983 = $0.008186 mỗi resolved ticket. Theo đúng chỉ số đề hỏi, mức tiết kiệm là `1 - (1.8048437/905)/(8.046994/983) = 75.64%` (khoảng **75.6%**). Script minh họa ở thư mục gốc in **77.57%** vì lấy `1 - 1.8048437/8.046994`, tức so **tổng phí model**, chưa chia cho số ticket giải quyết. Ngưỡng 0.6 nằm trên đường Pareto.
2. Với `human_cost_usd=1.5`, ngưỡng tối ưu **trong 11 cấu hình cascade** dịch lên **1.0** (chuyển hết lên Sonnet), cost $0.03454/resolved. Lý do: ticket sai giờ tốn $1.50, lớn hơn nhiều so với chênh lệch giá model, nên mỗi ticket thêm được giải quyết đúng đáng giá hơn phần tiền trả thêm cho Sonnet. Cost per resolved giảm khi tăng ngưỡng (0.6: $0.159, 0.8: $0.049, 0.9: $0.037, 1.0: $0.035). **Nếu được chọn cả phương án gọi thẳng Sonnet, baseline rẻ hơn mọi cấu hình cascade** ở $0.03413/resolved vì không phải trả lượt Haiku trước. [Bảng quét có tính phí người](pareto_human.csv).
3. Trong 11 ngưỡng đã quét và chưa tính phí người, chỉ ở ngưỡng **1.0** cascade đắt hơn gọi thẳng Sonnet trên mỗi resolved ticket: $0.00860 so với $0.00819. Khi đó cả 1,000 ticket đều trả Haiku rồi Sonnet, cùng giải quyết 983 ticket như Sonnet-only, nên phần phí Haiku làm cascade đắt hơn khoảng 5%. Mốc escalate khoảng **95%** chỉ là ước lượng điểm hòa vốn cho **tổng phí gọi model** khi phí Haiku bằng 1/20 phí Sonnet và chi phí ticket tương đương; nó không tự xác định điểm hòa vốn của **cost per resolved**, vì tỷ lệ giải quyết có thể khác nhau.
4. Cần kiểm trên **traffic thật**: confidence của Haiku có được hiệu chỉnh (calibrated) không, tỉ lệ ticket dễ/khó có giống 70/30 không, phân tích theo từng nhóm khách hàng/loại ticket và đo p95 latency/TTFT vì cascade thêm một lần gọi. Tỷ lệ giải quyết 90.5% chỉ cao hơn gate 90% **0.5 điểm phần trăm** trên tập giả lập 1,000 ticket; cần tập kiểm định độc lập, khoảng tin cậy đủ hẹp và canary/A/B trước khi ship, rồi theo dõi drift.

## Bài 4 · Prompt caching

1. Hit rate hoà vốn: **20.8%** với TTL 5 phút (0.25/1.20) và **51.3%** với TTL 1 giờ (1/1.95), cho Sonnet. Nên trả thêm cho TTL 1 giờ khi cùng một prefix được dùng lại sau 5 phút và số hit tăng đủ bù phí ghi. Với TTL 1 giờ phải đạt trên 51.3% mới rẻ hơn **không cache**; nếu TTL 5 phút đã đạt 80% hit thì TTL 1 giờ phải đạt **trên 87.7% hit** mới rẻ hơn TTL 5 phút trên cùng workload: `(2 - (0.8 × 0.05 + 0.2 × 1.25)) / (2 - 0.05) = 87.69%`.
2. Khoá cache là toàn bộ phần prefix tới breakpoint. Order ID thay đổi mỗi request và nằm ở đầu nên prefix khác nhau ngay từ segment đầu tiên, không có phần chung nào để cache. Mô phỏng cho thấy chỉ 2 hit / 8 miss (so với 9 hit / 1 miss khi để phần ổn định lên trước). Mỗi lần miss vẫn phải ghi cache với hệ số 1.25x (5m), nên trả thêm phí mà không được đọc lại.
3. Sau khi cache (hit 80%), cost là $0.01004/request, trong đó output (500 token × $10/MTok = $0.005) chiếm khoảng **50%**. Đòn bẩy tiếp theo: giảm output (giới hạn độ dài, định dạng ngắn gọn), định tuyến sang model nhỏ hơn bằng cascade, hoặc dùng Batch API cho tác vụ không cần realtime.
4. (tuỳ chọn) Đã đo lại trên llama.cpp (`llama-server` b13070, Qwen3-1.7B Q4_K_M, CPU 8 luồng, 1 slot, `cache_prompt=true`). Prompt thu nhỏ còn khoảng 1,800 token, dựng theo hai layout của bài và gửi 10 request với cùng danh sách order ID như `caching.py` ([script](optional/llama_exp.py), [số liệu từng request](optional/llama_results.csv)). Thời gian đo là từ khi gửi request đến khi nhận xong **một token** (`n_predict=1`), dùng làm xấp xỉ TTFT.
   - **Prefix ổn định trước**: request đầu miss, 9 request sau đều tái dùng 1,775/1,797 token (99%). Trung vị từ request 2 đến 10 là **365 ms**.
   - **Order ID lên đầu**: 8/10 request chỉ tái dùng 5 token; hai mã A101 và B202 lặp lại hit gần như toàn bộ prompt. Trung vị từ request 2 đến 10 là **7.14 s**, khoảng 19.6 lần layout ổn định.
   - Kết quả vẫn khớp mô phỏng về số hit: 9 hit / 1 miss so với 2 hit / 8 miss. Số đo thời gian phụ thuộc máy và trạng thái server, nên không dùng tỷ lệ 19.6 lần làm dự báo production.
   - Request thứ hai của layout ổn định chậm **2.4 s** dù tái dùng 99% token; lần đo trước cũng có một request tương tự mất 2.7 s. Chạy chẩn đoán 3 lượt × 5 request ([script](optional/llama_diag.py)) không tái hiện được độ chậm này. Nguyên nhân chưa xác định; vì vậy dùng trung vị và lưu số liệu từng request để người đọc tự kiểm tra.

## Bài 5 · Semantic-cache trap

1. Ở ngưỡng 0.85: 8 hit, trong đó 7 là false hit, nên false-hit rate là **88%**. Một false hit trả cho khách câu trả lời của đơn hàng/số điện thoại/mã giảm giá khác, tức thông tin sai về đơn hàng (và có thể lộ thông tin của người khác).
2. Ở ngưỡng 0.95 thì không còn hit nào (0 hit). False-hit rate về 0 chỉ vì cache vô dụng, không còn tiết kiệm gì. Điểm similarity không tách được hai loại: near-miss nằm ở 0.83 đến 0.93, còn paraphrase đúng nằm ở 0.51 đến 0.92, hai khoảng chồng lên nhau. Tăng ngưỡng để loại near-miss thì loại luôn cả paraphrase đúng.
3. Entity guard chỉ bắt khác biệt về chữ số. Ví dụ, “đơn #77 **đã** hoàn tiền” và “đơn #77 **chưa** hoàn tiền” có cùng tập entity nhưng đáp án khác nhau. Nó cũng bỏ sót ngày tháng viết bằng chữ, tên riêng không có chữ số, ý định khác nhau hoặc hai mã đổi vai trò cho nhau. Với dữ liệu khách hàng, còn cần tách cache theo tenant/quyền truy cập và kiểm lại thông tin dễ thay đổi.
4. (tuỳ chọn) Đã chạy lại với `gemini-embedding-001` ([script](optional/ex05_real.py), [CSV từng cặp](optional/embedding_results.csv)). Paraphrase đúng có điểm cao hơn (0.930 đến 0.996, trung bình 0.963) nhưng near-miss cũng tăng (0.860 đến 0.950, trung bình 0.908), và hai khoảng vẫn chồng nhau ở 0.93 đến 0.95. Kết quả theo ngưỡng:

   | Ngưỡng | Offline: hit, false-hit | Gemini: hit, false-hit | Gemini + guard |
   |---|---|---|---|
   | 0.85 | 8, 88% | 16, 50% | 8 hit, 0 false |
   | 0.90 | 7, 86% | 13, 38% | 8 hit, 0 false |
   | 0.95 | 0 hit (không có gì để đo) | 5 hit, 0% (mất 3 trên 8 hit đúng) | 5 hit, 0 false |

   Vậy bẫy **nhẹ đi về tỷ lệ** (88% xuống 50% ở ngưỡng 0.85) nhưng **không biến mất**: vẫn có 8 false hit trên 16 hit. Ở 0.95 hết false hit nhưng chỉ còn 5/8 paraphrase được hit, mất 3 hit đúng. Điểm cao nhất của near-miss là 0.949996506 và có một paraphrase sát mốc 0.95, nên mốc 0.95 nằm sát biên. Trên **tập 16 cặp này**, mốc 0.955 cho 5 hit đúng và 0 false hit; chưa thể coi đó là ngưỡng an toàn trên traffic thật. Kết hợp ngưỡng 0.85 với entity guard cho 8 hit đúng và 0 false hit trong tập mẫu, nhiều hơn việc chỉ nâng ngưỡng (5 hit). Với embedding offline cùng guard chỉ giữ được 1 hit, nên guard phát huy tốt hơn khi embedding tốt. Giới hạn: guard chỉ bắt khác biệt về chữ số (xem câu 3), và tập chỉ có 16 cặp nên các tỷ lệ chỉ mang tính minh hoạ.

## Bài 6 · Log sampling

1. Giảm **5.9 lần** (50,000 log còn 8,538), giữ đủ 98/98 ERROR. Thấp hơn "10 đến 100 lần" của slide vì **567/5,000 trace** có WARN/ERROR, chậm trên 10s hoặc cost trên $1 và phải giữ đủ 5,670 log. Riêng số này đã vượt mức 5,000 log tối đa để đạt giảm 10 lần, nên mức giảm tốt nhất theo policy hiện tại cũng chỉ khoảng **8.8 lần**. Phần trace bình thường còn giữ 10% INFO và 1% DEBUG, khiến mức giảm thực tế là 5.9 lần. Ở production, nếu tỉ lệ trace bất thường thấp hơn thì mức giảm có thể cao hơn.
2. Dùng chung một `bucket(trace_id)` giúp quyết định nhất quán **theo từng mức log** trong một trace. Với trace bình thường, bucket dưới 1% giữ cả INFO và DEBUG; từ 1% đến dưới 10% chỉ giữ INFO; từ 10% trở lên bỏ cả hai. Chỉ trace có ERROR/WARN, chậm hoặc cost cao mới được giữ đầy đủ. Tung đồng xu riêng cho từng log có thể làm mất các bước cùng mức log ở giữa trace, khó phân tích.
3. Head sampling quyết định giữ hay bỏ ngay khi trace bắt đầu, lúc chưa biết kết quả. Nó bỏ sót trace chậm (chỉ biết latency khi trace kết thúc), trace cost cao, và trace lỗi xảy ra muộn. Đây đúng là các trace quan trọng nhất.
4. Tăng tỉ lệ INFO/DEBUG cho một khoảng thời gian ngắn hoặc cho một tenant/feature cụ thể (sampling động), hoặc bật debug theo yêu cầu bằng cờ trên trace_id. Giữ policy mặc định cho phần còn lại và đặt trần ngân sách log, tính trước bằng `log_cost` (ở 1M log/ngày, 4 KB/log: $2.10/ngày giảm còn $0.36/ngày sau sampling).

## Bài 7 · Cut-validation gate

1. Ứng viên rẻ nhất là **100% Haiku** (giảm 94% cost). Nó bị loại vì eval score 0.818, dưới mức tối thiểu 0.90 (`eval_below_min`) và giảm 0.102 so với baseline, vượt mức cho phép 0.02 (`eval_regression`).
2. Scale-to-zero giữ eval 0.92 nhưng p95 latency 9400 ms và p95 TTFT 8900 ms vì cold start. Đề xuất giữ tối thiểu 1 instance đã nạp model trong giờ có traffic và chỉ scale-to-zero khi không có yêu cầu nhạy với độ trễ, kèm warm-up trước giờ lên. Đây là phương án cần **đo lại** p95 latency, p95 TTFT và cost per resolved (gồm phí instance giữ ấm) rồi chạy lại gate; chưa thể khẳng định nó sẽ PASS từ dữ liệu hiện có.
3. Cắt cost mà cost không giảm thì không có lợi ích, chỉ thêm rủi ro. Ứng viên order ID lên đầu: eval vẫn 0.92 và latency qua SLO, nhưng cost tăng 11% vì hit rate thấp mà vẫn trả write premium. Gate phải bắt được trường hợp "tưởng là tối ưu" nhưng thực tế phản tác dụng, nên điều kiện là `cost >= baseline` thì fail.
4. Gắn vào CI cho mọi thay đổi cấu hình router/model/cache (pull request đổi cấu hình phải chạy gate, exit code 1 thì chặn merge) và chạy lại trước khi ship. Quyền override thuộc về chủ sở hữu SLO (trưởng nhóm kỹ thuật) cùng đại diện tài chính, phải có lý do ghi lại và thời hạn, không để người đề xuất thay đổi tự override.

| Ứng viên | Cost/resolved | Eval | p95 latency | p95 TTFT | Kết quả |
|---|---:|---:|---:|---:|---|
| Cascade 0.6 | $0.00199 | 0.905 | 3,900 ms | 700 ms | **PASS** |
| 100% Haiku | $0.00049 | 0.818 | 1,900 ms | 300 ms | FAIL: eval |
| Scale-to-zero | $0.00680 | 0.920 | 9,400 ms | 8,900 ms | FAIL: latency, TTFT |
| Order ID lên đầu | $0.00910 | 0.920 | 3,350 ms | 560 ms | FAIL: cost tăng |

## Kết quả và cách chạy lại

- [Cost ledger](ledger.txt) · [Router Pareto CSV](pareto.csv) · [Pareto có phí người](pareto_human.csv) · [Biểu đồ Pareto](pareto.png) · [Showback](showback.md) · [Gate cho bốn ứng viên](gate_results.txt).
- Từ thư mục `exercises/`, cài `python -m pip install -r requirements.txt` rồi chạy `python -m pytest -q`. Bảy bài chính chạy offline.
- [Điều kiện đo và CSV tùy chọn](optional/RESULTS.md). Thí nghiệm Gemini ở bài 5 cần `GEMINI_API_KEY`: `python optional/ex05_real.py`. Thí nghiệm llama.cpp ở bài 4 cần binary và model GGUF riêng: `python optional/llama_exp.py <llama-server> <model.gguf>`. Script chẩn đoán dùng cùng hai đối số với `optional/llama_diag.py` và ghi log cục bộ vào thư mục `optional/`.
