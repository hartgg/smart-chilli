"""แปลงโมเดลเดิม ไม่เทรนใหม่; ไม่อัปโหลดไฟล์โมเดลอัตโนมัติ"""
import sys
import json
import hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import torch
from app import config
from app.services.inference import _load_model

root = config.BASE_DIR
output = root / "ml_weights" / "mobilenetv2.onnx"
output.parent.mkdir(exist_ok=True)
model, classes = _load_model()
torch.onnx.export(model, torch.zeros(1,3,224,224), str(output), input_names=["image"],
                  output_names=["logits"], opset_version=17, dynamo=False)
metadata = {"classes":classes,"preprocessing":"resize_224_imagenet",
            "source_sha256":hashlib.sha256(config.MODEL_PATH.read_bytes()).hexdigest(),
            "onnx_sha256":hashlib.sha256(output.read_bytes()).hexdigest()}
(root/"deploy").mkdir(exist_ok=True)
(root/"deploy"/"model-metadata.json").write_text(json.dumps(metadata,indent=2),encoding="utf-8")
print("Exported:",output,"bytes:",output.stat().st_size)
