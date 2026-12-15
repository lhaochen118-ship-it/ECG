# Báo cáo thời gian và độ trễ GPU RTX PRO 6000, và đề xuất hướng sau V3 (2026-12-14)

Báo cáo này được trả lời trong chat theo yêu cầu của chủ dự án. Số liệu gốc nằm ở `ops/state_anon.json` và trong log kernel của V1/V2. Chủ dự án đã chọn hướng 1 (residual chứng nhận trên LightGBM), từ đó dẫn tới `research_v4/PLAN_V4.md`.

## 1. Thời gian chạy và độ trễ của GPU RTX PRO 6000

Ba nguồn số liệu có độ đầy đủ khác nhau:

- **Đợt chạy gốc (orchestrator, 11–12/12):** ghi đủ thời điểm push, thời gian chờ và thời gian chạy. Mọi con số chính bên dưới lấy từ đây (`ops/state_anon.json`).
- **V1/V2:** log kernel chỉ ghi lúc kernel khởi động và thời gian chạy, không ghi lúc push. Vì vậy độ trễ chỉ biết được ở vài job có ghi lại.
- **V3:** chỉ chạy CPU, không dùng RTX.

**10 job GPU trên RTX đã hoàn thành (tính cả các lần push bị hủy trước đó):**

| Chỉ số | Giá trị |
|---|---|
| Tổng thời gian chạy thật | 13.250 s (3 giờ 41 phút) |
| Tổng thời gian chờ, tính từ lần push đầu tiên đến khi bắt đầu chạy | 25.924 s (7 giờ 12 phút) |
| **Tỷ lệ thời gian chờ** | **66,2%** (chạy 33,8%) |
| Nếu bỏ job dài nhất J2.8x (chạy 2 giờ 43 phút) | **chờ 87,6%**, chạy 12,4% |
| Trong 10 lần push chạy được ngay, không cần push lại | chờ 38,8%, chạy 61,2% |

Đây là tổng thời gian của từng job cộng lại, không phải thời gian đồng hồ, vì một số job chạy song song.

**Các độ trễ dài nhất:**

- **Job chờ lâu nhất là J3.3:**
  - Từ lần push đầu đến khi có kết quả mất **13.609 s, tức 3 giờ 47 phút**, trong khi chỉ chạy 326 s. Thời gian chờ chiếm **97,6%**.
  - Job bị push 5 lần trên e03, mỗi lần chờ 35–61 phút rồi bị hủy. Sau đó nó được đẩy sang e04–e07, và chỉ e07 nhận chạy sau 54 s.
- **Lần push đơn lẻ chờ lâu nhất:** khoảng 61 phút (3.644 s) rồi bị hủy, gặp ở J3.3 và ở các probe RTX trên e04–e07.
- **Lần push chờ lâu nhất nhưng vẫn chạy được:** 1.211 s (20,2 phút), ở J2.1-s0.
- **Tổng thời gian chờ của các lần push bị hủy:** 17.985 s (5 giờ).
- **V1/V2:**
  - Probe RTX: push khoảng 14:2x, khởi động lúc 15:40, tức chờ khoảng 75 phút.
  - X2 (V2): chờ hơn 95 phút, chạy chưa đến 5 phút.
  - Thời gian chạy của các job còn lại trên RTX: D02 1.320 s, D04-D 1.096 s, R0-REPRO 1.193 s, D10 399 s, D04-synth 146 s.

**Kết luận về GPU:** với job ngắn dưới 15 phút, thời gian chờ hàng đợi RTX luôn dài hơn thời gian chạy, thường gấp 2–10 lần. Phần lớn job V1/V3 thật ra chỉ cần CPU; chúng được đưa lên RTX vì máy RTX có 48 CPU. Hàng đợi CPU ở V3 nhanh hơn hẳn: mọi kernel đều chạy trong khoảng 1 phút sau khi push.

## 2. Đề xuất hướng nghiên cứu sau V3

Tôi xếp theo thứ tự ưu tiên, dựa trên những kết quả còn đứng được:

1. **Residual được chứng nhận đặt lên base learner bất kỳ, kể cả LightGBM.** Nên ưu tiên.
   - **Lý do:** D3b cho thấy residual được chứng nhận an toàn (0 lần gây hại trên null) và có ích khi có residual thật. Điểm yếu duy nhất là memory nền thua boosting.
   - **Cách làm:** thay memory bằng LightGBM hoặc TabPFN, rồi kiểm tra phần residual được chứng nhận có "không bao giờ làm hại, đôi khi giúp" hay không.
   - **Xác nhận độc lập:** dùng 2 task còn để dành chưa đụng tới là mercedes_benz và allstate_claims.
   - **Sửa thiết kế gate:** với 104 unit thì phải đạt đúng 0/104 mới qua Wilson upper ≤ .05. Ngay cả khi tỷ lệ thật chỉ 1% (dưới α = 5%), gate này vẫn rớt phần lớn số lần. Nên khóa trước cỡ mẫu null khoảng 400 unit; khi đó 4/400 có upper khoảng 2,5%.
   - **Cần GPU:** chỉ nếu chọn base là TabPFN.

2. **Chọn memory (ARD hay isotropic) bằng chứng nhận trên tập V.**
   - **Lý do:** D4 cho thấy ARD giúp với ames, không tác dụng với employee_salaries và gây hại với qsar.
   - **Cách làm:** chọn memory theo từng task bằng e-process. Cách này rẻ, chỉ cần CPU, và nhắm thẳng vào nguyên nhân D4 FAIL.

3. **Đóng track A và track B.**
   - A1 hợp lệ nhưng không có thêm power so với EB-CS.
   - B3 cho thấy độ bền đến từ hàm loss Huber chứ không phải M1-ms.
   - Tôi chỉ đề xuất ghi lại thành kết quả âm hoặc ghi chú kỹ thuật, không đầu tư thêm.

4. **Hạ tầng.** Mặc định chạy CPU. Chỉ dùng RTX cho job thật sự cần GPU (TabPFN) và dài trên 30 phút, nếu không thì thời gian chờ chiếm phần lớn.

Nếu bạn chọn hướng nào, tôi sẽ viết plan và protocol rồi khóa trước khi chạy, như ở V3.
