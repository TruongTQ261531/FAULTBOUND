FAULTBOUND F04-D · Đối chiếu lý thuyết và bàn giao cho Codex Cloud
Ngày 19/12/2026 · Checkpoint 37ada6b · Phân tích độc lập, chưa sửa repository.

Quyết định đề xuất — Có thể bắt đầu viết bản thảo EASE Research Papers. Giữ quyết định nộp ở mức có điều kiện. Cần cho người đọc thấy đóng góp nào đến từ mô hình kiểm thử, bổ đề nào cho phép nén dữ liệu và kết quả nào được kế thừa. Chưa có cơ sở tuyên bố ưu tiên tuyệt đối hay chấm 9/10.
1. Ba đối chiếu ảnh hưởng trực tiếp đến bài
Nguồn gốc	Có thể sử dụng trực tiếp	Phần cần tự chứng minh
Lokshtanov, Marx, Saurabh, Theorem 6.1	Dưới ETH, Chromatic Number với bảng màu biến thiên và phủ đỉnh kích thước k không có thời gian 2^o(k log k) nhân đa thức.	Chuyển một đồ thị sang hai lịch kiểm thử hợp lệ với ngưỡng 0 và chi phí bằng nhau.
Araújo và cộng sự, IPEC 2018, phần 1	Một lớp màu có chi phí cực đại của một trọng số vô hướng. Tham số đối ngẫu đo phần tiết kiệm so với tổng trọng số.	Chi phí có dấu của FAULTBOUND là hiệu của hai cực đại trừ phí mỗi lớp. Không thể lấy ngay định lý một cực đại để khẳng định cận theo k+t. Chưa loại trừ cách mã hóa khác.
Björklund, Husfeldt, Koivisto, mục 3.3–3.4, Theorem 4	Max Weighted Partition cho phép các hàm riêng theo từng phần, phần rỗng, điểm nguyên âm và dựng nghiệm. Với h phần tử, L hàm và biên độ M, thời gian O*(2^h L² M).	Phải chứng minh cách thay n đỉnh bằng h đỉnh lõi, xử lý phần ngoài lõi và phục hồi phân hoạch hợp lệ. Thừa số M phụ thuộc giá trị số.
Đây là đối chiếu có mục tiêu. Ba công trình trên chưa giải quyết câu hỏi có tồn tại công trình khác đã nêu chính xác bổ đề nén cho chi phí có dấu này hay chưa.
2. Cận dưới viết gọn cho bài
Dẫn Định lý 6.1. Cho G, một phủ X kích thước k và ngân sách màu ℓ. Xử lý trực tiếp trường hợp tầm thường để ℓ không vượt số đỉnh. Thêm một test fail s xung đột với toàn bộ G và u+1 test pass khác nhau. Lịch A chạy pass đầu tiên, G, s, rồi các pass còn lại. Lịch B chạy G cùng thứ tự, tất cả pass, rồi s. Mỗi test tốn một đơn vị. Mọi khối của G cho −1, s cho u và buộc đứng riêng. Với c khối của G, chênh lệch là (u−c)/(D(c+1)), D=|V(G)|+u+2. Biểu thức giảm nghiêm ngặt theo c, nên cận trên đạt tại χ(G). Chọn u=ℓ+1 cho U>0 và u=ℓ cho U≥0. Phủ mới X∪{s} có k+1 phần tử. Công thức APFDc cùng chi phí cho đúng tỷ số này.

Do đó chuyển được cận ETH sang bài toán dấu trên lịch hợp lệ. Đặt phần tự quy từ 3-SAT ở phụ lục làm chứng minh độc lập nếu cần. Cận khớp cấp số mũ của F04-C khi chỉ xét k. Chưa có cận dưới khớp cơ số 3 theo k+t. Xem chứng minh gốc của dự án.
3. Hệ quả đề xuất cho APFD
Áp dụng sau bổ đề nén F04-D. Ký hiệu C là lõi gồm phủ X và s đỉnh neo, h=k+s≤k+t. R là toàn bộ đỉnh ngoài lõi. Không cần giảm số cột để suy ra cận tiệm cận này. Ký hiệu n là số đỉnh sau co SAME và N là tổng số test kể cả pass.

