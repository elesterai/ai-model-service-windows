# 使用官方 PyTorch 映像檔作為基底 (包含 CUDA/cuDNN)
FROM pytorch/pytorch:2.3.1-cuda12.1-cudnn8-runtime

# 安裝 OpenCV 系統依賴
RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# 設定工作目錄
WORKDIR /app

# 複製依賴清單並安裝
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 複製應用程式程式碼
COPY app/ ./app
RUN chmod +x app/start.sh

# 暴露服務埠口
EXPOSE 8000
EXPOSE 8501

# 啟動命令
ENTRYPOINT ["/bin/bash", "app/start.sh"]
