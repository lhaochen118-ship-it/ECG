# J3.4 — Phân tích thất bại (luật khoá D-015, commit bf536c2)

Kết quả theo luật: **INCOMPLETE** — 43 cặp (bộ × nhánh) kém TFM có ý nghĩa ở J2.1/J3.2; 40 được quy nguyên nhân kiểm chứng, 3 không: dev/blood-transfusion-service-center/tfm, dev/heloc/tfm, holdout/credit_card_clients_default/tfm.

## Tổng hợp (nguyên nhân chính / phụ)

- **kernel**: MEM-KERNEL / MEMORY-OPTIMAL: 10; MEM-KERNEL / CAPTURED: 10; MEM-KERNEL / NO-LOW-DIM: 3; MEM-KERNEL / LIBRARY: 2; MEM-KERNEL / V-SIZE: 1
- **tfm**: MEM-LOGIT / MEMORY-OPTIMAL: 13; OTHER / MEMORY-OPTIMAL: 3; MEM-LOGIT / LIBRARY: 1

## Đọc kết quả
1. **Nhánh kernel (phép so sánh chính, D-013): 26/26 thất bại là MEM-KERNEL.** Phần hợp nhất không bao giờ làm tệ hơn memory của chính nó (consolidation_part ≤ 0.01 ở mọi bộ; thường âm = EGC tốt hơn memory). Toàn bộ khoảng cách tới TFM là của kernel memory. Nguyên nhân phụ: MEMORY-OPTIMAL 10 (không còn phần dư học được), CAPTURED 10 (EGC đã lấy phần lớn cấu trúc thấp chiều nhưng memory quá xa TFM), NO-LOW-DIM 3, LIBRARY 2 (jm1, taiwanese_bankruptcy), V-SIZE 1 (churn).
2. **Nhánh EGC-TFM, phân loại: 14/17 là MEM-LOGIT.** Với 0 bước chứng nhận, memory logit (TFM hồi quy trên phần dư w) kém bộ phân loại TabICL gốc (clf_mem_gap tới 1.42 ở hazelnut). Phần dư của TFM gốc gần như không học được (MEMORY-OPTIMAL 16/17) → không còn gì cho khối G hợp nhất. Hồi quy EGC-TFM = TFM (0 bước, hòa).
3. **3 trường hợp không giải thích (luật):** blood-transfusion, heloc, credit_card_clients (tfm, nhị phân), thua 0.5–1.2%; clf_mem_gap 0.006/0.002/0.001 < ngưỡng 0.01. Quan sát (không đổi luật): ở blood-transfusion clf_mem_gap = 0.5×total, cùng hướng MEM-LOGIT; hai bộ còn lại là chênh lệch nhỏ chưa quy được.

## Hệ quả (chưa phải tuyên bố)
- Nút thắt là **chất lượng memory**, không phải cơ chế chứng nhận: kernel memory kém TFM 2–113%; EGC không gây hại.
- Phân loại với TFM cần memory = bộ phân loại TFM gốc (logit của nó), không phải TFM hồi quy trên w — thay đổi thiết kế, cần giao thức mới nếu chủ dự án muốn thử.

## Nhánh được ủng hộ (thăm dò, sau khi thấy dữ liệu — không xác nhận)
- H04 (EGC ≥ memory, kernel, 30 bộ): kém có ý nghĩa 1/30 (QSAR_fish_toxicity), tốt hơn 13/30.
- H18 (phân loại, 22 bộ nhị phân TabArena): kém 0/22, tốt hơn 11/22.

## Bảng đầy đủ