Với mỗi tập độc lập khác rỗng S đặt w(S)=q(min b−min a)−p. Đặt gᵢ=max(0,w({i})) cho i thuộc R. Tách hằng số G₀ bằng tổng gᵢ trên R. Tạo L=h+|R| hàm trên các tập con của C. Mọi hàm cho điểm 0 trên tập rỗng.
1. Tạo h hàm giống nhau, mỗi hàm cho w(S) khi S độc lập và khác rỗng.
2. Với mỗi i thuộc R tạo một hàm cho w(S∪{i})−gᵢ khi S khác rỗng và S∪{i} độc lập.
3. Gọi B≥1 là một cận trên trị tuyệt đối mọi điểm hợp lệ. Gán −(2h+1)B cho mọi lựa chọn cấm. Có nhiều nhất h phần khác rỗng. Một phần cấm khiến tổng nhỏ hơn −hB, trong khi h phần đơn hợp lệ đạt ít nhất −hB. Nếu h=0, trả G₀ trực tiếp.
Chứng minh. Trong mỗi khối có đỉnh lõi, giữ phần lõi và nhiều nhất một đỉnh ngoài lõi cần thiết để đạt min a. Loại các đỉnh ngoài khác chỉ có thể tăng min b khi min a giữ nguyên. Mỗi khối chỉ chứa đỉnh ngoài lõi có điểm không vượt gᵢ của một đỉnh đạt min a trong khối. Các đỉnh chưa dùng khác có gᵢ không âm. Vì vậy tổng cực đại của các hàm trên cộng G₀ ít nhất bằng tối ưu gốc. Ngược lại, mỗi phần mang hàm riêng của i sử dụng i tối đa một lần. Gắn i vào phần khác rỗng được giao. Đưa các đỉnh chưa dùng có gᵢ dương thành khối riêng. Đưa đỉnh còn lại vào khối chứa đỉnh neo j đã chọn theo thứ tự bⱼ≤bᵢ và N(i)⊆N(j). Không phát sinh cạnh xung đột và min b không giảm, nên điểm không giảm. Hai chiều cho đẳng thức và cách dựng nghiệm. Phần rỗng được phép theo định nghĩa k-partition trong mục 3.3 của bài gốc.

Phạm vi. Áp dụng Định lý 4 với M=(2h+1)B. Trong APFD, tọa độ hạng nằm trong [1,N]. Khởi tạo ngưỡng 0 rồi cập nhật theo V(P)/|P| như F04-D. Mỗi lần |p|≤nN, 1≤q≤n nên B có thể lấy 4nN+1. Có số lần gọi đa thức mỗi hướng. Do đó toàn khoảng APFD có cận O*(2^(k+t)) kèm nghiệm. Với APFDc nguyên có tổng thời lượng bị chặn đa thức cũng suy ra kết quả tương tự. Nếu thời lượng mã hóa nhị phân tùy ý, M có thể tăng theo cấp số mũ của độ dài bit. Giữ O*(3^(k+t)) của F04-D cho trường hợp tổng quát. Kết quả này là hệ quả suy ra từ hai nguồn, chưa có benchmark cho thuật toán nhanh và chưa xác lập quyền ưu tiên.
4. Kiểm tra độc lập
Chạy python3 check_f04d_partition.py bằng Python 3.12.16. Duyệt mỗi đồ thị đơn gán nhãn có từ một đến năm đỉnh, chọn một phủ tối thiểu, chạy sáu cấu hình gồm hai hướng xếp hạng tại ngưỡng 0, ngưỡng dương và âm, tọa độ lặp và một ca điểm dương đồng nhất. Đối chiếu trực tiếp phân hoạch gốc với đa thức bao hàm–loại trừ theo các phần có nhãn, bỏ các lựa chọn bị cấm. Hệ số ở tổng kích thước h sau khi buộc phủ hết lõi loại mọi giao nhau.
Kiểm tra	Kết quả
Đồ thị	1.099
So sánh điểm tối ưu	6.594
Có ít nhất một đỉnh ngoài lõi	6.110
Lõi rỗng	9
Tối ưu đúng bằng 0	398
Sai lệch	0
Mã nhỏ này tính đa thức trực tiếp, chưa dùng biến đổi nhanh, chưa kiểm tra dựng nghiệm. Sáu cấu hình trên từng đồ thị không bao phủ hết mọi hoán vị, tọa độ và phủ. Kết quả độc lập với số liệu chạy trong repo.
5. Cách trình bày thực nghiệm
Theo bảng gốc, trên 22 cặp lịch sử giữ lại, hai giả định biên cùng chọn một bên ở 19 ca. Trong 19 ca, 13 có chứng nhận ngay, 6 bị giữ lại, gồm 4 sai theo nhãn can thiệp và 2 đúng. Cả 4 ca sai vẫn chưa kết luận sau 3 câu hỏi. Đó là lợi ích ngăn kết luận thiếu căn cứ kèm đánh đổi về số quyết định, chưa chứng minh khôi phục đúng 4 bên thắng. Báo cáo ngưỡng 0/1/2/3 tương ứng 13/15/15/15. So sánh thứ tự theo thời lượng với thứ tự băm cố định. Không gán 4/19 cho mọi chính sách TCP, lỗi đồng thời ngoài vận hành hay QTF so với ML. Nêu rõ 1 ca đồng thuận sai trong 10 cặp đối chiếu được hai issue. Mốc 25,20 lần thuộc một cấu hình tổng hợp. Tách lợi ích của tiêu chí chứng nhận khỏi lợi ích hiệu năng của bộ giải.
6. Prompt độc lập cho Codex Cloud
Sao chép phần bên dưới nếu chuyển sang phiên khác. Không cần tải file kèm để thực hiện.
Mở https://github.com/TruongTQ261531/FAULTBOUND trên Codex Cloud. Dùng checkpoint 37ada6bb1e208078fa49239581f0766d7db760ed của research/f04-d-algorithmic-frontiers. Xác minh SHA và đọc AGENTS.md nếu có, F04D_STATUS.md, docs/research/F04D_{THEORY,LOWER_BOUNDS,EQUIVALENCE_AUDIT,PRACTICAL_UTILITY,FINAL_SCIENTIFIC_DECISION}.md và src/f04d/solver.py. Không thay main, push, tạo PR, nộp bài hay chỉnh các receipt lịch sử.

