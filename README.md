# 台北科技大學無人機社 - 社團管理系統

本專案為專為「北科大無人機社」量身打造的自動化社團管理系統。系統採用 Python Django 框架開發，並透過 Docker 進行容器化部署，包含權限、公文自動化 (Gemini AI)、資產管理、法規與考績等多項核心功能。

## 系統功能特色

1. **核心身分與權限系統 (RBAC)**
   - 依據章程自動區分身分：試聽生 (TRIAL)、正式社員 (MEMBER)、籌備幹部 (PREP_OFFICER)、幹部 (OFFICER)。
   - 內建三大行政分組與各職位管理。
2. **自動化活動報名**
   - 支援自動建檔：非社員只需輸入學號姓名即可報名，系統自動以「試聽生」身分建檔。
   - 試聽生報名次數限制（最多 2 次）。
3. **智慧資產與租借管理**
   - 詳細的資產狀態追蹤與報廢紀錄。
   - 嚴格的租借防呆機制：依據身分與是否通過考核，自動限制當月租借次數 (2次/10次/無限制)，並禁止試聽生借用。
4. **社費與貢獻考績系統**
   - 獨立的 `FeeRecord` 紀錄學期制 ($500) 與終身制 ($1000) 繳費狀態與社服發放狀況。
   - 幹部專屬的 `ContributionRecord` (貢獻值) 審核系統。
5. **警告與自動停權系統**
   - 開立警告滿 3 次，系統自動將該社員「停權 2 個月」。停權期間將全面封鎖報名與租借功能。
6. **AI 公文自動化與匯出**
   - 串接 Google Gemini API，將白話文一鍵轉換為大專院校標準公文格式。
   - 支援直接匯出為 `.docx` (Word) 與 `.pdf` 格式。

---

## 快速啟動指南

### 1. 系統需求
- [Docker](https://docs.docker.com/get-docker/) & Docker Compose
- 一組 Google Gemini API Key

### 2. 環境變數設定
請在專案根目錄下的 `.env` 檔案中，填入您的 Gemini API Key：
```env
SECRET_KEY=django-insecure-drone-club-dev-key
DEBUG=True
GEMINI_API_KEY=在此填入您的_Gemini_API_Key
```

### 3. Word 模板準備 (公文匯出用)
請準備一份名為 `template.docx` 的 Word 模板檔案（需包含支援 `docxtpl` 的變數標籤，如 `{{ subject }}`），並將其放置於以下目錄：
```
src/documents/templates/template.docx
```

### 4. 啟動系統
在專案根目錄（與 `docker-compose.yml` 同層）下執行：
```bash
# 建置並在背景啟動容器
docker compose up --build -d
```
> **注意**：系統預設將 PostgreSQL 資料庫存放在 Docker Volume (`postgres_data`) 中，即使主機重開機，資料也不會遺失。

### 5. 初始化資料庫與組織架構
第一次啟動系統時，需要進入 Web 容器內執行資料庫遷移與初始化指令：
```bash
# 進入 web 容器
docker compose exec web bash

# 執行資料庫遷移 (建立所有資料表)
python src/manage.py makemigrations
python src/manage.py migrate

# 自動初始化社團章程中所規定的幹部與分組 (社長、公關組等)
python src/manage.py init_roles

# 建立第一組最高權限的管理員帳號 (依照提示輸入帳號密碼)
python src/manage.py createsuperuser
```

### 6. 使用系統
完成上述步驟後，您即可打開瀏覽器前往：
- **Django 管理後台**: [http://localhost:8000/admin](http://localhost:8000/admin)
登入您剛才建立的管理員帳號，即可開始進行各項資料的管理與測試！
