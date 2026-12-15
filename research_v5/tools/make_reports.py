"""Write results/<JOB>/REPORT.md for every V5 job from protocol/LOCK/_runs.log/summary/verdict + a hand-written
interpretation (INTERP). Re-run after any job finishes: python research_v5/tools/make_reports.py"""
import json
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parents[1] / "results"

INTERP = {
    "W0-W1": """W0/W1 kiểm tính đúng (không phải kết quả khoa học).
- **Kết quả:** 27 test ID PASS (C0-01..04, E0-01..14, P0-01..05, S0-01..07, SPEC-REF).
- **P0-05:** lần full đầu FAIL vì hai nhóm có cùng multiset z nên hoà số thực. Đã sửa bằng tie-break dung sai tương
  đối 1e-9 (chọn index nhỏ nhất) và kiểm 20k seed không lệch. Log FAIL được giữ ở `run1_FAIL_*`.
- **junit cuối** (`junit_cps.xml`, 16 passed) chạy trên code sau amendment S1-A1. Bản trước A1 được giữ ở
  `run2_pre_A1_junit_cps.xml.txt`.
- **C0-03 trên mọi task thật:** xem `results/C0-03-REAL/` (130/130 unit PASS, kiểm sau khi chạy).""",
    "E1-DIRECT": """e-process mixture-betting (DEFAULT_GRID, ngưỡng log(1/α)) trên Z bị chặn: hiệu chỉnh null trực tiếp.
- **Null:** mọi null đăng ký có tỷ lệ vượt ngưỡng CP upper ≤ .034, dưới gate .06. Tỷ lệ điểm: .0016–.0296, dưới α = .05.
- **E1-09:** Bonferroni theo checkpoint giữ được α.
- **E1-10 (REPORTED):** power theo drift là 15.7% ở drift .05 và 66.5% ở drift .1; n dừng trung vị khoảng 480–500.
- **Hạn chế:** chỉ kiểm e-process với Z có phân phối đăng ký, không kiểm toàn pipeline (pipeline do E1-E2E kiểm).""",
    "E1-E2E": """CRB end-to-end ở null: E1-06 hoán vị y (n = 2000), E1-07 base oracle (không còn residual; nhiễu Gauss và t3).
- **Kết quả:** chứng nhận sai 1/1000 (CP upper .0047) và 0/1000 (CP upper ≤ .006). Abstain 99.9–100%.
- **So với V4-E1** (33/400 sai): lỗi lệch loss đã được loại bỏ, vì chứng nhận và đánh giá dùng cùng Huber.
- **Bản không chứng nhận** (CRB_uncert) có gain trung vị âm khoảng −.5%. Chứng nhận chính là thứ ngăn bước có hại.""",
    "E2-CONTROLS": """Positive/negative controls cho FrozenBaseCRB trên base LightGBM fit trên H (xem bảng trong summary).
- **Screening:** gate 3/4 cấu trúc lõi qua (E2-01/02/03); E2-04 PAIR chỉ chứng nhận 22% ở n = 2000. Median gain
  tương đối .157. Harmful-cert 0 ở mọi ô.
- **Ở n = 500:** gần như không chứng nhận (0–3%) dù CRB_uncert tìm được gain .07–.13. Chi phí của chứng nhận là power ở n nhỏ.
- **E2-07 ở n = 5000:** 57% chứng nhận với gain dương .022. Base trên H vẫn có bias/variance sửa được; không có
  chứng nhận gây hại.
- **E2-08 (ngoại suy support):** gain khoảng 63%, là use-case mạnh nhất.
- **Full:** xem verdict.json. Nếu verdict.json chưa có thì job đang chạy.""",
    "P1-SIM": """IUT Pareto-safe (global AND mọi nhóm), luồng global iid tách khỏi luồng group-conditional; 45 thiết kế × 2000 rep.
- **Null:** false-safe tối đa 51/2000 (P1-06 K10 sát biên, CP upper .032). Overlap null P1-10: 43/2000.
- **Power:** P1-01 ≥ .9975.
- **Chi phí nhãn:** adaptive tiết kiệm 41–72% so với uniform, nhưng gần như 0% so với active round-robin khi H1 đúng.
  Khoản tiết kiệm so với active RR chỉ xuất hiện khi có nhóm bị hại (fail-fast 15–29% ở P1-08).
- **Kết luận:** claim nên là "hợp lệ + fail-fast", không phải "tiết kiệm nhãn nhờ bottleneck".
- **Chưa báo cáo riêng:** chi phí sàng lọc (screening cost) cho nhóm hiếm có trong bảng summary (median_screen_cost).
  Cỡ mẫu nhóm tối thiểu chưa tách thành cột riêng.""",
    "S1-SIM": """Ratio set CP hữu hạn bin (tail δ/(4J)), envelope dưới từng điểm, e-process α = .025, tổng ngân sách lỗi .05.
- **Coverage:** CP lower ≥ .9979 ở mọi thiết kế thường. False-cert robust ≤ .0041 (CP upper).
- **Unweighted:** chứng nhận sai 96–100% ở null có shift.
- **Vi phạm giả định:** S1-08 (shift trong bin) và S1-09 (concept drift): robust sai 2.5% (J2) và .1% (J4), trong
  khi plug-in/oracle sai 86–89%.
- **S1-10 bin hiếm:** abstain đúng luật.
- **Power (âm):** gần 0 với D hai điểm ±1 khi J ≥ 4. Gate PASS dựa vào các thiết kế nhiễu thấp của amendment A1
  (power 92–100%), thêm sau screening và trước full.
- **Chưa tính:** độ rộng cận dưới robust (robust lower-gain width).
- **Hướng sửa:** envelope theo bin (LP).""",
    "P2-REAL": """5 task dev, nhóm định nghĩa từ covariate. Một patch học từ S; V chia đôi thành nửa global và nửa group.
- **Kết quả full:** 50/50 ABSTAIN_INSUFFICIENT_EVIDENCE. False-safe 0. Không có cờ an toàn.
- **Nguyên nhân:**
  - nhóm có ít hơn m0 = 20 dòng (bike: spring/winter; house_prices: 4 nhóm);
  - gain thật quá nhỏ so với cận δM (.4–1.2%). Bike có gain +56% nhưng vẫn bị chặn bởi nhóm thiếu.
- **Kết luận:** an toàn nhưng không có power trên dữ liệu thật ở cỡ V hiện tại.""",
    "S2-REAL": """4 cặp source/target: 2 cặp chọn mẫu theo X (giả định đúng do xây dựng), 2 cặp thời gian tự nhiên (giả định đáng ngờ).
- **Kết quả full:** robust 0/40 chứng nhận. Coverage 20/20. W_max 1.35–5.7.
- **So sánh:** unweighted chứng nhận 2/40, cả hai không gây hại. Gain target −1.4…+1.2%.
- **bike_year (screening):** gain dương ở nguồn nhưng âm ở đích (concept drift); không phương pháp nào chứng nhận nó.
- **Kết luận:** an toàn nhưng không có power trên dữ liệu thật.""",
    "E3-REAL": """8 task dev; các arm F_frozen, CRB_cert, CRB_uncert, LGB_retrain_HS/HSV, LGB_tuned_HS.
- **Gate đăng ký trước:** ở size full, (a) median gain các task > 0, (b) ≥ 6/8 task dương, (c) không task nào < −5%;
  thêm so sánh xem retrain có trội hơn không.
- **Phụ thuộc:** registry ghi E2-04 là phụ thuộc. E2-04 yếu, nhưng gate E2 tổng (3/4) cho phép chạy.
- **Screening RED FLAG** (xem `RED_FLAG_SCREENING.md`): bike_sharing (temporal) ở n = 2000 được chứng nhận 5/5 nhưng
  gain trên T là −1.54, vì T (mùa đông) nằm ngoài support của S/V (hè/thu), tức V và T không cùng phân phối.
- **Hệ quả:** không chạy full (spec §8). Verdict E3-01 = STOPPED_AT_SCREENING. Lượt full tự khởi động bị dừng sau 28
  unit; raw được giữ ở `raw/full_ABORTED_screening_redflag/` và không dùng.
- **Giá trị thực dụng ở screening:** CRB_cert dương chỉ ở bike/wind/qsar. retrain_HSV thường tốt hơn.""",
    "E3b-REAL": """Giao thức E3 mới (D-026): V cùng giai đoạn với T. Với bike/wind, giai đoạn triển khai (30% cuối) được chia
thành khối và gán ngẫu nhiên vào V hoặc T; task iid/grouped giữ như E3; seed mới.
- **Luật red flag đăng ký trước:** ô (task, size) có ≥ 3 seed được chứng nhận và gain T trung vị (trên các seed được
  chứng nhận) < −.05.
- **Gate:** giống E3, ở size full.
- **Sai lệch cố ý khỏi spec §4.4** ("latest T").
- **Screening** (`SCREENING_RESULT.md`): không red flag; 0/19 chứng nhận gây hại; bike n = 2000 nay bỏ phiếu trắng.
- **Thực dụng âm:** chỉ dương ở bike/wind; dự báo gate FAIL.
- **Lỗi size "full"** bỏ 3 task; đã sửa bằng amendment A1 (commit `1c46246`).
- **Full: E3b-01 FAIL** (3/8 task dương; retrain ≥ CRB ở 6/8). An toàn: 0/66 chứng nhận gây hại. Xem `FULL_RESULT.md`.""",
}


