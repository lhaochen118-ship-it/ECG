"""Export owner messages + agent text reports of a session transcript to markdown, redacting Kaggle tokens and real
account names. usage: python export_chat.py <session.jsonl> <names_file (one real name per line)> <out.md>"""
import json
import re
import sys

src, names, dst = sys.argv[1:4]
pat = [l.strip() for l in open(names) if l.strip() and l.strip().lower() not in ("token", "username")]
out = ["# Lưu trữ hội thoại phiên 2026-12-14 → 12-15 (V3 → V4 → V5.1)\n",
       "Tài liệu gồm mọi tin nhắn của chủ dự án và mọi báo cáo văn bản của agent, theo thứ tự thời gian.",
       "- Bí mật Kaggle và tên tài khoản thật đã được che bằng [REDACTED].",
       "- Thông báo tự động và tool call không được lưu ở đây.",
       "- Sinh bằng `research_v5/tools/export_chat.py`.\n"]
for l in open(src):
    try:
        r = json.loads(l)
    except Exception:
        continue
    t = r.get("type")
    m = r.get("message", {})
    c = m.get("content") if isinstance(m, dict) else None
    if t == "user":
        txt = c if isinstance(c, str) else "".join(x.get("text", "") for x in c or [] if isinstance(x, dict)
                                                   and x.get("type") == "text")
        s = txt.lstrip()
        if not s or s.startswith(("<task-notification", "Stop hook feedback", "[SYSTEM NOTIFICATION", "<system-reminder",
                                  "<command-")) or "<task-notification>" in s:
            continue
        if "This session is being continued" in txt:
            txt = "[ngữ cảnh được tự động tóm tắt vì hết context]"
        who = "CHỦ DỰ ÁN"
    elif t == "assistant" and isinstance(c, list):
        txt = "".join(x.get("text", "") for x in c if x.get("type") == "text")
        if len(txt.strip()) < 40:
            continue
        who = "AGENT"
    else:
        continue
    txt = re.sub(r"KGAT_[A-Za-z0-9]+", "[REDACTED]", txt)
    for p in pat:
        txt = re.sub(r"\b" + re.escape(p) + r"\b", "[REDACTED]", txt)
    out.append(f"\n---\n### {who} — {r.get('timestamp', '')}\n\n{txt}\n")
open(dst, "w").write("\n".join(out))
print(len(out) - 5, "messages")
