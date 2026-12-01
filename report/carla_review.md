# Report review lô ảnh CARLA

Kịch bản của lô: xem [SCENARIO.md](../SCENARIO.md). Mỗi ảnh điền 3 dòng; ảnh thứ hai vẽ [nhãn mô phỏng](../labels_carla/README.md). Cuối file viết tổng kết cho cả lô.

**Cách tôi review.** Với mỗi ảnh tôi xem song song ảnh RGB và overlay nhãn, rồi đối chiếu số liệu trong `labels_carla/objects.json` (box, `visibility`, `visible_pixels`, số đối tượng có box `null`). Kích thước box ghi theo dạng `x,y,w,h` (pixel, ảnh 960×540). Quy ước lọc tôi đề xuất dùng xuyên suốt:

| Quy tắc | Ngưỡng | Lý do |
|---|---|---|
| Bỏ box quá nhỏ | cạnh ngắn < 20 px **hoặc** `visible_pixels` < 400 | Đúng hướng dẫn gán nhãn (< 20×20 px), detector không học được gì |
| Bỏ box "mảnh vụn" | `visibility` < 0.15 | Chỉ còn dải gầm xe/bánh xe lộ ra dưới gầm buýt, gây nhiễu |
| Giữ nhưng gắn `occluded` | 0.15 ≤ `visibility` < 0.7 | Ca che khuất có ích cho huấn luyện |
| Giữ bình thường | `visibility` ≥ 0.7 | |

---

## 01. 0043cbf5.png

![0043cbf5.png](../data/class_pack/road/qc/rgb/0043cbf5.png)

![nhãn 0043cbf5.png](../labels_carla/overlay/0043cbf5.png)

- Hiện trạng: Đường 4 làn rộng, trống trơn; xe buýt nằm vuông góc giữa đường ở khoảng cách trung bình (box rộng 579 px), người đi bộ (áo kaki) đi ngang ngay trước sườn xe, đúng ý tưởng S-01. Nhưng **không thấy mưa**: không có vệt mưa, không có giọt trên kính, mặt đường chỉ hơi bóng ở vùng xa; trời xám đều giống chạng vạng khô hơn là "đêm mưa". Không có xe con nào phía trước (kịch bản yêu cầu "một xe con phía trước"), cả khung hình chỉ có 2 vật thể.
- Nhận xét nhãn: Box bus (224,73,579,242) ôm sát thân, có tính cả gương chiếu hậu bên phải nên rộng hơn thân khoảng 30 px — chấp nhận được vì gương là một phần xe. Box person (528,208,42,128) sát người, mask sạch. Có 11 xe và 3 người trong `objects.json` mang box `null` (bị buýt che hoàn toàn) — đúng là không vẽ được, nhưng cho thấy "người khuất sau buýt" ở frame này **hoàn toàn không thấy**, không có giá trị huấn luyện.
- Cần cải thiện kịch bản: Tăng mưa thực sự nhìn thấy: `precipitation` 42 → 80, `precipitation_deposits` → 70–80, `wetness` → 80 và bật hiệu ứng giọt nước trên ống kính (hậu xử lý). Spawn bắt buộc 1 xe con ở làn ego cách 15–20 m để đúng mô tả "xe con phía trước".

## 02. 097fbf54.png

![097fbf54.png](../data/class_pack/road/qc/rgb/097fbf54.png)

![nhãn 097fbf54.png](../labels_carla/overlay/097fbf54.png)

- Hiện trạng: Xe buýt **đâm xuyên một cây thông** — tán cây mọc ra từ cửa sổ và thân cây nằm dưới bánh sau, phía trước buýt gần như chạm tường đá bên phải. Đây là lỗi đặt vật thể (spawn không kiểm tra va chạm), ảnh trông không thật. Có đèn đường và mặt đường ướt phản chiếu nhẹ ở giữa — mưa thể hiện tốt hơn ảnh 01 nhưng vẫn không thấy hạt mưa. Người đi bộ đứng sát bánh trước bên phải.
- Nhận xét nhãn: Box bus (96,52,659,271), vis 0.938 — phần bị tán cây che đã được trừ, mask đúng. Box person (620,207,48,145) sát. 29 xe + 10 người có box `null`; mật độ khai báo cao nhưng không lộ ra một vật nào.
- Cần cải thiện kịch bản: Loại frame này khỏi tập huấn luyện (vật thể xuyên nhau dạy model sai hình dạng buýt). Khi spawn buýt cần kiểm tra bounding box với static mesh (cây, tường) và lùi buýt ra giữa làn, cách lề ≥ 1,5 m.

## 03. 1351ff43.png

![1351ff43.png](../data/class_pack/road/qc/rgb/1351ff43.png)

![nhãn 1351ff43.png](../labels_carla/overlay/1351ff43.png)

