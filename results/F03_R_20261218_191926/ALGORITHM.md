# F03-R · Kiểm tra đóng góp thuật toán

Trạng thái nghiên cứu thăm dò trên ba stage phát triển. Các kết quả dưới đây áp dụng cho một cặp thứ tự đầy đủ, chung tập test, cùng verdict và chi phí tuần tự không âm. Mỗi failure thuộc đúng một fault quan sát được. Mỗi fault có trọng số như nhau. Phân hoạch không mô tả lỗi chồng lấn, fault chưa bị phát hiện hay lịch chạy song song. Dương nghĩa là A hơn B. D là số test với APFD hoặc hai lần tổng thời lượng với APFDc. Mọi phép so sánh theo ngưỡng dùng số hữu tỉ trên tọa độ chưa chia D.

## 1. Từ phân hoạch sang bài toán gán

Đặt F(k) là tử số tối đa khi có k block. Theo lập luận đổi chỗ trong PROOF.md, chọn j có b nhỏ nhất. Mỗi block ngoài block của j giữ lại một phần tử đạt min a rồi chuyển các phần tử khác về block của j. Min b ngoài chỉ có thể tăng, min a ở tâm chỉ có thể giảm. Cách làm này giữ nguyên k. Với S gồm k−1 singleton, dᵢ=bᵢ−aᵢ, ta có

    F(k) = bⱼ + max [ Σᵢ∈S dᵢ − a_q ],  j ∉ S, q ∉ S.

Một cột bắt buộc có trọng số −aᵢ, k−1 cột giống nhau có trọng số dᵢ, hàng j bị cấm ở cột thường, mỗi hàng dùng tối đa một lần. Cột bắt buộc nhận q, một đại diện của phần còn lại. Đây là một phép quy về bài toán gán có cấu trúc. Đối chứng matching trong support.py dùng quy hoạch động theo số cột thường đã cấp và cờ đã cấp cột bắt buộc, O(m²) thời gian và O(m) bộ nhớ. Đối chứng khác trong verify_zip.py duyệt q rồi tối đa hóa tổng k−1 delta còn lại. Hai cách vẫn dùng bổ đề đổi chỗ. Chỉ vét cạn phân hoạch ở m nhỏ mới kiểm độc lập cả bổ đề.

Trừ kt và tối ưu k tự do cho gⱼ=0, gᵢ=max(0,dᵢ−t) với i khác j. Với q đã chọn, lấy mọi singleton sinh lợi trừ q. Khi đó

    H(t) = bⱼ − t + Σgᵢ − minᵢ(aᵢ+gᵢ).

H giảm nghiêm ngặt và nghiệm bằng cực đại của F(k)/k. Chi tiết loại theo trung vị và witness ở PROOF.md. Đây là cách viết chuyên biệt của tối ưu phân thức. Không cần giả sử điểm đổi nhánh của min chỉ ở dᵢ. Chi phí O(m) là số phép toán, bỏ qua độ dài bit. certificate còn gọi V4, tổng O(m log m). Khi đảo hướng chênh lệch cần đổi a,b trước phép tối ưu.

## 2. Khoảng số fault tương thích với một ngưỡng — mở rộng hậu nghiệm

Với t cố định, tập K(t) gồm mọi k sao cho F(k) ≥ kt. Tập này rỗng hoặc là một đoạn số nguyên. Để chứng minh, dùng đồ thị hai phía với một cột bắt buộc chung và m−1 cột thường. Tô hai màu các matching tối ưu cỡ k−1 và k+1. Sau khi bỏ cạnh chung, hiệu đối xứng gồm các đường và chu trình xen kẽ. Có ít nhất hai đường dư một cạnh của matching lớn. Đổi màu một đường như vậy cho hai matching cỡ k. Cột bắt buộc được cả hai phủ nên không thể là đầu mút, và vẫn được cả hai phủ sau đổi. Tổng trọng số không đổi. Do đó 2F(k) ≥ F(k−1)+F(k+1). Trừ kt giữ tính lõm. Kết luận này chỉ về k khả thi, không nói mọi điểm giữa hai giá trị chênh lệch đều đạt được.

Trong support.py, excess trả một k khả thi khi H(t) ≥ 0. Ở hai phía của k này, việc kiểm tra thuộc K có tính đơn điệu. Để tìm biên trái hoặc phải, xét các vị trí cắt sau s=k−1 phần tử lớn nhất theo (dᵢ,i), bỏ j. Chọn pivot theo hạng trung vị trong phần chưa biết. Với P là prefix, tính đúng F(k) bằng công thức V4

    bⱼ + tổng delta của P + max(−min a ngoài P, delta kế tiếp − min b trong P).

Bỏ nhánh không hợp lệ khi không có phần tử kế tiếp hoặc P rỗng. Nếu đại diện q ở P, phải thay nó bằng phần tử kế tiếp, mất d_q+a_q=b_q. Nếu q ngoài P, dùng nguyên P. Vì vậy mỗi bước chỉ giữ số lượng, tổng d và min b bên trái, min a và max d có thể chọn bên phải. j tham gia min a nhưng không tham gia max d. Khi cắt về trái, pivot trở thành phần tử lớn nhất của suffix đã loại. Khi cắt về phải, cộng prefix đến hết pivot vào trạng thái. Kiểm k=1 riêng. Trạng thái bao phủ chính xác hai miền đã bỏ, miền chưa biết giảm ít nhất một nửa mỗi bước. Chọn trung vị xác định bằng _select. Tổng O(m) phép toán và O(m) bộ nhớ cho hai biên, kể cả hòa. Liệt kê K cần thêm O(|K|). Không áp dụng lập luận này cho tập phân hoạch có ràng buộc tùy ý.