| list | dataset | arm | kém TFM | primary | secondary | total | memory | consol. | gain_low | gain_full | cap_def | cap_v50 | clf_mem_gap |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dev | Amazon_employee_access | kernel | ✗ | MEM-KERNEL | MEMORY-OPTIMAL | 0.123 | 0.163 | -0.030 | 0.000 | 0.000 | 0.000 | 0.000 |  |
| dev | Amazon_employee_access | tfm | ✗ | MEM-LOGIT | MEMORY-OPTIMAL | 0.072 | 0.000 | 0.072 | 0.000 | 0.000 | -0.059 | -0.059 | 0.059 |
| dev | Another-Dataset-on-used-Fiat-500 | kernel | ✗ | MEM-KERNEL | NO-LOW-DIM | 0.161 | 0.161 | -0.000 | 0.006 | 0.019 | 0.012 | 0.033 |  |
| dev | Another-Dataset-on-used-Fiat-500 | tfm |  | TIE | MEMORY-OPTIMAL | -0.000 | 0.000 | -0.000 | 0.001 | 0.001 | 0.000 | 0.000 |  |
| dev | Fitness_Club | kernel | ✗ | MEM-KERNEL | MEMORY-OPTIMAL | 0.047 | 0.047 | -0.000 | 0.004 | 0.000 | 0.000 | 0.000 |  |
| dev | Fitness_Club | tfm | ✗ | MEM-LOGIT | MEMORY-OPTIMAL | 0.008 | 0.000 | 0.008 | -0.008 | -0.000 | -0.013 | -0.013 | 0.013 |
| dev | Food_Delivery_Time | kernel | ✗ | MEM-KERNEL | CAPTURED | 0.023 | 0.045 | -0.021 | 0.017 | 0.021 | 0.015 | 0.022 |  |
| dev | Food_Delivery_Time | tfm |  | TIE | MEMORY-OPTIMAL | -0.004 | 0.000 | -0.004 | 0.003 | 0.009 | -0.000 | -0.000 |  |
| dev | Is-this-a-good-customer | kernel | ✗ | MEM-KERNEL | MEMORY-OPTIMAL | 0.099 | 0.099 | 0.000 | -0.000 | 0.002 | 0.000 | 0.016 |  |
| dev | Is-this-a-good-customer | tfm |  | MEM-LOGIT | MEMORY-OPTIMAL | 0.057 | 0.000 | 0.057 | -0.001 | 0.000 | -0.055 | -0.055 | 0.055 |
| dev | QSAR_fish_toxicity | kernel |  | MEM-KERNEL | MEMORY-OPTIMAL | 0.021 | 0.021 | 0.000 | 0.001 | -0.000 | 0.000 | 0.000 |  |
| dev | QSAR_fish_toxicity | tfm |  | TIE | MEMORY-OPTIMAL | 0.000 | 0.000 | 0.000 | 0.001 | 0.000 | -0.000 | -0.000 |  |
| dev | airfoil_self_noise | kernel | ✗ | MEM-KERNEL | CAPTURED | 1.056 | 1.056 | -0.000 | 0.078 | 0.238 | 0.068 | 0.128 |  |
| dev | airfoil_self_noise | tfm |  | TIE | MEMORY-OPTIMAL | -0.000 | 0.000 | -0.000 | -0.004 | -0.005 | 0.000 | 0.000 |  |
| dev | blood-transfusion-service-center | kernel | ✗ | MEM-KERNEL | MEMORY-OPTIMAL | 0.021 | 0.021 | -0.000 | -0.005 | -0.001 | 0.000 | 0.000 |  |
| dev | blood-transfusion-service-center | tfm | ✗ | OTHER | MEMORY-OPTIMAL | 0.012 | 0.000 | 0.012 | -0.001 | 0.000 | -0.006 | -0.006 | 0.006 |
| dev | churn | kernel | ✗ | MEM-KERNEL | V-SIZE | 0.527 | 0.635 | -0.057 | 0.238 | 0.273 | 0.106 | 0.126 |  |
| dev | churn | tfm | ✗ | MEM-LOGIT | MEMORY-OPTIMAL | 0.139 | 0.000 | 0.139 | -0.006 | -0.001 | -0.272 | -0.272 | 0.272 |
| dev | diabetes | kernel |  | MEM-KERNEL | MEMORY-OPTIMAL | 0.041 | 0.041 | -0.000 | 0.022 | 0.004 | 0.000 | 0.000 |  |
| dev | diabetes | tfm |  | MEM-LOGIT | MEMORY-OPTIMAL | 0.019 | 0.000 | 0.019 | 0.000 | -0.002 | -0.018 | -0.018 | 0.018 |
| dev | hazelnut-spread-contaminant-detection | kernel | ✗ | MEM-KERNEL | CAPTURED | 0.704 | 0.704 | 0.000 | 0.173 | 0.258 | 0.245 | 0.273 |  |
| dev | hazelnut-spread-contaminant-detection | tfm | ✗ | MEM-LOGIT | MEMORY-OPTIMAL | 0.421 | 0.000 | 0.421 | -0.000 | -0.002 | -0.772 | -0.701 | 1.419 |
| dev | healthcare_insurance_expenses | kernel | ✗ | MEM-KERNEL | NO-LOW-DIM | 0.105 | 0.105 | 0.000 | 0.004 | 0.016 | 0.042 | 0.043 |  |
| dev | healthcare_insurance_expenses | tfm |  | TIE | MEMORY-OPTIMAL | -0.000 | 0.000 | -0.000 | 0.000 | 0.000 | 0.000 | 0.000 |  |
| dev | heloc | kernel | ✗ | MEM-KERNEL | MEMORY-OPTIMAL | 0.030 | 0.031 | -0.001 | 0.017 | 0.009 | 0.000 | 0.004 |  |
| dev | heloc | tfm | ✗ | OTHER | MEMORY-OPTIMAL | 0.006 | 0.000 | 0.006 | -0.000 | -0.000 | -0.002 | -0.002 | 0.002 |
| dev | houses | kernel | ✗ | MEM-KERNEL | NO-LOW-DIM | 0.178 | 0.271 | -0.072 | 0.008 | 0.036 | 0.098 | 0.098 |  |
| dev | houses | tfm |  | TIE | MEMORY-OPTIMAL | -0.000 | 0.000 | -0.000 | 0.001 | 0.000 | 0.000 | 0.000 |  |
| dev | jm1 | kernel | ✗ | MEM-KERNEL | LIBRARY | 0.060 | 0.060 | -0.000 | 0.011 | 0.013 | 0.000 | 0.000 |  |
| dev | jm1 | tfm | ✗ | MEM-LOGIT | MEMORY-OPTIMAL | 0.018 | 0.000 | 0.018 | -0.000 | -0.001 | -0.035 | -0.035 | 0.035 |
| dev | miami_housing | kernel | ✗ | MEM-KERNEL | MEMORY-OPTIMAL | 0.265 | 0.265 | 0.000 | -0.000 | 0.002 | 0.004 | 0.016 |  |
| dev | miami_housing | tfm |  | TIE | MEMORY-OPTIMAL | -0.000 | 0.000 | -0.000 | 0.000 | 0.001 | 0.000 | 0.000 |  |
| dev | qsar-biodeg | kernel |  | MEM-KERNEL | LIBRARY | 0.094 | 0.094 | -0.000 | 0.054 | 0.058 | 0.000 | 0.000 |  |
| dev | qsar-biodeg | tfm |  | MEM-LOGIT | MEMORY-OPTIMAL | 0.034 | 0.000 | 0.034 | 0.001 | -0.005 | -0.100 | -0.100 | 0.100 |
| dev | seismic-bumps | kernel | ✗ | MEM-KERNEL | MEMORY-OPTIMAL | 0.107 | 0.123 | -0.014 | 0.000 | 0.000 | 0.040 | 0.067 |  |
| dev | seismic-bumps | tfm | ✗ | MEM-LOGIT | MEMORY-OPTIMAL | 0.115 | 0.000 | 0.115 | -0.000 | -0.000 | -0.126 | -0.104 | 0.145 |
| dev | taiwanese_bankruptcy_prediction | kernel | ✗ | MEM-KERNEL | LIBRARY | 0.369 | 0.371 | -0.002 | 0.071 | 0.088 | 0.005 | 0.005 |  |
| dev | taiwanese_bankruptcy_prediction | tfm | ✗ | MEM-LOGIT | MEMORY-OPTIMAL | 0.314 | 0.000 | 0.314 | -0.001 | 0.008 | -0.359 | -0.359 | 0.359 |
| dev | wine_quality | kernel | ✗ | MEM-KERNEL | MEMORY-OPTIMAL | 0.054 | 0.054 | 0.000 | -0.001 | -0.006 | 0.000 | 0.000 |  |
| dev | wine_quality | tfm |  | TIE | MEMORY-OPTIMAL | -0.000 | 0.000 | -0.000 | 0.000 | 0.000 | -0.000 | -0.000 |  |
| holdout | E-CommereShippingData | kernel | ✗ | MEM-KERNEL | CAPTURED | 0.116 | 0.146 | -0.027 | 0.061 | 0.043 | 0.046 | 0.058 |  |
| holdout | E-CommereShippingData | tfm | ✗ | MEM-LOGIT | MEMORY-OPTIMAL | 0.054 | 0.000 | 0.054 | 0.000 | -0.000 | -0.037 | -0.027 | 0.065 |
| holdout | HR_Analytics_Job_Change_of_Data_Scientists | kernel | ✗ | MEM-KERNEL | CAPTURED | 0.051 | 0.072 | -0.020 | 0.018 | 0.017 | 0.050 | 0.027 |  |
| holdout | HR_Analytics_Job_Change_of_Data_Scientists | tfm | ✗ | MEM-LOGIT | MEMORY-OPTIMAL | 0.013 | 0.000 | 0.013 | -0.000 | -0.000 | -0.011 | -0.011 | 0.011 |
| holdout | Marketing_Campaign | kernel | ✗ | MEM-KERNEL | CAPTURED | 0.223 | 0.223 | 0.000 | 0.059 | 0.086 | 0.045 | 0.071 |  |
| holdout | Marketing_Campaign | tfm | ✗ | MEM-LOGIT | MEMORY-OPTIMAL | 0.115 | 0.000 | 0.115 | -0.000 | -0.000 | -0.140 | -0.140 | 0.140 |
| holdout | NATICUSdroid | kernel | ✗ | MEM-KERNEL | CAPTURED | 0.355 | 0.618 | -0.161 | 0.249 | 0.263 | 0.320 | 0.322 |  |
| holdout | NATICUSdroid | tfm | ✗ | MEM-LOGIT | MEMORY-OPTIMAL | 0.233 | 0.000 | 0.233 | 0.000 | 0.000 | -0.118 | -0.103 | 0.467 |
| holdout | bank-marketing | kernel | ✗ | MEM-KERNEL | MEMORY-OPTIMAL | 0.036 | 0.046 | -0.010 | -0.000 | -0.002 | 0.019 | 0.004 |  |
| holdout | bank-marketing | tfm | ✗ | MEM-LOGIT | MEMORY-OPTIMAL | 0.015 | 0.000 | 0.015 | -0.000 | -0.000 | -0.021 | -0.021 | 0.021 |
| holdout | credit-g | kernel |  | MEM-KERNEL | MEMORY-OPTIMAL | 0.031 | 0.031 | -0.000 | -0.001 | 0.006 | 0.000 | -0.008 |  |
| holdout | credit-g | tfm |  | MEM-LOGIT | MEMORY-OPTIMAL | -0.007 | 0.000 | -0.007 | -0.001 | -0.006 | -0.022 | -0.022 | 0.022 |
| holdout | credit_card_clients_default | kernel | ✗ | MEM-KERNEL | MEMORY-OPTIMAL | 0.032 | 0.035 | -0.004 | -0.001 | 0.001 | 0.000 | 0.000 |  |
| holdout | credit_card_clients_default | tfm | ✗ | OTHER | MEMORY-OPTIMAL | 0.005 | 0.000 | 0.005 | -0.001 | -0.000 | -0.001 | -0.001 | 0.001 |
| holdout | in_vehicle_coupon_recommendation | kernel | ✗ | MEM-KERNEL | CAPTURED | 0.087 | 0.123 | -0.031 | 0.044 | 0.064 | 0.062 | 0.051 |  |
| holdout | in_vehicle_coupon_recommendation | tfm |  | OTHER | MEMORY-OPTIMAL | 0.018 | 0.000 | 0.018 | -0.000 | 0.004 | -0.008 | -0.007 | 0.008 |
| holdout | online_shoppers_intention | kernel | ✗ | MEM-KERNEL | CAPTURED | 0.187 | 0.257 | -0.055 | 0.104 | 0.101 | 0.091 | 0.076 |  |
| holdout | online_shoppers_intention | tfm | ✗ | MEM-LOGIT | MEMORY-OPTIMAL | 0.095 | 0.000 | 0.095 | -0.000 | -0.000 | -0.093 | -0.105 | 0.105 |
| holdout | polish_companies_bankruptcy | kernel | ✗ | MEM-KERNEL | CAPTURED | 0.785 | 1.129 | -0.130 | 0.264 | 0.286 | 0.285 | 0.272 |  |
| holdout | polish_companies_bankruptcy | tfm | ✗ | MEM-LOGIT | LIBRARY | 0.454 | 0.000 | 0.454 | 0.022 | 0.011 | -0.572 | -0.363 | 0.572 |
