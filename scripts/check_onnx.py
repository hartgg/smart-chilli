"""เปรียบเทียบ engine บนภาพทดสอบเดิม ไม่ใช่ผลประเมินความแม่นยำชุดใหม่"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import config
config.ONNX_PATH=config.BASE_DIR/"ml_weights"/"mobilenetv2.onnx"
from app.services import inference, onnx_inference

samples=[]
for folder in sorted((config.BASE_DIR.parent/"test_upload_images").iterdir()):
    if folder.is_dir():
        samples.extend(list(folder.glob("*.jpg"))[:5])
assert len(samples)>=4
maximum=0
for path in samples:
    original=inference.predict(path)
    exported=onnx_inference.predict(path)
    assert original["label"]==exported["label"],path
    delta=max(abs(original["probs"][k]-exported["probs"][k]) for k in original["probs"])
    maximum=max(maximum,delta)
    assert delta<1e-4,(path,delta)
print("PASS equivalent predictions:",len(samples),"images; maximum score difference",maximum)