- Hiện trạng: Giao lộ có đèn tín hiệu đỏ ở phía xa, cột đèn đường hai bên. Buýt nằm ngang qua vạch giữa, người đi bộ đi ngang ngay trước buýt ở nửa trái — bố cục chuẩn S-01. Mặt đường khô, sáng xám, sương mỏng; không có xe khác ở giao lộ dù là giờ có đèn tín hiệu, rất phi thực tế.
- Nhận xét nhãn: Box bus (133,75,569,240) và person (394,210,40,120) đều sát, vis ≈ 0.99–1.0. Chỉ 7 đối tượng trong file, 5 xe `null`. Không thiếu nhãn vật nhìn thấy.
- Cần cải thiện kịch bản: Ở giao lộ nên đặt thêm 2–3 xe dừng chờ đèn đỏ ở làn đối diện/làn bên (tối thiểu 1 xe lộ ≥ 50%) để có ca `car` bị buýt che một phần; tăng `wetness` để mặt đường có phản chiếu đèn tín hiệu.

## 04. 1ec8b76a.png

![1ec8b76a.png](../data/class_pack/road/qc/rgb/1ec8b76a.png)

![nhãn 1ec8b76a.png](../labels_carla/overlay/1ec8b76a.png)

- Hiện trạng: Người đi bộ đứng **trên lề/mép vỉa hè** bên trái, khuất sau thân cây, không phải đang băng qua trước buýt; một xe con đỏ chạy ở làn bên phải phía xa. Đuôi buýt đè lên mép vỉa hè. Đèn đường tạo vùng sáng trên mặt đường ướt — cảnh có không khí đêm mưa khá hơn.
- Nhận xét nhãn: Box person (264,200,44,123) vis = 1.0 nhưng thực tế người bị thân cây che một phần mép trái — visibility không trừ phần cây che (CARLA chỉ tính che bởi actor?), cần kiểm tra lại. Box car #16 (774,227,129,39) sát xe đỏ. Bus vis 0.926 do cây che phần đuôi — hợp lý.
- Cần cải thiện kịch bản: Giữ ảnh như ca "người đứng sát lề, chuẩn bị bước xuống"; nhưng cần thêm frame người đã ở giữa làn. Visibility nên tính cả che khuất bởi static mesh (cây, cột) chứ không chỉ actor.

## 05. 2b359456.png

![2b359456.png](../data/class_pack/road/qc/rgb/2b359456.png)

![nhãn 2b359456.png](../labels_carla/overlay/2b359456.png)

- Hiện trạng: Buýt **rất gần** (box rộng 713 px, chiếm ~75% bề ngang ảnh), gần hơn mức 10–12 m của kịch bản; đầu buýt leo lên vỉa hè lát gạch có chậu hoa. Người đi bộ đi ngang trước giữa thân buýt. Khối đỏ sau đầu buýt là quầy/kiosk (prop tĩnh), không phải xe. Không thấy dấu hiệu mưa rõ.
- Nhận xét nhãn: Box bus (20,25,713,316) và person (409,205,46,156) sát. **Car #4 (444,295,77,5), vis 0.012, chỉ 55 px** — chỉ là vệt gầm xe lộ dưới gầm buýt, phải lọc. Không thiếu nhãn (khối đỏ không thuộc lớp nào).
- Cần cải thiện kịch bản: Ràng buộc khoảng cách buýt 10–12 m thật (kiểm tra bằng vị trí actor, box bus nên rộng ~480–620 px). Không cho bánh buýt nằm trên vỉa hè.

## 06. 316d1bd3.png

![316d1bd3.png](../data/class_pack/road/qc/rgb/316d1bd3.png)

![nhãn 316d1bd3.png](../labels_carla/overlay/316d1bd3.png)

- Hiện trạng: Khu dân cư, đường cong có vạch đứt; buýt nằm hơi chéo, người đi bộ đi ngang trước nửa phải buýt. Có đèn đường ở xa bên trái, mặt đường có vệt ướt loang. Không có xe nào khác, nhà dân bên phải tối.
- Nhận xét nhãn: Box bus (180,69,628,255) vis 0.985 và person (560,208,44,138) sát. 8 xe + 2 người `null`. Không thiếu nhãn.
- Cần cải thiện kịch bản: Thêm xe đỗ dọc lề khu dân cư (đúng bối cảnh) và ít nhất 1 người đi bộ phụ lộ một phần ở hai đầu buýt (visibility 0.3–0.7) thay vì luôn bị che 100%.

## 07. 3c3a5540.png

![3c3a5540.png](../data/class_pack/road/qc/rgb/3c3a5540.png)

![nhãn 3c3a5540.png](../labels_carla/overlay/3c3a5540.png)

- Hiện trạng: Có xe con (sedan xanh đen) ở đường nhánh bên trái, đèn pha bật; buýt đỗ ngang, người đi bộ đi trước bánh sau. Mặt đường có phản chiếu đèn đỏ — dấu hiệu đường ướt tốt nhất trong lô. Tòa nhà gạch đỏ bên phải.
- Nhận xét nhãn: Car #12 (0,233,207,71) bị cắt ở mép trái ảnh → nên gắn `truncated`. **Car #7 (428,283,82,18), vis 0.183** chỉ là gầm/bánh xe sau buýt — mỏng 18 px, lọc theo ngưỡng chiều cao < 20 px. Bus và person sát.
- Cần cải thiện kịch bản: Ảnh này gần đúng kịch bản nhất về ánh sáng/mặt đường; nên lấy làm mẫu "preset đêm mưa". Thêm thuộc tính `truncated` tự động khi box chạm biên ảnh.

