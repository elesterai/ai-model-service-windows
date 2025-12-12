# AI Model Service - Windows 部署指南

本指南將協助您在 Windows 10/11 筆記型電腦 (配備 NVIDIA GPU) 上部署 AI Model Service。

> **⚠️ 重要提示**：本專案涉及大型 AI 模型的 Docker Image 建置 (約 4GB+)，極易導致 WSL2 記憶體耗盡而崩潰。請務必詳閱「系統資源配置」章節。

## 系統需求
*   **OS**: Windows 10 或 11 (建議更新至最新版本)
*   **GPU**: NVIDIA RTX 3070 Laptop (或其他支援 CUDA 的 GPU)
*   **RAM**: 建議 16GB 以上 (Minikube 需配置約 8-12GB)
*   **磁碟空間**: 建議 C 槽或 WSL 安裝位置保留至少 20GB 空間

## 0. 關鍵前置設定 (防止崩潰與衝突)

在開始安裝前，請先執行以下兩項設定，這能避免 90% 的安裝失敗。

### 步驟 A：解決 Port 80 衝突 (IIS)
Windows 內建的 IIS 伺服器常佔用 Port 80，導致 `kubectl` 連線失敗 (出現 HTTP 500.19 錯誤)。
以**系統管理員身分**開啟 PowerShell，執行：
```powershell
iisreset /stop
net stop w3svc
```

### 步驟 B：限制 WSL2 資源 (防止 SIGBUS 崩潰)
為了避免 `docker build` 過程中吃光記憶體導致系統死當，必須手動限制資源。
1.  按 `Win + R`，輸入 `%UserProfile%`，按 Enter。
2.  建立一個名為 `.wslconfig` 的檔案 (注意前面有點)。
3.  使用記事本開啟，貼上以下內容並儲存：
    ```ini
    [wsl2]
    memory=12GB
    swap=8GB
    processors=4
    ```
    *(若您的電腦總記憶體僅 16GB，建議將 memory 設為 8GB)*
4.  設定完成後，需執行 `wsl --shutdown` 才會生效。

---

## 安裝步驟

### 1. 安裝 WSL2
**建議方法 (Microsoft Store)**：
因為指令安裝常因網路問題卡住，建議直接至 **Microsoft Store** 搜尋並安裝以下兩個項目：
1.  **Windows Subsystem for Linux** (企鵝圖示)
2.  **Ubuntu 22.04 LTS** (安裝後開啟，設定使用者名稱與密碼)
    *   *注意：使用者名稱 (Username) 僅限小寫字母。*

**備用方法 (指令)**：
```powershell
wsl --install
```
*如果卡在 0%，請嘗試 `Ctrl+C` 取消後，使用 `dism` 指令手動開啟功能，或下載微軟官方 MSI 更新檔。*

### 2. 安裝 Docker Desktop
1.  下載並安裝 [Docker Desktop for Windows](https://www.docker.com/products/docker-desktop/)。
2.  安裝時確保勾選 **"Use WSL 2 based engine"**。
3.  **常見錯誤**：若顯示 "WSL needs updating"，請執行 `wsl --update` 或下載微軟提供的 `.msi` 核心更新檔。
4.  啟動 Docker Desktop，確保左下角顯示綠色的 "Engine running"。

### 3. 安裝 Minikube & kubectl
若 `winget` 找不到套件，請直接下載執行檔。

*   **Minikube**: [下載最新版 minikube-installer.exe](https://github.com/kubernetes/minikube/releases/latest/download/minikube-installer.exe)
*   **Kubectl**: [下載最新版 kubectl.exe](https://kubernetes.io/docs/tasks/tools/install-kubectl-windows/) (需加入系統 PATH)

---

## 部署專案

### 1. 初次啟動與環境變數
開啟 PowerShell (建議以系統管理員身分)，進入專案目錄：
```powershell
cd "path\to\ai-model-service-windows"
```

啟動 Minikube (確保分配足夠記憶體)：
```powershell
minikube start --driver=docker --memory=8192 --cpus=4
```

**⚠️ 關鍵步驟**：切換 Docker 環境變數指向 Minikube 內部
```powershell
minikube -p minikube docker-env | Invoke-Expression
```
*(執行此行後，後續的 docker build 才會正確存入 K8s 環境)*

### 2. 執行部署腳本
允許執行腳本權限：
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

開始部署：
```powershell
.\setup_windows.ps1
```
*腳本會自動執行：建置 Docker Image、部署 Kubernetes 資源、開啟 Port Forwarding。*

> **注意**：建置 Image 過程需下載 PyTorch (約 4GB)，解壓縮時進度條可能會停滯 5-10 分鐘，請耐心等待，切勿關閉視窗。

---

## 日常操作指南 (SOP)

### 如何正確關閉 (釋放電腦資源)
開發結束後，建議關閉 Minikube 以釋放記憶體。
1.  在 Port Forwarding 的視窗按 `Ctrl + C` 停止連線。
2.  執行關閉指令：
    ```powershell
    minikube stop
    ```
3.  (選用) 若要完全釋放 WSL 佔用的記憶體：
    ```powershell
    wsl --shutdown
    ```

### 下次如何重新啟動
下次開機繼續開發時，**不需要**再重新 Build Image。
1.  啟動 Minikube：
    ```powershell
    minikube start
    ```
2.  開啟傳送門 (Port Forwarding)：
    ```powershell
    kubectl port-forward --address 0.0.0.0 service/ai-model-service 8501:80
    ```
3.  瀏覽器開啟 [http://localhost:8501](http://localhost:8501)。

### 程式碼更新流程
若修改了 `app/` 下的程式碼，需要更新服務：
1.  切換環境：`minikube -p minikube docker-env | Invoke-Expression`
2.  重建 Image：`docker build -t ai-model-service:v1 .`
3.  重啟 Pod：`kubectl rollout restart deployment/ai-model-deployment`

---

## 故障排除 (Troubleshooting)

*   **SIGBUS / docker build 崩潰**:
    *   原因：WSL2 記憶體耗盡。
    *   解法：請確認已依照本文「步驟 B」設定 `.wslconfig`，並執行 `wsl --shutdown` 重啟。
*   **Docker 指令卡住不動**:
    *   原因：WSL 核心死當。
    *   解法：工作管理員強制結束 `Docker Desktop` 與 `VmmemWSL`，執行 `wsl --shutdown` 後重開 Docker。
*   **Error: 500.19 / kubectl 連線失敗**:
    *   原因：IIS 佔用 Port 80。
    *   解法：執行 `iisreset /stop`。
*   **ErrImagePull / ImagePullBackOff**:
    *   原因：K8s 試圖從網路拉取 Image 但失敗。
    *   解法：確認 `deployment.yaml` 中包含 `imagePullPolicy: Never` (或 `IfNotPresent`)，並確認您有先執行 `minikube -p minikube docker-env ...` 才進行 build。