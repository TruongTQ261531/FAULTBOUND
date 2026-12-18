# FAULTBOUND F04-D

**CONDITIONAL GO cho EASE 2027 Research Papers.** Đã kiểm tra D1–D8 trong phạm vi nguồn truy cập được. Cần đối chiếu thêm định lý gốc gần nhất về tô màu có chi phí theo lớp và cận dưới theo phủ đỉnh trước khi chốt phạm vi đóng góp. Chưa xác lập quyền ưu tiên hoặc mức mới 9/10.

- Dưới giả thuyết ETH, ngay cả quyết định dấu trên lịch đầy đủ, chi phí đơn vị cũng không thể giải trong 2^o(k log k) nhân đa thức theo đầu vào. Cận trên F04-C khớp cấp số mũ. Với k đỉnh phủ và t kiểu lân cận ngoài phủ, thuật toán mới dùng O*(3^(k+t)) và dựng được phân hoạch tối ưu.
- Trong 22 trường hợp lịch sử giữ lại, có 19 lần hai giả định cực đoan cùng chọn một bên. Bốn lần chọn sai theo nhãn can thiệp. Bộ kiểm chứng chưa kết luận bên thắng trong cả bốn trường hợp này. Số kết luận chắc chắn tăng từ 13 lên 15 sau tối đa ba câu trả lời đúng. Nếu biết trước ánh xạ thì có thể chọn chứng cứ đủ ngắn cho 19 trường hợp.
- Sáu trường hợp tái tổ hợp được báo cáo riêng. Đối chiếu issue bổ sung tìm được hai báo cáo khác nhau cho 10/13 cặp có tiêu đề sửa lỗi rõ ràng. Dữ liệu phản ánh hiệu ứng sửa đổi khi chạy lại bộ kiểm thử mới hơn trên mã cũ. Chưa thể khẳng định hai sự cố cùng xuất hiện trong vận hành.
- Khôi phục đúng 3/88 bản Closure và giữ riêng 85 bản chưa xác minh. Thời gian chạy được cải thiện trên một số đồ thị lớn có cấu trúc. Bộ giải cũ vẫn nhanh hơn trên nhiều phiên nhỏ. Tiêu chí chính sách F04-C vẫn thất bại và F03-A vẫn FAIL_REPLAY.

[Đề cương khóa trước](docs/research/F04D_PROTOCOL.md) · [Thuật toán](docs/research/F04D_THEORY.md) · [Cận dưới](docs/research/F04D_LOWER_BOUNDS.md) · [Đối chiếu tài liệu](docs/research/F04D_EQUIVALENCE_AUDIT.md) · [Dữ liệu](docs/research/F04D_DATA_VALIDATION.md) · [Issue](docs/research/F04D_INTENT.md) · [Hiệu năng](docs/research/F04D_BENCHMARK.md) · [Giá trị thực tiễn](docs/research/F04D_PRACTICAL_UTILITY.md) · [Phản biện](docs/research/F04D_REVIEWER_CHALLENGE.md) · [Kết luận](docs/research/F04D_FINAL_SCIENTIFIC_DECISION.md)

[Mã nguồn](src/f04d) · [Kiểm thử](tests/f04d) · [Kết quả và cách tái lập](results/F04_D/README.md) · [Checksum](results/F04_D/SHA256SUMS) · [Việc tiếp theo](NEXT_ACTIONS.md) · [F04-C](F04C_STATUS.md)
