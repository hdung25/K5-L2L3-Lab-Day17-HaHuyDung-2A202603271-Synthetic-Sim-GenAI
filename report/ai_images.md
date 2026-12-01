# Ảnh sinh bằng AI

**Mục tiêu.** Bù các chỗ lô CARLA S-01 còn thiếu (xem tổng kết trong [carla_review.md](carla_review.md)): trẻ em xuất hiện cạnh/trước xe buýt, mưa đêm thật sự nhìn thấy, ngõ phố đông người, sương mù/ngược sáng, giờ tan tầm có xe máy dày đặc — tất cả trong bối cảnh Việt Nam, góc nhìn dashcam.

## Tóm tắt

- **Model / công cụ:** Stable Diffusion 1.5 bản fine-tune ảnh thật **Realistic Vision V5.1** (`SG161222/Realistic_Vision_V5.1_noVAE`, giấy phép CreativeML OpenRAIL-M) + VAE `stabilityai/sd-vae-ft-mse`, chạy bằng thư viện `diffusers` trên GPU RTX 3050 4 GB (fp16). Sampler DPM++ 2M Karras, 30 bước, CFG 6.5, kích thước **768×432** (16:9 giống dashcam), ~12 s/ảnh. Script: [`scripts/gen_ai_images.py`](../scripts/gen_ai_images.py), prompt + seed: [`scripts/ai_prompts.json`](../scripts/ai_prompts.json), log sinh ảnh: [`scripts/ai_generation_log.json`](../scripts/ai_generation_log.json).
- **Prompt:** 32 prompt (25 prompt vòng 1 + 7 prompt vòng 2 nhắm vào chỗ còn thiếu), xem bảng bên dưới. Negative prompt dùng chung.
- **Số ảnh sinh ra:** 96   **Số ảnh giữ lại:** 30 (6 ảnh/nhóm × 5 nhóm), **loại 66** — trong đó **15 ảnh hỏng nặng** (sai góc nhìn, viền/khung lạ, biến dạng, sai bối cảnh), 51 ảnh còn lại không hỏng nhưng thiếu đối tượng chính của kịch bản hoặc trùng bố cục.
- **Nhãn:** `ai_images/boxes.xml` (CVAT for images 1.1, task `Day17-ai-images`, mở lại được bằng `python scripts/label_ai.py --resume ai_images/boxes.xml`). **196 box: 98 `person`, 80 `car`, 18 `bus`**; 38 box `occluded`, 10 box `truncated`; 44 box được sửa/thêm tay (`source=fixed`).

## 1. Quy trình

1. **Sinh vòng 1** — 25 prompt (5/nhóm) × 2 seed = 50 ảnh. Xem contact sheet theo nhóm và ghi nhận: G1 hiếm khi có cả trẻ em lẫn xe buýt; G4 gần như không có người; G5 thiếu xe buýt và 3 ảnh bị góc nhìn từ trên cao (không phải dashcam).
2. **Sinh vòng 2** — thêm 7 prompt nhắm đúng chỗ thiếu (ghi rõ vị trí buýt "parked on the right side", "child walking out from in front of the bus", "eye level", "two city buses ahead"…) × 3 seed, đồng thời thêm seed thứ 3 cho 25 prompt cũ → 46 ảnh. Tổng 96 ảnh.
3. **Chọn ảnh** — mỗi nhóm chọn 6 ảnh: có đủ đối tượng chính của kịch bản, góc nhìn ngang tầm mắt, không biến dạng nặng, bố cục khác nhau. Sau bước gán nhãn tôi thay thêm 2 ảnh (G2 và G3) vì ảnh cũ không có người băng qua đường / không có người trong ngõ.
4. **Gán nhãn sơ bộ** bằng detector YOLO11-L (COCO) qua [`scripts/prelabel_yolo.py`](../scripts/prelabel_yolo.py): ánh xạ `person→person`, `car/truck→car`, `bus→bus`, bỏ `motorcycle/bicycle`, bỏ box < 20×20 px, tự gắn `truncated` khi box chạm biên ảnh.
5. **Rà tay từng ảnh** trên ảnh phóng to 1.5× có lưới tọa độ, sửa bằng [`scripts/apply_label_fixes.py`](../scripts/apply_label_fixes.py) (mỗi chỉnh sửa có ghi chú lý do): xóa box trùng (YOLO trả cả `car` và `truck` cho cùng một xe ở 4 ảnh), xóa box nhầm (xe máy đỗ không người), đổi lớp (xe van → `car`, xe buýt nhỏ → `bus`), bật `occluded` cho 38 vật bị che, thêm 4 người bị bỏ sót.
6. **Kiểm tra** XML bằng chính parser của bài (`simkit.cvat.parse_xml` qua `label_ai.py --resume`) — 30/30 ảnh hợp lệ.

