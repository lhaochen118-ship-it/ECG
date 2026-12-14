# J3.7 — Kiểm toán tuyên bố (Mục 29) — luật trong ops/claims_audit.py (D-016)

| # | Tuyên bố | Job | Kết quả từng job | Phán quyết |
|---|---|---|---|---|
| C1 | Cổng hợp nhất kiểm soát lỗi ở mức α (Định lý 6), kể cả SYN-REDUND và đối kháng | J1.2, J3.1 | J1.2: PASS; J3.1: FAIL | **REFUTED / KHÔNG ỦNG HỘ** |
| C2 | Cấu trúc dư thừa so với bộ nhớ không được chứng nhận (Mệnh đề 10): khác biệt với residual_gain=fixed | J1.2, J2.2:residual_gain_fixed | J1.2: PASS; J2.2:residual_gain_fixed: variant not run | **KHÔNG CÓ BẰNG CHỨNG** |
| C3 | Lượng hợp nhất tự điều chỉnh theo khả năng dự đoán; hợp nhất toàn phần overfit ở SNR thấp | J1.3, J3.6 | J1.3: FAIL; J3.6: not run | **REFUTED / KHÔNG ỦNG HỘ** |
| C4 | EGC-TFM không bao giờ tệ hơn TFM có ý nghĩa và cải thiện trên ≥ 20% bộ | J2.1, J3.2 | J2.1: FAIL; J3.2: FAIL | **REFUTED / KHÔNG ỦNG HỘ** |
| C5 | Cổng mới lạ cải thiện ngoại suy (≥ 10% trên SYN-SHIFT và dịch chuyển thật) | J1.4, J2.4 | J1.4: NOT_SUPPORTED; J2.4: NOT_SUPPORTED | **REFUTED / KHÔNG ỦNG HỘ** |
| C6 | Lợi ích lớn nhất ở n vừa (cực đại nội tại) | J2.3 | J2.3: FAIL | **REFUTED / KHÔNG ỦNG HỘ** |
| C7 | Tốc độ học thấp chiều nhờ hợp nhất (độ dốc log-log) | J3.5 | J3.5: FAIL | **REFUTED / KHÔNG ỦNG HỘ** |

## Kết quả ngoài Mục 29 (có bằng chứng; không nâng thành tuyên bố vì G3 FAIL → không công bố)

| # | Nội dung | Job | Kết quả | Phán quyết |
|---|---|---|---|---|
| H04 | EGC không tệ hơn memory-only của chính nó | J1.5 | J1.5: FAIL | **REFUTED / KHÔNG ỦNG HỘ** |
| H18 | EGC cho phân loại không tệ hơn memory-only | J2.6 | J2.6: SUPPORT | **ỦNG HỘ** |
| H20 | n = 20000 chạy < 30 phút (kernel và TFM) | J2.8 | J2.8: SUPPORT | **ỦNG HỘ** |
| H09 | EGC thu hẹp khoảng cách OOD so với memory | J2.4 | J2.4: NOT_SUPPORTED | **REFUTED / KHÔNG ỦNG HỘ** |
| EGC-TFMc | memory = logit bộ phân loại TFM gốc: không tệ hơn TFM (thăm dò) | J2.1c | J2.1c: FAIL | **REFUTED / KHÔNG ỦNG HỘ** |
| Repro | Tái lập 100% (J3.3) | J3.3 | J3.3: FAIL | **REFUTED / KHÔNG ỦNG HỘ** |

**Mục 29: 0/7 tuyên bố có bằng chứng ủng hộ.** Theo registry (thất bại → bỏ tuyên bố không có bằng chứng), mọi tuyên bố không ở trạng thái ỦNG HỘ bị bỏ. G3 FAIL → không công bố (D-014).

Những gì KHÔNG tuyên bố (giữ nguyên Mục 29): EGC vượt SOTA; bảo đảm cho refit; bảo đảm dưới dịch chuyển phân phối; G + F là cấu trúc thật.
