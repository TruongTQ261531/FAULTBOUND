# FAULTBOUND F04-A • Số quan hệ chung fault tối thiểu

**18/12/2026 • Thăm dò trên ABB, sau khi biết kết quả ActiveMQ.** Phân tích này tái sử dụng tọa độ F03-R và không sửa F03-A. Chưa có gói Windows F03_R_20261218_191926.zip trong phiên này. Các nhận xét về PR-1012 dựa trên báo cáo của người dùng.

## Câu hỏi

Trong mô hình phân hoạch của FAULTBOUND, nếu có thể xác nhận một số cặp failure chung fault, tối thiểu cần bao nhiêu quan hệ như vậy để bên thắng tại hai ánh xạ biên vẫn thắng với mọi cách gộp còn lại? Một nhóm r+1 failure chỉ cần r liên kết tạo cây. Mọi cặp đều được phép, mỗi liên kết tốn một đơn vị và tất cả liên kết đề xuất được giả định đúng. Chưa biết có thể xác nhận các liên kết đó trong thực tế hay không.

Với PR-1012, nếu số liệu local đúng thì số liên kết tối thiểu bằng 1. Không liên kết nào thì có phân hoạch đảo chiều. Một liên kết giữa lớp BrokerQueueNetworkWithDisconnectTest và bất kỳ lớp fail khác là đủ. Điều kiện cần để đảo chiều là lớp này đứng riêng. Đứng riêng chưa đủ để khẳng định đảo chiều. Một câu hỏi có/không về hai lớp bất kỳ không thể luôn chốt hạng khi hai biên đồng thuận nhưng vẫn có đảo chiều. Xem chứng minh trong PROOF.md.

## Dữ liệu đã chạy

