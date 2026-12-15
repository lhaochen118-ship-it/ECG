# REPORT — W0-W1

## Diễn giải

W0/W1 kiểm tính đúng (không phải kết quả khoa học).
- **Kết quả:** 27 test ID PASS (C0-01..04, E0-01..14, P0-01..05, S0-01..07, SPEC-REF).
- **P0-05:** lần full đầu FAIL vì hai nhóm có cùng multiset z nên hoà số thực. Đã sửa bằng tie-break dung sai tương
  đối 1e-9 (chọn index nhỏ nhất) và kiểm 20k seed không lệch. Log FAIL được giữ ở `run1_FAIL_*`.
- **junit cuối** (`junit_cps.xml`, 16 passed) chạy trên code sau amendment S1-A1. Bản trước A1 được giữ ở
  `run2_pre_A1_junit_cps.xml.txt`.
- **C0-03 trên mọi task thật:** xem `results/C0-03-REAL/` (130/130 unit PASS, kiểm sau khi chạy).

## verdict.json

```json
{
 "C0-01": "PASS",
 "C0-02": "PASS",
 "C0-03": "PASS",
 "C0-04": "PASS",
 "E0-01": "PASS",
 "E0-02": "PASS",
 "E0-03": "PASS",
 "E0-04": "PASS",
 "E0-05": "PASS",
 "E0-06": "PASS",
 "E0-07": "PASS",
 "E0-08": "PASS",
 "E0-09": "PASS",
 "E0-10": "PASS",
 "E0-11": "PASS",
 "E0-12": "PASS",
 "E0-13": "PASS",
 "E0-14": "PASS",
 "P0-01": "PASS",
 "P0-02": "PASS",
 "P0-03": "PASS",
 "P0-04": "PASS",
 "P0-05": "PASS",
 "S0-01": "PASS",
 "S0-02": "PASS",
 "S0-03": "PASS",
 "S0-04": "PASS",
 "S0-05": "PASS",
 "S0-06": "PASS",
 "S0-07": "PASS",
 "SPEC-REF": "PASS"
}
```

Bảng đầy đủ kèm CI chính xác (Clopper–Pearson một phía, k/n): `summary.json`.

## Sai lệch dùng chung cho mọi job V5

- Dòng raw có `runtime_s`, `peak_memory_mb`, `data_hash` (job dữ liệu thật) nhưng không có `protocol_hash` hay
  `code_sha` trên từng dòng như schema §7.2. Hai giá trị này nằm ở `LOCK.json`/`protocol.sha256` và `_runs.log`
  của mỗi lượt chạy. Kích thước mô hình không được ghi.
