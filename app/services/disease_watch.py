"""Operational warm/humid screening, not infection or disease-stage prediction."""
import math

def screen(label,confidence,context):
 result={'version':'weather-watch-v1','status':'unavailable','message':'ข้อมูลสภาพแวดล้อมยังไม่พร้อม ไม่สามารถสรุปความเสี่ยงได้','is_simulated':bool(context.get('is_simulated')),'infection_confirmed':False}
 if label!='healthy' or confidence<.6:return {**result,'status':'not_applicable','message':'คำเตือนนี้ใช้กับภาพที่โมเดลจัดเป็นใบปกติอย่างมั่นใจเท่านั้น'}
 if context.get('reason') in ('dataset_image','unknown_capture_time','not_requested'):return result
 features=context.get('features',{});t=features.get('temperature',{});h=features.get('humidity',{})
 for f in (t,h):
  if not f.get('usable') or f.get('valid_bins',0)<5 or f.get('latest_age_minutes',999)>10:return result
  if not isinstance(f.get('mean'),(int,float)) or not math.isfinite(f['mean']):return result
 if not (-10<=t['mean']<=60 and 0<=h['mean']<=100):return result
 matched=25<=t['mean']<=30 and h['mean']>=80
 result.update(status='watch' if matched else 'not_triggered',temperature_mean=t['mean'],humidity_mean=h['mean'],window_minutes=30,thresholds={'temperature_c':[25,30],'humidity_min':80},rule_type='project_defined_screen_not_validated_forecast')
 result['message']=('เฝ้าระวัง: อากาศอุ่นและชื้นเข้าเงื่อนไขทดลอง ควรตรวจรอยบนใบและผลเพิ่มเติม ไม่ได้หมายความว่าติดเชื้อหรือเป็นโรคระยะที่ 1' if matched else 'ไม่เข้าเงื่อนไขเฝ้าระวังที่กำหนด ไม่ได้ยืนยันว่าปลอดโรค')
 if result['is_simulated']:result['message']='สาธิตด้วยข้อมูลจำลองเท่านั้น — '+result['message']
 return result
