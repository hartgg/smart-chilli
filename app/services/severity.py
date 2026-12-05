"""Experimental image-area estimates; thresholds are project-defined, not clinical grades."""
import base64,hashlib,io,json
from functools import lru_cache
import numpy as np
from PIL import Image,ImageOps
from app import config

@lru_cache(maxsize=1)
def load():
 import onnxruntime as ort
 path=config.BASE_DIR/'deploy/severity.onnx'
 meta=json.loads((config.BASE_DIR/'deploy/severity-metadata.json').read_text())
 if hashlib.sha256(path.read_bytes()).hexdigest()!=meta['onnx_sha256']:raise ValueError('Severity checksum mismatch')
 options=ort.SessionOptions();options.intra_op_num_threads=1;options.inter_op_num_threads=1
 return ort.InferenceSession(str(path),options,providers=['CPUExecutionProvider']),meta

def grade(percent):
 return 'ไม่พบพื้นที่อาการจากโมเดล' if percent==0 else 'กลุ่ม 2: พื้นที่อาการน้อย (ทดลอง)' if percent<=5 else 'กลุ่ม 3: พื้นที่อาการมากขึ้น (ทดลอง)'

def assess(path,label,confidence):
 base={'experimental':True,'threshold_version':'symptom-groups-v2','thresholds':{'group2_max':5},'scope':'visible_leaf_only'}
 if label not in ('anthracnose','cercospora_leaf_spot'):
  return {**base,'status':'unsupported','message':'ยังไม่ประเมินพื้นที่อาการสำหรับกลุ่มนี้'}
 if confidence<config.LOW_CONFIDENCE:
  return {**base,'status':'unassessable','message':'ผลจำแนกโรคไม่ชัดเจน กรุณาถ่ายใหม่'}
 session,meta=load()
 with Image.open(path) as source:im=ImageOps.exif_transpose(source).convert('RGB').resize((256,256),Image.Resampling.BICUBIC)
 x=np.asarray(im,dtype=np.float32).transpose(2,0,1)[None]/255
 logits=session.run(None,{session.get_inputs()[0].name:x})[0];mask=logits[0].argmax(0);leaf=mask>0;lesion=mask==2
 if leaf.sum()<655:
  return {**base,'status':'unassessable','message':'แบ่งพื้นที่ใบไม่ได้หรือใบเล็กเกินไป กรุณาถ่ายใบเดียวให้ชัดและเต็มภาพ'}
 percent=float(lesion.sum()/leaf.sum()*100)
 # Overlay remains at model resolution; the UI preserves the square aspect ratio.
 rgba=np.zeros((256,256,4),dtype=np.uint8);rgba[leaf]=[50,180,90,60];rgba[lesion]=[240,60,60,150]
 overlay=Image.alpha_composite(im.convert('RGBA'),Image.fromarray(rgba));buf=io.BytesIO();overlay.convert('RGB').save(buf,format='JPEG',quality=85)
 return {**base,'status':'ok','area_percent':round(percent,2),'level':grade(percent),'leaf_pixels':int(leaf.sum()),'lesion_pixels':int(lesion.sum()),'model_version':'TinyUNet / '+meta['source_sha256'][:16], 'overlay':'data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode(),'message':'กลุ่มตามพื้นที่อาการ ไม่ใช่ระยะติดเชื้อหรือหลักฐานการลุกลาม เกณฑ์ 5% ตั้งเพื่อทดลอง เฉพาะใบในภาพ ไม่ใช่ทั้งต้น','quality_note':'ยังไม่ตรวจจับใบซ้อนหรือภาพเบลอได้อย่างน่าเชื่อถือ กรุณาตรวจภาพระบายรอยโรคก่อนใช้ผล'}
