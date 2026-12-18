# Tái kiểm tra từ kho kết quả

Đứng ở thư mục gốc checkout trên Windows. Python 3.11.4, thư viện chuẩn, không dùng -O. Dùng một thư mục mới bên ngoài snapshot đã lưu. Tại lần chạy local, F04A được giải nén riêng trong work/r4 sau khi kiểm tên, kích thước, đường dẫn, symlink, CRC và SHA-256. Các lệnh sau dùng bố cục của bản giao trên GitHub. Cần giữ nguyên byte khi checkout. Các lệnh không huấn luyện ML.

~~~powershell
$env:PYTHONUTF8='1'
$S = (Resolve-Path reference/F04A).Path
$R = (Resolve-Path results/F03_R_20261218_191926).Path
$A = (Resolve-Path results/F03_A).Path
$C = (Resolve-Path results/F04_A_20261218_203059/code).Path
$O = (New-Item -ItemType Directory -Path "check-$(Get-Date -Format yyyyMMdd_HHmmss)").FullName
Set-Location $S
python -B "$R/code/verify_zip.py" "$R.zip" $A > "$O/f03r_recheck.json"
python -B pilot.py "$R/pilot.json" > "$O/pilot.json"
python -B verify.py > "$O/verify.json"
python -B experiment.py inputs "$O/rerun" > "$O/experiment.log"
python -B test_pilot.py > "$O/bridge.txt"
python -B bench.py inputs > "$O/bench.json"
python -B "$C/independent.py" . $R $O > "$O/audit.json"
python -B "$C/active.py" $R $O > "$O/active_check.json"
python -B "$C/baselines.py" . $R $O > "$O/baselines.log"
~~~

Dùng PowerShell 7 ghi UTF-8. Kiểm mã thoát 0 ở từng bước. Chỉ so kết quả xác định sau khi chuẩn hóa xuống dòng. Bản tham chiếu và bản chạy lại không ghi đè nhau. bench.json giữ cả chín mẫu từng thuật toán, benchmark.csv lưu trung vị và p95. test_pilot.py dùng dữ liệu tham chiếu ABB, còn pilot.py đọc trực tiếp pilot.json ActiveMQ.

Trong rerun/certificates.jsonl, whole_component là nhóm chứng nhận thắng nghiêm ngặt, component_002 là nhóm loại đảo từ 0,02. Các chỉ số đếm từ 0 theo vector trong reference/F04A/inputs, không phải ID test. Cột degrees áp dụng cho ngưỡng nghiêm ngặt. abb_independent.csv ghi mức xấu nhất trước và sau co dưới dạng phân số. baselines.csv lưu cả hai ngưỡng. Phép kiểm tham lam bổ sung xét vị trí r−1, r và r+1 dựa trên chặn cộng một, đồng thời kiểm lại kết quả tìm nhị phân của ngưỡng nghiêm ngặt. Để so từng byte, dùng SHA256SUMS trong thư mục tương ứng và danh sách ở gốc kho. Tệp chỉ mục không tự chứa hash của chính nó.
