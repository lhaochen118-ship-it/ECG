# REPORT — P1-SIM

## Diễn giải

IUT Pareto-safe (global AND mọi nhóm), luồng global iid tách khỏi luồng group-conditional; 45 thiết kế × 2000 rep.
- **Null:** false-safe tối đa 51/2000 (P1-06 K10 sát biên, CP upper .032). Overlap null P1-10: 43/2000.
- **Power:** P1-01 ≥ .9975.
- **Chi phí nhãn:** adaptive tiết kiệm 41–72% so với uniform, nhưng gần như 0% so với active round-robin khi H1 đúng.
  Khoản tiết kiệm so với active RR chỉ xuất hiện khi có nhóm bị hại (fail-fast 15–29% ở P1-08).
- **Kết luận:** claim nên là "hợp lệ + fail-fast", không phải "tiết kiệm nhãn nhờ bottleneck".
- **Chưa báo cáo riêng:** chi phí sàng lọc (screening cost) cho nhóm hiếm có trong bảng summary (median_screen_cost).
  Cỡ mẫu nhóm tối thiểu chưa tách thành cột riêng.

## Khoá giao thức

- protocol.sha256: `1cafe9f4bbeb6c17a4dd46b60ac0bf86f2dd202b40032a2f1eed0cba616ca7ea`
- LOCK.json: 13 file được hash, khoá lúc 2026-12-14T13:23:36Z
- Verify: `python -c "from research_v5.common.lock import verify; print(verify('research_v5/results/P1-SIM'))"`

## Các lượt chạy (provenance)

Cột code_sha là HEAD lúc lượt chạy kết thúc. Nếu có commit trong lúc job chạy (chỉ đụng file của job khác),
sha có thể là commit sau khi job bắt đầu; tính toàn vẹn của code job được bảo đảm bằng lock hash, mà `run.py` verify khi khởi động.

| level | units | wall (s) | workers | code_sha | python | numpy | lightgbm |
|---|---|---|---|---|---|---|---|
| full | 900 | 1600 | 1 | ea24612568 | 3.13.18 | 2.5.5 | 4.7.0 |
| screening | 225 | 406 | 1 | 106bc2bc13 | 3.13.18 | 2.5.5 | 4.7.0 |
| smoke | 45 | 80 | 1 | 106bc2bc13 | 3.13.18 | 2.5.5 | 4.7.0 |

## Số unit (raw)

| level | dòng | status | tổng runtime unit (s) | peak RAM tối đa (MB) |
|---|---|---|---|---|
| smoke | 4500 | {'ok': 4500} | 79.2 | 129.65625 |
| screening | 22500 | {'ok': 22500} | 404.4 | 138.92578125 |
| full | 90000 | {'ok': 90000} | 1595.5 | 167.984375 |

## verdict.json

```json
{
 "job": "P1-SIM",
 "level": "full",
 "verdict": {
  "P1-02": "PASS",
  "P1-03": "PASS",
  "P1-04": "PASS",
  "P1-05": "PASS",
  "P1-06": "PASS",
  "P1-07": "PASS",
  "P1-01": "PASS",
  "P1-08": "PASS",
  "P1-09": "PASS",
  "P1-10": "REPORTED",
  "P1 gate": "PASS"
 }
}
```

Bảng đầy đủ kèm CI chính xác (Clopper–Pearson một phía, k/n): `summary.json`.

## Sai lệch dùng chung cho mọi job V5

- Dòng raw có `runtime_s`, `peak_memory_mb`, `data_hash` (job dữ liệu thật) nhưng không có `protocol_hash` hay
  `code_sha` trên từng dòng như schema §7.2. Hai giá trị này nằm ở `LOCK.json`/`protocol.sha256` và `_runs.log`
  của mỗi lượt chạy. Kích thước mô hình không được ghi.
