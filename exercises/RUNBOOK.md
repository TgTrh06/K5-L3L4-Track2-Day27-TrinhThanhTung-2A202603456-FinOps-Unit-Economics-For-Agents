# Chạy lại Lab 27 trên Windows

Các lệnh dưới đây dùng PowerShell từ thư mục gốc Day 27, nơi có thư mục `exercises`. Đã kiểm tra với Python 3.12.6, NumPy 2.5.5, pytest 9.2.0 và Matplotlib 3.11.2. Chỉ bước tải thư viện cần mạng. Cả bảy bài chạy offline, không yêu cầu API key.

## 1. Chuẩn bị môi trường

```powershell
if (-not (Test-Path .venv/Scripts/python.exe)) {
    python -m venv .venv
}
$py = (Resolve-Path .venv/Scripts/python.exe).Path
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
& $py -m pip install -r exercises/requirements.txt
& $py -m pip check
Set-Location exercises
```

Giữ cửa sổ PowerShell này cho các bước tiếp theo. Nếu môi trường đã cài đủ thư viện, có thể bỏ qua lệnh `pip install`.

## 2. Kiểm thử

```powershell
& $py -m pytest -q
```

Kết quả tham chiếu là **55 passed**. Để kiểm tra riêng một bài, ví dụ bài 3, chạy `& $py -m pytest ex03_cascade_pareto -q`. Biến môi trường `SOLUTIONS_DIR` cần để trống để bộ test nạp code từ thư mục bài làm.

## 3. Tái tạo kết quả

Chạy trong `exercises`. Các lệnh ghi lại năm tệp kết quả được liệt kê bên dưới. Chạy bài 3 trước khi vẽ để biểu đồ dùng đúng CSV vừa tạo.

```powershell
& $py ex01_unit_economics/cost_calculator.py | Set-Content -Encoding utf8 cost_ledger.txt
& $py ex02_attribution/attribution.py | Set-Content -Encoding utf8 showback.md
& $py ex03_cascade_pareto/cascade.py
& $py plot_pareto.py
& $py ex04_prompt_caching/caching.py
& $py ex05_semantic_cache_trap/trap.py
& $py ex06_log_sampling/sampler.py

$data = "ex07_cut_gate/data"
$report = foreach ($cut in Get-ChildItem "$data/cut_*.json" | Sort-Object Name) {
    & $py ex07_cut_gate/gate.py "$data/baseline.json" $cut.FullName
    "  exit=$LASTEXITCODE"
    ""
}
($report -join [Environment]::NewLine).TrimEnd() | Set-Content -Encoding utf8 gate_results.txt
Get-Content gate_results.txt
```

Vòng lặp ghi mã thoát ngay sau mỗi lần chạy. **Một PASS và ba FAIL** là kết quả đúng của bốn ứng viên. Nếu chạy riêng script bằng PowerShell, kiểm tra `$LASTEXITCODE` ngay sau lệnh. Cascade 0,6 trả 0. Haiku, prefix bắt đầu bằng mã đơn và scale-to-zero đều trả 1. Đây là kết quả đánh giá ứng viên, tách biệt với trạng thái của pytest.

## 4. Đối chiếu bài nộp

| Tệp | Nội dung |
|---|---|
| [cost_ledger.txt](cost_ledger.txt) | Chi phí model, tool, nhân viên và CPRT của A và B |
| [showback.md](showback.md) | Chi phí production theo tenant, tính năng và tỷ lệ thiếu tag |
| [pareto.csv](pareto.csv) | 11 ngưỡng từ 0,0 đến 1,0 khi chưa tính phí nhân viên |
| [pareto.png](pareto.png) | Biên Pareto, ngưỡng đạt yêu cầu rẻ nhất và baseline |
| [gate_results.txt](gate_results.txt) | Kết quả, mã lỗi và mã thoát cho từng ứng viên |

Bài 3 dùng seed 42 và in thêm phép so sánh với phí nhân viên 1,50 USD. Bài 6 dùng seed 7. Bài 4–6 in kết quả ra terminal. [ANSWERS.md](ANSWERS.md) tổng hợp số liệu và giải thích kết quả của cả bảy bài. Các thí nghiệm tùy chọn với llama.cpp và Gemini nằm ngoài lần chạy offline này.
