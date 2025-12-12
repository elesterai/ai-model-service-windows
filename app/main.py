import io
import torch
import base64
import numpy as np
from PIL import Image
from fastapi import FastAPI, UploadFile, File, HTTPException
from ultralytics import YOLO

app = FastAPI(title="GPU-Accelerated YOLO Object Detection Service")

# 設定裝置
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Using device: {device}")

# 載入 YOLOv8n 模型 (會自動下載權重)
# 第一次執行時需要網路連線下載模型
model = YOLO("yolov8x.pt") 

@app.get("/")
def read_root():
    return {"message": "YOLO Object Detection Service is running", "device": device}

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    if file.content_type and not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File provided is not an image.")

    try:
        # 讀取影像
        image_data = await file.read()
        image = Image.open(io.BytesIO(image_data)).convert("RGB")
        
        # 執行 YOLO 推論
        # conf=0.25 是預設信心閾值
        results = model.predict(image, device=device, conf=0.25)
        
        # 處理結果
        result = results[0] # 取第一張圖的結果
        
        # 1. 取得繪製好邊框的圖片 (BGR -> RGB -> PIL -> Base64)
        annotated_array = result.plot() # numpy array (BGR)
        annotated_image = Image.fromarray(annotated_array[..., ::-1]) # BGR to RGB
        
        buffered = io.BytesIO()
        annotated_image.save(buffered, format="JPEG")
        img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
        
        # 2. 整理偵測數據
        detections = []
        for box in result.boxes:
            cls_id = int(box.cls[0])
            class_name = result.names[cls_id]
            conf = float(box.conf[0])
            xyxy = box.xyxy[0].tolist() # [x1, y1, x2, y2]
            
            detections.append({
                "class_name": class_name,
                "confidence": conf,
                "bbox": xyxy
            })

        return {
            "device_used": device,
            "detections": detections,
            "annotated_image_base64": img_str
        }

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))