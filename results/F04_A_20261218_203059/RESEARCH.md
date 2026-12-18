# Định vị F04-A và giới hạn của kết quả

## Một phép quy cần tính đến khi đánh giá novelty

Gọi một phân hoạch là xấu khi lợi thế của đối thủ đạt hoặc vượt ngưỡng cần chặn. Với mỗi phân hoạch xấu P, lập tập C(P) gồm các cặp nằm ở hai block khác nhau. Một tập cạnh bằng chứng E loại được P khi và chỉ khi E giao C(P) khác rỗng. Do đó E chứng nhận bên thắng khi và chỉ khi nó chạm mọi C(P) xấu. Đây là một bài toán hitting set có cấu trúc, có thể có rất nhiều ràng buộc. Nếu không có P xấu, nghiệm rỗng đủ. Nếu phân hoạch một block xấu thì C(P) rỗng và không thể chứng nhận bằng liên kết dương.

Mọi chu trình trong E đều có cạnh thừa do tính bắc cầu. Sau khi thay từng thành phần bằng cây, chi phí bằng m trừ số thành phần. Phần cần bảo vệ về mặt thuật toán là cấu trúc đặc biệt của họ phân hoạch xấu do điểm paired APFD(c) sinh ra. Bổ đề dồn nhóm và quy tắc thay nhiều nhất một thành viên trong prefix cho phép tìm một nghiệm tối ưu mà không liệt kê toàn bộ họ. Quy về hitting set không chứng minh bài toán này khó như hitting set tổng quát. Cũng không tự chứng minh tính mới.

## Đối chiếu tài liệu có mục tiêu

- [Cheng và cộng sự, ISSTA 2024, §5.1.1](https://mir.cs.uiuc.edu/~marinov/publications/ChengETAL24LongRTP.pdf#page=8) so sánh xếp hạng TCP ở hai ánh xạ. F04-A giữ cố định hai lịch chạy và hỏi cần bao nhiêu quan hệ cùng fault để loại mọi phân hoạch bất lợi còn lại. Kết quả local refit không bác bỏ kết luận tổng hợp của bài báo.
- [Ashtiani, Kushagra và Ben-David](https://arxiv.org/abs/1606.02404) xét tương tác với chuyên gia bằng câu hỏi cùng cụm. F04-A tối thiểu hóa số khẳng định dương giả định đúng. Cần phân biệt nghiệm tồn tại này với chính sách hỏi thích nghi và chi phí nhận câu trả lời không.
- [Reaching a joint decision with minimal elicitation of voter preferences](https://www.sciencedirect.com/science/article/abs/pii/S0020025514003569) và [Preferential reducts and constructs in robust multiple criteria ranking and sorting](https://link.springer.com/article/10.1007/s00291-014-0361-z) là tiền lệ cho mục tiêu quyết định với thông tin tối thiểu. So sánh ưu tiên do người ra quyết định cung cấp khác quan hệ tương đương giữa các failure. Cần kiểm cả sự khác biệt giữa tối tiểu theo bao hàm và tối thiểu về số lượng.
- [Eppstein và Hirschberg](https://ics.uci.edu/~eppstein/pubs/EppHir-TR-95-12.pdf) nghiên cứu chọn tập con kích thước cố định có trung bình trọng số lớn nhất. Chọn hạng và tối ưu tập con tuyến tính đã có tiền lệ. F04-A dùng chi phí tăng theo số liên kết, có khoản phạt do phần tử đại diện. Chưa có kết luận rằng không thể quy tiếp về một bài toán chọn đã biết.

Rà soát định hướng trên các đoạn công khai, không phải tổng quan hệ thống. Chưa xác lập quyền ưu tiên của bổ đề dồn nhóm, công thức chi phí tối thiểu hay chặn cộng một. O(m) áp dụng cho linear_minimum khi tọa độ đã căn ID, đo bằng số phép toán. Việc xuất đồ thị cặp, xác minh chéo và tính độ dài bit của số nguyên nằm ngoài phát biểu đó.

## Kiểm định thực tế còn thiếu

Cần cohort riêng có nhãn fault được xác nhận độc lập và khóa quy tắc trước khi xem hiệu ứng. Tách rõ chung fault, khác fault và chưa đủ bằng chứng. So với cặp ngẫu nhiên, neo tham lam và chiến lược dựa trên điểm ưu tiên ở cùng ngân sách. Ghi cả phản hồi âm, số bước xác minh, tỷ lệ chứng chỉ thật, tỷ lệ quyết định đúng và tỷ lệ bỏ ngỏ theo dự án. Không thay nhãn nguyên nhân bằng sự trùng nhau của thông báo lỗi. Ba stage ActiveMQ và hai hệ thống ABB hiện tại chỉ dùng cho phát triển.
