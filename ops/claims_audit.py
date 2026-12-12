"""J3.7 — claims audit (registry: every claim of RESEARCH_MASTER_PLAN §29 tied to job + result; success = 100% of
claims have evidence, failure action = drop unsupported claims). Reads results/<job>/status.json only; writes
results/J3.7/claims_audit.md and results/J3.7/status.json. Mapping rule fixed in this file (D-016):
  a claim is SUPPORTED iff every job the plan lists for it exists and its result is PASS/SUPPORT;
  REFUTED iff any listed job FAILed / NOT_SUPPORTED against the claim's direction;
  NO-EVIDENCE iff a listed job was not run (cancelled / never planned with the needed variant).
Usage: python ops/claims_audit.py"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLAIMS = [
    ("C1", "Cổng hợp nhất kiểm soát lỗi ở mức α (Định lý 6), kể cả SYN-REDUND và đối kháng", ["J1.2", "J3.1"]),
    ("C2", "Cấu trúc dư thừa so với bộ nhớ không được chứng nhận (Mệnh đề 10): khác biệt với residual_gain=fixed",
     ["J1.2", "J2.2:residual_gain_fixed"]),
    ("C3", "Lượng hợp nhất tự điều chỉnh theo khả năng dự đoán; hợp nhất toàn phần overfit ở SNR thấp", ["J1.3", "J3.6"]),
    ("C4", "EGC-TFM không bao giờ tệ hơn TFM có ý nghĩa và cải thiện trên ≥ 20% bộ", ["J2.1", "J3.2"]),
    ("C5", "Cổng mới lạ cải thiện ngoại suy (≥ 10% trên SYN-SHIFT và dịch chuyển thật)", ["J1.4", "J2.4"]),
    ("C6", "Lợi ích lớn nhất ở n vừa (cực đại nội tại)", ["J2.3"]),
    ("C7", "Tốc độ học thấp chiều nhờ hợp nhất (độ dốc log-log)", ["J3.5"]),
]
# results outside §29 that have evidence (reported, NOT promoted to claims: G3 FAIL -> no publication, D-014)
EXTRA = [("H04", "EGC không tệ hơn memory-only của chính nó", ["J1.5"]),
         ("H18", "EGC cho phân loại không tệ hơn memory-only", ["J2.6"]),
         ("H20", "n = 20000 chạy < 30 phút (kernel và TFM)", ["J2.8"]),
         ("H09", "EGC thu hẹp khoảng cách OOD so với memory", ["J2.4"]),
         ("EGC-TFMc", "memory = logit bộ phân loại TFM gốc: không tệ hơn TFM (thăm dò)", ["J2.1c"]),
         ("Repro", "Tái lập 100% (J3.3)", ["J3.3"])]
GOOD = {"PASS", "SUPPORT"}
BAD = {"FAIL", "NOT_SUPPORTED", "REFUTED"}


def status(job):
    if ":" in job:
        return None, "variant not run"
    f = os.path.join(ROOT, "results", job, "status.json")
    if not os.path.exists(f):
        return None, "not run"
    d = json.load(open(f))
    return d.get("result"), d.get("gate") or d.get("hypothesis") or ""


def verdict(jobs):
    rs = [status(j)[0] for j in jobs]
    if any(r in BAD for r in rs):
        return "REFUTED / KHÔNG ỦNG HỘ"
    if any(r is None for r in rs):
        return "KHÔNG CÓ BẰNG CHỨNG"
    if all(r in GOOD for r in rs):
        return "ỦNG HỘ"
    return "CHƯA KẾT LUẬN (" + ",".join(map(str, rs)) + ")"


def main():
    L = ["# J3.7 — Kiểm toán tuyên bố (Mục 29) — luật trong ops/claims_audit.py (D-016)", "",
         "| # | Tuyên bố | Job | Kết quả từng job | Phán quyết |", "|---|---|---|---|---|"]
    out = {}
    for cid, text, jobs in CLAIMS + EXTRA:
        per = "; ".join(f"{j}: {status(j)[0] or status(j)[1]}" for j in jobs)
        v = verdict(jobs)
        out[cid] = dict(jobs=jobs, verdict=v)
        L.append(f"| {cid} | {text} | {', '.join(jobs)} | {per} | **{v}** |")
        if cid == "C7":
            L += ["", "## Kết quả ngoài Mục 29 (có bằng chứng; không nâng thành tuyên bố vì G3 FAIL → không công bố)",
                  "", "| # | Nội dung | Job | Kết quả | Phán quyết |", "|---|---|---|---|---|"]
    n_sup = sum(out[c[0]]["verdict"] == "ỦNG HỘ" for c in CLAIMS)
    L += ["", f"**Mục 29: {n_sup}/{len(CLAIMS)} tuyên bố có bằng chứng ủng hộ.** Theo registry (thất bại → bỏ tuyên bố "
               "không có bằng chứng), mọi tuyên bố không ở trạng thái ỦNG HỘ bị bỏ. G3 FAIL → không công bố (D-014).",
          "", "Những gì KHÔNG tuyên bố (giữ nguyên Mục 29): EGC vượt SOTA; bảo đảm cho refit; bảo đảm dưới dịch "
              "chuyển phân phối; G + F là cấu trúc thật."]
    os.makedirs(os.path.join(ROOT, "results", "J3.7"), exist_ok=True)
    open(os.path.join(ROOT, "results", "J3.7", "claims_audit.md"), "w").write("\n".join(L) + "\n")
    json.dump(dict(gate="G3", result="PASS" if n_sup == len(CLAIMS) else "FAIL", claims_supported=n_sup,
                   n_claims=len(CLAIMS), claims=out, rule="see ops/claims_audit.py"),
              open(os.path.join(ROOT, "results", "J3.7", "status.json"), "w"), indent=1)
    print(f"claims supported {n_sup}/{len(CLAIMS)}")


if __name__ == "__main__":
    main()
