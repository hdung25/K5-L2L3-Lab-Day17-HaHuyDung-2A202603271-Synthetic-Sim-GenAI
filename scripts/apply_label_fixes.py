"""Áp các chỉnh sửa thủ công (sau khi rà từng ảnh) lên nhãn YOLO sơ bộ, xuất ai_images/boxes.xml.

    python scripts/apply_label_fixes.py out/prelabel.xml ai_images/boxes.xml

Chỉ số box theo thứ tự trong out/prelabel.xml (thứ tự độ tin cậy giảm dần).
Box được sửa/thêm tay mang thuộc tính source=fixed, còn lại source=auto (đã kiểm tra, giữ nguyên).
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from simkit.cvat import parse_xml, write_xml  # noqa: E402
from simkit.labels import ROAD  # noqa: E402

TITLE = "Day17-ai-images"
# remove: box sai/trùng; relabel: đổi lớp; occluded: vật bị che; add: box thiếu (xtl, ytl, xbr, ybr)
FIXES = {
    "g1_01.png": {"relabel": {5: "car"}, "occluded": [0]},           # xe van trắng là car; buýt bị bé che
    "g1_03.png": {"remove": [5], "occluded": [0]},                   # 5 trùng 3 (car+truck)
    "g1_06.png": {"occluded": [1, 3]},
    "g2_01.png": {"occluded": [6]},
    "g2_02.png": {"occluded": [3]},
    "g2_03.png": {"occluded": [6]},
    "g2_04.png": {"occluded": [3, 8]},
    "g2_05.png": {"occluded": [8]},
    "g3_01.png": {"add": [("person", (421, 293, 443, 343), "0")]},
    "g3_02.png": {"occluded": [2, 3]},
    "g3_03.png": {"occluded": [4]},
    "g3_04.png": {"remove": [4], "occluded": [5, 6], "add": [("person", (421, 222, 443, 262), "1")]},
    "g3_05.png": {"remove": [4, 7], "occluded": [3]},                # 4, 7 là xe máy đỗ, không có người
    "g3_06.png": {"add": [("person", (399, 259, 419, 300), "0")]},
    "g4_03.png": {"remove": [6, 7], "relabel": {5: "bus"}, "occluded": [1, 2, 3]},
    "g4_05.png": {"add": [("person", (427, 220, 447, 259), "0")]},  # người cầm ô trong sương
    "g4_06.png": {"remove": [9, 10], "occluded": [2]},
    "g5_01.png": {"occluded": [4, 6, 8]},
    "g5_02.png": {"occluded": [1]},
    "g5_03.png": {"occluded": [4, 5, 6]},
    "g5_04.png": {"occluded": [5]},
    "g5_05.png": {"occluded": [3, 5, 6, 7, 8, 9, 11]},
    "g5_06.png": {"remove": [4, 7], "relabel": {6: "car"}, "occluded": [1, 3]},  # 4 là xe máy; 6/7 trùng
}

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
sizes = {}
for p in sorted((ROOT / "ai_images").glob("*.png")):
    with Image.open(p) as im:
        sizes[p.name] = im.size
found = parse_xml(src, TITLE, sizes, ROAD)
for name, fix in FIXES.items():
    boxes = found[name]
    for i, label in fix.get("relabel", {}).items():
        boxes[i]["label"] = label
        boxes[i]["attributes"]["source"] = "fixed"
    for i in fix.get("occluded", []):
        boxes[i]["occluded"] = "1"
        boxes[i]["attributes"]["source"] = "fixed"
    keep = [b for i, b in enumerate(boxes) if i not in set(fix.get("remove", []))]
    for label, bounds, occ in fix.get("add", []):
        keep.append({"label": label, "bounds": list(bounds), "occluded": occ,
                     "attributes": {"truncated": "false", "source": "fixed"}})
    found[name] = keep
write_xml(dst, TITLE, sizes, found)
total = sum(len(v) for v in found.values())
by = {c: sum(b["label"] == c for v in found.values() for b in v) for c in ROAD}
print(f"{len(found)} ảnh, {total} box: {by}")