## 2. Prompt đã dùng

Negative prompt (mọi ảnh): `cartoon, anime, illustration, painting, 3d render, cgi, drawing, text, watermark, logo, deformed, distorted, disfigured, extra limbs, bad anatomy, mutated, blurry, low quality, aerial view, top-down view, fisheye`

| Nhóm | Mã prompt | Prompt | Seed |
|---|---|---|---|
| G1 | g1_a | dashcam photo, Vietnamese residential street, a child stepping out from behind a parked bus into the road, parked car, daytime, photorealistic, eye level, wide angle | 1100–1102 |
| G1 | g1_b | car dashcam photo, Hanoi residential street, little schoolboy with backpack walking out from behind a parked white bus, motorbikes, overcast afternoon, realistic photo | 1200–1202 |
| G1 | g1_c | dashcam photo, Vietnamese street at a bus stop, a young girl crossing the road in front of a stopped yellow city bus, cars parked, daytime, realistic | 1300–1302 |
| G1 | g1_d | dashcam photo, Vietnamese neighborhood street, kid running into the road from behind a parked minibus, woman on the sidewalk, late afternoon, photorealistic | 1400–1402 |
| G1 | g1_e | dashcam photo, Vietnamese street after school, students in white uniform crossing near a parked bus, cars, daytime, realistic photo | 1500–1502 |
| G1 | g1_f *(v2)* | dashcam photo, Vietnamese street, large white bus parked on the right side of the road, a small child walking out from in front of the bus into the street, daytime, realistic photo, eye level | 1600–1602 |
| G1 | g1_g *(v2)* | dashcam photo, yellow school bus parked at the roadside in Vietnam, a little boy crossing the road next to the bus, daytime, realistic photo | 1700–1702 |
| G1 | g1_h *(v2)* | dashcam photo, Vietnamese street, parked city bus at the curb, child running across the road in front of the car, motorbikes, daytime, realistic photo | 1800–1802 |
| G2 | g2_a | dashcam photo, Hanoi street at night, heavy rain, pedestrian with umbrella crossing the road, wet road reflections, street lights, photorealistic | 2100–2102 |
| G2 | g2_b | dashcam photo, Vietnamese city street at night in heavy rain, person in raincoat crossing at zebra crossing, city bus, car tail lights, wet asphalt reflections, realistic | 2200–2202 |
| G2 | g2_c | dashcam photo through rainy windshield, Vietnamese street at night, two pedestrians crossing, cars ahead with red tail lights, neon signs reflecting on wet road, realistic | 2300–2302 |
| G2 | g2_d | dashcam photo, Hanoi road at night, rain, pedestrian crossing in front of a bus, taxi in the next lane, puddles, reflections, photorealistic | 2400–2402 |
| G2 | g2_e | dashcam photo, Saigon street at night, heavy rain, woman in poncho crossing the street, motorbike riders in raincoats, cars, headlight glare, realistic | 2500–2502 |
| G3 | g3_a | dashcam photo, narrow Vietnamese alley, parked cars, people walking, motorbikes, daytime, photorealistic | 3100–3102 |
| G3 | g3_b | dashcam photo, narrow street in Hanoi old quarter, parked small cars, pedestrians walking, tube houses, daytime, realistic photo | 3200–3202 |
| G3 | g3_c | dashcam photo, narrow residential alley in Ho Chi Minh City, parked white car and van, people walking, morning light, realistic | 3300–3302 |
| G3 | g3_d | dashcam photo, narrow Vietnamese lane, cars parked on both sides, adults and children walking, shophouses, sunny day, photorealistic | 3400–3402 |
| G3 | g3_e | dashcam photo, small Vietnamese alley street, parked taxi and pickup truck, people walking and riding motorbikes, daytime, realistic | 3500–3502 |
| G4 | g4_a | dashcam photo, Vietnamese road in dense fog, bus and cars ahead, person on roadside, low visibility, photorealistic | 4100–4102 |
| G4 | g4_b | dashcam photo, Vietnamese highway in thick morning fog, coach bus ahead with tail lights, car in next lane, person walking on road shoulder, realistic | 4200–4202 |
| G4 | g4_c | dashcam photo, Vietnamese city street at sunset, strong backlight, sun glare, silhouettes of pedestrians, bus and cars ahead, lens flare, realistic | 4300–4302 |
| G4 | g4_d | dashcam photo, foggy road in northern Vietnam, bus with headlights ahead, parked car, person walking at roadside, realistic photo | 4400–4402 |
| G4 | g4_e | dashcam photo, Hanoi road in dense winter fog, cars ahead, public bus at bus stop, people waiting, low contrast, photorealistic | 4500–4502 |
| G4 | g4_f *(v2)* | dashcam photo, foggy Vietnamese street in the early morning, pedestrian crossing the road in front of the car, bus and cars ahead in the fog, realistic photo | 4600–4602 |
| G4 | g4_g *(v2)* | dashcam photo, Vietnamese street at sunset, strong backlight glare, a man walking across the road, a city bus and cars ahead, realistic photo | 4700–4702 |
| G5 | g5_a | dashcam photo, crowded Vietnamese city street at rush hour, buses, cars, pedestrians, many motorbikes, photorealistic | 5100–5102 |
| G5 | g5_b | dashcam photo, Hanoi rush hour traffic jam in the evening, city bus in next lane, cars ahead, pedestrians, motorbikes, realistic | 5200–5202 |
| G5 | g5_c | dashcam photo, Ho Chi Minh City busy intersection at rush hour, buses, taxis, cars, people crossing at zebra crossing, realistic photo | 5300–5302 |
| G5 | g5_d | dashcam photo, crowded Vietnamese street at 6pm, city bus at bus stop with passengers, cars and motorbikes, people on sidewalk, photorealistic | 5400–5402 |
| G5 | g5_e | dashcam photo, busy Vietnamese city street at rush hour, light rain, buses, cars, pedestrians with umbrellas, motorbikes, realistic | 5500–5502 |
| G5 | g5_f *(v2)* | dashcam photo, eye level, Hanoi street at rush hour, a big green city bus driving ahead, cars, many motorbikes, pedestrians on the sidewalk, realistic photo | 5600–5602 |
| G5 | g5_g *(v2)* | dashcam photo, eye level, Vietnamese city traffic at rush hour, two city buses ahead, cars and motorbikes around, people walking, overcast, realistic photo | 5700–5702 |

