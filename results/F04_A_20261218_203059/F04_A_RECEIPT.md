# FAULTBOUND F04-A · Số liên kết chung fault tối thiểu

**Đã tái lập các kết quả xác định của gói F04-A và kiểm tra trên ActiveMQ local.** Đây là nghiên cứu thăm dò sau F03-R. Chứng chỉ đưa ra các quan hệ mà nếu đúng sẽ đủ để quyết định thứ hạng. Chưa có xác minh về nguyên nhân thật của từng failure.

Kết quả chính trên ABB là 27/146 cycle chỉ cần một liên kết. Trong 23/146 cycle có một failure đặc biệt mà nối với bất kỳ failure nào khác cũng đủ. Trên ActiveMQ PR-1012 có đúng một failure như vậy. Hai stage ActiveMQ còn lại đã xác định được bên thắng ngay khi chưa có thêm thông tin.

## ActiveMQ · QTF và ML_fall fit lại

Dùng [pilot F03-R](../F03_R_20261218_191926/pilot.json), build 1, single, d_nofilter, seed_0, APFDc. Mô hình ML local dùng 155 build train. F03-A vẫn FAIL_REPLAY khi so điểm công bố. Không fit lại, không thay thứ tự, không tìm seed. Không có stage nào bị loại.

| PR | Lớp fail | Bên thắng ở hai đầu | Liên kết tối thiểu để thắng nghiêm ngặt | Để chặn đảo ≥0,02 | Biên lớn nhất đối thủ trừ bên thắng trước → sau |
|---|---:|---|---:|---:|---:|
| 1010 | 2 | ML refit | 0 | 0 | −0,264072 → −0,264072 |
| 1012 | 18 | QTF | 1 | 1 | +0,067902 → −0,056174 |
| 1013 | 3 | ML refit | 0 | 0 | −0,251028 → −0,251028 |

PR-1012 có 17/153 cặp đủ cho cả hai ngưỡng. Cả 17 đều chứa **BrokerQueueNetworkWithDisconnectTest**. Ví dụ chứng chỉ nối lớp này với WireformatNegociationTest. Nếu hai lớp thật sự chung một fault thì QTF hơn ít nhất 0,056174 điểm khi xét mọi cách nhóm còn lại. Không có bằng chứng này, phân hoạch tách riêng lớp đầu và gộp 17 lớp khác cho phép ML hơn 0,067902 điểm. Đây là chứng minh cả tính đủ và tính tối thiểu.

Đối chiếu thêm với biên phá hòa F03-R. Cùng phân hoạch đảo trên vẫn đảo với mọi cách phá hòa hợp lệ. Khi gộp lớp ID 17 với bất kỳ lớp khác, cận thấp nhất của QTF trừ ML vẫn dương qua 204 tổ hợp liên kết và thứ tự cực trị mỗi chiều. Do vậy kết luận cần một liên kết trên PR-1012 bền với phá hòa trong nhóm cùng điểm. Kết quả này dựa vào các biên đã lưu trong [ties_by_k.csv](../F03_R_20261218_191926/ties_by_k.csv), không mở rộng sang ABB.

Nếu lấy đều một cặp trong 153 cặp thì 11,11% là cặp có tính đủ theo mô hình. Không biết xác suất cặp ấy thật sự chung fault. Một câu hỏi có/không không bảo đảm luôn quyết định được bên thắng. Nhánh có chứa phân hoạch một fault, nhánh không chứa phân hoạch mỗi failure một fault. Phân hoạch đảo chiều thuộc một trong hai nhánh nên ít nhất một nhánh vẫn bất định.

[Chi tiết pilot](pilot.json) · [Tổng hợp theo stage](activemq.csv) · [Tất cả cặp, cả hai ngưỡng](activemq_pairs.csv) · [Kiểm tra phá hòa](active_check.json)

## ABB · APFDc, thời lượng lịch sử so với ML

Dùng bốn tệp tọa độ F03-R. Đơn vị chính là execution. Trong 436 cycle có failure, 281 có cùng bên thắng nghiêm ngặt ở hai đầu. Có 146 cycle trong 281 cycle này cho phép đối thủ hơn ít nhất 0,02 ở một phân hoạch. Đây là tập xét chính. Không lấy số cycle có lợi cho thuật toán làm điều kiện chọn.

| Nguồn all | Cycle | 1 liên kết | 2 | ≥3 | Trung vị | Có đỉnh nối ai cũng đủ | Tỷ phần cặp đủ trung bình |
|---|---:|---:|---:|---:|---:|---:|---:|
| Paint Control | 63 | 24 | 3 | 36 | 5 | 21 | 18,470% |
| IOF/ROL | 83 | 3 | 11 | 69 | 6 | 2 | 1,473% |
| Gộp mô tả | 146 | 27 | 14 | 105 | 6 | 23 | 8,807% |

Tỷ phần cặp đủ được tính riêng trong từng cycle rồi lấy trung bình, tương ứng chọn đều cycle trước rồi chọn đều cặp. Nếu gộp mọi cặp rồi mới chia, tỷ phần chỉ 0,0240% vì cycle lớn có nhiều cặp hơn. Cả hai đều giả định liên kết được chọn là đúng. Cột đỉnh đặc biệt đếm cycle có ít nhất một đỉnh bậc m−1, là tập con của cột một liên kết.

