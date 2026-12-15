# REPORT — S2-REAL

## Diễn giải

4 cặp source/target: 2 cặp chọn mẫu theo X (giả định đúng do xây dựng), 2 cặp thời gian tự nhiên (giả định đáng ngờ).
- **Kết quả full:** robust 0/40 chứng nhận. Coverage 20/20. W_max 1.35–5.7.
- **So sánh:** unweighted chứng nhận 2/40, cả hai không gây hại. Gain target −1.4…+1.2%.
- **bike_year (screening):** gain dương ở nguồn nhưng âm ở đích (concept drift); không phương pháp nào chứng nhận nó.
- **Kết luận:** an toàn nhưng không có power trên dữ liệu thật.

## Khoá giao thức

- protocol.sha256: `9a1d449aa2ad18a35451ccf0a79614e6ed6f3b4809d01ed6a43da1dcda7d0e23`
- LOCK.json: 10 file được hash, khoá lúc 2026-12-14T14:38:34Z
- Verify: `python -c "from research_v5.common.lock import verify; print(verify('research_v5/results/S2-REAL'))"`

## Các lượt chạy (provenance)

Cột code_sha là HEAD lúc lượt chạy kết thúc. Nếu có commit trong lúc job chạy (chỉ đụng file của job khác),
sha có thể là commit sau khi job bắt đầu; tính toàn vẹn của code job được bảo đảm bằng lock hash, mà `run.py` verify khi khởi động.

| level | units | wall (s) | workers | code_sha | python | numpy | lightgbm |
|---|---|---|---|---|---|---|---|
| full | 40 | 62 | 1 | 4d577e8587 | 3.13.18 | 2.5.5 | 4.7.0 |
| screening | 12 | 15 | 1 | 9a35082316 | 3.13.18 | 2.5.5 | 4.7.0 |
| smoke | 1 | 3 | 1 | ea24612568 | 3.13.18 | 2.5.5 | 4.7.0 |

## Số unit (raw)

| level | dòng | status | tổng runtime unit (s) | peak RAM tối đa (MB) |
|---|---|---|---|---|
| smoke | 1 | {'ok': 1} | 2.7 | 255.2890625 |
| screening | 12 | {'ok': 12} | 14.2 | 272.87890625 |
| full | 40 | {'ok': 40} | 62.0 | 276.08203125 |

## verdict.json

```json
{
 "job": "S2-REAL",
 "level": "full",
 "verdict": "REPORTED",
 "safety_flag": false,
 "failures": 0,
 "note": "registry S2-01: coverage diagnostics, finite W_max, target scored after certificate"
}
```

Bảng đầy đủ kèm CI chính xác (Clopper–Pearson một phía, k/n): `summary.json`.

## Sai lệch dùng chung cho mọi job V5

- Dòng raw có `runtime_s`, `peak_memory_mb`, `data_hash` (job dữ liệu thật) nhưng không có `protocol_hash` hay
  `code_sha` trên từng dòng như schema §7.2. Hai giá trị này nằm ở `LOCK.json`/`protocol.sha256` và `_runs.log`
  của mỗi lượt chạy. Kích thước mô hình không được ghi.
