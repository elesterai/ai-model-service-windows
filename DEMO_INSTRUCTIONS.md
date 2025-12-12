# 現場 Demo 執行指南

本指南提供現場演示的標準流程，確保能順利展示「K8s 上 GPU 加速 AI 服務」的功能。

## 事前準備 (Linux Server)

請確保在 Demo 開始前，Minikube 已經啟動且服務已部署（以節省現場等待時間）。
如果尚未啟動，請執行：
```bash
cd ~/ai-model-service
bash setup_linux.sh
```

確認服務狀態：
```bash
kubectl get pods
# 預期輸出: ai-model-deployment-xxx 1/1 Running
```

---

## Demo 流程

### 步驟 1: 展示 K8s 部署與 GPU 請求
向觀眾展示 `k8s/deployment.yaml`，強調 GPU 資源請求部分：
```yaml
resources:
  limits:
    nvidia.com/gpu: 1
```

### 步驟 2: 即時查看 GPU 使用情況 (可選)
開啟一個終端機視窗，執行 `watch` 指令監控 GPU。當推論發生時，可能會看到瞬間的 Volatile GPU-Util 變化。
```bash
watch -n 0.5 nvidia-smi
```

### 步驟 3: 發送推論請求 (使用 Python Client)
這是最清楚的展示方式。

1. **執行 Client 腳本**：
   ```bash
   python3 client.py test.jpg --url http://192.168.49.2:30007/predict
   ```

2. **解釋輸出結果**：
   指向輸出中的 "device_used": "cuda"，這證明了模型是在 GPU 上運行的，而不是 CPU。
   ```text
   Response: {'class_index': 258, 'confidence': 0.45..., 'device_used': 'cuda'}
   ```

### 步驟 4: 使用 curl 測試 (備用方案)
如果不想用 Python，也可以用 curl 展示 Raw API 呼叫：
```bash
curl -X POST "http://192.168.49.2:30007/predict" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@test.jpg;type=image/jpeg"
```

### 步驟 5: 查看 Pod 日誌驗證
展示後端日誌，證明請求被接收處理。
```bash
kubectl logs -l app=ai-model-service --tail=20
```

---

## 常見問題救援

*   **如果連不上服務 (Connection refused)**：
    檢查 Minikube IP 是否變更：
    ```bash
    minikube ip
    ```
    確認 Service NodePort 是否為 30007：
    ```bash
    kubectl get svc ai-model-service
    ```

*   **如果 Pod 狀態不是 Running**：
    查看詳細錯誤：
    ```bash
    kubectl describe pod -l app=ai-model-service
    ```