Tôi giữ nguyên ý của prompt gợi ý trong SCENARIO.md, chỉ thêm chi tiết (vị trí buýt, "eye level", trang phục mưa, đèn hậu) để model đặt đúng đối tượng.

## 3. 30 ảnh giữ lại và nhãn

![Ảnh AI kèm box (1/2)](figures/ai_labels_1.jpg)

![Ảnh AI kèm box (2/2)](figures/ai_labels_2.jpg)

*Đỏ = `person`, xanh = `car`, vàng = `bus`; dấu `*` cạnh số là `occluded`.*

| Ảnh | Nguồn (prompt_seed) | Nội dung chính | person / car / bus | Ghi chú nhãn |
|---|---|---|---|---|
| g1_01 | g1_f_s1600 | Bé trai đi giữa làn, buýt vàng và xe van phía trước | 1 / 4 / 1 | Buýt bị bé che → `occluded`; xe van trắng YOLO gán `bus` → sửa thành `car` |
| g1_02 | g1_f_s1601 | Buýt trắng đỗ sát trái, bé bước ra ngay đầu buýt | 1 / 3 / 1 | Ca G1 chuẩn nhất; buýt chạm mép trái → `truncated` |
| g1_03 | g1_f_s1602 | Bé đi thẳng về phía buýt đang tới | 1 / 3 / 1 | Xóa box trùng car/truck; buýt `occluded` |
| g1_04 | g1_g_s1702 | Bé đeo cặp băng ngang, buýt vàng đỗ bên trái | 1 / 1 / 1 | Buýt kiểu school bus Mỹ — không giống Việt Nam |
| g1_05 | g1_h_s1801 | Hai xe buýt nhỏ, bé gái trên vỉa hè, người đi xe máy | 2 / 2 / 2 | Xe buýt nhỏ kiểu "xe lam" vẫn gán `bus` |
| g1_06 | g1_c_s1302 | Buýt vàng lớn ở trạm, buýt xanh phía sau, người đạp xe | 2 / 0 / 2 | Buýt xanh và người đạp xe sau buýt → `occluded` |
| g2_01 | g2_a_s2101 | Người cầm ô băng qua phố đêm mưa, mặt đường phản chiếu | 6 / 3 / 0 | Người ở mép trái `truncated` |
| g2_02 | g2_d_s2400 | Buýt bật đèn trong mưa đêm, taxi làn bên | 1 / 4 / 1 | Có dải trắng mảnh ở mép trên ảnh (artifact) |
| g2_03 | g2_a_s2100 | Hai người chung ô đi giữa đường lát đá, đám đông hai bên | 8 / 1 / 0 | Người đứng sau bị che → `occluded` |
| g2_04 | g2_e_s2500 | Hai người mặc áo mưa trên xe máy, taxi vàng, sedan trắng | 7 / 2 / 0 | Người ngồi sau và người khuất sau xe → `occluded` |
| g2_05 | g2_e_s2502 | Hai xe máy mặc áo mưa, nhóm người cầm ô bên trái | 9 / 1 / 0 | Không gán xe máy, chỉ gán người lái |
| g2_06 | g2_b_s2202 | Người áo mưa đỏ đạp xe trong mưa, phố đêm | 3 / 3 / 0 | — |
| g3_01 | g3_c_s3300 | Phố hẹp, ô tô đỗ, người đi bộ | 2 / 2 / 0 | Thêm tay 1 người đi bộ YOLO bỏ sót |
| g3_02 | g3_b_s3201 | Phố cổ, dãy ô tô đỗ dọc lề | 1 / 5 / 0 | 2 xe đỗ nối đuôi → `occluded` |
| g3_03 | g3_e_s3501 | Ngõ có xe bán tải, nhiều người đi xe máy | 4 / 1 / 0 | — |
| g3_04 | g3_a_s3100 | Ngõ hẹp, nhiều người đi xe máy | 8 / 0 / 0 | Cụm người trái bị dính thân (biến dạng); xóa 1 box trùng, thêm 1 người |
| g3_05 | g3_b_s3200 | Phố hẹp, ô tô đỗ, người ngồi trước nhà | 2 / 4 / 0 | Xóa 2 box `person` nhầm trên xe máy đỗ không người |
| g3_06 | g3_e_s3502 | Ngõ có người đi xe máy hai chiều | 4 / 0 / 0 | Thêm tay 1 người |
| g4_01 | g4_a_s4100 | Đường cao tốc sương dày, buýt đỏ và 2 xe con | 0 / 2 / 1 | Xe mờ, tương phản thấp — ca khó |
| g4_02 | g4_b_s4201 | Sương mù, buýt đi trước, xe van đối diện bật đèn | 0 / 1 / 1 | Xe van → `car` |
| g4_03 | g4_c_s4301 | Ngược sáng hoàng hôn, xe buýt nhỏ cổ, hàng xe con | 2 / 5 / 1 | Xóa 2 box trùng; xe buýt nhỏ đổi `car` → `bus`; 3 xe nối đuôi `occluded` |
| g4_04 | g4_g_s4700 | Hoàng hôn ngược sáng, buýt vàng cắt mép trái | 0 / 2 / 1 | Buýt `truncated` |
| g4_05 | g4_f_s4601 | Phố sương mù, người cầm ô giữa đường | 1 / 4 / 0 | Thêm tay người cầm ô (20×39 px) bị YOLO bỏ sót vì sương |
| g4_06 | g4_c_s4302 | Mặt trời ngay sau buýt, người đạp xe bên trái | 4 / 5 / 1 | Xóa 2 box trùng; xe con khuất sau xe van `occluded` |
| g5_01 | g5_d_s5402 | Giờ tan tầm, buýt vàng nhỏ, xe máy dày, ô tô | 6 / 4 / 1 | Người trong cửa hàng và ô tô bị người lái che → `occluded` |
| g5_02 | g5_f_s5601 | Phố lớn Hà Nội, buýt xanh lá, xe máy chở đôi | 5 / 1 / 3 | Người ngồi sau `occluded`; xe tải nhỏ → `car` |
| g5_03 | g5_d_s5400 | Nhiều xe máy chở người băng ngang vạch | 7 / 0 / 0 | 3 người khuất sau nhau `occluded` |
| g5_04 | g5_e_s5501 | Mưa nhẹ, xe ba bánh/ô tô nhỏ, người cầm ô trên xe máy | 6 / 3 / 0 | Người mép trái `truncated` |
| g5_05 | g5_b_s5201 | Kẹt xe, 10 ô tô nối đuôi, xe máy | 2 / 10 / 0 | 7 xe `occluded`; xe gần nhất cắt mép phải/dưới `truncated` |
| g5_06 | g5_g_s5700 | Phố cao tầng, xe máy, ô tô, xe van nhỏ | 2 / 4 / 0 | Xóa box nhầm (đầu xe máy đỏ ở mép trái) và box trùng bus/car |