def runs(job):
    out = []
    for p in sorted((R / job / "raw").glob("*/_runs.log")):
        for l in open(p):
            out.append(json.loads(l))
    return out


def unit_counts(job):
    c = {}
    for lvl in ("smoke", "screening", "full"):
        rows = [json.loads(l) for p in sorted((R / job / "raw" / lvl).glob("*.jsonl")) for l in open(p)]
        if rows:
            st = Counter(r.get("status", "ok") for r in rows)
            rt = [r.get("runtime_s") for r in rows if isinstance(r.get("runtime_s"), (int, float))]
            pm = [r.get("peak_memory_mb") for r in rows if isinstance(r.get("peak_memory_mb"), (int, float))]
            c[lvl] = dict(rows=len(rows), status=dict(st), sum_runtime_s=round(sum(rt), 1),
                          max_peak_mb=max(pm) if pm else None)
    return c


def main():
    for job in INTERP:
        d = R / job
        if not d.exists():
            continue
        L = ["# REPORT — " + job, "", "## Diễn giải", "", INTERP[job], ""]
        lock = d / "LOCK.json"
        if lock.exists():
            lk = json.loads(lock.read_text())
            L += ["## Khoá giao thức", "",
                  f"- protocol.sha256: `{(d / 'protocol.sha256').read_text().strip()[:64]}`",
                  f"- LOCK.json: {len(lk.get('files', lk))} file được hash, khoá lúc {lk.get('time', lk.get('locked_at', '?'))}",
                  "- Verify: `python -c \"from research_v5.common.lock import verify; print(verify('research_v5/results/"
                  + job + "'))\"`", ""]
        rs = runs(job)
        if rs:
            L += ["## Các lượt chạy (provenance)", "",
                  "Cột code_sha là HEAD lúc lượt chạy kết thúc. Nếu có commit trong lúc job chạy (chỉ đụng file của job khác),",
                  "sha có thể là commit sau khi job bắt đầu; tính toàn vẹn của code job được bảo đảm bằng lock hash, mà `run.py` verify khi khởi động.", "",
                  "| level | units | wall (s) | workers | code_sha | python | numpy | lightgbm |", "|---|---|---|---|---|---|---|---|"]
            for r in rs:
                pk = r.get("packages", {})
                L.append(f"| {r['level']} | {r.get('tasks_run')} | {r['wall_s']:.0f} | {r['workers']} | {r['code_sha'][:10]} | "
                         f"{r.get('python')} | {pk.get('numpy')} | {pk.get('lightgbm')} |")
            L.append("")
        uc = unit_counts(job)
        if uc:
            L += ["## Số unit (raw)", "", "| level | dòng | status | tổng runtime unit (s) | peak RAM tối đa (MB) |",
                  "|---|---|---|---|---|"]
            for k, v in uc.items():
                L.append(f"| {k} | {v['rows']} | {v['status']} | {v['sum_runtime_s']} | {v['max_peak_mb']} |")
            L.append("")
        for name in ("verdict.json", "verdict_screening.json", "verdict_smoke.json"):
            if (d / name).exists():
                L += [f"## {name}", "", "```json", (d / name).read_text().strip(), "```", ""]
                break
        for name in ("summary.json", "summary_screening.json"):
            if (d / name).exists():
                L += [f"Bảng đầy đủ kèm CI chính xác (Clopper–Pearson một phía, k/n): `{name}`.", ""]
                break
        L += ["## Sai lệch dùng chung cho mọi job V5", "",
              "- Dòng raw có `runtime_s`, `peak_memory_mb`, `data_hash` (job dữ liệu thật) nhưng không có `protocol_hash` hay",
              "  `code_sha` trên từng dòng như schema §7.2. Hai giá trị này nằm ở `LOCK.json`/`protocol.sha256` và `_runs.log`",
              "  của mỗi lượt chạy. Kích thước mô hình không được ghi.", ""]
        (d / "REPORT.md").write_text("\n".join(L))
        print("wrote", job)


if __name__ == "__main__":
    main()
