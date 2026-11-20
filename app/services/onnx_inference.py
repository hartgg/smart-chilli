"""MobileNetV2 น้ำหนักเดิม ผ่าน ONNX Runtime เพื่อลด RAM ของโฮสต์"""
import hashlib
import json
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps
from app import config

@lru_cache(maxsize=1)
def load():
    import onnxruntime as ort
    metadata = json.loads((config.BASE_DIR / "deploy" / "model-metadata.json").read_text())
    if hashlib.sha256(config.ONNX_PATH.read_bytes()).hexdigest() != metadata["onnx_sha256"]:
        raise ValueError("ONNX checksum mismatch")
    options = ort.SessionOptions()
    options.intra_op_num_threads = 1
    options.inter_op_num_threads = 1
    return ort.InferenceSession(str(config.ONNX_PATH), options, providers=["CPUExecutionProvider"]), metadata

def predict(path):
    session, metadata = load()
    with Image.open(path) as img:
        img = ImageOps.exif_transpose(img).convert("RGB").resize((224,224), Image.Resampling.BILINEAR)
        x = np.asarray(img, dtype=np.float32)/255
    x = ((x-np.array([.485,.456,.406],dtype=np.float32))/np.array([.229,.224,.225],dtype=np.float32)).transpose(2,0,1)[None]
    scores = session.run(None, {session.get_inputs()[0].name:x})[0][0]
    p = np.exp(scores-scores.max()); p = p/p.sum()
    probs = {c:float(v) for c,v in zip(metadata["classes"], p)}
    label = max(probs, key=probs.get)
    return {"label":label,"confidence":probs[label],"probs":probs,
            "model_version":"MobileNetV2 / "+metadata["source_sha256"][:16]+" / ONNX"}
