# 專題報告：K8s 上實現 GPU 加速的 AI 模型服務化

## 1. 專題概述

本專題的目標是將一個深度學習模型（ResNet50 影像分類模型）容器化，並部署到支援 GPU 的 Kubernetes 叢集上。透過 Kubernetes 的調度能力與 NVIDIA Container Toolkit 的支援，實現高效的 GPU 資源共享與 AI 服務管理。最終成果是一個可透過 REST API 存取的 AI 推論服務。

## 2. 系統架構

本系統採用微服務架構，主要組件包括：

*   **Client**: 使用 Python 腳本或 curl 發送 HTTP POST 請求（包含影像數據）。
*   **Kubernetes Service (NodePort)**: 暴露服務埠口，將外部流量負載平衡至 Pod。
*   **Kubernetes Pod**: 運行 AI 模型服務的單元，宣告了 GPU 資源需求 (`nvidia.com/gpu: 1`)。
*   **Container**: 基於 PyTorch 與 CUDA 的 Docker 容器，負責執行 FastAPI 應用程式。
*   **Hardware**: 配備 NVIDIA RTX 3090 的 Linux 伺服器。

```mermaid
graph LR
    Client[Client (Python/curl)] -- HTTP POST /predict (Image) --> NodePort[K8s Service (NodePort: 30007)]
    NodePort -- Route Traffic --> Pod[AI Model Pod]
    
    subgraph Kubernetes Cluster
        Pod -- Request GPU --> Kubelet
        Kubelet -- Allocate --> GPU[NVIDIA RTX 3090]
        
        subgraph Pod Container
            FastAPI[FastAPI Server]
            ResNet[ResNet50 Model]
            PyTorch[PyTorch + CUDA Runtime]
        end
    end
```

## 3. 核心技術與設計決策

### 3.1 容器化技術 (Docker)
*   **Base Image**: 選用 `pytorch/pytorch:2.3.1-cuda12.1-cudnn8-runtime`。
    *   *決策原因*: 此版本對 RTX 3090 (Ampere 架構) 支援度極佳，且包含必要的 CUDA 與 cuDNN 函式庫，確保模型能使用 GPU 加速。
*   **API Framework**: 使用 `FastAPI` 與 `Uvicorn`。
    *   *決策原因*: 相比 Flask，FastAPI 效能更高（基於 Starlette），且原聲支援異步處理 (Async)，更適合高併發的 AI 推論場景。

### 3.2 容器調度 (Kubernetes)
*   **Resource Limits**: 在 Deployment YAML 中明確指定 `resources.limits.nvidia.com/gpu: 1`。
    *   *機制*: 這會觸發 K8s 的 Scheduler 尋找有 GPU 的節點，並透過 Device Plugin 將 GPU 掛載到容器內。
*   **Service Type**: 使用 `NodePort`。
    *   *決策原因*: 方便在開發與測試階段直接透過節點 IP 存取服務，無需配置複雜的 Ingress Controller。

## 4. 環境設定步驟 (Linux + RTX 3090)

本專案提供了一鍵部署腳本 `setup_linux.sh`，手動設定流程如下：

1.  **安裝 NVIDIA Driver 與 Container Toolkit**:
    ```bash
    sudo apt-get install -y nvidia-container-toolkit
    sudo nvidia-ctk runtime configure --runtime=docker
    sudo systemctl restart docker
    ```
2.  **啟動 Minikube (支援 GPU)**:
    ```bash
    minikube start --driver=docker --gpus=all
    ```
3.  **建置與部署**:
    ```bash
    minikube image build -t ai-model-service:v1 .
    kubectl apply -f k8s/
    ```

## 5. 遇到的挑戰與解決方案

在開發過程中，我們面臨了跨平台與硬體相容性的重大挑戰。

### 挑戰 1: Windows Minikube Driver 不相容
*   **問題**: 初始在 Windows 上使用 VirtualBox Driver，導致無法使用 GPU Passthrough。
*   **解決**: 遷移至 Docker Driver (`minikube start --driver=docker`)，這是在 Windows WSL2 環境下支援 GPU 的標準做法。

### 挑戰 2: Docker Image 載入權限錯誤
*   **問題**: 使用 `minikube image load` 時，因 Windows 檔案系統權限問題導致失敗。
*   **解決**: 改用 `minikube image build` 直接在 Minikube 的 Docker Daemon 內部建置映像檔，完全避開了宿主機與虛擬機之間的檔案傳輸權限問題。

### 挑戰 3: 硬體 (RTX 5070Ti) 的 PyTorch 相容性
*   **問題**: 在 Windows 開發機上配備了最新的 RTX 5070Ti (Blackwell 架構)。PyTorch 2.3.1 (CUDA 12.1) 甚至最新的 Nightly Build (CUDA 12.4) 都出現 `no kernel image is available` 錯誤。這是因為軟體生態系尚未完全適配此最新硬體。
*   **解決**: **更換硬體環境**。將部署目標轉移至支援度成熟的 RTX 3090 Linux 伺服器。這證明了在 AI 工程中，選擇穩定的硬體/軟體組合比追求最新硬體更為關鍵。

### 挑戰 4: Linux Docker 權限與 Runtime 設定
*   **問題**: 轉移至 Linux 後，Minikube 啟動失敗，報錯 `could not select device driver "" with capabilities: [[gpu]]`。
*   **解決**: 
    1. 將使用者加入 `docker` 群組解決 Socket 權限問題。
    2. 安裝並配置 `nvidia-container-toolkit`，並重啟 Docker Daemon，成功讓 Docker 識別 GPU。

## 6. API 測試與成果

### API 規格
*   **Endpoint**: `POST /predict`
*   **Input**: Multipart Form Data (Image file)
*   **Output**: JSON (Class Index, Confidence, Device Used)

### 測試範例
```bash
python3 client.py test.jpg --url http://<NODE_IP>:30007/predict
```

### 執行結果
```json
{
    "class_index": 258,
    "confidence": 0.4559,
    "device_used": "cuda"
}
```
`device_used: cuda` 證明模型成功運行於 GPU 之上。
