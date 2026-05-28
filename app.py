from __future__ import annotations

import html
import mimetypes
import os
import sqlite3
import uuid
from datetime import datetime
from email.parser import BytesParser
from email.policy import default
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "outputs"
DB_PATH = DATA_DIR / "tasks.db"
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8000"))
ALLOWED_EXTENSIONS = {".pdf", ".txt"}
TASK_TYPES = {
    "extract_text": "文字抽取",
    "count_pages": "頁數統計",
    "split": "檔案拆分",
    "merge": "檔案合併",
    "compress": "檔案壓縮",
}


def now_text() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def connect_db(timeout: float = 8) -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(str(DB_PATH), timeout=timeout)


def ensure_storage() -> None:
    with connect_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                original_filename TEXT NOT NULL,
                stored_filename TEXT NOT NULL,
                task_type TEXT NOT NULL,
                status TEXT NOT NULL,
                worker_name TEXT,
                input_path TEXT NOT NULL,
                output_path TEXT,
                created_at TEXT NOT NULL,
                started_at TEXT,
                finished_at TEXT,
                error_message TEXT,
                result_summary TEXT
            )
            """
        )
        columns = {
            row[1] for row in conn.execute("PRAGMA table_info(tasks)").fetchall()
        }
        if "result_summary" not in columns:
            conn.execute("ALTER TABLE tasks ADD COLUMN result_summary TEXT")


def db_rows() -> list[sqlite3.Row]:
    with connect_db() as conn:
        conn.row_factory = sqlite3.Row
        return conn.execute(
            """
            SELECT
                id, original_filename, task_type, status, worker_name,
                created_at, finished_at, output_path, error_message, result_summary
            FROM tasks
            WHERE NOT (
                status = 'canceled'
                AND result_summary LIKE '已改由合併任務 %'
            )
            ORDER BY created_at DESC
            """
        ).fetchall()


def db_counts() -> dict[str, int]:
    with connect_db() as conn:
        rows = conn.execute(
            "SELECT status, COUNT(*) FROM tasks GROUP BY status"
        ).fetchall()
    counts = {"queued": 0, "running": 0, "done": 0, "failed": 0, "canceled": 0}
    counts.update({status: count for status, count in rows})
    return counts


def db_worker_cards() -> list[dict[str, str]]:
    workers = ["worker-1", "worker-2", "worker-3"]
    cards = []
    with connect_db() as conn:
        conn.row_factory = sqlite3.Row
        for worker in workers:
            running = conn.execute(
                """
                SELECT id, task_type
                FROM tasks
                WHERE worker_name = ? AND status = 'running'
                ORDER BY started_at DESC
                LIMIT 1
                """,
                (worker,),
            ).fetchone()
            latest = conn.execute(
                """
                SELECT id, status
                FROM tasks
                WHERE worker_name = ?
                ORDER BY COALESCE(finished_at, started_at, created_at) DESC
                LIMIT 1
                """,
                (worker,),
            ).fetchone()
            if running:
                cards.append(
                    {
                        "name": worker,
                        "state": "running",
                        "detail": f"{running['id']} / {TASK_TYPES.get(running['task_type'], running['task_type'])}",
                    }
                )
            elif latest:
                cards.append(
                    {
                        "name": worker,
                        "state": "idle",
                        "detail": f"last: {latest['status']} {latest['id']}",
                    }
                )
            else:
                cards.append(
                    {
                        "name": worker,
                        "state": "idle",
                        "detail": "等待任務",
                    }
                )
    return cards


def create_task(
    original_filename: str,
    stored_filename: str,
    task_type: str,
    input_path: str | None = None,
) -> str:
    task_id = uuid.uuid4().hex[:12]
    with connect_db() as conn:
        conn.execute(
            """
            INSERT INTO tasks (
                id, original_filename, stored_filename, task_type, status,
                worker_name, input_path, created_at
            )
            VALUES (?, ?, ?, ?, 'queued', NULL, ?, ?)
            """,
            (
                task_id,
                original_filename,
                stored_filename,
                task_type,
                input_path or str(UPLOAD_DIR / stored_filename),
                now_text(),
            ),
        )
    return task_id


def cancel_task(task_id: str) -> bool:
    with connect_db() as conn:
        cursor = conn.execute(
            """
            UPDATE tasks
            SET status = 'canceled', finished_at = ?
            WHERE id = ? AND status = 'queued'
            """,
            (now_text(), task_id),
        )
    return cursor.rowcount > 0


def parse_multipart(body: bytes, content_type: str) -> tuple[dict[str, str], dict[str, list[tuple[str, bytes]]]]:
    message = BytesParser(policy=default).parsebytes(
        f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode()
        + body
    )
    fields: dict[str, str] = {}
    files: dict[str, list[tuple[str, bytes]]] = {}
    for part in message.iter_parts():
        params = dict(part.get_params(header="content-disposition", failobj=[]))
        name = params.get("name")
        filename = params.get("filename")
        if not name:
            continue
        payload = part.get_payload(decode=True) or b""
        if filename:
            files.setdefault(name, []).append((filename, payload))
        else:
            fields[name] = payload.decode("utf-8", errors="replace").strip()
    return fields, files


def safe_filename(filename: str) -> str:
    name = Path(filename).name.replace(" ", "_")
    stem = Path(name).stem or "upload"
    suffix = Path(name).suffix.lower()
    return f"{stem[:60]}-{uuid.uuid4().hex[:8]}{suffix}"


def render_page(message: str = "", message_type: str = "info") -> bytes:
    rows = db_rows()
    counts = db_counts()
    worker_cards = db_worker_cards()
    task_rows = "\n".join(render_task_row(row) for row in rows)
    node_cards = "\n".join(render_worker_card(card) for card in worker_cards)
    empty_state = (
        "<tr><td colspan='8' class='empty'>目前沒有任務。上傳 PDF 或 TXT 後，任務會以 queued 狀態出現在這裡。</td></tr>"
        if not rows
        else ""
    )
    alert = (
        f"<div class='alert {html.escape(message_type)}'>{html.escape(message)}</div>"
        if message
        else ""
    )
    html_text = f"""<!doctype html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>智慧文件處理雲平台</title>
  <style>
    :root {{
      color-scheme: light;
      --ink: #1c2430;
      --muted: #667085;
      --line: #d9e0e8;
      --panel: #ffffff;
      --bg: #f4f7f9;
      --accent: #1d6f8f;
      --accent-dark: #16566f;
      --warn: #a04721;
      --ok: #247455;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans TC", sans-serif;
      color: var(--ink);
      background: var(--bg);
    }}
    header {{
      background: #273645;
      color: #fff;
      padding: 28px clamp(20px, 4vw, 56px);
      border-bottom: 5px solid var(--accent);
    }}
    header h1 {{
      margin: 0 0 8px;
      font-size: clamp(28px, 4vw, 44px);
      font-weight: 750;
      letter-spacing: 0;
    }}
    header p {{
      margin: 0;
      color: #d8e4ec;
      max-width: 820px;
      line-height: 1.7;
    }}
    main {{
      width: min(1180px, calc(100% - 32px));
      margin: 28px auto 44px;
      display: grid;
      gap: 20px;
    }}
    .summary {{
      display: grid;
      grid-template-columns: repeat(5, minmax(130px, 1fr));
      gap: 12px;
    }}
    .metric, .panel {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
    }}
    .metric {{
      padding: 16px;
      min-height: 92px;
    }}
    .metric span {{
      display: block;
      color: var(--muted);
      font-size: 14px;
      margin-bottom: 8px;
    }}
    .metric strong {{
      font-size: 30px;
      line-height: 1;
    }}
    .grid {{
      display: grid;
      grid-template-columns: minmax(260px, 320px) minmax(0, 1fr);
      gap: 20px;
      align-items: start;
    }}
    .panel {{
      padding: 20px;
      min-width: 0;
    }}
    h2 {{
      margin: 0 0 16px;
      font-size: 20px;
      letter-spacing: 0;
    }}
    label {{
      display: block;
      font-weight: 700;
      margin: 14px 0 8px;
    }}
    input[type="file"], select {{
      width: 100%;
      border: 1px solid var(--line);
      border-radius: 6px;
      padding: 11px 12px;
      background: #fff;
      font: inherit;
    }}
    button {{
      border: 0;
      border-radius: 6px;
      background: var(--accent);
      color: #fff;
      min-height: 42px;
      padding: 0 16px;
      font: inherit;
      font-weight: 750;
      cursor: pointer;
    }}
    button:hover {{ background: var(--accent-dark); }}
    .submit {{ width: 100%; margin-top: 18px; }}
    .cancel {{
      background: #fff;
      color: var(--warn);
      border: 1px solid #e3b49d;
      min-height: 34px;
      padding: 0 12px;
    }}
    .cancel:hover {{
      background: #fff4ee;
      color: var(--warn);
    }}
    .alert {{
      border-radius: 8px;
      padding: 12px 14px;
      border: 1px solid var(--line);
      background: #fff;
    }}
    .alert.success {{ border-color: #a8d7c1; color: var(--ok); background: #f1fbf6; }}
    .alert.error {{ border-color: #e6b2a3; color: var(--warn); background: #fff4ee; }}
    table {{
      width: 100%;
      border-collapse: collapse;
      table-layout: fixed;
    }}
    .tasks-table {{
      min-width: 1080px;
    }}
    th, td {{
      padding: 12px 10px;
      border-bottom: 1px solid var(--line);
      text-align: left;
      vertical-align: middle;
      word-break: break-word;
    }}
    th {{
      color: var(--muted);
      font-size: 13px;
      font-weight: 750;
    }}
    .status {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-width: 82px;
      min-height: 28px;
      border-radius: 999px;
      background: #edf6f8;
      color: var(--accent-dark);
      font-weight: 800;
      font-size: 13px;
    }}
    .status.running {{ background: #fff4d8; color: #885a00; }}
    .status.done {{ background: #e8f7ee; color: var(--ok); }}
    .status.failed {{ background: #fff0f0; color: #a33131; }}
    .status.canceled {{ background: #f7ece7; color: var(--warn); }}
    .result {{
      color: var(--muted);
      font-size: 13px;
      line-height: 1.45;
    }}
    .empty {{
      color: var(--muted);
      text-align: center;
      padding: 28px 10px;
    }}
    .nodes {{
      display: grid;
      grid-template-columns: 1fr;
      gap: 10px;
      margin-top: 16px;
    }}
    .node {{
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 12px;
      background: #fbfcfd;
    }}
    .node b {{ display: block; margin-bottom: 4px; }}
    .node span {{ color: var(--muted); font-size: 13px; }}
    .node.running {{ border-color: #e4c46a; background: #fffaf0; }}
    .node.idle {{ border-color: #cdd9d2; background: #f8fcfa; }}
    @media (max-width: 860px) {{
      .summary, .grid {{ grid-template-columns: 1fr; }}
      .table-wrap {{ overflow-x: auto; }}
    }}
    .table-wrap {{ overflow-x: auto; }}
  </style>
</head>
<body>
  <header>
    <h1>智慧文件處理雲平台</h1>
    <p>任務管理原型：上傳文件後建立 queued 任務，背景 worker 會取出工作並更新 running、done、failed 等狀態。</p>
  </header>
  <main>
    {alert}
    <section class="summary" aria-label="任務統計">
      <div class="metric"><span>Queued</span><strong>{counts["queued"]}</strong></div>
      <div class="metric"><span>Running</span><strong>{counts["running"]}</strong></div>
      <div class="metric"><span>Done</span><strong>{counts["done"]}</strong></div>
      <div class="metric"><span>Failed</span><strong>{counts["failed"]}</strong></div>
      <div class="metric"><span>Canceled</span><strong>{counts["canceled"]}</strong></div>
    </section>
    <section class="grid">
      <div class="panel">
        <h2>建立文件任務</h2>
        <form action="/tasks" method="post" enctype="multipart/form-data">
          <label for="file">上傳檔案</label>
          <input id="file" name="file" type="file" accept=".pdf,.txt" multiple required>
          <label for="task_type">處理類型</label>
          <select id="task_type" name="task_type" required>
            {render_options()}
          </select>
          <button class="submit" type="submit">建立 queued 任務</button>
        </form>
        <div class="nodes" aria-label="計算節點">
          {node_cards}
        </div>
      </div>
      <div class="panel">
        <h2>任務列表</h2>
        <div class="table-wrap">
          <table class="tasks-table">
            <thead>
              <tr>
                <th style="width: 120px;">Task ID</th>
                <th style="width: 220px;">檔名</th>
                <th style="width: 120px;">類型</th>
                <th style="width: 105px;">狀態</th>
                <th style="width: 105px;">Worker</th>
                <th style="width: 235px;">結果</th>
                <th style="width: 140px;">時間</th>
                <th style="width: 80px;">操作</th>
              </tr>
            </thead>
            <tbody>
              {task_rows}
              {empty_state}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  </main>
  <script>
    const fileInput = document.querySelector("#file");
    const shouldPauseRefresh = () => {{
      const active = document.activeElement;
      const isEditing = active && ["INPUT", "SELECT", "BUTTON"].includes(active.tagName);
      return (fileInput && fileInput.files.length > 0) || isEditing;
    }};
    setInterval(() => {{
      if (!shouldPauseRefresh()) {{
        window.location.reload();
      }}
    }}, 5000);
  </script>
</body>
</html>"""
    return html_text.encode("utf-8")


def render_options() -> str:
    return "\n".join(
        f'<option value="{html.escape(value)}">{html.escape(label)}</option>'
        for value, label in TASK_TYPES.items()
    )


def render_task_row(row: sqlite3.Row) -> str:
    status = html.escape(row["status"])
    action = ""
    if row["status"] == "queued":
        action = f"""
        <form action="/tasks/{html.escape(row["id"])}/cancel" method="post">
          <button class="cancel" type="submit">取消</button>
        </form>
        """
    worker = row["worker_name"] or "-"
    result = render_result_cell(row)
    time_text = row["finished_at"] or row["created_at"]
    filename = render_filename_cell(row)
    return f"""
    <tr>
      <td>{html.escape(row["id"])}</td>
      <td>{filename}</td>
      <td>{html.escape(TASK_TYPES.get(row["task_type"], row["task_type"]))}</td>
      <td><span class="status {status}">{status}</span></td>
      <td>{html.escape(worker)}</td>
      <td><div class="result">{result}</div></td>
      <td>{html.escape(time_text)}</td>
      <td>{action}</td>
    </tr>
    """


def render_filename_cell(row: sqlite3.Row) -> str:
    filename = row["original_filename"]
    if row["task_type"] == "merge" and filename.startswith("merge: "):
        names = [item.strip() for item in filename.removeprefix("merge: ").split(",") if item.strip()]
        label = f"合併 {len(names)} 個檔案" if names else "合併檔案"
        title = html.escape(filename)
        return f'<span title="{title}">{html.escape(label)}</span>'
    return html.escape(filename)


def render_result_cell(row: sqlite3.Row) -> str:
    text = row["result_summary"] or row["error_message"] or "-"
    escaped_text = html.escape(text)
    if row["status"] == "done" and row["output_path"]:
        download_name = f'{row["id"]}-result{Path(row["output_path"]).suffix}'
        return (
            f'{escaped_text}<br>'
            f'<a href="/outputs/{html.escape(row["id"])}" download="{html.escape(download_name)}">下載結果</a>'
        )
    return escaped_text


def render_worker_card(card: dict[str, str]) -> str:
    return f"""
    <div class="node {html.escape(card["state"])}">
      <b>{html.escape(card["name"])}</b>
      <span>{html.escape(card["state"])} · {html.escape(card["detail"])}</span>
    </div>
    """


def status_redirect(message: str, message_type: str = "info") -> str:
    return f"/?message={quote(message)}&type={quote(message_type)}"


class AppHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path.startswith("/outputs/"):
            task_id = path.removeprefix("/outputs/")
            self.handle_download_output(task_id)
            return
        if path != "/":
            self.redirect("/")
            return
        query = parse_qs(urlparse(self.path).query)
        message = query.get("message", [""])[0]
        message_type = query.get("type", ["info"])[0]
        self.respond_html(render_page(message, message_type))

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        if path == "/tasks":
            self.handle_create_task()
            return
        if path.startswith("/tasks/") and path.endswith("/cancel"):
            task_id = path.removeprefix("/tasks/").removesuffix("/cancel")
            ok = cancel_task(task_id)
            if ok:
                self.redirect(status_redirect("已取消 queued 任務", "success"))
            else:
                self.redirect(status_redirect("只有 queued 任務可以取消", "error"))
            return
        self.redirect("/")

    def handle_create_task(self) -> None:
        content_type = self.headers.get("Content-Type", "")
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length)
        if "multipart/form-data" not in content_type:
            self.redirect(status_redirect("表單格式錯誤", "error"))
            return

        fields, files = parse_multipart(body, content_type)
        task_type = fields.get("task_type", "")
        uploads = files.get("file", [])
        if task_type not in TASK_TYPES or not uploads:
            self.redirect(status_redirect("請選擇任務類型並上傳檔案", "error"))
            return

        saved_uploads = []
        for original_filename, payload in uploads:
            suffix = Path(original_filename).suffix.lower()
            if suffix not in ALLOWED_EXTENSIONS:
                self.redirect(status_redirect(f"{original_filename} 不是 PDF 或 TXT 檔", "error"))
                return
            if not payload:
                self.redirect(status_redirect(f"{original_filename} 是空檔案", "error"))
                return

            stored_filename = safe_filename(original_filename)
            (UPLOAD_DIR / stored_filename).write_bytes(payload)
            saved_uploads.append((original_filename, stored_filename))

        created_task_ids = []
        if task_type == "merge" and len(saved_uploads) > 1:
            original_names = ", ".join(item[0] for item in saved_uploads)
            stored_names = "\n".join(item[1] for item in saved_uploads)
            input_paths = "\n".join(str(UPLOAD_DIR / item[1]) for item in saved_uploads)
            created_task_ids.append(
                create_task(
                    f"merge: {original_names}",
                    stored_names,
                    task_type,
                    input_paths,
                )
            )
        else:
            for original_filename, stored_filename in saved_uploads:
                created_task_ids.append(create_task(original_filename, stored_filename, task_type))

        if len(created_task_ids) == 1:
            message = f"任務 {created_task_ids[0]} 已建立為 queued"
        else:
            message = f"已建立 {len(created_task_ids)} 筆 queued 任務"
        self.redirect(status_redirect(message, "success"))

    def handle_download_output(self, task_id: str) -> None:
        with connect_db() as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute(
                "SELECT output_path FROM tasks WHERE id = ? AND status = 'done'",
                (task_id,),
            ).fetchone()
        if not row or not row["output_path"]:
            self.respond_html(render_page("找不到可下載的結果檔", "error"), HTTPStatus.NOT_FOUND)
            return

        path = Path(row["output_path"]).resolve()
        try:
            path.relative_to(OUTPUT_DIR.resolve())
        except ValueError:
            self.respond_html(render_page("輸出檔路徑不合法", "error"), HTTPStatus.FORBIDDEN)
            return
        if not path.exists() or not path.is_file():
            self.respond_html(render_page("結果檔不存在", "error"), HTTPStatus.NOT_FOUND)
            return

        content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        data = path.read_bytes()
        safe_download_name = f"{task_id}-result{path.suffix}"
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Content-Disposition", f'attachment; filename="{safe_download_name}"')
        self.end_headers()
        self.wfile.write(data)

    def respond_html(self, body: bytes, status: HTTPStatus = HTTPStatus.OK) -> None:
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def redirect(self, location: str) -> None:
        self.send_response(HTTPStatus.SEE_OTHER)
        self.send_header("Location", location)
        self.end_headers()

    def log_message(self, format: str, *args: object) -> None:
        timestamp = now_text()
        print(f"[{timestamp}] {self.address_string()} {format % args}")


def main() -> None:
    ensure_storage()
    server = ThreadingHTTPServer((HOST, PORT), AppHandler)
    print(f"智慧文件處理雲平台第二週原型：http://{HOST}:{PORT}")
    print("按 Ctrl+C 停止伺服器")
    server.serve_forever()


if __name__ == "__main__":
    main()
