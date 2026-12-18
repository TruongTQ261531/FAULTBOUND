# FAULTBOUND · Kết quả nghiên cứu

## F04-C · Kiểm chứng thứ hạng với bằng chứng xung đột

[Trạng thái](F04C_STATUS.md) · [Chứng minh](docs/research/F04C_MATCHING_THEOREM.md) · [Kết quả và tái lập](results/F04_C/README.md) · [Quyết định khoa học](docs/research/F04C_SCIENTIFIC_DECISION.md)

Ở một ngưỡng cố định, chỉ cần giữ tối đa r đại diện ngoài lõi. Một thuật toán khác dùng kích thước phủ đỉnh làm tham số. Trên 30 ca can thiệp có đo thời lượng, adaptive và leverage cùng đạt 29/30 sau tối đa ba câu hỏi đúng. Chưa đủ cơ sở để khẳng định chính sách mới tốt hơn.

Các checksum F04-B của README và NEXT_ACTIONS đi với [mốc e150622](https://github.com/TruongTQ261531/FAULTBOUND/tree/e150622b4a5989e3c08f5111d6803c0bc2265791). Lệnh kiểm tra F04-C tự đọc hai bản cũ từ Git.

## F04-B · Chọn câu hỏi để kiểm chứng thứ hạng

[Trạng thái](F04B_STATUS.md) · [Kết luận khoa học](docs/research/F04B_SCIENTIFIC_DECISION.md) · [Kết quả và tái lập](results/F04_B/README.md)

Với tối đa 10 câu hỏi và câu trả lời đúng, phương pháp thích nghi xác nhận đúng bên thắng trong 446/872 trường hợp ABB, so với 452/872 khi chỉ dùng điểm số. Hai ánh xạ lỗi trên mỗi chu kỳ đều là mô phỏng. Chưa đủ bằng chứng để khẳng định ưu thế ổn định.

## F04-A · Số quan hệ chung fault tối thiểu

[Biên nhận F04-A](results/F04_A_20261218_203059/F04_A_RECEIPT.md) · [Tải ZIP kết quả](results/F04_A_20261218_203059.zip) · [Hướng dẫn tái lập](results/F04_A_20261218_203059/RUN.md) · [Mã và chứng minh](results/F04_A_20261218_203059/code) · [Giới hạn nghiên cứu](results/F04_A_20261218_203059/RESEARCH.md)

Trên 146 cycle ABB đủ tiêu chí, có 27 cycle chỉ cần một liên kết đúng để bảo đảm thứ hạng. Trên ActiveMQ PR-1012, một liên kết như vậy cũng đủ. Chi phí này giả định liên kết được xác nhận đúng. Chưa biết số lần hỏi hay công sức điều tra thực tế.

- [ABB, kết quả chính và độ nhạy](results/F04_A_20261218_203059/primary.csv)
- [ABB, 1.191 bản ghi chứng chỉ](results/F04_A_20261218_203059/rerun/certificates.jsonl)
- [ActiveMQ, ba stage](results/F04_A_20261218_203059/activemq.csv) và [mọi cặp ở hai ngưỡng](results/F04_A_20261218_203059/activemq_pairs.csv)
- [Benchmark Windows](results/F04_A_20261218_203059/benchmark.csv) và [kiểm tra độc lập](results/F04_A_20261218_203059/audit.json)

## Nguồn và lịch sử

- [F03-R](results/F03_R_20261218_191926/F03_R_RECEIPT.md) phân tích cận trên thứ tự local. [Gói kết quả](results/F03_R_20261218_191926.zip).
- [F03-A](results/F03_A/F03_A_RECEIPT.md) giữ FAIL_REPLAY. Điểm ML_fall fit lại khác công bố. [Gói kết quả](results/F03_A_LOCAL.zip).
- [F02-R](results/F02_R_RECEIPT.md) tái lập QTF một stage. [Gói kết quả](results/F02_R_HANDOFF.zip).
- [Tham chiếu F04-A](reference/F04A) và [tọa độ ABB F03-R](reference/F03R/results) được lưu riêng với bản chạy Windows. Báo cáo gốc F04-A viết trước khi kiểm tra gói Windows. Dùng biên nhận local ở trên để xem phần đã kiểm tra bổ sung.

[Danh sách SHA-256](ARTIFACTS.sha256) bao phủ kết quả lịch sử và reference. [SHA-256 của F04-B](results/F04_B/SHA256SUMS) bao phủ gói mới. Dùng git -c core.autocrlf=false clone để tránh thay đổi xuống dòng trên Windows. Báo cáo lịch sử phản ánh tình trạng chia sẻ tại thời điểm từng lần chạy. Các thư mục ở đây gồm kết quả dẫn xuất, mã, log và chứng chỉ. Không kèm kho báo cáo Jenkins thô hay model đã fit.
