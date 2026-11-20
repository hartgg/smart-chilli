"""ใช้ private bucket; ไม่บันทึก signed URL ที่หมดอายุลงฐานข้อมูล"""
import re
from urllib.parse import quote
import httpx
from app import config

def headers():
    key = config.SUPABASE_SERVICE_ROLE_KEY
    if not config.SUPABASE_URL.startswith("https://") or not key:
        raise RuntimeError("Supabase storage configuration missing")
    result = {"apikey": key}
    if key.startswith("eyJ"):
        result["Authorization"] = "Bearer " + key
    return result

def object_url(name):
    return f"{config.SUPABASE_URL}/storage/v1/object/{quote(config.SUPABASE_BUCKET, safe='')}/{quote(name, safe='/')}"

def upload_image(path):
    name = "diagnoses/" + path.name
    with httpx.Client(timeout=30) as client:
        response = client.post(object_url(name), headers={**headers(), "Content-Type":"image/jpeg", "x-upsert":"false"}, content=path.read_bytes())
        if response.status_code not in (200,201):
            raise RuntimeError("Storage upload failed")
    return name

def delete_object(name):
    with httpx.Client(timeout=20) as client:
        r = client.delete(f"{config.SUPABASE_URL}/storage/v1/object/{quote(config.SUPABASE_BUCKET, safe='')}", headers=headers(), json={"prefixes":[name]})
        if r.status_code not in (200,204):
            raise RuntimeError("Storage cleanup failed")

def signed_image(name):
    if not re.fullmatch(r"diagnoses/[0-9a-f]{32}\.jpg", name):
        raise ValueError("Invalid image object")
    with httpx.Client(timeout=20) as client:
        r = client.post(f"{config.SUPABASE_URL}/storage/v1/object/sign/{quote(config.SUPABASE_BUCKET, safe='')}/{name}", headers=headers(), json={"expiresIn":600})
        if r.status_code != 200:
            raise RuntimeError("Storage signing failed")
        url = r.json()["signedURL"]
        if url.startswith("/object/"):
            return config.SUPABASE_URL + "/storage/v1" + url
        if url.startswith(config.SUPABASE_URL + "/storage/v1/"):
            return url
        raise RuntimeError("Unexpected signed URL origin")