## 08. 40394169.png

![40394169.png](../data/class_pack/road/qc/rgb/40394169.png)

![nhãn 40394169.png](../labels_carla/overlay/40394169.png)

- Hiện trạng: Cảnh nằm **trong hầm/bãi đỗ ngầm** (trần bê tông, tường gạch men, đèn huỳnh quang) nhưng sàn lại đọng nước như mưa — mâu thuẫn vật lý, không phải "đêm mưa ngoài đường". Đuôi buýt gần cột bê tông lớn bên trái. Ánh sáng vàng ấm chói, không giống đêm.
- Nhận xét nhãn: Box bus (190,68,606,260) và person (272,208,49,138) sát. **Car #2 (240,286,38,9), vis 0.031, 185 px** — mảnh vụn, lọc. 13 xe + 5 người `null`.
- Cần cải thiện kịch bản: Loại các điểm spawn nằm trong hầm/bãi đỗ khỏi danh sách (lọc theo waypoint có mái che). Nếu muốn ca "trong hầm" thì tách thành kịch bản riêng và tắt hiệu ứng nước đọng.

## 09. 4cdef839.png

![4cdef839.png](../data/class_pack/road/qc/rgb/4cdef839.png)

![nhãn 4cdef839.png](../labels_carla/overlay/4cdef839.png)

- Hiện trạng: Đầu buýt **cắm vào góc tòa nhà** trắng bên phải (đầu xe và tường chồng lên nhau), bánh trước nằm sát vỉa hè. Người đi bộ đi ngang trước nửa phải buýt. Mặt đường có vệt ướt mờ bên trái; không xe nào khác.
- Nhận xét nhãn: Box bus (107,52,614,275) vis 0.988 — phần đầu xe lẫn vào tường vẫn được tính "nhìn thấy", mask đầu xe hơi sai ở chỗ giao tường. Box person (506,209,43,133) sát.
- Cần cải thiện kịch bản: Thêm kiểm tra va chạm buýt–tòa nhà khi spawn (như ảnh 02). Loại hoặc đánh dấu frame lỗi hình học.

## 10. 506e3c94.png

![506e3c94.png](../data/class_pack/road/qc/rgb/506e3c94.png)

![nhãn 506e3c94.png](../labels_carla/overlay/506e3c94.png)

- Hiện trạng: Khu ngoại ô, đường cong có bồn cỏ, cây và nhà gỗ; buýt nằm trên khúc cua, đầu xe lấn lên cỏ. Người đi bộ đi ngang trước bánh sau. Bóng buýt đổ ngược hướng đèn đường trông lạ. Không có xe nào khác, chỉ 5 đối tượng trong file.
- Nhận xét nhãn: Box bus (122,67,604,255) và person (318,210,45,129) sát; mask người phủ đúng cả phần chồng lên bánh xe. Không thiếu nhãn.
- Cần cải thiện kịch bản: Tránh đặt buýt trên khúc cua có bồn cỏ (bánh lên cỏ); chọn điểm đường thẳng ≥ 30 m. Bối cảnh ngoại ô ít xe là hợp lý, nhưng vẫn nên có 1 xe đỗ.

## 11. 5b7d2bfe.png

![5b7d2bfe.png](../data/class_pack/road/qc/rgb/5b7d2bfe.png)

![nhãn 5b7d2bfe.png](../labels_carla/overlay/5b7d2bfe.png)

- Hiện trạng: Đường thẳng rộng, cột đèn, hàng cây lá vàng và tường gạch bên phải; buýt chắn gần hết đường, người đi bộ đi trước bánh trước. Mặt đường có mảng ướt lấp loáng phía trước camera. Chỉ 3 đối tượng trong cả file — mật độ 40 xe / 20 người không thể hiện.
- Nhận xét nhãn: Box bus (157,78,544,239) và person (479,212,38,115) sát. Không thiếu nhãn.
- Cần cải thiện kịch bản: Kiểm tra lại việc spawn: chỉ 1 xe `null` cho thấy ở điểm này gần như không có traffic. Nên spawn traffic trong bán kính 80 m quanh ego thay vì rải đều toàn bản đồ.

## 12. 6274601d.png

![6274601d.png](../data/class_pack/road/qc/rgb/6274601d.png)

![nhãn 6274601d.png](../labels_carla/overlay/6274601d.png)

- Hiện trạng: Buýt rất gần (box rộng 680 px), chắn gần toàn bộ tầm nhìn — đây là ca "buýt chắn tầm nhìn" đúng nghĩa. Người đi bộ đi ngang trước bánh sau bên trái. Khu chung cư bên phải; mặt đường sáng xám, khô, có sương nhẹ.
- Nhận xét nhãn: Box bus (46,32,680,302) và person (242,204,52,146) sát. 21 xe + 13 người `null` — rất nhiều actor nhưng tất cả đều bị che hoàn toàn, không một ai lộ ra ở hai đầu buýt.
- Cần cải thiện kịch bản: Thêm frame người phụ đang **ló ra một nửa** ở đầu/đuôi buýt (vis 0.3–0.6) — đó mới là ca hiếm cần dữ liệu. Có thể dịch camera ngang ±1 m giữa các frame để tạo góc nhìn lộ dần.

