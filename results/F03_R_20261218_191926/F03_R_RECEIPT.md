# FAULTBOUND F03-R · Biên nhận thực nghiệm

**Hoàn tất phần phát triển. 3/3 cặp hợp lệ, 0 loại. F03-A giữ FAIL_REPLAY.** Chỉ dùng sáu thứ tự đã lưu của ActiveMQ, build 1, single, seed_0, LRTS-All d_nofilter. Mọi chênh lệch là QTF trừ ML_fall fit lại trên 155 build train. Không phải ML gốc, không phải F03-B hay xác nhận độc lập. Kết quả giữ riêng trên máy.

## Phát hiện chính

PR-1012 có 18 lớp fail. Ở hai giả định quen thuộc, một fault chung và 18 fault riêng, QTF hơn tương ứng 0,05617 và 0,30214 APFDc. Tuy vậy, nếu BrokerQueueNetworkWithDisconnectTest là một nhóm riêng và 17 lớp khác tạo thành một nhóm, **ML fit lại hơn 0,06790**. Phân hoạch này giữ nguyên chênh lệch dưới mọi cách phá hòa phù hợp với điểm ưu tiên gốc.

Phân tích hậu nghiệm còn chỉ ra điều kiện cần. Nếu lớp trên chung fault với bất kỳ lớp fail nào còn lại, **QTF hơn ít nhất 0,05617** trên mọi phân hoạch còn hợp lệ, kể cả khi phá hòa khác đi. Tách riêng lớp này chưa đủ để bảo đảm đảo chiều, vì phân hoạch 18 nhóm cũng tách lớp đó. Kết quả gợi ý cần kiểm tra quan hệ nguyên nhân nào trước, chưa xác định fault thật.

[Xem biểu đồ tương tác PR-1012](PR1012.html) · [Mọi giá trị k](all_k.csv) · [Phân hoạch theo ID](witnesses.json) · [Chẩn đoán liên kết](links.json)

## Kết quả chính xác trên thứ tự đã lưu

Nguồn của bảng là F03-A local, QTF và ML_fall refit155. Dấu dương nghiêng về QTF. Cột cuối chỉ các k có ít nhất một phân hoạch đảo hướng so với cả hai đầu cùng dấu, biên độ từ 0,02 trở lên. Các ô hiển thị làm tròn, quyết định dùng phân số chính xác.

| PR | Chỉ số | Lớp / fail | k=1 | k=m | Cận toàn cục | k đảo ≥0,02 |
|---|---|---:|---:|---:|---:|---|
| 1010 | APFDc | 874 / 2 | −0,26407 | −0,50968 | [−0,50968, −0,26407] | không |
| 1012 | APFDc | 874 / 18 | +0,05617 | +0,30214 | [−0,06790, +0,66098] | 2, 3 |
| 1013 | APFDc | 875 / 3 | −0,25103 | −0,39836 | [−0,46235, −0,25103] | không |
| 1010 | APFD | 874 / 2 | −0,89931 | −0,93936 | [−0,93936, −0,89931] | không |
| 1012 | APFD | 874 / 18 | −0,07895 | −0,22883 | [−0,58238, +0,24447] | 2–9 |
| 1013 | APFD | 875 / 3 | −0,87771 | −0,91581 | [−0,92800, −0,87771] | không |

1010 là đối chứng không có k trung gian. 1013 có đúng năm phân hoạch và ML fit lại thắng cả năm ở cả hai chỉ số. Không có ca hòa tại hai đầu. Trên 1012, APFD và APFDc đảo theo hai hướng khác nhau. Mỗi cực trị dùng cùng phân hoạch khi so hai thứ tự. Hai cực trị có thể dùng hai phân hoạch khác nhau. Các giá trị nằm giữa hai cận không nhất thiết đạt được.

## Ablation và độ nhạy

