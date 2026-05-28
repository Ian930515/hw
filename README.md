# 智慧文件處理雲平台 - 第二週原型

本週目標對應提案書的第 2 週：完成檔案上傳、任務資料表、任務列表，讓使用者可以建立 `queued` 任務。

## 執行方式

### Docker Compose 一鍵啟動

```bash
docker compose up --build
```

開啟瀏覽器：

```text
http://127.0.0.1:8000
```

停止服務：

```bash
docker compose down
```

Compose 會同時啟動 1 個 Web app 與 3 個 worker container，並共用 `data/`、`uploads/`、`outputs/` 讓任務資料、上傳檔與輸出檔可以被所有服務讀寫。

### 本機 Python 啟動

```bash
python3 app.py
```

開啟瀏覽器：

```text
http://127.0.0.1:8000
```

另開三個終端機啟動 worker：

```bash
python3 worker.py worker-1
python3 worker.py worker-2
python3 worker.py worker-3
```

## 已完成

- PDF / TXT 檔案上傳
- SQLite 任務資料表自動建立
- 任務建立後狀態為 `queued`
- 任務列表顯示 Task ID、檔名、任務類型、狀態、建立時間
- 尚未執行的 queued 任務可取消為 `canceled`
- `worker.py` 可啟動 worker-1 / worker-2 / worker-3 處理 queued 任務
- 任務可從 `queued` 變成 `running`，完成後變成 `done`，失敗則變成 `failed`
- Dashboard 會顯示 worker 名稱、結果摘要與任務統計，並每 5 秒自動刷新
- 支援一次選取多個檔案；非合併任務會為每個檔案建立一筆任務
- 任務完成後可在結果欄點「下載結果」

## 目前支援的任務

- `count_pages`：PDF 頁數估算；TXT 行數、詞數、字元數統計
- `extract_text`：TXT 文字抽取；PDF 可在安裝 pypdf 後抽取文字，未安裝時會先產生基本摘要
- `split`：TXT 拆成兩份；PDF 逐頁拆成小 PDF，並打包 ZIP
- `compress`：將上傳檔案壓縮成 ZIP
- `merge`：一次選取多個 PDF 會合併成一份 PDF；一次選取多個 TXT 會合併成一份 TXT；混合格式會打包成 ZIP

## 產生資料

- `data/tasks.db`：任務資料庫
- `uploads/`：使用者上傳檔案
- `outputs/`：worker 產生的輸出檔