## 13. 659549ba.png

![659549ba.png](../data/class_pack/road/qc/rgb/659549ba.png)

![nhãn 659549ba.png](../labels_carla/overlay/659549ba.png)

- Hiện trạng: Đầu buýt sát tường đá, đèn pha buýt tạo vệt sáng tròn trên tường. Phía xa bên trái thấy dãy nhà và một xe con nhỏ ở sau đuôi buýt. Mặt đường ướt có phản chiếu, đèn đường bật — gần với đêm mưa. Người đi bộ đi trước bánh trước.
- Nhận xét nhãn: **Car #17 (222,235,23,29), vis 0.265, 410 px** — xe ở đuôi buýt, nhỏ nhưng nhìn thấy được; giữ với `occluded`. **Car #2 (256,284,80,6), vis 0.028** chỉ là vệt gầm, lọc. Bus và person sát.
- Cần cải thiện kịch bản: Giữ khoảng cách buýt–tường ≥ 2 m để có không gian cho người/xe đi ra từ đầu buýt (đó là ca nguy hiểm thật).

## 14. 6b3f55f3.png

![6b3f55f3.png](../data/class_pack/road/qc/rgb/6b3f55f3.png)

![nhãn 6b3f55f3.png](../labels_carla/overlay/6b3f55f3.png)

- Hiện trạng: Xe thể thao đỏ ở làn phải phía sau đầu buýt, bật đèn; cột đèn và vỉa hè trái. Người đi bộ đi ngang trước nửa trái buýt. Đường khô, không thấy mưa.
- Nhận xét nhãn: **Car #14 (779,227,181,59)** chạm mép phải ảnh (x+w = 960) → cần `truncated`. Box bus và person sát. 20 xe + 10 người `null`.
- Cần cải thiện kịch bản: Thêm biến thể xe con ở làn ego phía trước (che một phần chân người) để có ca person bị che bởi car, hiện không có trong lô.

## 15. 72f550e0.png

![72f550e0.png](../data/class_pack/road/qc/rgb/72f550e0.png)

![nhãn 72f550e0.png](../labels_carla/overlay/72f550e0.png)

- Hiện trạng: Đầu buýt sát tường ốp đá bên phải, người đi bộ đứng ngay đầu xe (vị trí "bước ra từ đầu buýt" — ca nguy hiểm). Mặt đường có vũng nước đọng phản chiếu — mưa thể hiện qua mặt đường khá tốt. Không có xe nào khác dù file có 30 xe.
- Nhận xét nhãn: Box person (650,211,38,122) sát; người chồng lên bánh trước nhưng mask tách đúng. Bus (175,86,564,230) sát. 30 xe + 11 người `null`.
- Cần cải thiện kịch bản: Ảnh tốt cho ca "người ở đầu buýt"; nên sinh thêm chuỗi frame người tiến ra khỏi đầu buýt vào làn ego (thời gian 1–2 s, 10 fps).

## 16. 8a6f0943.png

![8a6f0943.png](../data/class_pack/road/qc/rgb/8a6f0943.png)

![nhãn 8a6f0943.png](../labels_carla/overlay/8a6f0943.png)

- Hiện trạng: Có **người thứ hai** (nữ, áo ba lỗ xanh) đứng trên vỉa hè phải cạnh ghế đá, thùng rác. Trang phục mùa hè, không ô/áo mưa trong "đêm mưa" — thiếu nhất quán. Người chính đi ngang trước bánh trước. Mặt đường sáng, có vệt phản chiếu.
- Nhận xét nhãn: Person #7 (759,187,53,187) và person #3 (604,207,48,145) đều sát; bus (142,61,629,271) sát. Không thiếu nhãn.
- Cần cải thiện kịch bản: Đa dạng hóa blueprint người đi bộ có ô/áo mưa (hoặc ít nhất trang phục dài tay) khi mưa; đây là một trong số rất ít frame có người phụ nhìn thấy, nên tăng tỷ lệ này.

## 17. 8ebd5b5d.png

![8ebd5b5d.png](../data/class_pack/road/qc/rgb/8ebd5b5d.png)

![nhãn 8ebd5b5d.png](../labels_carla/overlay/8ebd5b5d.png)

- Hiện trạng: Buýt gần (box rộng 656 px), nằm đè lên vạch vàng giữa; người đi bộ hướng sang trái, đứng sát bánh sau. Có mảng ướt loang lổ ở góc trái dưới, trời xám sương. Chỉ 3 đối tượng, không xe khác.
- Nhận xét nhãn: Box bus (139,39,656,298) và person (278,206,53,148) sát. Không thiếu nhãn.
- Cần cải thiện kịch bản: Ảnh gần như trùng bố cục với 01, 03, 11 (buýt giữa đường trống, 1 người) — nên giảm số frame lặp kiểu này và thay bằng biến thể khác về góc buýt (yaw 60–120° thay vì luôn ~90°).