- **k=2, hậu nghiệm.** Mỗi chỉ số có 1/3 stage đảo được và k=2 tìm đúng 1/1, không có ca xác định nhầm bên thắng. Trên 1012, k=2 trả [−0,06790, +0,46620] cho APFDc. Đã đạt biên đảo toàn cục nhưng bỏ hụt 0,19478 ở chiều QTF. k=3 cho [−0,02142, +0,60282]. k=4 đạt cận trên toàn cục. Với APFD, k=2 cho [−0,48227, +0,16762], đánh giá thiếu 0,07685 ở chiều đảo. Xem ablation.csv, signed_gap là chênh cực trị có dấu, positive_risk_gap chỉ tính phần rủi ro dương.
- **Phá hòa.** APFDc_uniqueBug của ML ở 1010 và 1013 cố định lần lượt 0,936746 và 0,961352. Trên 1012 khoảng là [0,625761, 0,643946]. Ba giá trị công bố tương ứng 0,933, 0,986 và 0,805 đều ở ngoài ngay cả khi xét làm tròn ba chữ số. Chỉ thay tie trong các nhóm prio_score hiện tại không thể giải thích sai khác. Nguyên nhân cụ thể vẫn chưa rõ. QTF khớp ba giá trị công bố sau làm tròn.
- **Phá hòa và ánh xạ đồng thời, hậu nghiệm.** PR-1012 có cận APFDc [−0,06790, +0,72034] khi cho phép cả hai thay đổi. Với k≥4, cận dưới nhỏ nhất vẫn dương, +0,01889. APFD có thể đảo từ k=2 đến 10, thêm k=10 so với thứ tự lưu. Đây là chẩn đoán cực trị, không chọn tie theo nhãn để tạo baseline.
- **Giả thuyết cùng fault, hậu nghiệm.** Trong 153 cặp lớp fail của PR-1012, 136 cặp còn tương thích riêng lẻ với đảo APFDc ≥0,02. Cả 17 cặp bị loại đều chứa ID 17 theo thứ tự fail QTF đếm từ 0. Với APFD, cả 153 còn tương thích riêng lẻ. Không cộng các giả thuyết thành mẫu độc lập.
- **Bằng chứng cloud có sẵn.** audit và ablation khớp JSON kèm gói khi đọc lại 5.196 bản ghi dẫn xuất. Ở ABB duration–ML bản all, k=2 tìm 144/146 ca. Không fit, chạy ABB hay lặp benchmark cloud. Không gộp ABB và LRTS.

## Đúng thuật toán và nguồn dữ liệu

Kiểm tra hai ZIP và SHA256SUMS trước khi sử dụng. Đối chiếu hash các thành phần trong manifest F03-A với dữ liệu local và commit LRTS 2c1b68e9b1d4ec6c4f304869e36af2e3168da889. Xác nhận đúng 155 khóa train theo thứ tự, 115.312 dòng theo manifest và log, ba stage pilot đều ngoài train. Kiểm lịch sử theo thời gian trên 167 build, đủ cả lớp pass và fail, ID, verdict, last_outcome, last_duration, chi phí gốc cộng đúng 0,001 giây một lần, điểm ưu tiên, tie và hash sáu export. Chỉ PR-1013 có một lớp mới. Không fit, chọn tham số hoặc đổi seed. Chứng cứ về quá trình fit gồm mã, log và hash đã lưu, không tái huấn luyện để chứng minh nguồn model.

Chuẩn hóa bằng sao chép nguyên byte. Adapter gắn khóa nguồn và kiểm last_outcome, giữ thứ tự ID theo QTF. Trạng thái khớp điểm là trường chẩn đoán riêng. Bản gói ban đầu đã tách so sánh ML công bố nhưng còn chặn theo điểm receipt local. Không sửa số tham chiếu. Xem code/adapter.diff, provenance.json và coverage.csv.

