# FAULTBOUND F06 • Kết quả và cách kiểm chứng

**Kết quả chính của F05 vẫn giữ nguyên.** Ở trung vị, chưa hỏi, Additional/QTF trên APFDc có 30 đồng thuận và chứng nhận được cả 30. Khi chỉ đổi sang APFD, 5 trong số 38 đồng thuận chọn sai bên theo nhãn can thiệp. Khi chỉ đổi lịch đầu sang CA-Add, con số là 3 trong 20. Ba ca sau đều là boltons.0, boltons.3 và boltons.4, cùng xuất hiện trong nhóm 5 ca. Không ghi nhận chứng nhận sai. Tất cả các so sánh F06 là hậu nghiệm trên dữ liệu đã có. **Gate C HOLD.**

## Trình tự

| Gate | Điều kiện đã kiểm tra | Đầu mối |
|---|---|---|
| 1 | Khóa ở 6c34318, đối chiếu 576 trạng thái F05 và 2.304 witness từ D và B. Ca biên có hai cực hòa nhưng cận −1/8 và +1/8. | [Giao thức](F06_PROTOCOL.md), [biên nhận](../../results/F06/gate1.json), commit 0c2a7b2 |
| 2 | 4 cấu hình × 48 ca × 3 timing × 4 ngân sách cho 2.304 lượt kiểm tra và 9.216 witness. X1 và X2 riêng lẻ BLOCKED_INPUT. | [Cơ chế và ví dụ](F06_MECHANISM.md), [biên nhận](../../results/F06/gate2.json), commit 9c245c8 |
| 3 | Vét cạn hai miền hữu hạn, kiểm 987 dòng ở ngân sách 0. Không có mâu thuẫn. Khớp cả 1.068 trạng thái clean lưu ở F04-D. | [Bổ đề](F06_SCREEN_THEORY.md), [biên nhận](../../results/F06/gate3.json), commit 4d2110f |
| 4 | 47 nhóm riêng × 4 ngân sách × 2 trọng số = 376 hàng. Chỉ nghiệm thu khi lệnh tái lập kết thúc với Gate 4 PASS. | [Cận](../../results/F06/means.csv), [kiểm tra số học](../../results/F06/gate4.json), [đối chiếu tiền lệ](F06_COLLISION_AUDIT.md) |

Số lượt kiểm tra phần mềm bao gồm đo lặp và trạng thái được giữ nguyên sau khi dừng. Không dùng số lượt làm mẫu số nghiên cứu. Thiếu tên node gốc ở F05 và trace dòng mã ở F04-D khiến X1 và X2 không thực hiện được. Phạm vi kết luận là **độ nhạy trong cohort F05**.

## Kết quả từng ca và độ nhạy

Tập lịch sử gồm 41 cặp trên 6 dự án. Tại trung vị, các số theo thứ tự ngân sách 0 / 1 / 2 / 3. “Thắng” gồm cả hai hướng. Mỗi câu hỏi được lựa chọn bằng leverage, sau đó mới tra nhãn để mô phỏng câu trả lời đúng. Dừng ở thắng hoặc hòa có chứng nhận. Sau ngân sách 0, so sánh toàn bộ quy trình vì transcript có thể khác nhau.

| Lịch A / B | Điểm | Chứng nhận thắng | Chứng minh hòa | Chưa rõ | Chứng nhận sai | Câu hỏi thực dùng lũy kế |
|---|---|---|---|---|---|---|
| F05 Additional / QTF | APFDc | 30/32/32/32 | 0/0/0/0 | 11/9/9/9 | 0/0/0/0 | 0/11/20/29 |
| M Additional / QTF | APFD | 19/22/25/27 | 0/0/0/0 | 22/19/16/14 | 0/0/0/0 | 0/22/41/57 |
| S CA-Add / QTF | APFDc | 14/21/23/25 | 0/0/0/0 | 27/20/18/16 | 0/0/0/0 | 0/27/47/65 |
| T Additional / Total | APFD | 20/24/28/30 | 0/0/0/0 | 21/17/13/11 | 0/0/0/0 | 0/21/38/51 |
| O QTF / Observed | APFDc | 31/36/39/40 | 0/0/0/0 | 10/5/2/1 | 0/0/0/0 | 0/10/15/17 |

Ở M, Run 2, cần phân biệt hai ca. Với humanize.6, cận là [0, 35/432]. Có thể bác bỏ thắng nghiêm ngặt bằng hòa, không có witness mang dấu ngược. Với python-dotenv.5, hai cực dự đoán thắng trong khi tham chiếu hòa. Đó là dự đoán sai, không phải đảo dấu tham chiếu. [Bảng theo nhóm](../../results/F06/summary.csv) giữ riêng hai hiện tượng này, kể cả số 0.

## Cận ngoài cho hiệu trung bình A trừ B

Với mỗi ca i và phân hoạch tương thích đang xét, $L_i\leq \Delta_i\leq U_i$. Nhân từng dòng với trọng số cố định không âm rồi cộng, ta có

$$
\sum_i w_i L_i\ \leq\ \sum_i w_i\Delta_i\ \leq\ \sum_i w_i U_i.
$$

