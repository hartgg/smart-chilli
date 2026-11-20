"""ทดสอบโมเดล best.pt แยกจากเว็บ

  python scripts/check_model.py                 -> แสดงชื่อ class
  python scripts/check_model.py ภาพใบพริก.jpg      -> ทำนายภาพนั้น
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.services import inference  # noqa: E402

model, classes = inference._load_model()
print("โหลดโมเดลสำเร็จ  classes =", classes)

if len(sys.argv) > 1:
    res = inference.predict(Path(sys.argv[1]))
    print("ผลทำนาย:", res["label"], f"({res['confidence']:.1%})")
    for k, v in sorted(res["probs"].items(), key=lambda kv: -kv[1]):
        print(f"  {k:24s} {v:.1%}")
