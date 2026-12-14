"""kwatch — push research_v3 CPU kernels and watch them (owner rule 2026-12-14: CPU QUEUED > 10 min → delete, re-push).
Spec JSON: [{"alias":"e14","job":"v3-d2-s0","args":"<slugs> <script> <args...>","alts":["e15"]}, ...]
Pulls each finished kernel to <dest>/<job>/. Exits when every kernel is terminal. Prints one line per event (aliases only).
usage: python research_v3/ops/kwatch.py spec.json dest"""
import json, os, re, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "research_v1", "ops"))
import kpush
QLIMIT, POLL, TERM = 600, 60, ("COMPLETE", "ERROR", "CANCEL_ACKNOWLEDGED", "CANCELLED")
MANIFEST = "research_v1/jobs/G0-D/dataset_manifest.csv"


def log(m): print(time.strftime("%H:%M:%S"), m, flush=True)


def push(k):
    ok = kpush.push(k["alias"], k["job"], "research_v3/ops/kentry.py", "none", True, [os.path.join(kpush.ROOT, f) for f in [MANIFEST] + k.get("data", [])],
                    k["args"].split(), [], [])
    k.update(t0=time.time(), state="PUSHED" if ok else "PUSH_FAIL", tries=k.get("tries", 0) + 1)
    log(f"PUSH {k['job']} {k['alias']} ok={ok} try={k['tries']}")


def main():
    spec, dest = json.load(open(sys.argv[1])), sys.argv[2]
    for k in spec: push(k)
    while any(k["state"] not in TERM + ("PULLED", "GAVE_UP") for k in spec):
        time.sleep(POLL)
        for k in spec:
            if k["state"] in TERM + ("PULLED", "GAVE_UP"): continue
            if k["state"] == "PUSH_FAIL":
                alts = k.get("alts", [])
                if k["tries"] >= 6: k["state"] = "GAVE_UP"; log(f"GAVE_UP {k['job']}"); continue
                if alts and k["tries"] % 2 == 0: k["alias"] = alts[(k["tries"] // 2 - 1) % len(alts)]
                time.sleep(30); push(k); continue
            s = kpush.status(k["alias"], k["job"])
            if s == "QUEUED" and time.time() - k["t0"] > QLIMIT:
                slug = "ecg-" + re.sub(r"[^a-z0-9-]", "-", k["job"].lower())
                if kpush.status(k["alias"], k["job"]) == "QUEUED":
                    kpush.kg(k["alias"], "kernels", "delete", f"{kpush.accounts()[k['alias']]['user']}/{slug}", "-y")
                    log(f"QUEUED>10min {k['job']} {k['alias']} deleted, re-push"); push(k)
                continue
            if s != k.get("last"): log(f"{k['job']} {k['alias']} {s}"); k["last"] = s
            if s in TERM:
                k["state"] = s; d = os.path.join(dest, k["job"]); kpush.pull(k["alias"], k["job"], d)
                log(f"PULLED {k['job']} {s} -> {d} wall={int(time.time() - k['t0'])}s"); k["state"] = "PULLED"; k["final"] = s
    json.dump(spec, open(os.path.join(dest, "kwatch_state.json"), "w"), indent=1)
    log("ALL_TERMINAL " + " ".join(f"{k['job']}={k.get('final', k['state'])}" for k in spec))


if __name__ == "__main__":
    main()