**Quy tắc gán nhãn áp dụng:** đúng bảng lớp trong GUIDE.md — `person` gồm cả người lái/ngồi sau xe máy, xe đạp (box chỉ bao người); `car` gồm ô tô con, xe van, xe tải nhỏ, xe ba bánh có cabin; `bus` gồm buýt, xe khách, buýt nhỏ. Không gán xe máy, xe đạp. Bỏ vật < 20×20 px (ví dụ người đi bộ rộng 11–17 px ở g1_01, g1_02, g4_04). Box bao **phần nhìn thấy**, bật `occluded` khi vật bị che một phần.

## 4. Ảnh đã loại

| Lý do | Số ảnh | Ví dụ |
|---|---:|---|
| Góc nhìn từ trên cao (không phải dashcam) | 6 | g5_c (3 seed), g5_b_s5200, g5_g_s5701, g5_g_s5702 |
| Viền / khung / dải sáng lạ quanh ảnh | 4 | g2_b_s2200, g2_b_s2201, g2_c_s2302, g5_f_s5602 |
| Chữ/biển hiệu vô nghĩa chiếm phần lớn ảnh | 1 | g2_c_s2301 ("RARG") |
| Sai bối cảnh Việt Nam (tuyết phủ đường) | 2 | g4_e_s4501, g4_e_s4502 |
| Người/xe biến dạng (trẻ em "cưỡi" xe máy, thân dính xe) | 2 | g1_g_s1701, g1_b_s1200 |
| **Tổng hỏng nặng** | **15** | |
| Không hỏng nhưng thiếu đối tượng chính (G1 không có buýt hoặc không có trẻ em, G4 không có người/xe, G3 không có người) hoặc trùng bố cục | 51 | g1_a_s1101, g3_d_s3401, g4_d_s4400… |