Hãy hoàn tất đối chiếu và chốt tuyên bố nghiên cứu cho EASE 2027 Research Papers. Làm liên tục đến khi có tài liệu đối chiếu, kiểm thử, bảng claim–evidence và dàn ý bài bằng tiếng Anh trong thư mục làm việc. Không chạy lại LRTS hay huấn luyện ML. Giữ F03-A FAIL_REPLAY.

1. Đọc trực tiếp Lokshtanov–Marx–Saurabh Theorem 6.1 https://sites.cs.ucsb.edu/~daniello/papers/slightlySuperexpSICOMP18.pdf . Dẫn cận Chromatic Number theo vertex cover. Chứng minh riêng phép chuyển sang lịch TCP ở ngưỡng 0, k tăng tối đa 1. Kiểm tra cả U>0 và U≥0.
2. Đối chiếu Araújo et al. https://doi.org/10.4230/LIPIcs.IPEC.2018.12 và Björklund–Husfeldt–Koivisto §3.3–3.4 Theorem 4 https://www.cs.helsinki.fi/u/mkhkoivi/publications/sicomp-2009.pdf . So sánh tham số, hàm điểm có dấu, số bit, dựng nghiệm và giả định. Tìm đối chứng trực tiếp cho phép nén bằng đỉnh neo có N(i)⊆N(j), b_j≤b_i. Không tuyên bố first khi còn thiếu bằng chứng.
3. Kiểm chứng hoặc bác bỏ hệ quả sau. Sau nén F04-D lấy h=k+s≤k+t, cộng nền tổng g_i ngoài lõi, dùng h hàm w(S) cho khối trần và một hàm w(S∪{i})−g_i cho mỗi i ngoài lõi. Tập rỗng cho điểm 0, lựa chọn cấm cho −(2h+1)B nếu B≥1 chặn trị tuyệt đối điểm hợp lệ. Áp dụng Theorem 4 Max Weighted Partition cho h phần tử, L hàm, O*(2^h L² M) với M=(2h+1)B. Chứng minh hai chiều, kiểm tra phân hoạch phục hồi, ngưỡng bằng 0, lõi rỗng và độ dài bit. Với APFD và ngưỡng V(P)/|P|, B đa thức theo số test. Kiểm tra hệ quả O*(2^(k+t)) cho toàn khoảng. Giữ cận 3^(k+t) cho APFDc với thời lượng nhị phân không hạn chế. Phân biệt kiểm tra vét cạn với triển khai thuật toán nhanh. Báo phản ví dụ nếu sai.
4. Đặt câu hỏi SE chính là khi nào hai giả định biên cùng dẫn tới kết luận sai. Đọc bảng gốc và trình bày 4/19, 6/19, 13/22, 15/22, phân biệt không kết luận với sửa đúng. Nêu cả 2 kết luận đúng bị giữ lại lúc đầu, kết quả ở nhóm có hai issue, giới hạn của nhãn can thiệp, baseline và thời gian chạy. Không quy 25,20× cho mọi ca. Báo rõ phần kế thừa, phần đã chứng minh, phần chưa xác lập ưu tiên và điều kiện còn thiếu trước khi nộp. Không tự chấm novelty.