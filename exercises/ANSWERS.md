# Lab 27 · Chi phí trên mỗi ticket do AI agent giải quyết

Họ tên: Trịnh Thanh Tùng
Mã sinh viên: 2A202603456

**Kết luận.** Khi chỉ tính phí gọi model, ngưỡng chuyển từ Haiku sang Sonnet 0,6 đạt tỷ lệ giải quyết 90,5% và giảm 75,64% chi phí trên mỗi ticket thành công. Nếu mỗi ticket còn lại tốn 1,50 USD để nhân viên xử lý, gọi thẳng Sonnet rẻ hơn mọi ngưỡng đã thử. Vì vậy, trước khi chọn router cần đo chi phí chuyển người trên dữ liệu thực tế.

Các phép tính dùng [bảng giá của đề](common/pricing.py). Chi phí trên mỗi ticket thành công (CPRT) bằng tổng chi phí của **tất cả** ticket chia cho số ticket agent tự giải quyết. [Hướng dẫn chạy lại](RUNBOOK.md) ghi các lệnh tạo kết quả.

## Bài 1 · Unit economics

[Bảng chi phí](cost_ledger.txt) cho hai cấu hình, mỗi cấu hình nhận 100 ticket. Đơn vị tiền là USD.

| Cấu hình | Phí/call | Số call | LLM | Tool | Nhân viên | Tổng | Đã giải quyết | CPRT |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A · Sonnet | 0,0100 | 300 | 3,00 | 0,20 | 12,00 | 15,20 | 92 | 0,165217 |
| B · Haiku | 0,0005 | 400 | 0,20 | 0,20 | 45,00 | 45,40 | 70 | 0,648571 |

1. **So sánh A và B.** Mỗi call của B chỉ tốn 1/20 chi phí của A, nhưng CPRT của B cao gấp **3,93 lần**. B chuyển 30 ticket cho nhân viên. Khoản 30 × 1,50 = 45 USD chiếm 99,12% tổng chi phí của B.

2. **Điểm hòa vốn.** Gọi x là chi phí nhân viên xử lý một ticket. Giữ nguyên số call và tỷ lệ giải quyết, ta có `(3,20 + 8x) / 92 = (0,40 + 30x) / 70`. Giải ra **x ≈ 0,08509 USD**. Khi đó hai cấu hình cùng tốn khoảng 0,04218 USD/ticket thành công. Dưới mức này B rẻ hơn, trên mức này A rẻ hơn.

3. **Chọn mẫu số.** Một lần thử lại làm số request tăng dù khách hàng vẫn đang chờ. B thực hiện thêm 100 call nhưng giải quyết ít hơn A 22 ticket. Đơn giá token cũng bỏ qua phí tool và công việc chuyển sang nhân viên. Tôi sẽ theo dõi CPRT cùng tỷ lệ giải quyết và tỷ lệ chuyển người.

## Bài 2 · Visibility & attribution

1. **Tenant chi nhiều nhất.** Trong 10 log production của [mẫu dữ liệu](ex02_attribution/data/spend_logs.json), [báo cáo showback](showback.md) ghi nhận `acme` đứng đầu với 0,1320 USD (40,8% của 0,32375 USD). Chưa thể kết luận cho cả tháng vì mẫu chỉ có ngày 01/12. Nếu toàn bộ 0,0270 USD chưa rõ tenant thuộc về `lawfirm`, tổng của họ sẽ là 0,1430 USD và vượt `acme`.

2. **Quy tắc tại gateway.** Lấy `user_id` từ danh tính đã xác thực, `feature` từ route đã đăng ký và `model` từ quyết định của router. Tác vụ nền dùng danh tính dịch vụ. Chỉ từ chối trước khi gọi model nếu sau bước bổ sung vẫn thiếu trường bắt buộc. Hai request `req-007` và `req-008` thiếu tag, chiếm 0,01875 / 0,32375 = **5,79%** chi phí prod. Đây là chỉ số khác với 8,3% chưa rõ tenant vì tenant không thuộc ba tag bắt buộc.

