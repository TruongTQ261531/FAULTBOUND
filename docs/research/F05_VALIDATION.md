# FAULTBOUND F05 • Kiểm chứng đối chứng TCP trên dự án mới

**Gate A PASS · Gate B PASS · Gate C HOLD · Gate D PASS trong phạm vi đã chạy.** Kết quả chính được khóa ở `7f56f3e` từ các quan sát đã lưu ở `7db62f3`. Bản thảo phục vụ kiểm tra nội bộ. Gói này còn định danh kho mã, chưa kiểm tra ẩn danh. Chưa quyết định nộp EASE 2027.

**Phát hiện chính.** Trên 41 cặp lịch sử từ 6 dự án mới, cả 30 ca hai cực đồng thuận đều được chứng nhận ngay. Không quan sát được trường hợp ngăn một đồng thuận sai dấu trong đối chứng chính. Hai câu trả lời có ích đều thuộc humanize, nơi hai cực ban đầu chọn hai bên khác nhau. Dữ liệu đủ qua ngưỡng xác nhận đã khóa. Mức tác động từng thấy ở F04-E không lặp lại ở đây.

## Gate B • Một đối chứng chính

[Additional Coverage và Quickest Test First](F05_PROTOCOL.md) dùng coverage dòng mã sản phẩm và thời lượng call trung vị trên phiên bản đã sửa. Phá hòa bằng tên node pytest gốc. APFDc tính trên chi phí khi đảo đồng thời hai bản sửa, kể cả test pass. Điểm dương ủng hộ Additional Coverage. Đây là **đầu vào hồi cứu trên baseline đã sửa** với test và fixture của lần sửa muộn hơn. Chưa có bằng chứng về tính sẵn có trước quyết định CI lịch sử.

Toàn bộ 10 dự án có kết quả sàng lọc. Từ 76 cặp lịch sử giữ lại 41 cặp trên 6 dự án. Trong đó 35 cặp có ít nhất 3 failure trên 6 dự án. 82 vị trí bản sửa chỉ dùng 66 commit riêng biệt. Các cặp có thể phụ thuộc nhau.

### Ngân sách 0 trên tập lịch sử mới

Hai cột cuối chỉ đếm các ca bị giữ lại. Các hàng không có dữ liệu hợp lệ được ghi rõ. Không có mẫu số để tính tỷ lệ sai trong số bị giữ lại.

| Dự án | Sàng lọc | Đủ điều kiện | Đồng thuận | Giữ lại | Sai dấu | Vốn đúng |
|---|---:|---:|---:|---:|---:|---:|
| markdown | 10 | 0 | 0 | 0 | 0 | 0 |
| werkzeug | 1 | 0 | 0 | 0 | 0 | 0 |
| flask | 1 | 0 | 0 | 0 | 0 | 0 |
| humanize | 7 | 4 | 2 | 0 | 0 | 0 |
| python-dotenv | 8 | 6 | 3 | 0 | 0 | 0 |
| pyparsing | 9 | 0 | 0 | 0 | 0 | 0 |
| soupsieve | 10 | 7 | 7 | 0 | 0 | 0 |
| rich | 10 | 7 | 7 | 0 | 0 | 0 |
| boltons | 10 | 8 | 8 | 0 | 0 | 0 |
| yarl | 10 | 9 | 3 | 0 | 0 | 0 |
| **Tổng** | **76** | **41** | **30** | **0** | **0** | **0** |

### Ngân sách 0–3 trên tập lịch sử mới

| Ngân sách | Chứng nhận thắng | Chứng minh hòa | Chưa kết luận | Chứng nhận sai | Câu hỏi leverage lũy kế |
|---:|---:|---:|---:|---:|---:|
| 0 | 30 | 0 | 11 | 0 | 0 |
| 1 | 32 | 0 | 9 | 0 | 11 |
| 2 | 32 | 0 | 9 | 0 | 20 |
| 3 | 32 | 0 | 9 | 0 | 29 |

Ở ngân sách 0, QTF được chứng nhận thắng 28 ca, Additional Coverage thắng 2 ca. 11 ca còn lại có hai dự đoán trái dấu. Trong 11 câu hỏi đầu, DIFFERENT(0,4) ở humanize.2 và DIFFERENT(0,3) ở humanize.6 cho phép chứng nhận thêm 2 ca QTF thắng. 18 câu hỏi sau chưa giúp chốt thêm ca nào. Còn 3 ca python-dotenv và 6 ca yarl chưa kết luận. Đây là trả lời đúng mô phỏng từ nhãn can thiệp. Không chạy tối ưu hindsight cho F05.

Khi dùng riêng từng lượt đo, mỗi lượt cho 31 ca đồng thuận và giữ lại 1 ca vốn đúng, lần lượt là python-dotenv.2 và python-dotenv.3. Số chứng nhận thắng vẫn là 30/32/32/32. Các lượt đo không phải quan sát độc lập.

### Tầng dựng lại riêng