## 5. Lỗi thường gặp ở ảnh AI

1. **Bỏ qua quan hệ không gian trong prompt.** "Child stepping out from behind a parked bus" gần như không bao giờ được vẽ đúng: model vẽ trẻ em *và* xe buýt nhưng đặt rời nhau (trẻ em ở giữa đường, buýt ở xa); ở vòng 1 chỉ 4/10 ảnh G1 có cả hai và không ảnh nào có trẻ em thật sự bước ra từ sau buýt. Phải viết lại prompt cụ thể ("bus parked on the right side", "walking out from in front of the bus") mới đạt — ca "khuất sau buýt rồi ló ra" thực sự vẫn chưa sinh được.
2. **Đối tượng nhỏ và xa bị nhòe / biến dạng.** Người ở xa thành vệt mờ không rõ tay chân (g2_01, g2_03), cụm người đi xe máy dính vào nhau (g3_04), xe máy đỗ trông như có người ngồi (g3_05) — gây cả nhãn nhầm của detector.
3. **Xe buýt không giống Việt Nam.** Model hay vẽ school bus vàng kiểu Mỹ (g1_04), buýt hai tầng đỏ kiểu Anh, hoặc xe lai kỳ lạ giữa van và buýt (g1_05, g4_03) → khó quyết định lớp `bus` hay `car`.
4. **Chữ và biển số vô nghĩa** ("SOHNOI", "RARG"), biển số không theo định dạng Việt Nam.
5. **Lệch kịch bản về điều kiện:** prompt "dense fog" đôi khi ra tuyết; prompt "rush hour, buses" lại ra ảnh không có buýt (9/10 ảnh G5 vòng 1) hoặc góc nhìn từ trên cao.
6. **Mưa vẫn chủ yếu thể hiện qua mặt đường bóng**, ít ảnh có hạt mưa hay giọt nước trên kính — giống hạn chế của CARLA.
7. **Không có nhãn sẵn:** phải gán thủ công; detector tiền gán sinh box trùng (car + truck) ở 4/30 ảnh và bỏ sót người trong sương/ở xa.

## 6. So với ảnh CARLA

