# 基於 Kubernetes 的 GPU 加速 AI 模型服務

本專案示範如何將一個預訓練的深度學習模型 (ResNet50) 容器化，並部署到支援 GPU 的 Kubernetes 叢集上。

## 專案結構

- `app/main.py`: FastAPI 應用程式，負責載入模型與處理請求。
- `Dockerfile`: 定義容器環境 (PyTorch + CUDA)。
- `k8s/`: Kubernetes 部署設定檔 (Deployment & Service)。
- `client.py`: 用於測試 API 的 Python 客戶端腳本。

## 前置需求

1.  **Docker**: 用於建置容器映像檔。
2.  **Kubernetes Cluster**: 需支援 GPU (例如安裝了 NVIDIA Device Plugin)。
3.  **Python 3**: 用於執行測試腳本。

## 快速開始

### 1. 建置 Docker 映像檔

在 `ai-model-service` 目錄下執行：

```bash
docker build -t ai-model-service:v1 .
```

### 2. 部署到 Kubernetes

應用 YAML 設定檔：

```bash
kubectl apply -f k8s/
```

確認 Pod 是否順利啟動並取得 GPU 資源：

```bash
kubectl get pods
# 查看 log 確認是否有偵測到 CUDA 裝置
kubectl logs -f deployment/ai-model-deployment
```

### 3. 測試服務

確保服務已啟動並透過 NodePort (30007) 暴露。準備一張圖片 (例如 `test.jpg`) 並執行：

```bash
# 安裝 client 依賴
pip install requests

# 發送請求
python client.py path/to/your/image.jpg
```

如果成功，您將會看到類似以下的回覆，顯示預測的類別 ID 與信心指數，以及使用的裝置 (應該顯示 `cuda:0`)：

```json
{
    "class_index": 208,
    "confidence": 0.95,
    "device_used": "cuda:0"
}
```

## 注意事項

- **GPU 支援**: Kubernetes 節點必須安裝 NVIDIA Drivers 與 NVIDIA Container Toolkit，並且叢集中需部署 NVIDIA Device Plugin，Pod 才能成功調度 GPU。
- **映像檔大小**: 由於包含 PyTorch 與 CUDA 函式庫，Docker 映像檔可能會達到數 GB，建置與拉取需要一些時間。