Theo ca dùng $w_i=1/M$. Theo dự án dùng $w_i=1/(J n_j)$ với J dự án có mặt trong đúng nhóm và $n_j$ ca của dự án j. Chỉ cần bất đẳng thức điểm một, không giả định các ca độc lập hay đạt đồng thời các đầu mút. Điểm tham chiếu được kiểm nằm trong cận. Nếu cận chứa 0 thì chưa chứng nhận được hướng, không suy ra tồn tại tổ hợp hòa hay đảo dấu. Đây là cận ngoài trên benchmark cố định. Không phải khoảng tin cậy và không suy rộng quần thể.

**41 ca lịch sử, trung vị.** Làm tròn để đọc, mọi quyết định dựa trên phân số chính xác. Mỗi dòng dùng đúng lịch và thước đo của ký hiệu trong bảng trên.

| Cấu hình | Ngân sách | Theo ca | Theo dự án | Hướng chứng nhận ở cả hai |
|---|---:|---:|---:|---|
| F05 | 0 | [−0.51951, −0.13735] | [−0.48695, −0.12142] | QTF |
| M | 0 | [−0.02452, 0.45297] | [−0.03142, 0.41973] | Chưa rõ |
| M | 1 | [0.01694, 0.43909] | [0.00894, 0.40479] | Additional |
| S | 0 | [−0.36546, −0.00735] | [−0.33641, −0.00314] | QTF |
| S | 1 | [−0.33527, −0.02404] | [−0.30801, −0.02057] | QTF |
| T | 0 | [−0.08873, 0.24656] | [−0.06846, 0.25635] | Chưa rõ |
| O | 0 | [0.39037, 0.67509] | [0.34028, 0.62050] | QTF |

Ở M, ngân sách 1 cho cận dưới dương theo ca ở cả ba timing. Theo dự án, Run 2 còn có cận dưới −0.00256 và phải đến ngân sách 2 mới chứng nhận được hướng. Ở S, ngân sách 0 cho cận trên âm ở trung vị, nhưng Run 1 theo dự án và Run 2 theo cả hai trọng số đều chứa 0. Đến ngân sách 1 cả hai trọng số ở cả ba timing đều chứng nhận QTF trên cặp S. Chứng nhận cho trung bình không xác định được bên thắng cho từng ca.

## Tái lập từ thư mục gốc

Linux, Bash, GNU coreutils, awk, find và Python 3. Không cần pip, Git, Internet hay thực thi test của dự án thượng nguồn.

```sh
bash src/f06/reproduce.sh
```

Có thể đặt PYTHON thành đường dẫn trình thông dịch. Script tự tìm python3 trước python, so checksum nguồn, chạy lại kiểm thử và đối chiếu tệp ở từng gate trước khi chuyển bước. Kết quả được dựng lại trong thư mục tạm. Bất kỳ lỗi nào dừng ở FAIL_VERIFICATION. Manifest được dựng lại từ các tệp kết quả mới sinh cùng mã, kiểm thử và tài liệu tĩnh đã xác minh. Xem [manifest](../../results/F06/SHA256SUMS).

### Cách truy ngược

* Các đường dẫn dưới đây thuộc `results/F06/`. Ghép theo panel, config, timing, case và budget. D0 chỉ duration/hash F04-D. C0 chỉ lexical/404C hash ở hai tầng riêng. Stored là lượt duy nhất có sẵn. Tên project là tiền tố đường dẫn cho C0.
* `baseline.csv`, `cases.csv`, `controls.csv` lần lượt chứa F05, bốn cấu hình mới và các đối chứng cũ. Hai dấu cực biên luôn mô tả tình huống chưa hỏi. `wrong_guess` so dự đoán ban đầu với tham chiếu. `contrary` và `zero_only` xét bằng chứng ở ngân sách hiện tại. Chỉ dùng b=0 để phân rã đồng thuận ban đầu. `classification` ưu tiên chứng nhận hiện hành. `verifier_decision` ghi riêng A, B, proved_tie và unresolved.
* Các tệp tương ứng `baseline.jsonl`, `traces.jsonl`, `controls.jsonl` chứa tọa độ và bốn bước. Mỗi witness dùng chỉ số failure gốc từ 0. Với Python, ids là digest của các failure, failures là vị trí của chúng trong bộ ID lưu trữ, orders là hai hoán vị trên toàn bộ ID. Các cạnh dùng chỉ số nhóm sau khi gộp SAME. Khóa D và B trong witnesses chỉ hai bộ giải. Mỗi bộ trả phân hoạch cận dưới trước, cận trên sau. Với transplants và Closure chỉ kiểm được tọa độ lưu trữ.
* `transitions.csv` so từng ca với F05 ở b=0. `transition_counts.csv` giữ đủ 7×7 ô cho từng cấu hình, tầng và timing. `projects.csv` là phân rã theo dự án. `screen.csv` và `fallback.csv` tách hai vai trò kiểm chứng. `means.csv` và `project_means.csv` lưu đủ phân số cùng cột thập phân để đọc. `uncertified` bao gồm trường hợp hai cận đều bằng 0.
