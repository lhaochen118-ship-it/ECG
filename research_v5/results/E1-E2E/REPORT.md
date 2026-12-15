# REPORT — E1-E2E

## Diễn giải

CRB end-to-end ở null: E1-06 hoán vị y (n = 2000), E1-07 base oracle (không còn residual; nhiễu Gauss và t3).
- **Kết quả:** chứng nhận sai 1/1000 (CP upper .0047) và 0/1000 (CP upper ≤ .006). Abstain 99.9–100%.
- **So với V4-E1** (33/400 sai): lỗi lệch loss đã được loại bỏ, vì chứng nhận và đánh giá dùng cùng Huber.
- **Bản không chứng nhận** (CRB_uncert) có gain trung vị âm khoảng −.5%. Chứng nhận chính là thứ ngăn bước có hại.

## Khoá giao thức

- protocol.sha256: `791615c8a1fa7861591c62636af233b0a09f683b4e438d859a6062da9af64cba`
- LOCK.json: 13 file được hash, khoá lúc 2026-12-14T13:21:18Z
- Verify: `python -c "from research_v5.common.lock import verify; print(verify('research_v5/results/E1-E2E'))"`

## Các lượt chạy (provenance)

Cột code_sha là HEAD lúc lượt chạy kết thúc. Nếu có commit trong lúc job chạy (chỉ đụng file của job khác),
sha có thể là commit sau khi job bắt đầu; tính toàn vẹn của code job được bảo đảm bằng lock hash, mà `run.py` verify khi khởi động.

| level | units | wall (s) | workers | code_sha | python | numpy | lightgbm |
|---|---|---|---|---|---|---|---|
| full | 2000 | 240 | 3 | ea24612568 | 3.13.18 | 2.5.5 | 4.7.0 |
| screening | 200 | 37 | 2 | 106bc2bc13 | 3.13.18 | 2.5.5 | 4.7.0 |
| smoke | 40 | 8 | 2 | 106bc2bc13 | 3.13.18 | 2.5.5 | 4.7.0 |

## Số unit (raw)

| level | dòng | status | tổng runtime unit (s) | peak RAM tối đa (MB) |
|---|---|---|---|---|
| smoke | 40 | {'ok': 40} | 14.9 | 204.515625 |
| screening | 200 | {'ok': 200} | 72.4 | 204.16796875 |
| full | 2000 | {'ok': 2000} | 715.4 | 205.125 |

## verdict.json

```json
{
 "job": "E1-E2E",
 "level": "full",
 "verdict": {
  "E1-06": "PASS",
  "E1-07": "PASS"
 }
}
```

Bảng đầy đủ kèm CI chính xác (Clopper–Pearson một phía, k/n): `summary.json`.

## Sai lệch dùng chung cho mọi job V5

- Dòng raw có `runtime_s`, `peak_memory_mb`, `data_hash` (job dữ liệu thật) nhưng không có `protocol_hash` hay
  `code_sha` trên từng dòng như schema §7.2. Hai giá trị này nằm ở `LOCK.json`/`protocol.sha256` và `_runs.log`
  của mỗi lượt chạy. Kích thước mô hình không được ghi.
