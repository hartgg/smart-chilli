"""รันโมเดล best.pt

best.pt ของโปรเจกต์นี้คือ MobileNetV2 (torchvision) แบบ image classification
 - ข้อมูลในไฟล์: state_dict, classes, preprocessing="resize_224_imagenet"
 - classes: healthy, anthracnose, cercospora_leaf_spot, leaf_curl
"""
import hashlib
from functools import lru_cache
from pathlib import Path

from app import config

FALLBACK_CLASSES = ["healthy", "anthracnose", "cercospora_leaf_spot", "leaf_curl"]


@lru_cache(maxsize=1)
def _load_model():
    """โหลดโมเดลครั้งเดียวตอนมี request แรก แล้วจำไว้ใช้ซ้ำ"""
    import torch
    import torchvision
    from torch import nn

    torch.set_num_threads(4)

    ckpt = torch.load(config.MODEL_PATH, map_location="cpu", weights_only=True)
    classes = list(ckpt["classes"])
    if set(classes) != set(FALLBACK_CLASSES):
        raise ValueError("ชุดคลาสของโมเดลไม่ตรงกับโครงการ")

    model = torchvision.models.mobilenet_v2(weights=None)
    model.classifier[1] = nn.Linear(model.last_channel, len(classes))
    model.load_state_dict(ckpt["state_dict"])
    model.eval()
    return model, classes


def _preprocess(path: Path):
    import torch
    from PIL import Image, ImageOps
    from torchvision import transforms

    tf = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ])
    with Image.open(path) as source:
        img = ImageOps.exif_transpose(source).convert("RGB")
        return tf(img).unsqueeze(0)


@lru_cache(maxsize=1)
def model_version():
    return "MobileNetV2 / " + hashlib.sha256(config.MODEL_PATH.read_bytes()).hexdigest()[:16]


def predict(path: Path) -> dict:
    """คืน {"label": str, "confidence": float, "probs": {class: prob}}"""
    if config.USE_MOCK_MODEL:
        raise RuntimeError("เว็บโครงการนี้ปิดการสุ่มผล กรุณาใช้โมเดลจริง")
    elif config.INFERENCE_BACKEND == "onnx":
        from app.services.onnx_inference import predict as onnx_predict
        return onnx_predict(path)
    else:
        import torch
        model, classes = _load_model()
        with torch.no_grad():
            p = torch.softmax(model(_preprocess(path)), dim=1)[0].tolist()
        probs = dict(zip(classes, p))

    label = max(probs, key=probs.get)
    return {"label": label, "confidence": probs[label], "probs": probs, "model_version": model_version()}
