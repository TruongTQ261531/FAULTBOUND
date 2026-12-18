# Nhật ký tái kiểm tra F03-R

Mốc thư mục theo máy Windows 20261218_191926. Tệp gốc đã kiểm nằm ngoài ZIP. Không có AGENTS.md hay PROTOCOL.md riêng trong workspace lúc kiểm kê. Có MATHEMATICAL_FOUNDATIONS.md và PROOF.md kèm gói. Không thay đổi V4. Bản solver và chứng minh kèm theo chỉ dùng riêng. Chỉ số trong links.csv và pilot.json dùng failure_index đếm từ 0. Dữ liệu trong JSON có ID lớp cần để kiểm witness, không công bố.

## Kiểm định ZIP chỉ cần thư viện chuẩn

Đặt code/verify_zip.py cạnh thư mục làm việc. Tham số thứ hai là thư mục cũ có orders/. Chạy Python 3.11.4, không bật -O.

~~~powershell
python -B code/verify_zip.py F03_R_20261218_191926.zip <outputs/F03_A>
~~~

Trình kiểm định tự kiểm CRC, SHA-256 các thành viên và đối chiếu với sáu order local. Không import solver. Khi tạo gói, chạy trước trên thư mục để lưu independent.json, sau đó trên chính ZIP và đối chiếu kết quả.

## Nhật ký lệnh phân tích

Trước khi giải nén kiểm đường dẫn, kích thước, trùng tên, symlink, CRC, sau đó kiểm checksum và so từng byte ZIP F03_A_LOCAL với thư mục F03_A. Code/check3.py là bước kiểm đầu vào khi đứng ở workspace, yêu cầu work/r3 chưa tồn tại. Không chạy bước giải nén lại vào thư mục đã có. Không chạy experiment.py hay verify.py cloud.

Các lệnh sau ghi cách gọi từ work/r3/run. Muốn tái lập dùng thư mục mới chứa bản sao code, results từ gói gốc, artifact từ checkout ghim và biến W trỏ tới work của workspace gốc. Thư mục mới O phải trống. Trên máy chạy thực tế W là ../.., O là outputs/F03_R_20261218_191926 theo đường dẫn tuyệt đối. Bản bridge_base chạy trước khi áp dụng diff. Bản code/lrts_pair.py đã gồm diff. Các đường dẫn nhật ký in ra được rút gọn, không lưu credential.

~~~powershell
$env:PYTHONUTF8='1'
$py = Join-Path $W 'env/Scripts/python.exe'
& $py -B test_bridge.py --evaluation "$pwd/artifact/evaluation"
python -B audit.py results
python -B ablation.py results
python -B provenance.py $W $O normalized
& $py -B test_bridge.py --evaluation "$pwd/artifact/evaluation"
python -B lrts_pair.py normalized "$O/pilot.json"
python -B stress.py
python -B bench.py $O
python -B analysis3.py $O normalized
python -B links.py $O
python -B ties.py $O normalized
python -B bench_links.py $O
python -B regression.py normalized
python -B figure.py $O
node checkfig.cjs "$O/PR1012.html"
python -B verify_zip.py $O "$W/../outputs/F03_A"
~~~

Lần đầu ties.py kiểm miền phá hòa chưa co, sau đó bổ sung dòng joined17 và kiểm lại. Thử nghiệm mới chỉ dùng các thứ tự đã có. Tệp bridge.log ghi kiểm thử sau sửa. cloud_audit.json và cloud_ablation.json là kết quả đối chiếu JSON đã lưu trong gói F03R, nguồn ABB. Các tệp JSON này giữ nguyên schema để so sánh. Tệp support_tests.json và regression.json ghi kiểm thử local mới. benchmark.json và link_timing.json giữ cả chuỗi số đo. Giao diện HTML dùng dữ liệu nhúng từ CSV và có kiểm tra mã tương tác 36 trạng thái bằng Node.

Bản kiểm nguồn yêu cầu đúng tệp local trên máy ban đầu, gồm D:/App/activemq.zip, work/pilot, work/lrts và outputs/F03_A. Ở môi trường khác không có dữ liệu riêng, vẫn có thể kiểm thuật toán bằng stress.py và kiểm lại các cận từ tọa độ pilot. Mã kiểm dùng assert, cần Python không tối ưu hóa. Bridge dùng CPython 3.9.25 của LRTS, các chương trình còn lại dùng CPython 3.11.4.