7/15 ca đủ điều kiện. Ở ngân sách 0 có 6 đồng thuận, giữ lại 1, sai dấu 0, vốn đúng 1. Đó là humanize.8, được chứng nhận sau DIFFERENT(1,2) rồi SAME(0,1). Chi tiết từng dự án, gồm các hàng 0, có trong [bảng đồng thuận](../../results/F05/agreement.csv), [bảng ngân sách](../../results/F05/budgets.csv) và bản thảo. Lọc theo panel và timing 0.

| Ngân sách | Chứng nhận thắng | Chứng minh hòa | Chưa kết luận | Chứng nhận sai | Câu hỏi leverage lũy kế |
|---:|---:|---:|---:|---:|---:|
| 0 | 5 | 0 | 2 | 0 | 0 |
| 1 | 5 | 0 | 2 | 0 | 2 |
| 2 | 6 | 0 | 1 | 0 | 4 |
| 3 | 6 | 0 | 1 | 0 | 5 |

### Thu thập và trường hợp loại

Pha online mất 1.213 giây trong giới hạn 2.400 giây. Cả 52 ca lỗi thu thập trên bản fixed được thử lại đúng một lần trong môi trường đã bổ sung phụ thuộc. So khớp toàn bộ 39 bản ghi còn lại trước và sau lượt này. Xem [biên nhận](../../results/F05/collection.json), [chẩn đoán cụ thể](../../results/F05/diagnostics.csv), [nhật ký từng cặp](../../results/F05/screen.csv) và [lý do loại theo dự án](../../results/F05/attrition.csv).

| Tầng | Sàng lọc | Lỗi thu thập hoặc tiến trình | Thiếu tín hiệu khi đảo riêng | Quá giờ | Bất ổn | Đủ điều kiện |
|---|---:|---:|---:|---:|---:|---:|
| Lịch sử | 76 | 13 | 12 | 8 | 2 | 41 |
| Dựng lại | 15 | 1 | 6 | 1 | 0 | 7 |

Các ca lịch sử bị loại do thu thập gồm 10 Markdown gặp cảnh báo thu thập pytest, 2 python-dotenv thiếu sh và 1 pyparsing thiếu matplotlib. Có 7 ca lịch sử quá giờ ở fixed và 1 ca quá giờ ở trace. Kiểm thử bất ổn hoặc quá giờ không được chạy lại để cải thiện kết quả. Tập được chọn thiên về các thay đổi có tín hiệu rõ và tách được. Không suy ra tần suất cho quần thể hoặc hiệu quả thực địa.

## Kiểm chứng và giới hạn quyết định

* [Bản thảo](F05_MANUSCRIPT.md) có ví dụ tính tay humanize.6 và phản ví dụ humanize.8 thuộc tầng dựng lại. [Bảng chi tiết](../../results/F05/cases.csv) và [witness](../../results/F05/witnesses.jsonl) chứa 576 trạng thái, 1.152 phân hoạch đạt cận. Đây là khối lượng kiểm tra trên cả hai tầng, ba cách dùng timing và bốn ngân sách, gồm cả các trạng thái sau khi đã dừng hỏi.
* [Hướng dẫn](F05_REPRODUCIBILITY.md) tách hai pha. Chạy `bash src/f05/reproduce.sh` từ thư mục gốc để kiểm tra ba manifest, 11 kiểm thử, 9 tệp xác định và 7 bảng bản thảo. Không chạy lịch sử ML hay benchmark tốc độ. [Đối chiếu nguồn](F05_COLLISION_AUDIT.md) ghi rõ các tài liệu không truy cập được và giới hạn của nhận định về tính mới.
* Gate C vẫn HOLD. Các cận mô tả từng ca. Tập điểm đạt được có thể rời rạc. Các ca chung bản sửa có thể không đồng thời đạt các cận tùy chọn. Không suy ra kiểm định hai phía từ hai đầu khoảng. Cần xem xét Gate B và kiểm tra riêng gói ẩn danh trước mọi quyết định nộp bài.

## Gate A và trình tự khóa

Mốc gốc là `2c383635e9edc4e1b0526ed1b7fa7ebac86d743a`. [Giao thức nội bộ](F05_PROTOCOL.md) ở `b630245` có trước lần thu thập trên dự án mới. Đây là khóa nội bộ trong Git. Chưa có đăng ký công khai. Mốc `bdc53fe` khóa 91 cặp và các digest trước khi thực thi kiểm thử ở nhóm dự án mới. Mốc `589f939` lưu mã đối chứng, kiểm chứng độc lập và cấu hình sửa môi trường trước khi xem điểm.