## 18. 96ed17c4.png

![96ed17c4.png](../data/class_pack/road/qc/rgb/96ed17c4.png)

![nhãn 96ed17c4.png](../labels_carla/overlay/96ed17c4.png)

- Hiện trạng: Buýt gần nhất lô (box rộng 726 px), chắn trọn hai làn có mũi tên rẽ; hàng rào gỗ và cây bên phải. Người đi bộ đi ngang giữa làn phía trước bánh trước. Mặt đường có ánh phản chiếu đèn đường.
- Nhận xét nhãn: Box bus (102,46,726,292) vis 0.986 và person (530,205,52,163) sát. 14 xe + 12 người `null`.
- Cần cải thiện kịch bản: Khoảng cách này (≈ 7–8 m) nằm ngoài 10–12 m; nếu giữ thì ghi đúng tham số thực để người dùng dữ liệu biết. Nên ghi khoảng cách thật vào metadata từng frame.

## 19. 9aa52ae6.png

![9aa52ae6.png](../data/class_pack/road/qc/rgb/9aa52ae6.png)

![nhãn 9aa52ae6.png](../labels_carla/overlay/9aa52ae6.png)

- Hiện trạng: Giao lộ có vạch dừng, đèn đỏ hai bên, dãy nhà gạch sáng đèn — bối cảnh đẹp. Buýt dừng trong giao lộ, người đi bộ đứng trước giữa thân buýt. Mặt đường ướt có vệt phản chiếu. Trong cửa sổ buýt có vài chấm xanh lạ (đèn nội thất hoặc artifact).
- Nhận xét nhãn: Box person (501,210,27,126) hẹp vì người quay nghiêng — vẫn sát. Bus (215,80,582,237) sát. Không thiếu nhãn.
- Cần cải thiện kịch bản: Giao lộ đèn đỏ mà không có xe nào chờ là phi thực tế: spawn 2–4 xe dừng ở các nhánh. Có thể dùng đúng điểm này để tạo ca "xe khác lao qua sau buýt".

## 20. a126bc19.png

![a126bc19.png](../data/class_pack/road/qc/rgb/a126bc19.png)

![nhãn a126bc19.png](../labels_carla/overlay/a126bc19.png)

- Hiện trạng: Dưới **cầu cạn** (dầm thép phía trên), đầu buýt **xuyên qua trụ cầu bê tông** bên phải — lỗi hình học rõ. Mặt đường dưới cầu vẫn ướt như ngoài trời. Ánh sáng vàng từ đèn dưới cầu, người đi bộ đi trước bánh trước.
- Nhận xét nhãn: Bus (150,63,594,258) vis 0.986 — phần đầu lẫn vào trụ cầu vẫn tính nhìn thấy, sai. Box person (583,209,41,128) sát.
- Cần cải thiện kịch bản: Loại spawn dưới cầu cạn hoặc kiểm tra va chạm với trụ; dưới mái che phải khô (giảm `wetness` cục bộ) để đúng vật lý.

## 21. a3cc7d29.png

![a3cc7d29.png](../data/class_pack/road/qc/rgb/a3cc7d29.png)

![nhãn a3cc7d29.png](../labels_carla/overlay/a3cc7d29.png)

- Hiện trạng: Xe con (Tesla tối màu) ló ra sau đuôi buýt bên trái, đèn pha sáng lóa trên mặt đường ướt — đây là ca "xe khuất sau buýt" có ích. Người đi bộ đi trước bánh sau. Đường rộng, cầu vượt xa phía sau.
- Nhận xét nhãn: Car #4 (49,234,129,77) vis 0.58 — giữ, gắn `occluded`. **Car #2 (307,294,6,2), vis 0.001, 9 px** — rác, phải lọc. Bus và person sát.
- Cần cải thiện kịch bản: Ảnh tốt; tăng số frame kiểu này (xe/người lộ 30–70% ở hai đầu buýt). Thêm bộ lọc tự động bỏ box < 20 px trước khi phát hành nhãn.

## 22. aa16401a.png

![aa16401a.png](../data/class_pack/road/qc/rgb/aa16401a.png)

![nhãn aa16401a.png](../labels_carla/overlay/aa16401a.png)

- Hiện trạng: Lại là **trong hầm** (tường gạch men, đèn ống huỳnh quang); một khối tường bê tông bên trái che đuôi buýt và có vẻ xuyên vào thân buýt. Không thể có mưa trong hầm. Người đi bộ đi trước bánh trước.
- Nhận xét nhãn: Bus (230,74,552,249) vis 0.862 — phần bị tường che đã trừ, nhưng mask phần đuôi lẫn với tường. Person (574,208,44,137) sát.
- Cần cải thiện kịch bản: Như ảnh 08: bỏ waypoint trong hầm. Lô có 3/30 ảnh trong hầm/bãi đỗ ngầm (08, 22, 24), sai bối cảnh.

## 23. b5167bd2.png

