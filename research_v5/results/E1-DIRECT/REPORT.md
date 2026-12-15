# REPORT — E1-DIRECT

## Diễn giải

e-process mixture-betting (DEFAULT_GRID, ngưỡng log(1/α)) trên Z bị chặn: hiệu chỉnh null trực tiếp.
- **Null:** mọi null đăng ký có tỷ lệ vượt ngưỡng CP upper ≤ .034, dưới gate .06. Tỷ lệ điểm: .0016–.0296, dưới α = .05.
- **E1-09:** Bonferroni theo checkpoint giữ được α.
- **E1-10 (REPORTED):** power theo drift là 15.7% ở drift .05 và 66.5% ở drift .1; n dừng trung vị khoảng 480–500.
- **Hạn chế:** chỉ kiểm e-process với Z có phân phối đăng ký, không kiểm toàn pipeline (pipeline do E1-E2E kiểm).

## Khoá giao thức

- protocol.sha256: `c5e7129f705680b869f8355a24b521b563f8c7f5b2e9926bad5ca8db5a669cce`
- LOCK.json: 13 file được hash, khoá lúc 2026-12-14T13:21:18Z
- Verify: `python -c "from research_v5.common.lock import verify; print(verify('research_v5/results/E1-DIRECT'))"`

## Các lượt chạy (provenance)

Cột code_sha là HEAD lúc lượt chạy kết thúc. Nếu có commit trong lúc job chạy (chỉ đụng file của job khác),
sha có thể là commit sau khi job bắt đầu; tính toàn vẹn của code job được bảo đảm bằng lock hash, mà `run.py` verify khi khởi động.

| level | units | wall (s) | workers | code_sha | python | numpy | lightgbm |
|---|---|---|---|---|---|---|---|
| full | 180 | 69 | 1 | ea24612568 | 3.13.18 | 2.5.5 | 4.7.0 |
| screening | 36 | 15 | 1 | 106bc2bc13 | 3.13.18 | 2.5.5 | 4.7.0 |
| smoke | 9 | 2 | 1 | 106bc2bc13 | 3.13.18 | 2.5.5 | 4.7.0 |

## Số unit (raw)

| level | dòng | status | tổng runtime unit (s) | peak RAM tối đa (MB) |
|---|---|---|---|---|
| smoke | 900 | {'ok': 900} | 1.3 | 131.7890625 |
| screening | 9000 | {'ok': 9000} | 14.5 | 135.38671875 |
| full | 45000 | {'ok': 45000} | 67.0 | 152.13671875 |

## verdict.json

```json
{
 "job": "E1-DIRECT",
 "level": "full",
 "verdict": {
  "E1-01": "PASS",
  "E1-02": "PASS",
  "E1-03": "PASS",
  "E1-04": "PASS",
  "E1-05": "PASS",
  "E1-08": "PASS",
  "E1-09": "PASS",
  "E1-10|drift=0.05": "REPORTED",
  "E1-10|drift=0.1": "REPORTED"
 }
}
```

Bảng đầy đủ kèm CI chính xác (Clopper–Pearson một phía, k/n): `summary.json`.

## Sai lệch dùng chung cho mọi job V5

- Dòng raw có `runtime_s`, `peak_memory_mb`, `data_hash` (job dữ liệu thật) nhưng không có `protocol_hash` hay
  `code_sha` trên từng dòng như schema §7.2. Hai giá trị này nằm ở `LOCK.json`/`protocol.sha256` và `_runs.log`
  của mỗi lượt chạy. Kích thước mô hình không được ghi.
