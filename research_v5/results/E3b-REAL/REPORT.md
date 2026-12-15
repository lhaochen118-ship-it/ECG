# REPORT — E3b-REAL

## Diễn giải

Giao thức E3 mới (D-026): V cùng giai đoạn với T. Với bike/wind, giai đoạn triển khai (30% cuối) được chia
thành khối và gán ngẫu nhiên vào V hoặc T; task iid/grouped giữ như E3; seed mới.
- **Luật red flag đăng ký trước:** ô (task, size) có ≥ 3 seed được chứng nhận và gain T trung vị (trên các seed được
  chứng nhận) < −.05.
- **Gate:** giống E3, ở size full.
- **Sai lệch cố ý khỏi spec §4.4** ("latest T").
- **Trạng thái:** xem verdict_screening.json / verdict.json; full chỉ chạy khi chủ dự án đồng ý.

## Khoá giao thức

- protocol.sha256: `d783de8108efcdc58ca87016948b8913e7cda80f1318dcdb5a0476f00bd81414`
- LOCK.json: 10 file được hash, khoá lúc 2026-12-15T12:40:31Z
- Verify: `python -c "from research_v5.common.lock import verify; print(verify('research_v5/results/E3b-REAL'))"`

## Các lượt chạy (provenance)

Cột code_sha là HEAD lúc lượt chạy kết thúc. Nếu có commit trong lúc job chạy (chỉ đụng file của job khác),
sha có thể là commit sau khi job bắt đầu; tính toàn vẹn của code job được bảo đảm bằng lock hash, mà `run.py` verify khi khởi động.

| level | units | wall (s) | workers | code_sha | python | numpy | lightgbm |
|---|---|---|---|---|---|---|---|
| smoke | 1 | 10 | 1 | c4f9094080 | 3.13.18 | 2.5.5 | 4.7.0 |

## Số unit (raw)

| level | dòng | status | tổng runtime unit (s) | peak RAM tối đa (MB) |
|---|---|---|---|---|
| smoke | 1 | {'ok': 1} | 10.2 | 304.11328125 |
| screening | 54 | {'ok': 54} | 432.2 | 332.02734375 |

## verdict_smoke.json

```json
{
 "job": "E3b-REAL",
 "level": "smoke",
 "verdict": {
  "red_flag": false
 }
}
```

## Sai lệch dùng chung cho mọi job V5

- Dòng raw có `runtime_s`, `peak_memory_mb`, `data_hash` (job dữ liệu thật) nhưng không có `protocol_hash` hay
  `code_sha` trên từng dòng như schema §7.2. Hai giá trị này nằm ở `LOCK.json`/`protocol.sha256` và `_runs.log`
  của mỗi lượt chạy. Kích thước mô hình không được ghi.
