# Số liệu đo

Tệp này do `tools/measure_signals.py --write` sinh ra, không sửa tay.

Nguồn: ngocminhta/FAIDSet, commit e2927dd1, giấy phép MIT: đoạn khóa luận và tóm tắt bài báo tiếng Việt. Văn AI là của các mô hình đời 2024-2025, nên các con số này sẽ cũ dần. Phần văn người có chữ trích từ PDF, nên số dấu câu có thể cao hơn thực tế.

## Nhịp câu

Độ lệch = độ lệch chuẩn của số chữ mỗi câu chia cho trung bình; chỉ tính bài từ 5 câu và 80 chữ.

| Nhóm | Số bài | Độ lệch 10% thấp nhất | Ở giữa | 10% cao nhất | Chữ mỗi câu |
|---|---|---|---|---|---|
| Người viết | 1700 | 0,221 | 0,374 | 0,647 | 33,3 |
| AI viết | 5643 | 0,113 | 0,196 | 0,315 | 32,8 |
| Người viết, AI sửa | 1187 | 0,209 | 0,35 | 0,643 | 29,5 |

## Từ ngữ và ký tự

Số lần trên 1.000 chữ.

| Dấu hiệu | Người viết | AI viết | Người viết, AI sửa | AI gấp | Kết quả |
|---|---|---|---|---|---|
| then chốt | 0,001 | 0,353 | 0,097 | 284,66 | AI dùng nhiều hơn |
| mở câu 'Tóm lại' | 0,006 | 0,223 | 0,025 | 35,92 | AI dùng nhiều hơn |
| nhấn mạnh | 0,016 | 0,346 | 0,051 | 21,46 | AI dùng nhiều hơn |
| không chỉ ... mà còn | 0,108 | 2,121 | 0,178 | 19,68 | AI dùng nhiều hơn |
| đòi hỏi | 0,021 | 0,396 | 0,143 | 18,81 | AI dùng nhiều hơn |
| sâu sắc | 0,02 | 0,248 | 0,039 | 12,5 | AI dùng nhiều hơn |
| tầm quan trọng | 0,035 | 0,339 | 0,062 | 9,78 | AI dùng nhiều hơn |
| trong bối cảnh | 0,047 | 0,456 | 0,173 | 9,69 | AI dùng nhiều hơn |
| đuôi ', giúp / góp phần / nhằm / tạo ...' | 0,436 | 3,188 | 0,922 | 7,31 | AI dùng nhiều hơn |
| đồng thời | 0,24 | 1,704 | 1,232 | 7,09 | AI dùng nhiều hơn |
| đóng vai trò | 0,125 | 0,855 | 0,396 | 6,83 | AI dùng nhiều hơn |
| trong việc | 0,44 | 2,785 | 0,927 | 6,33 | AI dùng nhiều hơn |
| đáng kể | 0,159 | 0,948 | 0,516 | 5,98 | AI dùng nhiều hơn |
| mang lại | 0,136 | 0,7 | 0,371 | 5,14 | AI dùng nhiều hơn |
| toàn diện | 0,055 | 0,243 | 0,156 | 4,46 | AI dùng nhiều hơn |
| mở câu 'Bên cạnh đó' | 0,192 | 0,701 | 0,252 | 3,65 | AI dùng nhiều hơn |
| từ đó | 0,419 | 1,349 | 0,693 | 3,22 | AI dùng nhiều hơn |
| mạnh mẽ | 0,198 | 0,381 | 0,243 | 1,92 | không rõ |
| mà | 1,3 | 2,364 | 1,427 | 1,82 | không rõ |
| dẫn đến việc | 0,033 | 0,053 | 0,122 | 1,58 | không rõ |
| mở câu 'Ngoài ra' | 0,305 | 0,415 | 0,341 | 1,36 | không rõ |
| không ngừng | 0,024 | 0,024 | 0,03 | 1,04 | không rõ |
| nhìn chung | 0,015 | 0,012 | 0,022 |  | quá ít mẫu |
| mở câu 'Hơn nữa' | 0,082 | 0,046 | 0,29 | 0,56 | người dùng nhiều hơn |
| không thể phủ nhận | 0,005 | 0,002 | 0,005 |  | quá ít mẫu |
| có thể hiểu | 0,031 | 0,013 | 0,016 |  | quá ít mẫu |
| nên | 0,874 | 0,33 | 0,539 | 0,38 | người dùng nhiều hơn |
| rất | 0,888 | 0,247 | 0,463 | 0,28 | người dùng nhiều hơn |
| ngoặc kép thẳng | 1,358 | 0,311 | 2,84 | 0,23 | người dùng nhiều hơn |
| nếu | 0,504 | 0,103 | 0,668 | 0,2 | người dùng nhiều hơn |
| dấu ngoặc đơn | 8,085 | 1,307 | 8,218 | 0,16 | người dùng nhiều hơn |
| vì | 0,845 | 0,109 | 0,656 | 0,13 | người dùng nhiều hơn |
| dấu hai chấm | 6,716 | 0,529 | 5,367 | 0,08 | người dùng nhiều hơn |
| gạch ngang vừa (U+2013) | 0,486 | 0,02 | 0,388 | 0,04 | người dùng nhiều hơn |
| thì | 0,841 | 0,028 | 0,142 | 0,03 | người dùng nhiều hơn |
| ngoặc kép cong (U+201C) | 0,426 | 0,005 | 0,318 | 0,01 | người dùng nhiều hơn |
| thực tế cho thấy | 0,0 | 0,022 | 0,011 |  | quá ít mẫu |
| về cơ bản | 0,017 | 0,0 | 0,008 |  | quá ít mẫu |
| gạch ngang dài (U+2014) | 0,007 | 0,0 | 0,026 |  | quá ít mẫu |

## Dùng để đoán ai viết thì sai tới đâu

Đo trên phần test, không dùng để chọn dấu hiệu. Một bài bị báo khi có từ 3 (hoặc 4) dấu hiệu, tính cả nhịp câu quá đều.

| Nhóm | Số bài | Từ 3 dấu hiệu | Từ 4 dấu hiệu |
|---|---|---|---|
| Người viết | 1130 | 1,9% | 0,7% |
| GPT | 330 | 87,3% | 64,8% |
| Gemini | 330 | 67,6% | 40,3% |
| DeepSeek | 330 | 71,5% | 49,4% |
| Llama | 329 | 28,6% | 12,5% |
| Người viết, GPT sửa | 493 | 5,9% | 1,2% |
| Người viết, Gemini sửa | 508 | 7,9% | 3,1% |

Bài người viết rồi nhờ AI sửa gần như không bị phát hiện, và vẫn có bài người viết bị báo nhầm. Vì vậy skill này không đưa ra điểm "giống AI" và không dùng để buộc tội ai.