![b5167bd2.png](../data/class_pack/road/qc/rgb/b5167bd2.png)

![nhãn b5167bd2.png](../labels_carla/overlay/b5167bd2.png)

- Hiện trạng: Dưới cầu cạn, ánh sáng **rất sáng gần như ban ngày** (đèn vàng mạnh), không khớp "chạng vạng −8°". Bánh trước buýt leo lên vỉa hè bên phải; bên trái có ghế đá và bụi cây. Mặt đường bóng ướt. Không có xe khác.
- Nhận xét nhãn: Bus (159,51,683,282) và person (485,206,49,153) sát. Không thiếu nhãn.
- Cần cải thiện kịch bản: Kiểm soát độ sáng: đo độ sáng trung bình ảnh và loại frame vượt ngưỡng (ví dụ mean luminance > 0.5) để giữ đúng điều kiện đêm.

## 24. ba18d40f.png

![ba18d40f.png](../data/class_pack/road/qc/rgb/ba18d40f.png)

![nhãn ba18d40f.png](../labels_carla/overlay/ba18d40f.png)

- Hiện trạng: Bãi đỗ ngầm, **một cột bê tông đâm xuyên giữa thân buýt** (buýt bị chia đôi). Người đi bộ đứng trong bóng tối trước cột, gần như không nhìn thấy bằng mắt thường. Sai bối cảnh và sai vật lý, nhưng ca "người trong bóng tối" thì đáng giá.
- Nhận xét nhãn: Bus (109,59,628,274) vis 0.66 — box là hợp của hai mảnh hai bên cột, hình dạng buýt bị cắt sai thực tế. Person (304,207,53,150) vis 1.0 về hình học nhưng độ tương phản cực thấp; nên gắn thêm cờ "khó/tối" thay vì coi là dễ.
- Cần cải thiện kịch bản: Loại frame (lỗi va chạm). Muốn có ca người trong bóng tối thì tạo ở ngoài đường: tắt 1–2 đèn đường gần người.

## 25. cac46a37.png

![cac46a37.png](../data/class_pack/road/qc/rgb/cac46a37.png)

![nhãn cac46a37.png](../labels_carla/overlay/cac46a37.png)

- Hiện trạng: **Ảnh khớp S-01 nhất**: tối thật, có vạch qua đường (zebra), mặt đường ướt phản chiếu đèn hậu đỏ, đèn pha một xe con đỏ ló ra sau đầu buýt, nhà và cột đèn phía xa, trời mù. Người đi bộ đi ngang trước đầu buýt.
- Nhận xét nhãn: Car #6 (664,235,57,36) vis 0.457 — giữ, `occluded`. **Car #2 (294,283,3,3), vis 0.002, 7 px** — lọc. Bus (145,69,547,248) và person (538,211,33,117) sát; người tối màu nhưng mask đúng.
- Cần cải thiện kịch bản: Dùng tham số ánh sáng/thời tiết của frame này làm chuẩn; đặt người đi đúng trên vạch zebra (hiện vạch zebra nằm trước buýt nhưng người lại ở sát thân buýt).

## 26. d5f2d73a.png

![d5f2d73a.png](../data/class_pack/road/qc/rgb/d5f2d73a.png)

![nhãn d5f2d73a.png](../labels_carla/overlay/d5f2d73a.png)

- Hiện trạng: Dưới cầu cạn sáng đèn vàng; phía trái là lòng đường dưới cầu kéo dài. Đầu buýt lấn lên vỉa hè phải. Người đi bộ đi trước giữa thân buýt. Mặt đường bóng, có vệt phản chiếu.
- Nhận xét nhãn: **Car #4 (113,230,9,4), vis 1.0, 27 px** — xe ở rất xa trong lòng cầu, quá nhỏ (< 20×20), phải lọc dù vis = 1. Bus (211,52,654,279) và person (482,209,48,146) sát.
- Cần cải thiện kịch bản: Ngoài lọc theo visibility cần lọc theo diện tích box. Như ảnh 20/23: hạn chế điểm spawn dưới cầu (đã chiếm 4/30 ảnh: 20, 23, 26, và 21 có cầu phía sau).

## 27. dc597ecd.png

![dc597ecd.png](../data/class_pack/road/qc/rgb/dc597ecd.png)

![nhãn dc597ecd.png](../labels_carla/overlay/dc597ecd.png)

- Hiện trạng: Ảnh tối nhất lô; một khối tường/tòa nhà đen lớn bên trái che đuôi buýt (cắt mất chữ "CARLA"), đầu buýt sát tường đá có đèn hắt. Người đi bộ đứng sát đuôi buýt trong vùng tối — rất khó thấy. Mặt đường ướt, có vũng sáng.
- Nhận xét nhãn: Bus (342,78,492,243) vis 0.797 — đúng vì bị tường che. Person (383,209,29,131) vis 1.0 nhưng độ tương phản rất thấp → ca khó, nên giữ và đánh dấu. 6 người `null`.
- Cần cải thiện kịch bản: Ca tối tốt nhưng buýt bị kẹp giữa hai tường — không giống đường thật. Đặt lại buýt ở đường hở, giữ mức tối này bằng cách giảm cường độ đèn đường.