Mốc 0,02 dùng t=D/50, đổi hướng nếu hai biên đều dương. Trên PR-1012, tập K ở APFDc là {2,3}. Kết quả trả lời câu hỏi cần biết số fault chính xác đến mức nào để loại trừ đảo chiều. Tính lõm nói chung là kiến thức đã có về bài toán gán. Cần đánh giá riêng đóng góp của phép giảm và cách tìm hai biên bằng các thống kê của prefix.

## 3. Một bằng chứng chẩn đoán có loại được đảo chiều không?

Đây là phân tích hậu nghiệm. Giả sử có bằng chứng độc lập hai failure i,h cùng fault. Co cặp thành phần tử với x=min(aᵢ,aₕ), y=min(bᵢ,bₕ). Co và bung là song ánh giữa phân hoạch tuân thủ giả thuyết và phân hoạch trên m−1 phần tử. Từng min và số block không đổi. D giữ nguyên. min a và min b có thể đến từ hai test khác nhau trong cặp. Không lấy trung bình chi phí.

Sau O(m) tiền xử lý, links.py trả H cho mỗi giả thuyết riêng trong O(1) phép toán. Lưu ba giá trị nhỏ nhất của a+g kèm ID, kể cả đồng hạng, và tổng g. Nếu cặp chứa j, chọn phần tử co làm neo và g*=0. Nếu không, giữ j và đặt g*=max(0,y−x−t). b nhỏ nhất vẫn là bⱼ. Cập nhật

    Hᵢₕ(t) = bⱼ − t + Σg − gᵢ − gₕ + g*
              − min(x+g*, min ngoài {i,h} của a+g).

Chỉ loại hai ID nên ba phần tử dự trữ là đủ. Với m=2 dùng riêng x+g*. Dùng H>0 cho đảo dấu nghiêm ngặt ở t=0, H≥0 cho ngưỡng dương. Toàn bộ ma trận tam giác cần Θ(m²) phép toán, tối ưu theo kích thước khi xuất tường minh mọi phần tử. Không suy ra cận dưới này cho việc chỉ tìm một lớp cần kiểm tra. Truy vấn chỉ cần hằng số trạng thái bổ sung sau bảng dữ liệu O(m). Các cột biên độ trong links.csv cần gọi thêm upper khi kiểm chứng, không tính vào chi phí truy vấn H.

Khi đảo có thể xảy ra, lớp i bắt buộc đứng riêng trong mọi phân hoạch đảo nếu và chỉ nếu không có h nào làm truy vấn cùng fault khả thi. Chiều thuận theo định nghĩa. Chiều ngược do mọi block chứa i không đơn đều có một h như vậy. Một truy vấn khả thi chỉ cung cấp tồn tại cho một cặp, các truy vấn khác nhau có thể cần các phân hoạch khác nhau. Nhiều liên kết đồng thời phải co thành phần liên thông và giải lại. Không gán nhãn nguyên nhân dựa trên tên test.

Trong PR-1012, theo APFDc cả hai ngưỡng loại đúng 17 liên kết với ID 17. Chứng chỉ âm là singleton 17 và nhóm 17 lớp còn lại. Chính chứng chỉ này đáp ứng cả 136 giả thuyết liên kết khác. Trên APFD cả 153 liên kết đều còn khả thi riêng lẻ. Một xác minh hữu ích cho kỹ sư là kiểm tra log, stack trace và lịch sử sửa lỗi của lớp 17 với các lớp khác. Chưa có xác minh nguyên nhân như vậy.

## 4. Phá hòa

Giữ các nhóm ưu tiên nghiêm ngặt theo prio_score. Với một phân hoạch cố định, đổi chỗ một pass đứng trước một fail cùng ưu tiên để đưa fail lên trước không làm muộn hơn lần phát hiện đầu của bất kỳ fault nào. Đúng cho hạng và cho chi phí không âm. Do đó khi tối thiểu hóa A−B chỉ cần dồn fail của A về cuối, fail của B lên đầu từng nhóm, và xét mọi hoán vị của các fail cùng ưu tiên. Khi tối đa hóa thì đảo vai trò. Thứ tự nội bộ của pass không ảnh hưởng. Vì tập hữu hạn nên có thể tối ưu chung thứ tự và phân hoạch theo cả hai chiều. Với uniqueBug riêng lẻ, cho fail ngắn trước trong nhóm để tối đa hóa điểm, do phép đổi chỗ hai fail kề nhau.

ties.py kiểm 12 tổ hợp mỗi chiều trên PR-1012, một tổ hợp mỗi chiều trên hai stage còn lại. Chi phí nhân giai thừa theo số fail cùng điểm, không có tuyên bố tuyến tính cho bước này. Đây là chẩn đoán cực trị, không phải sinh thêm baseline. w0 và w1 giữ nguyên hai phân hoạch đạt cận từ thứ tự lưu. joined17 xét mọi liên kết của ID 17 trên PR-1012 và mọi k. Biên độ sau thay đổi tie không phải khoảng tin cậy và không định danh trạng thái RNG ban đầu.
