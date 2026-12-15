# REPORT — E3-REAL

## Diễn giải

8 task dev; các arm F_frozen, CRB_cert, CRB_uncert, LGB_retrain_HS/HSV, LGB_tuned_HS.
- **Gate đăng ký trước:** ở size full, (a) median gain các task > 0, (b) ≥ 6/8 task dương, (c) không task nào < −5%;
  thêm so sánh xem retrain có trội hơn không.
- **Phụ thuộc:** registry ghi E2-04 là phụ thuộc. E2-04 yếu, nhưng gate E2 tổng (3/4) cho phép chạy.
- **Screening RED FLAG** (xem `RED_FLAG_SCREENING.md`): bike_sharing (temporal) ở n = 2000 được chứng nhận 5/5 nhưng
  gain trên T là −1.54, vì T (mùa đông) nằm ngoài support của S/V (hè/thu), tức V và T không cùng phân phối.
- **Hệ quả:** không chạy full (spec §8). Verdict E3-01 = STOPPED_AT_SCREENING. Lượt full tự khởi động bị dừng sau 28
  unit; raw được giữ ở `raw/full_ABORTED_screening_redflag/` và không dùng.
- **Giá trị thực dụng ở screening:** CRB_cert dương chỉ ở bike/wind/qsar. retrain_HSV thường tốt hơn.

## Khoá giao thức

- protocol.sha256: `058327622681b6dd40d378644530b70c3b2f37884475b4db55f9ff10884c22d9`
- LOCK.json: 10 file được hash, khoá lúc 2026-12-14T14:38:34Z
- Verify: `python -c "from research_v5.common.lock import verify; print(verify('research_v5/results/E3-REAL'))"`

## Các lượt chạy (provenance)

Cột code_sha là HEAD lúc lượt chạy kết thúc. Nếu có commit trong lúc job chạy (chỉ đụng file của job khác),
sha có thể là commit sau khi job bắt đầu; tính toàn vẹn của code job được bảo đảm bằng lock hash, mà `run.py` verify khi khởi động.

| level | units | wall (s) | workers | code_sha | python | numpy | lightgbm |
|---|---|---|---|---|---|---|---|
| screening | 120 | 295 | 4 | e0433df17d | 3.13.18 | 2.5.5 | 4.7.0 |
| smoke | 1 | 9 | 2 | 4a87187032 | 3.13.18 | 2.5.5 | 4.7.0 |

## Số unit (raw)

| level | dòng | status | tổng runtime unit (s) | peak RAM tối đa (MB) |
|---|---|---|---|---|
| smoke | 1 | {'ok': 1} | 7.5 | 265.51953125 |
| screening | 120 | {'ok': 120} | 1132.2 | 567.1015625 |

## verdict_screening.json

```json
{
 "job": "E3-REAL",
 "level": "screening",
 "verdict": {}
}
```

Bảng đầy đủ kèm CI chính xác (Clopper–Pearson một phía, k/n): `summary_screening.json`.

## Sai lệch dùng chung cho mọi job V5

- Dòng raw có `runtime_s`, `peak_memory_mb`, `data_hash` (job dữ liệu thật) nhưng không có `protocol_hash` hay
  `code_sha` trên từng dòng như schema §7.2. Hai giá trị này nằm ở `LOCK.json`/`protocol.sha256` và `_runs.log`
  của mỗi lượt chạy. Kích thước mô hình không được ghi.