| Tiêu chí | Ảnh CARLA (S-01) | Ảnh AI (Realistic Vision) |
|---|---|---|
| Độ chân thực bề ngoài | Đồ họa game, vật liệu "nhựa", ánh sáng phẳng | Gần ảnh chụp thật: ánh đèn, phản chiếu nước, sương, ngược sáng tốt hơn rõ |
| Bối cảnh Việt Nam | Không có (Town03 kiểu Mỹ/Âu, không có xe máy) | Có: nhà ống, dây điện, xe máy dày đặc, áo mưa, nón lá |
| Đa dạng | 1 mẫu buýt, 1 mẫu người, nền lặp | Nhiều kiểu người (trẻ em, người cầm ô, người đi xe máy), nhiều kiểu xe và thời tiết |
| Kiểm soát kịch bản | Điều khiển chính xác vị trí, khoảng cách, góc buýt bằng tham số | Kém: không đảm bảo đặt trẻ em sau buýt, số lượng xe, khoảng cách |
| Nhãn | Tự động, chính xác tới pixel: box, mask instance/semantic, visibility | Không có — phải tự gán; chỉ có box, không có mask/visibility, có sai số chủ quan |
| Lỗi đặc trưng | Vật xuyên nhau (buýt xuyên tường/trụ), mưa không hiện | Biến dạng người/xe nhỏ, chữ vô nghĩa, buýt "ngoại", góc nhìn sai |
| Tính lặp lại | Seed + tham số tái tạo được cả cảnh lẫn nhãn | Seed tái tạo được ảnh nhưng không tái tạo được nhãn |
| Chi phí | Cần cài CARLA, GPU mạnh, viết kịch bản | Nhanh (~12 s/ảnh trên GPU 4 GB), dễ đổi bối cảnh bằng prompt |

**Kết luận:** ảnh AI bù tốt phần CARLA yếu nhất là **độ chân thực và bối cảnh Việt Nam** (xe máy, áo mưa, phố hẹp), nên hợp để tăng đa dạng hoặc làm tập kiểm thử domain gap; nhưng **không thay được CARLA cho ca hiếm cần kiểm soát hình học** (người ló ra từ sau buýt với visibility xác định) và nhãn chính xác. Hướng kết hợp tôi đề xuất: dùng CARLA để có bố cục + nhãn chính xác, rồi dùng img2img/ControlNet (depth hoặc segmentation từ CARLA) để "phủ" vẻ ngoài ảnh thật Việt Nam lên — giữ được nhãn mà tăng độ chân thực.

## Giấy phép

Ảnh sinh bằng Realistic Vision V5.1 (fine-tune từ Stable Diffusion 1.5), tuân thủ giấy phép CreativeML OpenRAIL-M: chỉ dùng cho mục đích học tập trong bài lab, không mô tả người thật cụ thể, không dùng sai mục đích theo các hạn chế của giấy phép.

---

## Công cụ và AI đã sử dụng

Phần này ghi lại những việc trợ lý AI (Claude Code, model Claude Opus 5.5) đã làm cùng tôi cho phần ảnh AI:

- **Thiết lập môi trường sinh ảnh:** thử dịch vụ sinh ảnh online (Pollinations) nhưng bị giới hạn lượt và lỗi 503 nên chuyển sang chạy cục bộ; tạo môi trường Python riêng có PyTorch CUDA + `diffusers` để chạy Realistic Vision V5.1 trên GPU RTX 3050 4 GB.
- **Viết script:** `scripts/gen_ai_images.py` (sinh ảnh theo prompt/seed, ghi log), `scripts/prelabel_yolo.py` (gán nhãn sơ bộ bằng YOLO11-L, ánh xạ lớp COCO sang `person/car/bus`, lọc box nhỏ, gắn `truncated`), `scripts/apply_label_fixes.py` (áp danh sách chỉnh sửa thủ công và xuất `boxes.xml`).
- **Soạn và chỉnh prompt:** viết 25 prompt vòng 1 dựa trên prompt gợi ý, rồi phân tích contact sheet để viết thêm 7 prompt vòng 2 cho chỗ thiếu (G1 trẻ em + buýt, G4 có người, G5 có buýt, góc nhìn ngang tầm mắt).
- **Rà soát:** xem contact sheet 96 ảnh để chọn 30 ảnh, xem từng ảnh phóng to có lưới tọa độ để sửa nhãn (xóa box trùng/nhầm, đổi lớp, bật `occluded`, thêm 4 người bị sót), phóng to các vùng nghi vấn; kiểm tra `boxes.xml` bằng parser của bài.
- **Soạn nháp report** này (bảng prompt, bảng ảnh, thống kê, so sánh với CARLA); tôi kiểm tra lại với ảnh và chỉnh nội dung cuối cùng.