3. **Phân bổ nội bộ.** Tôi chọn showback trước để các nhóm đối soát quyền sở hữu, nhất là `req-012` thiếu cả tenant lẫn team. Rủi ro là nhóm chưa chịu chi phí trực tiếp nên có thể trì hoãn tối ưu. Tôi sẽ giao chủ sở hữu ngân sách cho từng nhóm và chỉ chuyển sang chargeback sau khi đối soát phần chưa phân bổ.

## Bài 3 · Routing & cascade theo Pareto

![Chi phí và tỷ lệ giải quyết tại 11 ngưỡng chuyển model, với đường yêu cầu 90%](pareto.png)

1. **Ngưỡng được chọn.** Trên 1.000 ticket giả lập, [bảng quét ngưỡng](pareto.csv) cho thấy 0,5 chỉ giải quyết 87,4%. Với **0,6**, router gọi thêm Sonnet cho 174 ticket và giải quyết tổng cộng 905 ticket. Đây là phương án có CPRT thấp nhất đạt yêu cầu 90%. CPRT giảm từ 0,008186 xuống 0,001994 USD, tiết kiệm **75,64%** theo số chưa làm tròn.

2. **Khi cộng 1,50 USD cho mỗi ticket chưa giải quyết.** Ngưỡng tối ưu trong nhóm cascade tăng lên **1,0**. Ở 0,6 có 95 ticket cần người xử lý, tốn thêm 142,50 USD. Ở 1,0 chỉ còn 17 ticket như Sonnet trực tiếp. CPRT tương ứng của cascade 1,0 và Sonnet là 0,034536 và 0,034127 USD. Nếu được chọn cả baseline, tôi chọn Sonnet vì cascade vẫn đắt hơn 1,20%.

3. **Khi nào cascade vượt chi phí Sonnet?** Với phí nhân viên bằng 0, chỉ ngưỡng **1,0** trong lưới đã thử đắt hơn Sonnet. Mọi ticket đều trả phí cả hai model để đạt cùng 98,3% giải quyết. CPRT tăng 5% lên 0,008595 USD. Khi phí nhân viên là 1,50 USD, cả 11 ngưỡng đều đắt hơn Sonnet.

4. **Trước khi triển khai.** Tôi sẽ đánh giá lại trên tập ticket thực tách theo thời gian, kiểm tra riêng từng loại yêu cầu và xem confidence có phản ánh xác suất đúng hay không. Biên 90,5% chỉ cao hơn yêu cầu 5 ticket trên 1.000. Cần đo độ biến động, tỷ lệ mở lại ticket, chi phí nhân viên, p95 latency và thời gian đến token đầu tiên (TTFT) trong thử nghiệm giới hạn lưu lượng.

## Bài 4 · Prompt caching

1. **Hit rate hòa vốn.** Với hệ số ghi w và đọc r, giải `h × r + (1 − h) × w = 1` được `h = (w − 1) / (w − r)`. Sonnet có r = 0,05, nên TTL 5 phút hòa vốn ở **20,83%**, TTL 1 giờ ở **51,28%**. Nếu TTL 5 phút đã đạt 80% hit thì hệ số chi phí prefix là 0,29. TTL 1 giờ phải đạt trên **87,69%** hit mới rẻ hơn vì mỗi lần ghi tốn gấp đôi giá input thường.

2. **Thứ tự prefix.** Đặt system, policy và tools trước cho phép dùng lại 8.000 token, đạt 9 hit/10 request. Đưa mã đơn lên đầu chỉ còn 2 hit vì chỉ A1 và B2 lặp lại. Mỗi mã mới làm thay đổi khóa cache ngay từ đầu, nên 8 lần miss vẫn phải trả phí ghi prefix. Nếu mọi mã đều mới, hit rate sẽ bằng 0.

