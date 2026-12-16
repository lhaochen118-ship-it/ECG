# OPS_RULES_V7 — thang đánh giá kết quả (chủ dự án 2026-12-16, D-033) + kế thừa OPS_RULES_V6

## Thang đánh giá (thay cho PASS/FAIL nhị phân của từng hướng)
| Nhãn | Khi nào |
|---|---|
| STRONG_POS | vượt rõ tiêu chí, an toàn giữ |
| POS | đạt tiêu chí |
| MIXED / WEAK_POS | đạt một phần, hoặc tốt ở một setup và không tốt ở setup khác |
| MILD_NEG | hơi âm (kém baseline một chút, power thấp, không cải thiện) → **BẮT BUỘC thử biến thể / setup khác** trước khi kết luận |
| FAIL | CHỈ khi thực sự rất tiêu cực: vi phạm an toàn có ý nghĩa thống kê (CP **dưới** của tỉ lệ hại/miss > giới hạn), hoặc hại rõ rệt trên đa số unit, hoặc bị thống trị hoàn toàn sau khi đã thử biến thể |

Gate khoá trước của job vẫn báo đúng như luật khoá (không sửa sau khi thấy kết quả), nhưng **kết luận về một HƯỚNG nghiên
cứu** dùng thang trên.

## Khi một hướng FAIL hoặc MILD_NEG
1. **Rà code kỹ** (đối chiếu công thức với bài báo/định lý, kiểm đơn vị, dấu, phạm vi, α chia đúng, rng, lỗi off-by-one),
   ghi biên bản rà vào REPORT.md của job ("Code review").
2. **Thử biến thể**: đổi setup (kích thước, phân bổ α, thứ tự kiểm định, chia mẫu, ngưỡng clip, tham số tuning đăng ký trước,
   dữ liệu khác). Một ý tưởng thất bại ở setup này có thể thành công ở setup khác.
3. Biến thể là thăm dò (exploratory) trên task dev; vẫn khoá protocol trước full; ghi rõ "chọn biến thể trên dev".
4. Chỉ gắn FAIL cho hướng sau bước 1–2.

## Kế thừa
Mọi quy tắc trong `research_v6/OPS_RULES_V6.md` (tiến độ %, báo số test case, không hỏi trừ lỗi môi trường/thêm acc,
ghi ý tưởng vào NEXT_BATCH_IDEAS, không commit token, khoá protocol trước full).