Cận tuyến tính, cực trị từ V4 và quy hoạch động gán trùng nhau. Một chương trình độc lập dùng tổng hậu tố tính điểm từ ID gốc cho cả 12 witness, kiểm phủ đúng một lần, đối chiếu 46 hàng theo k, vét cạn 2 và 5 phân hoạch mỗi chỉ số ở m=2,3. Không vét cạn m=18. Kiểm lại 628 dòng co cặp ở hai tiêu chí. Dùng số thập phân đã xuất quy đồng chính xác. Phân tích phụ quy về mili giây cho sai khác cực trị tối đa 4,28 × 10⁻¹⁸, không đổi tập k đảo. Các kiểm thử bổ sung gồm 863 bộ tọa độ, 5.751 ngưỡng, 448 đối chiếu co cặp bằng vét cạn, 264 đối chiếu phá hòa, cùng kiểm thử đối xứng, hòa, 0 cục bộ, số lớn, đổi ID và nhân chi phí. Bridge gốc và đã sửa đều qua 4/4, có cảnh báo deprecation của pandas. Kiểm thử không thay thế chứng minh.

## Benchmark trên máy local

AMD Ryzen 5 7235HS, 4 nhân 8 luồng, Windows, Python 3.11.4. Nguồn bảng là tọa độ APFDc F03-A local QTF và ML_fall refit155. Đơn vị µs/lượt, trung vị / p95 của 101 lô 80 lượt sau 30 lượt làm nóng, thứ tự thuật toán xáo trộn theo seed cố định. Loại I/O, fit, xếp hạng và dựng tọa độ. Cột V4 tạo cả đường k và mô tả witness gọn.

| PR · m | Tuyến tính | Presort hai cận | Sắp xếp và quét hai cận | V4 mọi k |
|---|---:|---:|---:|---:|
| 1010 · 2 | 21,27 / 39,55 | 20,30 / 37,76 | 12,25 / 22,59 | 21,53 / 40,18 |
| 1012 · 18 | 73,51 / 106,57 | 62,19 / 79,35 | 62,58 / 82,23 | 136,48 / 179,05 |
| 1013 · 3 | 25,93 / 44,06 | 26,29 / 44,22 | 17,79 / 34,34 | 34,51 / 61,68 |

Không có lợi thế tốc độ nhất quán của cách tuyến tính. Ba kích thước đều dưới ngưỡng 40 của nhánh chọn trung vị lớn. Trên 1012, tìm riêng khoảng k đảo APFDc bằng support tốn 250,72 µs trung vị, chậm hơn dựng V4. fixed2 chỉ mất 21,98 µs và trả ít thông tin hơn. Không suy ra tốc độ tiệm cận từ pilot.

Benchmark hậu nghiệm cho cùng đầu ra H của mọi cặp tại ngưỡng 0,02, 10 lượt làm nóng và 101 lần đo đơn. Trên 1012 APFDc, co và quét lại mất 20,73 / 25,15 ms, dùng lại ba cực tiểu mất 3,35 / 4,20 ms. Tỷ lệ trung vị khoảng 6,2 lần. Ở m=2 bản dùng lại chậm hơn, 39,6 so với 24,8 µs. Đây là phép đo vi mô một máy. Xem benchmark.csv và link_timing.csv, số đo gốc ở JSON tương ứng.

## Quyết định nghiên cứu

Đọc [lập luận thuật toán](ALGORITHM.md), [đối chiếu tài liệu](NOVELTY.md) và [lệnh tái kiểm tra](RUN.md). Điểm đáng theo đuổi là biến bất định thứ hạng thành câu hỏi kiểm chứng cụ thể về quan hệ giữa các failure. Chưa xác lập ưu tiên thuật toán. Chưa đủ bằng chứng cho khái quát hóa hoặc tuyên bố sẵn sàng EASE 2027. Không có cohort bổ sung với thứ tự phù hợp trong phạm vi cho phép nên không lập protocol xác nhận mới. Không chạy F03-B, không sửa nguồn, không phát hành hay push.
