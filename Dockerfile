FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 INFERENCE_BACKEND=onnx STORAGE_BACKEND=supabase DATABASE_SCHEMA=smart_chilli ONNX_PATH=/tmp/chilli-model.onnx ENABLE_SIMULATOR=1
WORKDIR /app
COPY deploy/requirements.txt /app/deploy/requirements.txt
RUN pip install --no-cache-dir -r /app/deploy/requirements.txt
COPY app /app/app
COPY deploy /app/deploy
COPY scripts/cloud_start.py /app/scripts/cloud_start.py
CMD ["python", "scripts/cloud_start.py"]
