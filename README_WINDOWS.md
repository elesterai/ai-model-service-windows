# AI Model Service - Windows 部署指南

本指南將協助您在 Windows 10/11 筆記型電腦 (配備 NVIDIA GPU) 上部署 AI Model Service。

## 系統需求
*   **OS**: Windows 10 或 11
*   **GPU**: NVIDIA RTX 3070 Laptop (或其他支援 CUDA 的 GPU)
*   **RAM**: 建議 16GB 以上 (Minikube 將佔用 8GB)

## 安裝步驟

### 1. 安裝 WSL2 (Windows Subsystem for Linux)
這是最關鍵的一步。請以**系統管理員身分**開啟 PowerShell 並執行：
```powershell
wsl --install
```
安裝完成後，**請重新開機**。重新開機後，Ubuntu 終端機應會自動跳出，請完成使用者設定。

### 2. 安裝 Docker Desktop
1.  下載並安裝 [Docker Desktop for Windows](https://www.docker.com/products/docker-desktop/)。
2.  安裝時請確保勾選 "Use WSL 2 based engine"。
3.  安裝完成後，啟動 Docker Desktop。
4.  進入 Settings -> Resources -> WSL Integration，確保您的 Ubuntu 發行版已勾選。

### 3. 安裝 Minikube
建議使用 Chocolatey 或 Winget 安裝，或者直接下載執行檔。
```powershell
winget install minikube
```

### 4. 安裝 kubectl
```powershell
winget install kubectl
```

## 部署專案

1.  開啟 PowerShell，進入本專案目錄：
    ```powershell
    cd "path\to\ai-model-service-windows"
    ```

2.  執行部署腳本：
    ```powershell
    .\setup_windows.ps1
    ```
    *如果遇到權限問題，請執行 `Set-ExecutionPolicy RemoteSigned` 解除限制。*

3.  等待部署完成，腳本會顯示服務 URL。

## 使用 GPU
本專案設定了 `minikube start --gpus=all`，Minikube 會透過 Docker 的 GPU Passthrough 功能使用您的 RTX 3070。
您可以在 Streamlit 介面上看到 `device_used: cuda`。

## 常見問題
*   **Minikube 啟動失敗**: 嘗試執行 `minikube delete` 清除舊的叢集，然後再重新執行腳本。
*   **GPU 無法使用**: 請確保您安裝了最新的 NVIDIA Game Ready Driver 或 Studio Driver。WSL2 的 GPU 驅動是包含在 Windows 驅動裡的。