3. **Khoản chi tiếp theo.** Với 80% hit, chi phí giảm từ 0,02140 xuống 0,01004 USD/request. Ở 100.000 request/ngày trong 30 ngày, tổng giảm từ 64.200 xuống 30.120 USD. Riêng 500 token output tốn 0,005 USD, chiếm **49,80%** sau cache. Tôi sẽ thử rút gọn mẫu trả lời và giới hạn độ dài theo loại yêu cầu, sau đó kiểm tra tỷ lệ giải quyết và số lần khách phải hỏi lại.

4. *Tùy chọn.* Chưa chạy llama.cpp. Kết quả 9/10 và 2/10 là mô phỏng khóa prefix bỏ qua TTL, chưa đo TTFT trên máy chủ.

## Bài 5 · Semantic-cache trap

Thử trên [16 cặp câu đã gắn nhãn](ex05_semantic_cache_trap/data/near_miss.jsonl) với embedding trigram ký tự. Tỷ lệ sai dùng số lần cache hit làm mẫu số.

| Ngưỡng | Hit đúng | Hit sai | Hit/16 | Tỷ lệ sai trong số hit | Hit đúng sau guard | Hit sai sau guard |
|---:|---:|---:|---:|---:|---:|---:|
| 0,80 | 3 | 8 | 68,75% | 72,73% | 3 | 0 |
| 0,85 | 1 | 7 | 50,00% | 87,50% | 1 | 0 |
| 0,90 | 1 | 6 | 43,75% | 85,71% | 1 | 0 |
| 0,95 | 0 | 0 | 0% | Không có hit | 0 | 0 |

1. **Ở ngưỡng 0,85**, có 7/8 hit sai, tức **87,50%**. Ví dụ, câu hỏi về mã SALE50 và SALE20 đạt độ tương đồng 0,930. Trả lời theo mã cũ có thể khiến khách tin rằng họ được hưởng ưu đãi khác. Với đơn hàng, trả nhầm còn có thể làm lộ thông tin của khách khác.

2. **Tăng lên 0,95** loại hết hit sai nhưng cũng mất toàn bộ hit đúng. Hàm trả 0,0 khi mẫu số bằng 0 theo quy ước. Khi đó cache không tiết kiệm được lần gọi nào. Ở 0,80 kèm guard vẫn giữ 3 hit đúng và loại cả 8 hit sai trên tập này.

3. **Giới hạn của guard.** So khớp tập từ chứa chữ số bỏ sót phủ định, ngày viết bằng chữ và vai trò của từng mã. “Đổi từ đơn #12 sang #34” và câu đảo ngược có cùng tập mã. Với câu trả lời cá nhân hóa, cần giới hạn cache theo người dùng và tenant đã xác thực, đồng thời kiểm tra quyền truy cập.

4. *Tùy chọn.* Chưa đo với Gemini. Nếu chỉ điểm các cặp cùng đáp án tăng, nhiều hit đúng hơn sẽ làm giảm tỷ lệ sai. Nếu điểm của các cặp khác mã cũng tăng, số hit sai có thể tăng. Cần đo riêng hai nhóm trên cùng tập gắn nhãn để kết luận.

## Bài 6 · Log sampling

1. **Mức giảm.** Giữ 8.538/50.000 log, giảm **5,86 lần** (82,92%) và giữ đủ **98/98 ERROR**. Có 567 trace bắt buộc giữ trọn, tương đương 5.670 log. Ngay cả bỏ hết trace bình thường cũng chỉ giảm tối đa 50.000 / 5.670 ≈ 8,82 lần. Với 1 triệu log/ngày, 4 KB/log, chi phí ingest và index ước tính giảm từ 2,10 xuống 0,36 USD/ngày.

2. **Dùng chung bucket.** Cùng `trace_id` cho cùng một giá trị băm. Với trace bình thường, bucket dưới 0,01 giữ cả INFO và DEBUG, từ 0,01 đến dưới 0,10 giữ toàn bộ INFO. Cách này giữ được chuỗi bước trong cùng cấp log và tránh tình trạng lấy mẫu từng dòng làm đứt đoạn quá trình xử lý.

