# F03-A-LOCAL · FAIL_REPLAY

**NO-GO F03-B.** Không cặp nào đạt đồng thời hai phương pháp. Cả sáu thứ tự hợp lệ. QTF khớp 3/3, ML_fall fit lại khớp 0/3. Dừng tại pilot, không tính đảo chiều, không push.

ActiveMQ · build 1 · stage single · d_nofilter · seed_0 · APFDc_uniqueBug. LRTS tại 2c1b68e9b1d4ec6c4f304869e36af2e3168da889. Chỉ xét đúng một hàng theo sáu trường định danh trong mỗi bảng điểm. Δ bằng round(raw, 3) trừ giá trị công bố theo số thập phân, không có dung sai.

| PR | Phương pháp | Dòng CSV | Công bố | Thô | Làm tròn | Δ |
|---|---|---:|---:|---:|---:|---:|
| 1010 | QTF | 1222 | 0.427 | 0.42706740030745566 | 0.427 | 0.000 |
| 1010 | ML_fall | 32 | 0.933 | 0.9367457010304924 | 0.937 | +0.004 |
| 1012 | QTF | 1262 | 0.941 | 0.9411091243895676 | 0.941 | 0.000 |
| 1012 | ML_fall | 72 | 0.805 | 0.6389723573035633 | 0.639 | −0.166 |
| 1013 | QTF | 1272 | 0.563 | 0.5629874780889875 | 0.563 | 0.000 |
| 1013 | ML_fall | 82 | 0.986 | 0.961352074060667 | 0.961 | −0.025 |

## Dữ liệu và mô hình

Đã kiểm SHA-256 handoff F02-R và các mục bên trong, đối chiếu SHA-256 ActiveMQ với handoff, MD5 9c8b1aa05ec3be9cacd915e76f9ff7e6. Không chạy lại F02-R. Dùng 167 báo cáo ActiveMQ theo thời gian đến hết PR-1013/1. Dữ liệu trước mỗi stage chỉ cập nhật lịch sử sau khi tính features của stage đó.

Checkout và mục lục kho xử lý chính thức không có prediction ml_data/activemq/prediction/PR-<id>_build1/stage_single/ml_fall_0.json.gz, model ml_data/activemq/model/scale_reg_fall_seed0.pkl hoặc bộ tcp_features dựng sẵn. Đọc theo byte range từ [kho LRTS](https://drive.google.com/file/d/13vnCA0tY2BMY9irfn0nV01bJnST6z4kx/view), lấy mục lục và vùng compare_commits của ActiveMQ. Kiểm tên theo trunk_sha và build_head_sha, kích thước, CRC và ghi SHA-256 của 167 tệp trang 1. Không tải toàn kho nên không kiểm hash toàn ZIP xử lý. Danh sách và hash ở manifest.json.

Dựng historical.csv, test_file_occ.csv, change_feature.csv và ml.csv theo artifact. Adapter dùng khoảng cách Levenshtein chuẩn của RapidFuzz để tăng tốc, đối chiếu mẫu với NLTK ở mỗi build có file thay đổi. Tái dùng sitecustomize.py của F02-R để chuẩn hóa đường dẫn glob Windows. Không sửa nguồn upstream.

Chỉ fit một lần bằng train_ml_model với fall, seed 0, HistGradientBoostingRegressor(learning_rate=0.1, random_state=0). training_builds.csv ghim gồm 155 build, 115312 dòng. Cả ba pilot thuộc testing_builds.csv. Không dùng nhãn pilot để fit, chọn hoặc tune. MinMaxScaler trên tập train và riêng từng stage dự đoán đúng predict_prob_helper. Đã kiểm đủ xác suất hữu hạn cho từng lớp. Chưa xác định nguyên nhân sai khác ML. Để đối chiếu sâu hơn cần prediction gốc của ba stage hoặc checkpoint gốc cùng features và môi trường tạo ra chúng.

## Kiểm tra đầu ra

Gọi eval_tcp_on_build với filters=[], save_ordered_tests=True, use_ordered_tests=False, NSEEDS=1. Mỗi lượt dùng tiến trình mới với random.Random(10) ở vòng đầu. Trạng thái thực tế của worker trong lần công bố song song chưa biết. Đọc lại bằng load_ordered_tests, kiểm cả dữ liệu JSON, thứ tự ưu tiên và tie_score. Tính lại compute_metrics với hai tập lọc rỗng và kiểm chéo bằng tổng chi phí hậu tố trừ nửa chi phí lớp fail. Kết quả thô trùng với khi xuất.

Mỗi cặp có cùng định danh duy nhất, verdict, last_outcome và duration cộng 0.001 giây đúng một lần. Đã kiểm last_duration và last_outcome theo lịch sử tuần tự. PR-1010 có 874 lớp (872 pass, 2 fail), PR-1012 có 874 (856, 18), PR-1013 có 875 (872, 3) gồm một lớp mới. Xem cohort.csv và metrics.csv. Không suy thứ tự từ điểm.

## Nhật ký và cách chạy

Windows x64, CPython 3.9.25, pandas 1.4.4, NumPy 1.26.4, SciPy 1.10.1, scikit-learn 1.1.1. Xem logs/env03.log. Adapter được lưu tại adapter/. Các lệnh dưới đây mô tả các bước trong thư mục làm việc riêng, với checkout lrts/, biến PYTHONPATH trỏ tới compat/, PYTHONUTF8=1 và ZIP gốc ở D:/App/activemq.zip. Cần thư mục pilot và đầu ra mới. Các tệp raw, model và dữ liệu train ở máy riêng, không nằm trong gói.

~~~powershell
python -B ranges.py
python -B idx.py
python -B -u prep.py
python -B changes.py
python -B -u features.py
$env:OMP_NUM_THREADS='2'
python -B -u fit.py
Remove-Item Env:OMP_NUM_THREADS
python -B -u adapter.py
~~~