| Biến thể ABB duration–ML | Tiêu chí cho đối thủ | Cycle | Chỉ cần 1 | Có đỉnh đặc biệt | Tổng tối ưu | Tổng neo tham lam | Tối ưu hơn 1 |
|---|---|---:|---:|---:|---:|---:|---:|
| all | < 0 | 146 | 27 | 23 | 2.343 | 2.396 | 53 |
| all | < 0,02 | 146 | 34 | 25 | 2.133 | 2.162 | 29 |
| first | < 0 | 137 | 17 | 9 | 1.654 | 1.698 | 44 |
| first | < 0,02 | 137 | 20 | 9 | 1.518 | 1.554 | 36 |

Với thắng nghiêm ngặt, tối ưu hòa neo ở 93/146 cycle, giảm đúng một liên kết ở 53 cycle. Tổng giảm 2,21%. Không quy đổi ra số giờ, số câu hỏi hay hiệu quả xử lý sự cố. Biến thể first chỉ giữ execution đầu theo Name trong mỗi cycle và dùng lại kết quả fit sẵn. Hai biến thể không phải mẫu độc lập. Cả hai hệ thống ABB cùng tổ chức.

[Bảng chính](primary.csv) · [Các cặp phương pháp và metric phụ](rerun/summary.csv) · [Chứng chỉ gốc của lần chạy](rerun/certificates.jsonl) · [So sánh từng trường hợp](baselines.csv)

## Kiểm chứng

- Hai tệp đầu vào F04-A đã đọc, README trong ZIP giống từng byte với báo cáo ngoài. Đã kiểm SHA256SUMS, 4/4 tọa độ ABB trùng từng byte với dữ liệu F03-R trên máy. ZIP Windows F03-R có 52 tệp, khớp thư mục local. Chương trình verify_zip.py đối chiếu lại 12 witness với sáu thứ tự F03-A và 628 dòng liên kết.
- verify.py kiểm 3.800 cấu hình và ngưỡng, 367.480 phân hoạch bằng chứng và 6.743.000 cặp phân hoạch tương thích, thêm 250 ca lớn, không sai khác. test_pilot.py qua 283 kiểm tra schema bằng ABB, không tính là pilot ActiveMQ.
- Kiểm tra lại 5.196 bản ghi, 1.191 đủ tiêu chí, 2.382 chứng chỉ ở hai ngưỡng. Trong đó 145 bản ghi có m≤7, kiểm bằng vét cạn mọi phân hoạch bằng chứng và mọi phân hoạch fault tương thích. Không coi 1.191 bản ghi là cycle độc lập.
- Kiểm chéo độc lập với mã F03-R cho mọi chứng chỉ và 6.396.842 phép kiểm cặp ABB tính cả hai ngưỡng. Với mỗi nghiệm r, xác nhận biên tối đa sau khi co và kiểm không có nghiệm r−1 bằng cách duyệt đại diện có y nhỏ nhất của nhóm chứa min a, bù các thành viên hợp lệ theo gain rồi tính lại H. Tính đơn điệu của co nhóm loại tiếp mọi chi phí thấp hơn. Đối chứng lớn dùng chung bổ đề dồn nhóm, không phải chứng minh độc lập bổ đề. Kiểm riêng 314 phép co cặp ActiveMQ bằng cận mọi k, bao gồm cả trường hợp chi phí 0.
- Năm tệp kết quả xác định trùng bản tham chiếu khi chuẩn hóa xuống dòng. Hash bản Windows và gốc nằm trong [audit.json](audit.json). Thời gian máy không phải tiêu chí khớp.

## Benchmark local

Windows x64, Python 3.11.4, AMD Ryzen 5 7235HS, 4 nhân 8 luồng. Trung vị 9 lượt, ms. So cùng đầu vào và cùng yêu cầu trả về chứng chỉ có chi phí tối thiểu. Các nghiệm có thể khác thành viên. Đã kiểm chi phí và tính đủ trước đo.

| Nguồn | Tuyến tính | Sắp xếp | Fenwick |
|---|---:|---:|---:|
| Lô ABB chính 146 cycle | 15,647 | 13,585 | 31,602 |
| Tổng hợp m=18 | 0,041 | 0,033 | 0,065 |
| Tổng hợp m=1.000 | 2,033 | 1,510 | 6,037 |
| Tổng hợp m=10.000 | 24,123 | 31,546 | 122,426 |
| Tổng hợp m=100.000 | 255,364 | 244,046 | 1.419,673 |

Bản sắp xếp nhanh hơn trên lô ABB. Chỉ một đầu vào cho mỗi kích thước tổng hợp, và các phương pháp đo theo thứ tự cố định. p95 nearest-rank trùng mẫu lớn nhất khi chỉ có chín lượt. Không có bằng chứng ưu thế tốc độ ổn định. [Mẫu đo](bench.json) · [Tổng hợp](benchmark.csv)

## Phạm vi kết luận

Chi phí là số cạnh trong các cây nối thành phần, mỗi cạnh được giả định đúng và tốn một đơn vị, mọi cặp đều được phép. Mô hình chỉ xét phân hoạch với một fault cho mỗi failure, trọng số bằng nhau và thời lượng tuần tự cố định. Một thành phần r+1 phần tử có thể nối bằng r cạnh từ phần tử đầu. Nghiệm chi phí 0 nghĩa là không cần thêm bằng chứng. Trường hợp không khả thi khác chi phí 0.

Xem [chứng minh](code/PROOF.md), [đối chiếu nghiên cứu](RESEARCH.md) và [lệnh chạy](RUN.md). Chưa có cohort độc lập kèm nhãn nguyên nhân đáng tin để đo tác dụng thực tế, chi phí câu trả lời phủ định hoặc tỷ lệ quyết định đúng. Không dùng chung thông báo lỗi làm nhãn. Chưa xác lập quyền ưu tiên thuật toán hay mức sẵn sàng nộp EASE.