## 28. e04b23dc.png

![e04b23dc.png](../data/class_pack/road/qc/rgb/e04b23dc.png)

![nhãn e04b23dc.png](../labels_carla/overlay/e04b23dc.png)

- Hiện trạng: Khu chung cư; người chính đứng ngay đầu buýt, có **người thứ hai** (áo sơ mi caro) đứng trên vỉa hè phải. Mặt đường sáng, ít dấu hiệu mưa; không có xe nhìn thấy dù file có 22 xe.
- Nhận xét nhãn: Person #29 (904,207,40,92) sát và nhìn thấy đủ; person #3 (665,206,53,152) sát; bus (97,61,670,274) sát. 13 người `null`.
- Cần cải thiện kịch bản: Hai người đi bộ ở đây vẫn trùng bộ trang phục quen thuộc; tăng đa dạng blueprint (trẻ em, người già, người mang ô, người đẩy xe).

## 29. e2d4c819.png

![e2d4c819.png](../data/class_pack/road/qc/rgb/e2d4c819.png)

![nhãn e2d4c819.png](../labels_carla/overlay/e2d4c819.png)

- Hiện trạng: Giao lộ có đèn tín hiệu và cột đèn; buýt dừng ngang, người đi bộ đi trước bánh sau. Cây lớn bên trái, đường khô, sáng xám. Không có xe khác.
- Nhận xét nhãn: Bus (227,75,598,245) và person (404,209,40,131) sát. Không thiếu nhãn.
- Cần cải thiện kịch bản: Gần như trùng ảnh 03 và 19 (giao lộ, đèn, buýt + 1 người). Nên đa dạng hướng buýt: buýt đi cùng chiều (nhìn đuôi xe), buýt đỗ ở trạm sát lề — không chỉ đặt ngang đường.

## 30. f49a4e3a.png

![f49a4e3a.png](../data/class_pack/road/qc/rgb/f49a4e3a.png)

![nhãn f49a4e3a.png](../labels_carla/overlay/f49a4e3a.png)

- Hiện trạng: Đầu buýt sát tường đá, đèn pha hắt vòng sáng lên tường (giống ảnh 13 và 15). Người đi bộ đi trước bánh trước. Cột đèn và vỉa hè trái, hàng rào gạch xa. Mặt đường hơi ướt.
- Nhận xét nhãn: **Car #2 (295,278,81,11), vis 0.094** — dải gầm xe dưới buýt, lọc. Bus (275,89,539,226) và person (599,211,38,117) sát.
- Cần cải thiện kịch bản: Ba ảnh 13, 15, 30 cùng một đoạn đường có tường đá — nền lặp lại; tăng số điểm spawn khác nhau (Town03 có > 100 điểm hợp lệ) hoặc đổi bản đồ (Town05, Town10HD).

---

## Tổng kết cả lô

### Số liệu nhanh (30 ảnh)

