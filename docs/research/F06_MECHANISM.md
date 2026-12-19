# Gate 2 • Cùng ca, cùng lượt đo, thay một yếu tố

Phạm vi là **phân tích độ nhạy trong cohort F05**. [Khóa nội bộ](F06_PROTOCOL.md) có trước các cấu hình M/S/T/O. Đối chứng F05 vẫn là Additional/QTF trên APFDc. Các phép đo fixed và AB đều hồi cứu. Mẫu số 41 cặp lịch sử và 7 cặp dựng lại giữ riêng. X1 thiếu ID thô hoặc hoán vị đúng tiền tố F04D trên cả 41/7. X2 thiếu trace coverage trên cả 22/6 của F04-D. [Hai ô đều bị chặn](../../results/F06/cross_cells.csv). Không thể tách nguyên nhân chênh lệch giữa F04 và F05.

## 41 ca lịch sử, trung vị, chưa hỏi

Cột “Ngược” đếm các ca đồng thuận có ít nhất một phân hoạch khả thi cho dấu ngược. “Giữ đúng” và “Giữ sai” so dự đoán đồng thuận bị giữ lại với nhãn can thiệp. “Một hòa” và “Đối dấu” mô tả hai cực. Số ca hai cực cùng hòa, số chứng minh hòa, số chỉ phản bác bằng hòa và số chứng nhận sai đều bằng 0 ở mỗi dòng dưới đây.

| Cặp và thước đo | Đồng thuận | Ngược | Giữ đúng | Giữ sai | Một hòa | Đối dấu | Chứng nhận A / B | Chưa rõ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| F05 Additional/QTF APFDc | 30 | 0 | 0 | 0 | 0 | 11 | 2 / 28 | 11 |
| M Additional/QTF APFD | 38 | 19 | 14 | 5 | 1 | 2 | 17 / 2 | 22 |
| S CA-Add/QTF APFDc | 20 | 6 | 3 | 3 | 0 | 21 | 4 / 10 | 27 |
| T Additional/Total APFD | 29 | 9 | 8 | 1 | 0 | 12 | 14 / 6 | 21 |
| O QTF/Observed APFDc | 37 | 6 | 6 | 0 | 0 | 4 | 29 / 2 | 10 |

**M** giữ hai lịch, chuyển từ midpoint có trọng số thời lượng sang hạng đơn vị. Trong 30 ca đã chốt ở F05, 17 vẫn chốt được, 7 đồng thuận đúng bị giữ, 4 đồng thuận sai, 1 có một cực hòa và 1 có hai dấu trái nhau. Trong 11 ca còn lại, 2 được chứng nhận, 7 giữ đúng, 1 giữ sai và 1 vẫn đối dấu. “Vẫn chốt được” chỉ nói về trạng thái, bên thắng có thể thay đổi. Tổng 5 đồng thuận sai gồm boltons.0, boltons.3, boltons.4, humanize.2, soupsieve.6.

**S** giữ QTF và chi phí AB, ưu tiên gain theo chi phí fixed. Trong 30 ca đã chốt, 13 vẫn có chứng nhận, 3 giữ đúng, 3 giữ sai và 11 đối dấu. Trong 11 ca còn lại, 1 được chứng nhận và 10 vẫn đối dấu. Cả 3 đồng thuận sai thuộc cùng ba ca boltons ở M. Không cộng các lần quan sát lặp. Ở ngân sách 3, các đồng thuận sai được nêu ở M và S vẫn chưa kết luận. Không có chuyển đổi từ dự đoán sai thành chứng nhận sai.

T và O là độ nhạy phụ. Observed là thứ tự gọi cục bộ ở fixed lượt đầu, không chứng minh được thứ tự CI lịch sử. T giữ nguyên hai lịch và không dùng thời lượng khi chấm. Ba dòng thời lượng của T vì thế lặp cùng thông tin.

## Kiểm tra bằng tay

* **Đồng thuận sai có witness mới.** boltons.0, M, trung vị. Theo chỉ số failure gốc, a = (130,220,327,270,349), b = (427,24,15,52,27), N = 510. Một khối cho −115/510 và mọi singleton cho −751/2550. Cả hai chọn QTF. Với {0} | {1,2,3,4}, đóng góp là 427−130 và 15−220. Hiệu là 92/1020 = 23/255, nghiêng về Additional. Đây cũng là nhãn can thiệp và cận trên. Cận dưới −74/153 khiến bộ kiểm chứng từ chối kết luận.
* **Witness ngược dù dự đoán vốn đúng.** python-dotenv.0, M, trung vị. Hai cực chọn Additional. Phân hoạch {0,1} | {2} cho (55−46+59−77)/(2×286) = −9/572. Nhãn {0} | {1,2} lại cho 19/286. Có thể phản bác tính tất yếu của dự đoán dù dự đoán trùng nhãn tham chiếu.
* **Chứng nhận không cần hỏi.** boltons.1, M, trung vị, có hai failure với a = (243,130), b = (452,439), N = 506. Hai phân hoạch duy nhất cho 259/506 và 309/506. Cận dưới dương nên Additional thắng nghiêm ngặt.

Hai ví dụ sau có chỉ số và ID gốc trong [examples.json](../../results/F06/examples.json). Cả ba có trong [traces.jsonl](../../results/F06/traces.jsonl). Không cần đưa ví dụ F04-E vào F06.

## Độ nhạy và sổ kiểm chứng

M có 5, 5, 6 đồng thuận sai theo thứ tự Median, Run 1, Run 2. Sáu ở Run 2 gồm 5 đảo dấu và 1 dự đoán thắng khi tham chiếu hòa. S có 3, 5, 5. Đây là cùng 41 cặp. Không tính ba lượt thành ba mẫu độc lập. Trên **7 ca dựng lại**, trung vị M có 5 đồng thuận, giữ 1 sai, 4 thắng được chứng nhận. S có 3 đồng thuận, giữ 0, chứng nhận 3. Không dùng tầng này để bổ sung mẫu lịch sử.

[Chuyển từng ca](../../results/F06/transitions.csv) giữ cả hai dấu, hướng chứng nhận và nhãn trước/sau. [Ma trận đủ cả số 0](../../results/F06/transition_counts.csv) có bảy trạng thái mỗi chiều. [Bảng theo cấu hình](../../results/F06/summary.csv) và [theo dự án](../../results/F06/projects.csv) tách cả bốn ngân sách. Sau ngân sách 0, kết quả mô tả toàn bộ quy trình gồm lịch, thước đo và transcript leverage riêng. [Dữ liệu từng trạng thái](../../results/F06/cases.csv) lưu số câu hỏi thực dùng lũy kế, kể cả khi đã dừng. Xem [đối chứng](../../results/F06/baseline.csv) riêng.
