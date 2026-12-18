# FAULTBOUND F02-R · BLOCKED

**ActiveMQ · PR-656 · build 1 · single · seed_0 · QTF · LRTS-All (`d_nofilter`)**

Tệp `activemq.zip` đính kèm vượt giới hạn chuyển tệp 32 MiB. Đã dừng trước khi kiểm tra MD5 và chạy replay. Chưa có thứ tự QTF để xác minh.

| Chỉ số | Công bố | Chạy lại | Δ sau làm tròn |
|---|---:|---:|---:|
| APFDc_uniqueBug | 0.996 | N/A | N/A |

Cả 36 checksum trong gói replay đều khớp. [Bảng kết quả LRTS đã ghim](https://github.com/lrtsuser/LRTS/blob/2c1b68e9b1d4ec6c4f304869e36af2e3168da889/artifact/evaluation/eval_outcome/d_nofilter/activemq/QTF.csv.zip) có đúng một dòng khớp cấu hình. PR-644 build 1 chỉ cung cấp lịch sử.

Để tiếp tục, cần xác minh MD5 của toàn bộ [tệp gốc trên Zenodo](https://zenodo.org/records/15603448) bằng `9c8b1aa05ec3be9cacd915e76f9ff7e6`. Chỉ PASS khi thứ tự QTF xuất ra và đọc lại hợp lệ cho đủ 325 lớp, đồng thời điểm sau khi làm tròn ba chữ số thập phân theo upstream khớp chính xác 0.996.

## Checksum

`SHA256SUMS` dùng để kiểm tra bản tóm tắt này. Gói bàn giao riêng `F02_R_HANDOFF.zip` có SHA-256 `ddf2425099f6340e300e5585947339bb07d17c93b9907d1b4ffece6f9a29b298`. Biên nhận, manifest và nhật ký được giữ riêng.