Dữ liệu dẫn xuất từ [ABB atcs-data](https://github.com/yourkevin/atcs-data/tree/85bae8b6dd58ef7d49c4c15690ba628a5187d4f7) qua F03-R, gồm thứ tự theo thời lượng lịch sử, tỷ lệ lỗi lịch sử và HistGradientBoostingClassifier đã fit. Không huấn luyện lại. Cặp chính là thời lượng với ML, APFDc. Trong 436 cycle có lỗi, 281 có hai biên cùng bên thắng, 146 cho phép đảo ít nhất 0,02. Đo chi phí chứng nhận bên thắng nghiêm ngặt trên 146 cycle này.

| Hệ thống | Cycle xét | Chỉ cần 1 | Cần 2 | Cần ≥3 | Trung vị | Có một failure mà ghép với bất kỳ đối tác nào cũng đủ |
|---|---:|---:|---:|---:|---:|---:|
| Paint Control | 63 | 24 | 3 | 36 | 5 | 21 |
| IOF/ROL | 83 | 3 | 11 | 69 | 6 | 2 |
| Tổng mô tả | 146 | 27 | 14 | 105 | 6 | 23 |

Cột cuối là tập con của cột chỉ cần một liên kết. Hai hệ thống khác nhau rõ rệt. Khi chỉ giữ lần đầu của mỗi Name/cycle, 137 cycle thỏa tiêu chí, 17 cần một liên kết và 9 có failure đặc biệt như trên. Không coi các biến thể là mẫu độc lập. Nếu chỉ cần loại trừ đảo chiều ≥0,02 thay vì bảo đảm thắng nghiêm ngặt, số cycle cần đúng một liên kết tăng từ 27 lên 34 trong biến thể chính.

Phương pháp tham lam neo vào failure có tọa độ b nhỏ nhất rồi ghép lần lượt theo lợi ích giảm dần. Nghiệm chính xác tốt hơn đúng 1 ở 53/146 cycle và hòa ở 93/146. Tổng số liên kết giả định giảm 2.396 xuống 2.343, khoảng 2,21%. Đây là giới hạn có chứng minh. Không suy ra giảm tương ứng thời gian điều tra lỗi hay số lần hỏi con người.

## Nghiệm thu và giới hạn

- PROOF.md chứng minh trong mô hình đã nêu rằng có một nghiệm tối ưu chỉ cần gộp một nhóm. Hàm linear_minimum dùng O(m) phép toán và bộ nhớ với m failure đã có tọa độ. Không bao gồm xếp hạng, kiểm thử chéo hay xuất toàn bộ đồ thị cặp.
- Vét cạn 3.800 lượt cấu hình và ngưỡng, có lặp, gồm 367.480 phân hoạch bằng chứng và 6.743.000 cặp phân hoạch tương thích. Không sai khác. Thêm 250 lượt lớn hơn đối chiếu ba cách tính. Bốn tệp JSONL đầu vào khớp hash F03-R. Phân tích đủ 1.191 bản ghi thỏa điều kiện trên các cặp, metric và biến thể, không phải 1.191 cycle độc lập.
- Benchmark median 9 lượt trên 146 cycle chính, cùng đầu ra. Python tuyến tính 6,28 ms, sắp xếp 5,38 ms, Fenwick 12,77 ms cho cả lô. Ở 100.000 failure tổng hợp, tuyến tính 137,47 ms và sắp xếp 146,16 ms. Không chứng minh ưu thế tốc độ trong thực tiễn. Mỗi kích thước tổng hợp chỉ dùng một đầu vào. Đây là bài toán khác việc quét 153 giả thuyết trong F03-R.
- Mô hình coi các execution là đơn vị độc lập để gán fault, chi phí tuần tự cố định, fault có trọng số bằng nhau. Giữ nguyên một thứ tự mỗi phương pháp. Chưa kiểm tra độ bền trước mọi cách phá hòa, nguyên nhân thật, khả năng quan sát từng liên kết, hoặc tính tổng quát ngoài hai hệ thống cùng tổ chức. Không diễn giải tỷ phần cặp đủ là xác suất hỏi thành công.

## Chạy lại

Dùng Python 3.10+ và thư viện chuẩn. Từ thư mục F04A, chạy lần lượt trong thư mục đầu ra mới.

    python verify.py
    python experiment.py inputs rerun
    python bench.py inputs

Mỗi dòng inputs chứa cycle, cặp, số lỗi, mẫu số, hai vector tọa độ và kết quả V4. Trong results/certificates.jsonl, whole_component là các chỉ số 0-based cho một nhóm đủ để bảo đảm thắng. Nối phần tử đầu với từng phần tử còn lại được một cây. component_002 chỉ loại trừ đảo ≥0,02. degrees là số đối tác đủ cho mỗi failure. any_partner trong bảng tổng hợp đếm cycle có đỉnh bậc m−1. greedy_r là số liên kết theo quy tắc neo. Tệp input_hashes.txt ràng buộc byte đầu vào. Không kèm dữ liệu thô.

## Kiểm tra chéo trên ActiveMQ khi có gói Windows

    python pilot.py pilot.json

pilot.py đọc định dạng JSON của lrts_pair.py, cần comparison bằng QTF minus ML_fall refit, variant bằng LRTS-All, stage bằng single, seed bằng 0. Mỗi mục matched cần failure_index, APFDc.left, APFDc.right và APFDc.denominator đã quy đồng số nguyên. Nếu schema khác, chỉ đổi định dạng trên bản sao sau khi kiểm tra ID, hash và chiều điểm. Không suy tọa độ từ cận. Kiểm tra mọi cặp bằng phép co độc lập khi m≤30. Chỉ diễn giải trên thứ tự đã cung cấp. Không tự chạy lại ML hay tìm seed.

## Định vị nghiên cứu

Các công trình gần cần đối chiếu gồm [Cheng et al. về hai ánh xạ trong TCP](https://mir.cs.uiuc.edu/~marinov/publications/ChengETAL24LongRTP.pdf), [Ashtiani et al. về truy vấn cùng cụm](https://arxiv.org/abs/1606.02404), [quyết định với thông tin ưu tiên tối thiểu](https://www.sciencedirect.com/science/article/abs/pii/S0020025514003569) và [Eppstein–Hirschberg về chọn tập con](https://ics.uci.edu/~eppstein/pubs/EppHir-TR-95-12.pdf). Đây chỉ là rà soát định hướng. Không nhận tính mới của từng kỹ thuật cơ sở. Cần kiểm tra tương đương riêng cho bài toán chứng nhận tối thiểu.

Bước xác nhận có giá trị nhất là dùng cohort độc lập có dữ liệu ánh xạ đáng tin cậy, tách các trường hợp không đủ chứng cứ. Đo tỷ lệ liên kết đề xuất thực sự đúng, số lần kiểm tra kể cả câu trả lời phủ định, tỷ lệ quyết định đúng theo ngân sách và mức bỏ ngỏ. So với chọn ngẫu nhiên, quy tắc neo và chiến lược dùng điểm của phương pháp. Không coi chung thông báo lỗi là chung nguyên nhân. Chưa có cơ sở tuyên bố sẵn sàng EASE.