* [Pilot](../../results/F05/pilot.json) chạy hai snapshot mỗi dự án pyflakes và pycodestyle, hai phiên thường và một phiên ghi coverage mỗi snapshot. Cả bốn giữ ổn định tập ID và thứ tự gọi. Số test giữ lại lần lượt là 705, 708, 767, 761. Số có dòng sản phẩm được ghi nhận là 702, 705, 767, 761.
* [Đối chiếu jinja.0](../../results/F05/adapter.json) dùng giá trị chính xác ở bốn ngân sách. Ở ngân sách 3, DIFFERENT(0,3), DIFFERENT(1,3), SAME(2,4) tạo năm nhóm với nhóm {2,4}. Hai cạnh còn lại là (0,3) và (1,3) trên chỉ số nhóm. Cận dưới là −602766793/6856991404, cận trên là 567347999/3428495702. Cả hai khớp F04-D/E. Hai phân hoạch đạt cận sau khi bung nhóm lần lượt là {1,2,4,0} {3,5} và {3} {2,4,1,5} {0}. Điểm tham chiếu là 63406957/1714247851. Vẫn chưa kết luận được.
* `f04d.solver.interval` gọi trực tiếp `f04d.solver.kernel(mode="frontier")` qua `partial`. Mỗi thành phần SAME lấy hai cực tiểu riêng. Chỉ DIFFERENT đã chiếu thành cạnh mới được đưa vào D. UNKNOWN không tạo cạnh. Kiểm lại thành viên, quan hệ và điểm từng witness trên ID gốc. So cả hai cận với F04-B không đặt cap, so điểm tham chiếu với phép tích phân trực tiếp. Việc dùng hàm đọc dữ liệu cũ trong F04-E không thay đổi bộ giải.
* Điều kiện đã khóa gồm ít nhất 10 cặp lịch sử từ ít nhất 3 dự án mới, trong đó ít nhất 3 cặp có từ 3 failure trên ít nhất 2 dự án. Cần đủ sổ sàng lọc, kiểm chứng tất cả các cặp đủ điều kiện và không cấp chứng nhận sai. Thiếu đầu vào hoặc chỉ có cohort cũ dẫn đến BLOCKED_INPUT. Lỗi điểm hoặc witness dẫn đến FAIL_VERIFICATION và được ưu tiên xử lý trước thiếu dữ liệu.

## Dữ liệu nào trả lời được câu hỏi nào

[Sổ đối chiếu các tầng cũ](../../results/F05/inventory.json) được tính lại từ các bảng gốc khi tái lập. Với các tầng thiếu thứ tự chạy gốc hoặc coverage bên dưới, kết luận cho các đại lượng này là **không đánh giá được từ artifact offline**. Thứ tự từ điển và thứ tự băm không đại diện cho CI mặc định. Không cộng mẫu số giữa các dòng.

| Tầng | Bằng chứng lưu trữ | Giới hạn |
|---|---|---|
| F04-D Python và F04-E | `runs.json.gz` có 68 bản ghi. `histories.csv` có 336 dòng. 22 lịch sử và 6 dựng lại trên click, jinja, sqlparse, marshmallow, python-semver. Nhóm phát triển có 4 lịch sử và 6 dựng lại. Có 3 Click phụ. | Có ID băm theo thứ tự tên gốc, verdict và call time ở bốn trạng thái. Thiếu thứ tự chạy thật và coverage. |
| F04-C controlled injections | `panel.json` và `ids.json` có 30 ca giữ lại trên 5 dự án. Trong 7 dự án thiết kế, more-itertools có 12 ca phát triển và packaging có 0 ca. | Có ID, timing, kết quả can thiệp đơn/kép và hoán vị thứ hai. Thiếu thứ tự chạy thật và coverage. |
| F04-C Defects4J-multifault | `join.json` có 311 bản ghi, 141 đủ điều kiện. `timed.csv` có 3.347 dòng dữ liệu. | Tọa độ cho lexical và 404C hash, thiếu thời lượng rời của test pass, thứ tự chạy thật và coverage. |
| F04-D Closure | `closure.json` có 88 bản ghi, chỉ phiên bản 7, 21, 75 đủ điều kiện. | Tọa độ và metadata, thiếu thời lượng rời của test pass, thứ tự chạy thật và coverage. Giữ riêng với 141 ca. |
| F03-R và F04-A | `reference/F03R/`, `results/F04_A_20261218_203059/`. ABB có 146 chu kỳ, ActiveMQ PR-1012 là minh họa trong ba cặp F03-R. | Ánh xạ ABB mô phỏng. ActiveMQ dùng ML_fall fit lại. F03-A vẫn FAIL_REPLAY, không chạy lại. |

Ở [F04-E](F04E_VALIDATION.md), 19/22 ca lịch sử đồng thuận. Trong 6 ca bị giữ lại có 4 sai dấu (click.7, jinja.0, sqlparse.0, marshmallow.2) và 2 vốn đúng (click.6, python-semver.3). Hai ca đúng được chứng nhận sau một SAME, bốn ca sai vẫn chưa kết luận ở ngân sách 3. Hai lần đo riêng có 2 ca sai mỗi lần. Trong 10 ca có hai issue riêng, chỉ jinja.0 đồng thuận sai. Leverage cho 13/15/15/15 thắng được chứng nhận, còn 19 ở ngân sách 3 là khả năng khi biết trước ánh xạ. Đó là hai phân tích riêng trên lịch duration và hash cũ. Không dùng chúng làm kết quả của đối chứng mới.
