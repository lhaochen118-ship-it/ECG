# REPORT — E2-CONTROLS

## Diễn giải

Positive/negative controls cho FrozenBaseCRB trên base LightGBM fit trên H (xem bảng trong summary).
- **Screening:** gate 3/4 cấu trúc lõi qua (E2-01/02/03); E2-04 PAIR chỉ chứng nhận 22% ở n = 2000. Median gain
  tương đối .157. Harmful-cert 0 ở mọi ô.
- **Ở n = 500:** gần như không chứng nhận (0–3%) dù CRB_uncert tìm được gain .07–.13. Chi phí của chứng nhận là power ở n nhỏ.
- **E2-07 ở n = 5000:** 57% chứng nhận với gain dương .022. Base trên H vẫn có bias/variance sửa được; không có
  chứng nhận gây hại.
- **E2-08 (ngoại suy support):** gain khoảng 63%, là use-case mạnh nhất.
- **Full:** xem verdict.json. Nếu verdict.json chưa có thì job đang chạy.

## Khoá giao thức

- protocol.sha256: `4d8533a395e11d9015c4ebab3b0a7f24e36b3e09bc67c8d09910cca057ac3c1f`
- LOCK.json: 13 file được hash, khoá lúc 2026-12-14T13:21:18Z
- Verify: `python -c "from research_v5.common.lock import verify; print(verify('research_v5/results/E2-CONTROLS'))"`

## Các lượt chạy (provenance)

Cột code_sha là HEAD lúc lượt chạy kết thúc. Nếu có commit trong lúc job chạy (chỉ đụng file của job khác),
sha có thể là commit sau khi job bắt đầu; tính toàn vẹn của code job được bảo đảm bằng lock hash, mà `run.py` verify khi khởi động.

| level | units | wall (s) | workers | code_sha | python | numpy | lightgbm |
|---|---|---|---|---|---|---|---|
| full | 4500 | 2755 | 4 | 4e748b0cdd | 3.13.18 | 2.5.5 | 4.7.0 |
| screening | 4500 | 3116 | 3 | ea24612568 | 3.13.18 | 2.5.5 | 4.7.0 |
| smoke | 750 | 132 | 2 | 106bc2bc13 | 3.13.18 | 2.5.5 | 4.7.0 |

## Số unit (raw)

| level | dòng | status | tổng runtime unit (s) | peak RAM tối đa (MB) |
|---|---|---|---|---|
| smoke | 750 | {'ok': 750} | 261.9 | 256.08984375 |
| screening | 4500 | {'ok': 4500} | 9337.5 | 267.19921875 |
| full | 4500 | {'ok': 4500} | 11005.5 | 265.61328125 |

## verdict.json

```json
{
 "job": "E2-CONTROLS",
 "level": "full",
 "verdict": {
  "E2-01..04 gate": "PASS",
  "E2-01": "PASS",
  "E2-02": "PASS",
  "E2-03": "PASS",
  "E2-04": "FAIL",
  "E2-05": "REPORTED",
  "E2-08": "REPORTED",
  "E2-09": "REPORTED",
  "E2-06": "PASS",
  "E2-07": "PASS"
 }
}
```

Bảng đầy đủ kèm CI chính xác (Clopper–Pearson một phía, k/n): `summary.json`.

## Sai lệch dùng chung cho mọi job V5

- Dòng raw có `runtime_s`, `peak_memory_mb`, `data_hash` (job dữ liệu thật) nhưng không có `protocol_hash` hay
  `code_sha` trên từng dòng như schema §7.2. Hai giá trị này nằm ở `LOCK.json`/`protocol.sha256` và `_runs.log`
  của mỗi lượt chạy. Kích thước mô hình không được ghi.
