# FAULTBOUND F02-R · PASS

Ngày 18/12/2026 · ActiveMQ · PR-656 · build 1 · single · seed_0 · QTF · LRTS-All (d_nofilter, filters=[])

| Chỉ số | Công bố | Chạy lại | round(value, 3) | Δ sau làm tròn |
|---|---:|---:|---:|---:|
| APFDc_uniqueBug | 0.996 | 0.9961685038410326 | 0.996 | 0.000 |

Đúng một dòng khớp trong [QTF.csv, dòng 2](https://github.com/lrtsuser/LRTS/blob/2c1b68e9b1d4ec6c4f304869e36af2e3168da889/artifact/evaluation/eval_outcome/d_nofilter/activemq/QTF.csv.zip). So sánh thập phân chính xác sau khi làm tròn theo upstream, không thêm dung sai.

## Kiểm tra thứ tự

Đã đọc lại QTF_0.json.gz và đối chiếu đủ 325 lớp duy nhất, 324 pass và 1 fail. Lớp fail đứng thứ 84 tính từ 1. Định danh, verdict hiện tại và trước đó, thời lượng và last_duration đều khớp. PR-644 build 1 có 411 lớp pass và cung cấp lịch sử cho cả 325 lớp, không được chấm điểm.

Kiểm tra độc lập xác nhận thứ tự tăng theo (last_duration + 0.000001, tie_score) với random.Random(10) theo thứ tự đầu vào. Tổng thời lượng từ 4561.209 lên 4561.534 giây sau khi cộng 0.001 giây đúng một lần mỗi lớp. Tổng chi phí từ lớp fail đến cuối trừ nửa chi phí lớp fail, chia cho tổng chi phí, cho đúng điểm thô của compute_metrics trên tệp đọc lại. Random chạy trong tiến trình riêng chỉ để kiểm tra xuất và đọc lại.

## Môi trường và lệnh

LRTS 2c1b68e9b1d4ec6c4f304869e36af2e3168da889. Windows x64 build 26300, CPython 3.9.25, pandas 1.4.4, NumPy 1.26.4, scikit-learn 1.1.1, SciPy 1.10.1. Đã kiểm tra 36/36 mục SHA256SUMS và MD5 activemq.zip khớp 9c8b1aa05ec3be9cacd915e76f9ff7e6. Chỉ đọc nội dung hai báo cáo build 1 đã ghim.

Từ F02, dùng môi trường riêng với thư mục compat trên PYTHONPATH. sitecustomize.py chỉ đổi dấu phân cách đường dẫn do glob trả về cho stage_*/test_class.csv.zip sang / để amend_last_outcome đọc được tên stage trên Windows. Giữ nguyên mã đã ghim. Thư mục run_PR656 được tạo mới, replay thoát với mã 0.

~~~powershell
python -B replay.py "D:\App\activemq.zip" run_PR656
python -B ../audit.py
~~~

SHA-256 của QTF_0.json.gz là afc23073bfb87fc1f3f7db8092311ea16b9b4a06a5ed9ac4daddadd7ac0dd0f9. Manifest, thứ tự và log được giữ riêng.

## Giới hạn

PASS chỉ xác nhận phép tái lập ở stage và seed đã khóa. Điểm làm tròn trùng nhau chưa chứng minh thứ tự giống hệt lần công bố. Không chạy DeConf, V4/ABB, toàn corpus hay F03. Không mở rộng kết luận khoa học.


Gói bàn giao riêng F02_R_HANDOFF.zip có SHA-256 `6343897f7574a975e9d722d2b0576e030fe03b9e9bd2c0eda567f36fe234c906`.
