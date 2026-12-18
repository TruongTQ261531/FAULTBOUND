# F04-A • Pilot thăm dò ngày 18/12/2026

Dùng lại bốn tệp tọa độ ABB đã khóa trong F03-R. Không dùng làm xác nhận độc lập. Đơn vị chính là mỗi execution, độ nhạy giữ hàng đầu theo Name. Cặp chính duration–ml, APFDc. Cặp và chỉ số khác chỉ là kiểm tra phụ. Không chọn cycle theo mức cải thiện. Không chạy lại training.

1. Tập quan tâm gồm các cycle mà k=1 và k=m có cùng bên thắng nghiêm ngặt nhưng có thể đảo ít nhất 0,02. Định hướng tọa độ sao cho điểm cần chặn là đối thủ trừ bên thắng ở hai đầu. Tìm số liên kết bằng nhau ít nhất buộc điểm đó <0 trên mọi phân hoạch. Báo riêng ngưỡng <0,02. Đếm cycle có ít nhất một cặp đủ, ít nhất một failure mà ghép với bất kỳ failure khác nào cũng đủ. Phân biệt hai loại kết quả.
2. So với chọn đều ngẫu nhiên một cặp (tỷ phần cặp đủ) và cách ghép failure có chênh lệch dương lớn nhất vào failure có b nhỏ nhất. Không giả định câu trả lời thật là có. Không kết luận số câu hỏi hay xác suất thành công trong vận hành.
3. Kiểm tra bằng oracle duyệt tất cả phân hoạch thật giả định và mọi phân hoạch bằng chứng nhỏ, với đồng điểm, dấu âm, ngưỡng sát biên. Kiểm tra mọi witness trả về trên ABB và tính tối thiểu bằng tìm kiếm độc lập trên nhóm nhỏ. Đo thời gian với cùng đầu ra. Chỉ công bố kết quả mô phỏng điều kiện, không khẳng định ưu tiên học thuật.
