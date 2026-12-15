# REPORT — P2-REAL

## Diễn giải

5 task dev, nhóm định nghĩa từ covariate. Một patch học từ S; V chia đôi thành nửa global và nửa group.
- **Kết quả full:** 50/50 ABSTAIN_INSUFFICIENT_EVIDENCE. False-safe 0. Không có cờ an toàn.
- **Nguyên nhân:**
  - nhóm có ít hơn m0 = 20 dòng (bike: spring/winter; house_prices: 4 nhóm);
  - gain thật quá nhỏ so với cận δM (.4–1.2%). Bike có gain +56% nhưng vẫn bị chặn bởi nhóm thiếu.
- **Kết luận:** an toàn nhưng không có power trên dữ liệu thật ở cỡ V hiện tại.

## Khoá giao thức

- protocol.sha256: `65aeaa908e90514a6e181d82ae932d909c6e7d482e03b0f5472e89d66a0165eb`
- LOCK.json: 10 file được hash, khoá lúc 2026-12-14T14:38:34Z
- Verify: `python -c "from research_v5.common.lock import verify; print(verify('research_v5/results/P2-REAL'))"`

## Các lượt chạy (provenance)

Cột code_sha là HEAD lúc lượt chạy kết thúc. Nếu có commit trong lúc job chạy (chỉ đụng file của job khác),
sha có thể là commit sau khi job bắt đầu; tính toàn vẹn của code job được bảo đảm bằng lock hash, mà `run.py` verify khi khởi động.

| level | units | wall (s) | workers | code_sha | python | numpy | lightgbm |
|---|---|---|---|---|---|---|---|
| full | 50 | 178 | 1 | de74e9e8cf | 3.13.18 | 2.5.5 | 4.7.0 |
| screening | 25 | 98 | 1 | 9a35082316 | 3.13.18 | 2.5.5 | 4.7.0 |
| smoke | 1 | 6 | 1 | ea24612568 | 3.13.18 | 2.5.5 | 4.7.0 |

## Số unit (raw)

| level | dòng | status | tổng runtime unit (s) | peak RAM tối đa (MB) |
|---|---|---|---|---|
| smoke | 1 | {'ok': 1} | 6.2 | 253.22265625 |
| screening | 25 | {'ok': 25} | 97.5 | 294.33984375 |
| full | 50 | {'ok': 50} | 177.4 | 284.49609375 |

## verdict.json

```json
{
 "job": "P2-REAL",
 "level": "full",
 "verdict": "REPORTED",
 "safety_flag": false,
 "failures": 0,
 "note": "registry P2-01: report abstention and label cost; no pass/fail gate"
}
```

Bảng đầy đủ kèm CI chính xác (Clopper–Pearson một phía, k/n): `summary.json`.

## Sai lệch dùng chung cho mọi job V5

- Dòng raw có `runtime_s`, `peak_memory_mb`, `data_hash` (job dữ liệu thật) nhưng không có `protocol_hash` hay
  `code_sha` trên từng dòng như schema §7.2. Hai giá trị này nằm ở `LOCK.json`/`protocol.sha256` và `_runs.log`
  của mỗi lượt chạy. Kích thước mô hình không được ghi.
