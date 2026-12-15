# REPORT — S1-SIM

## Diễn giải

Ratio set CP hữu hạn bin (tail δ/(4J)), envelope dưới từng điểm, e-process α = .025, tổng ngân sách lỗi .05.
- **Coverage:** CP lower ≥ .9979 ở mọi thiết kế thường. False-cert robust ≤ .0041 (CP upper).
- **Unweighted:** chứng nhận sai 96–100% ở null có shift.
- **Vi phạm giả định:** S1-08 (shift trong bin) và S1-09 (concept drift): robust sai 2.5% (J2) và .1% (J4), trong
  khi plug-in/oracle sai 86–89%.
- **S1-10 bin hiếm:** abstain đúng luật.
- **Power (âm):** gần 0 với D hai điểm ±1 khi J ≥ 4. Gate PASS dựa vào các thiết kế nhiễu thấp của amendment A1
  (power 92–100%), thêm sau screening và trước full.
- **Chưa tính:** độ rộng cận dưới robust (robust lower-gain width).
- **Hướng sửa:** envelope theo bin (LP).

## Khoá giao thức

- protocol.sha256: `63b80db5391601d0aba70f582dc95b7dc35e4769e79c45e608bbeeeb0eb018fd`
- LOCK.json: 13 file được hash, khoá lúc 2026-12-14T13:26:37Z
- Verify: `python -c "from research_v5.common.lock import verify; print(verify('research_v5/results/S1-SIM'))"`

## Các lượt chạy (provenance)

Cột code_sha là HEAD lúc lượt chạy kết thúc. Nếu có commit trong lúc job chạy (chỉ đụng file của job khác),
sha có thể là commit sau khi job bắt đầu; tính toàn vẹn của code job được bảo đảm bằng lock hash, mà `run.py` verify khi khởi động.

| level | units | wall (s) | workers | code_sha | python | numpy | lightgbm |
|---|---|---|---|---|---|---|---|
| full | 872 | 2334 | 1 | 4a87187032 | 3.13.18 | 2.5.5 | 4.7.0 |
| screening | 56 | 43 | 1 | 106bc2bc13 | 3.13.18 | 2.5.5 | 4.7.0 |
| screening | 16 | 7 | 2 | 106bc2bc13 | 3.13.18 | 2.5.5 | 4.7.0 |
| smoke | 14 | 3 | 1 | 106bc2bc13 | 3.13.18 | 2.5.5 | 4.7.0 |
| smoke | 4 | 1 | 1 | 106bc2bc13 | 3.13.18 | 2.5.5 | 4.7.0 |

## Số unit (raw)

| level | dòng | status | tổng runtime unit (s) | peak RAM tối đa (MB) |
|---|---|---|---|---|
| smoke | 1800 | {'ok': 1800} | 3.7 | 124.0703125 |
| screening | 18000 | {'ok': 18000} | 54.9 | 132.38671875 |
| full | 218000 | {'ok': 218000} | 2323.9 | 225.375 |

## verdict.json

```json
{
 "job": "S1-SIM",
 "level": "full",
 "verdict": {
  "S1-01": "PASS",
  "S1-02": "PASS",
  "S1-03": "PASS",
  "S1-04": "PASS",
  "S1-06": "PASS",
  "S1-05": "PASS",
  "S1-07": "PASS",
  "S1-08": "REPORTED",
  "S1-09": "REPORTED",
  "S1-10": "PASS",
  "S1 gate": "PASS"
 }
}
```

Bảng đầy đủ kèm CI chính xác (Clopper–Pearson một phía, k/n): `summary.json`.

## Sai lệch dùng chung cho mọi job V5

- Dòng raw có `runtime_s`, `peak_memory_mb`, `data_hash` (job dữ liệu thật) nhưng không có `protocol_hash` hay
  `code_sha` trên từng dòng như schema §7.2. Hai giá trị này nằm ở `LOCK.json`/`protocol.sha256` và `_runs.log`
  của mỗi lượt chạy. Kích thước mô hình không được ghi.
