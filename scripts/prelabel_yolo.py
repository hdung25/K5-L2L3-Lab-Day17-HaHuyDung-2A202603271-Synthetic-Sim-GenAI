"""Gán nhãn sơ bộ ảnh trong ai_images/ bằng YOLO, xuất CVAT XML để sửa tiếp bằng label_ai.py --resume.

    python scripts/prelabel_yolo.py --weights yolo11l.pt --out out/prelabel.xml

Ánh xạ lớp COCO -> lớp bài: person -> person, car/truck -> car, bus -> bus.
Bỏ motorcycle/bicycle (người lái vẫn được gán person), bỏ box < 20x20 px.
Script còn vẽ overlay vào out/prelabel_vis/ để rà soát bằng mắt.
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from simkit.cvat import write_xml  # noqa: E402

MAP = {"person": "person", "car": "car", "truck": "car", "bus": "bus"}
COLORS = {"person": "red", "car": "deepskyblue", "bus": "gold"}

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--weights", required=True)
parser.add_argument("--out", type=Path, default=ROOT / "out/prelabel.xml")
parser.add_argument("--conf", type=float, default=0.30)
args = parser.parse_args()

from ultralytics import YOLO  # noqa: E402

model = YOLO(args.weights)
paths = sorted(p for p in (ROOT / "ai_images").iterdir() if p.suffix.lower() in (".png", ".jpg", ".jpeg"))
sizes, found = {}, {}
vis_dir = ROOT / "out/prelabel_vis"
vis_dir.mkdir(parents=True, exist_ok=True)
for path in paths:
    image = Image.open(path).convert("RGB")
    w, h = image.size
    sizes[path.name] = (w, h)
    result = model.predict(image, conf=args.conf, imgsz=1024, verbose=False)[0]
    boxes = []
    for (x1, y1, x2, y2), cls, conf in zip(result.boxes.xyxy.tolist(), result.boxes.cls.tolist(),
                                          result.boxes.conf.tolist()):
        label = MAP.get(result.names[int(cls)])
        if not label:
            continue
        x1, y1 = max(0.0, x1), max(0.0, y1)
        x2, y2 = min(float(w), x2), min(float(h), y2)
        if x2 - x1 < 20 or y2 - y1 < 20:
            continue
        truncated = x1 <= 1 or y1 <= 1 or x2 >= w - 1 or y2 >= h - 1
        boxes.append({"label": label, "bounds": [round(v, 1) for v in (x1, y1, x2, y2)], "occluded": "0",
                      "attributes": {"truncated": "true" if truncated else "false", "source": "auto"},
                      "conf": round(conf, 2)})
    found[path.name] = boxes
    draw = ImageDraw.Draw(image)
    for i, b in enumerate(boxes):
        draw.rectangle(b["bounds"], outline=COLORS[b["label"]], width=3)
        draw.text((b["bounds"][0] + 3, b["bounds"][1] + 2), f"{i}:{b['label']} {b['conf']}", fill=COLORS[b["label"]])
    image.save(vis_dir / (path.stem + ".jpg"), quality=85)
    print(path.name, len(boxes), [(b["label"], b["conf"]) for b in boxes])

for rows in found.values():
    for row in rows:
        row.pop("conf")
args.out.parent.mkdir(parents=True, exist_ok=True)
write_xml(args.out, "Day17-ai-images", sizes, found)
print("->", args.out)
