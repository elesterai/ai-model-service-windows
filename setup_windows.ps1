# setup_windows.ps1

Write-Host "=== 開始設定 AI Model Service 環境 (Windows/WSL2/RTX 3070 Laptop) ===" -ForegroundColor Cyan

# 1. 檢查 Docker
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Error "錯誤: 未偵測到 Docker。請先安裝 Docker Desktop for Windows。"
    exit 1
}
Write-Host "✓ Docker 已安裝" -ForegroundColor Green

# 2. 檢查 Minikube
if (-not (Get-Command minikube -ErrorAction SilentlyContinue)) {
    Write-Error "錯誤: 未偵測到 Minikube。請先安裝 Minikube。"
    exit 1
}
Write-Host "✓ Minikube 已安裝" -ForegroundColor Green

# 3. 檢查 kubectl
if (-not (Get-Command kubectl -ErrorAction SilentlyContinue)) {
    Write-Error "錯誤: 未偵測到 kubectl。請先安裝 kubectl。"
    exit 1
}
Write-Host "✓ kubectl 已安裝" -ForegroundColor Green

# 4. 啟動 Minikube (使用 docker driver 和 GPU)
Write-Host "正在啟動 Minikube (Driver=docker, GPU=all)..." -ForegroundColor Yellow
$minikubeStatus = minikube status
if ($minikubeStatus -match "Running") {
    Write-Host "Minikube 已經在執行中。"
} else {
    # 注意: Windows 上通常需要確保 Docker Desktop 的 WSL2 backend 已經開啟
    # 這裡分配 4 CPU 和 8GB RAM 給 Minikube，確保跑得動 YOLOv8x
    minikube start --driver=docker --gpus=all --cpus=4 --memory=8192
}

# 5. 啟用 Metrics Server
Write-Host "正在啟用 Metrics Server..." -ForegroundColor Yellow
minikube addons enable metrics-server

# 6. 建置 Docker Image
Write-Host "正在 Minikube 中建置 Docker Image (ai-model-service:v1)..." -ForegroundColor Yellow
minikube image build -t ai-model-service:v1 .

# 7. 部署 K8s 資源
Write-Host "正在部署 Kubernetes 資源..." -ForegroundColor Yellow
kubectl apply -f k8s/

# 8. 等待 Pod 啟動
Write-Host "等待 Pod 啟動中..." -ForegroundColor Yellow
# Windows 下有時候 timeout 語法可能不同，但 kubectl 是通用的
kubectl wait --for=condition=ready pod -l app=ai-model-service --timeout=300s

# 9. 顯示服務 URL
Write-Host "=== 部署成功！ ===" -ForegroundColor Green
Write-Host "服務 URL (請嘗試第一個 URL):"
minikube service ai-model-service --url

Write-Host "`n若要開啟 Port Forwarding (推薦):"
Write-Host "kubectl port-forward --address 0.0.0.0 service/ai-model-service 8501:80"