| Chỉ số | Giá trị |
|---|---|
| Ảnh có người chính băng qua trước buýt | 30/30 (luôn cùng **một** mẫu người áo kaki) |
| Ảnh có thêm người nhìn thấy | 2/30 (16, 28) |
| Ảnh có xe con nhìn thấy rõ (vis ≥ 0.4, ≥ 20 px) | 6/30 (04, 07, 14, 21, 25, và 13 ở mức nhỏ) |
| Ảnh có "xe con phía trước" ở làn ego như kịch bản | 0/30 |
| Box rác cần lọc (vis < 0.15 hoặc < 20 px) | 9 box ở 8 ảnh: 05, 07, 08, 13, 21, 25, 26, 30 |
| Box chạm biên cần `truncated` | 07 (car #12), 14 (car #14) |
| Ảnh buýt xuyên vật thể tĩnh (cây/tường/trụ/cột) | 6/30: 02, 09, 20, 22, 24, 27 |
| Ảnh bánh buýt đè lên vỉa hè/cỏ | 5/30: 04, 05, 10, 23, 26 |
| Ảnh trong hầm / bãi đỗ ngầm | 3/30: 08, 22, 24 |
| Ảnh thấy hạt mưa / giọt nước trên kính | 0/30 (chỉ có mặt đường ướt ở ~12 ảnh) |
| Box bus rộng (thay cho khoảng cách) | 492–726 px; ảnh 05, 12, 18 gần hơn 10–12 m |

### 3 vấn đề lặp lại

1. **Mưa đêm không thật sự hiện ra.** Không ảnh nào có vệt mưa hay giọt nước trên ống kính; nhiều ảnh (01, 03, 12, 14, 28, 29) mặt đường gần như khô, trời xám đều như chạng vạng. Một số ảnh lại sáng như ban ngày dưới cầu (23, 26) hoặc trong hầm có nước đọng (08, 22, 24). Như vậy lô chưa đạt mục tiêu "đêm mưa" của S-01.
2. **Đặt buýt lỗi và bố cục lặp.** Buýt luôn là cùng một mẫu Fuso Rosa, luôn vuông góc ~90° và đầu xe hướng sang phải, bị teleport không kiểm tra va chạm nên xuyên cây/tường/trụ cầu và leo vỉa hè (11/30 ảnh có lỗi hình học). Người chính luôn là cùng một mô hình người lớn áo kaki, luôn ở trước thân buýt, nhìn thấy đủ (vis ≈ 1.0) — không có trẻ em, người mang ô, người bị che một phần.
3. **Mật độ khai báo không thành dữ liệu nhìn thấy.** File nhãn có tới 41 actor/ảnh, nhưng tất cả người "khuất sau buýt" đều bị che **100%** (box `null`) và phần lớn xe ở xa ngoài tầm nhìn; chỉ 2/30 ảnh có người phụ, không ảnh nào có xe con ở làn ego. Nhãn tự sinh vẫn giữ các mảnh 3–9 px với vis 0.001–0.09 → cần lọc trước khi phát hành, và `visibility` chưa tính che khuất bởi vật tĩnh (ảnh 04, 09, 20).

### Tình huống còn thiếu

- Người/trẻ em **ló ra một phần** ở đầu hoặc đuôi buýt (vis 0.2–0.7) — chính là ca hiếm của kịch bản nhưng hoàn toàn vắng.
- Xe con phía trước ở làn ego; person bị car che; xe khác vượt ra từ sau buýt.
- Buýt ở các tư thế khác: đỗ tại trạm sát lề, đi cùng chiều (thấy đuôi), quay đầu, chéo 45°.
- Đa dạng người: trẻ em, người già, người cầm ô/mặc áo mưa, nhóm 2–3 người, người đi xe máy (lớp `person`).
- Mưa thật: hạt mưa, giọt nước/lau kính, đèn pha lóa trên đường ướt; và ngược lại các ca sương mù dày, ngược sáng.
- Bối cảnh giao thông hỗn hợp (xe máy dày đặc) như ở Việt Nam — phần này tôi bù bằng ảnh AI.

### Đề xuất cho lần chạy sau

| Nhóm | Hiện tại | Đề xuất |
|---|---|---|
| Thời tiết | rain 42, cloud 66, fog 12 | `precipitation` 70–90, `precipitation_deposits` 70, `wetness` 80, `fog_density` 10–30 (sweep), thêm lớp giọt nước trên ống kính |
| Thời điểm | sun −8° | Sweep −15° … −5°; loại frame có độ sáng trung bình > 0.5 |
| Vị trí spawn | teleport tự do, có cả hầm/gầm cầu | Chỉ waypoint ngoài trời, đường thẳng ≥ 30 m; kiểm tra va chạm bounding box buýt với static mesh; cách tường/lề ≥ 1,5 m |
| Buýt | 1 mẫu, yaw ≈ 90°, 7–12 m | Yaw 0°/45°/90°/180°, khoảng cách 8–20 m ghi vào metadata; thêm mẫu buýt lớn/coach nếu có asset |
| Người đi bộ | 1 mẫu chính, luôn vis ≈ 1 | ≥ 8 blueprint (có trẻ em); 1–3 người phụ đặt ở **đầu/đuôi buýt** với vis mục tiêu 0.2–0.7; sinh chuỗi frame người bước ra |
| Xe khác | 40 xe rải toàn bản đồ | Spawn trong bán kính 80 m; bắt buộc 1 xe con ở làn ego 15–20 m; 2–4 xe chờ ở giao lộ |
| Đa dạng nền | Town03, ~30 điểm, lặp tường đá/gầm cầu | Thêm Town05/Town10HD, mỗi điểm spawn tối đa 2 frame |
| Nhãn | giữ mọi actor | Lọc vis < 0.15 hoặc cạnh < 20 px; tự gắn `truncated` khi chạm biên; visibility tính cả che bởi vật tĩnh; cờ `low_contrast` cho người trong bóng tối |

**Kết luận:** giữ lại khoảng 18–20/30 ảnh dùng được (loại các ảnh lỗi hình học 02, 09, 20, 24 và ảnh trong hầm 08, 22; ảnh 05/12/18 giữ nhưng ghi đúng khoảng cách). Ảnh 07, 21 và 25 nên dùng làm mẫu chuẩn cho lần chạy sau.

---

## Công cụ và AI đã sử dụng

Phần này ghi lại việc trợ lý AI (Claude Code, model Claude Opus 5.5) đã hỗ trợ tôi trong file này:

- Đọc `labels_carla/objects.json` bằng script Python để thống kê từng ảnh: box, `visibility`, `visible_pixels`, số actor có box `null`, và lọc ra các box dưới ngưỡng (< 20 px, vis < 0.15).
- Ghép ảnh RGB và ảnh overlay theo cặp (Pillow) rồi xem từng cặp; phóng to vùng nghi vấn (ví dụ khối màu đỏ ở ảnh 05 — xác nhận là kiosk, không phải xe).
- Soạn nháp nhận xét cho từng ảnh, bảng thống kê và đề xuất tham số; tôi đối chiếu lại với ảnh và chỉnh nội dung cuối cùng.