3. **Tail sampling.** Khi request bắt đầu, chưa biết tổng chi phí hoặc độ trễ cuối cùng. Một trace có thể vượt 10 giây do tool bị chậm hoặc vượt 1 USD sau nhiều vòng thử lại. Nếu bỏ trace ngay từ đầu, đội vận hành mất các bước dẫn tới sự cố.

4. **Điều tra request bình thường.** Tôi sẽ tăng tỷ lệ INFO cho một feature trong khung thời gian ngắn, dùng cùng bucket và giảm lấy mẫu trace bình thường ở nhóm khác để bù. Với ngân sách 0,36 USD/ngày và 4 KB/log, trần xấp xỉ 171.429 log/ngày. Ưu tiên trace bắt buộc, theo dõi chi phí theo giờ và tự khôi phục tỷ lệ cũ khi hết thời gian.

## Bài 7 · Cut-validation gate

[Kết quả CLI](gate_results.txt) dùng [SLO của bài 7](ex07_cut_gate/data/slo.json) và baseline có eval 92%, CPRT 0,00819 USD. Ứng viên phải đạt eval ít nhất 90%, giảm tối đa 2 điểm phần trăm, p95 latency ≤ 4.000 ms, p95 TTFT ≤ 800 ms và CPRT thấp hơn baseline.

| Phương án | Eval | p95 latency (ms) | p95 TTFT (ms) | CPRT (USD) | Thay đổi | Kết quả |
|---|---:|---:|---:|---:|---:|---|
| Cascade 0,6 | 90,5% | 3.900 | 700 | 0,00199 | −75,70% | PASS |
| Chỉ Haiku | 81,8% | 1.900 | 300 | 0,00049 | −94,02% | FAIL · cả hai điều kiện eval |
| Scale-to-zero | 92,0% | 9.400 | 8.900 | 0,00680 | −16,97% | FAIL · cả hai SLO thời gian |
| Mã đơn đứng đầu | 92,0% | 3.350 | 560 | 0,00910 | +11,11% | FAIL · không tiết kiệm |

Bài 7 dùng eval trong JSON riêng. Bài 3 đo tỷ lệ giải quyết trên tập giả lập. Mức giảm 75,70% ở đây dùng chi phí đã làm tròn trong JSON, còn 75,64% ở bài 3 dùng số đầy đủ trong CSV.

1. **Ứng viên rẻ nhất** là 100% Haiku. Eval giảm 10,2 điểm phần trăm so với baseline, đồng thời thấp hơn yêu cầu 90%. Gate trả cả `eval_below_min` và `eval_regression`.

2. **Giảm ảnh hưởng của cold start.** Tôi sẽ cho cụm tự vận hành về 0 khi ít lưu lượng, chuyển request sang model đang sẵn sàng qua API trong lúc khởi động lại. Cần đo lại cả hai p95 và cộng phí API dự phòng vào CPRT. Phần ngân sách còn lại trước khi mất lợi ích là 0,00819 − 0,00680 = 0,00139 USD/ticket thành công nếu tỷ lệ giải quyết giữ nguyên.

3. **Chi phí phải giảm thực sự.** Đưa mã đơn lên đầu làm ít request dùng lại được prefix, trong khi cache miss vẫn phát sinh phí ghi. Cấu hình này đạt chất lượng và độ trễ nhưng tăng chi phí 11,11%. Nếu chi phí bằng baseline, đề xuất cũng không tạo khoản tiết kiệm nào nên gate trả `no_savings`.

4. **Vị trí kiểm tra và quyền ngoại lệ.** Chạy gate trong CI sau khi đánh giá trên cùng tập dữ liệu và trước khi đổi router. Mã thoát 1 chặn bước triển khai và lưu lý do cùng cấu hình. Tôi đề xuất chủ dịch vụ và SRE cùng duyệt ngoại lệ có thời hạn, ghi rõ lý do, người theo dõi và điều kiện quay lui.
