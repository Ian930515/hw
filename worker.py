from __future__ import annotations

import argparse
import re
import sqlite3
import sys
import time
import zipfile
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
LOCAL_PACKAGES = BASE_DIR / ".python-packages"
if LOCAL_PACKAGES.exists():
    sys.path.insert(0, str(LOCAL_PACKAGES))

DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "outputs"
DB_PATH = DATA_DIR / "tasks.db"
WORKERS = {"worker-1", "worker-2", "worker-3"}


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


def claim_task(worker_name: str) -> sqlite3.Row | None:
    with connect_db(timeout=8) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("BEGIN IMMEDIATE")
        task = conn.execute(
            """
            SELECT *
            FROM tasks
            WHERE status = 'queued'
            ORDER BY created_at ASC
            LIMIT 1
            """
        ).fetchone()
        if not task:
            conn.rollback()
            return None
        conn.execute(
            """
            UPDATE tasks
            SET status = 'running',
                worker_name = ?,
                started_at = ?,
                error_message = NULL,
                result_summary = NULL
            WHERE id = ? AND status = 'queued'
            """,
            (worker_name, now_text(), task["id"]),
        )
        conn.commit()
        return task


def finish_task(task_id: str, output_path: Path | None, summary: str) -> None:
    with connect_db() as conn:
        conn.execute(
            """
            UPDATE tasks
            SET status = 'done',
                output_path = ?,
                finished_at = ?,
                result_summary = ?,
                error_message = NULL
            WHERE id = ?
            """,
            (str(output_path) if output_path else None, now_text(), summary, task_id),
        )


def fail_task(task_id: str, message: str) -> None:
    with connect_db() as conn:
        conn.execute(
            """
            UPDATE tasks
            SET status = 'failed',
                finished_at = ?,
                error_message = ?,
                result_summary = NULL
            WHERE id = ?
            """,
            (now_text(), message, task_id),
        )


def output_file(task: sqlite3.Row, suffix: str) -> Path:
    safe_name = Path(task["original_filename"].replace("merge: ", "merged")).stem
    safe_name = safe_name.replace(" ", "_").replace(",", "_") or "output"
    return OUTPUT_DIR / f"{task['id']}-{safe_name}{suffix}"


def input_paths(task: sqlite3.Row) -> list[Path]:
    return [Path(item) for item in str(task["input_path"]).splitlines() if item.strip()]


def count_pdf_pages(path: Path) -> int:
    try:
        import fitz

        with fitz.open(path) as doc:
            return len(doc)
    except ModuleNotFoundError:
        pass
    data = path.read_bytes()
    pages = len(re.findall(rb"/Type\s*/Page\b", data))
    return max(pages, 1)


def extract_pdf_text(path: Path) -> str:
    try:
        import fitz

        chunks = []
        with fitz.open(path) as doc:
            for index, page in enumerate(doc, 1):
                text = page.get_text("text").strip()
                chunks.append(f"--- page {index} ---\n{text}")
        return "\n\n".join(chunks).strip() or "PDF 未抽取到可讀文字。"
    except ModuleNotFoundError:
        pass

    try:
        from pypdf import PdfReader
    except ModuleNotFoundError:
        pages = count_pdf_pages(path)
        return (
            f"目前環境未安裝 PyMuPDF / pypdf，因此先完成 PDF 基本讀取。"
            f"此 PDF 約 {pages} 頁；若要完整文字抽取，請安裝 PyMuPDF 或 pypdf 後再執行。"
        )
    reader = PdfReader(str(path))
    chunks = []
    for index, page in enumerate(reader.pages, 1):
        text = page.extract_text() or ""
        chunks.append(f"--- page {index} ---\n{text}")
    return "\n\n".join(chunks).strip() or "PDF 未抽取到可讀文字。"


def split_pdf_pages(input_path: Path, output_path: Path) -> int:
    try:
        import fitz
    except ModuleNotFoundError as exc:
        raise RuntimeError("PDF 拆分需要 PyMuPDF") from exc

    with fitz.open(input_path) as source:
        page_count = len(source)
        if page_count == 0:
            raise ValueError("PDF 沒有可拆分的頁面")
        with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for page_index in range(page_count):
                part = fitz.open()
                try:
                    part.insert_pdf(source, from_page=page_index, to_page=page_index)
                    pdf_bytes = part.tobytes()
                finally:
                    part.close()
                zf.writestr(f"page-{page_index + 1:03d}.pdf", pdf_bytes)
    return page_count


def process_task(task: sqlite3.Row) -> tuple[Path | None, str]:
    paths = input_paths(task)
    input_path = paths[0] if paths else Path(task["input_path"])
    if not input_path.exists():
        raise FileNotFoundError(f"找不到輸入檔案：{input_path}")

    task_type = task["task_type"]
    suffix = input_path.suffix.lower()

    if task_type == "count_pages":
        out = output_file(task, "-page-count.txt")
        if suffix == ".pdf":
            pages = count_pdf_pages(input_path)
            summary = f"PDF 頁數：約 {pages} 頁"
        elif suffix == ".txt":
            text = input_path.read_text(encoding="utf-8", errors="replace")
            lines = len(text.splitlines())
            words = len(text.split())
            chars = len(text)
            summary = f"TXT 統計：{lines} 行、{words} 個詞、{chars} 字元"
        else:
            raise ValueError("不支援的檔案格式")
        out.write_text(summary + "\n", encoding="utf-8")
        return out, summary

    if task_type == "extract_text":
        out = output_file(task, "-text.txt")
        if suffix == ".txt":
            text = input_path.read_text(encoding="utf-8", errors="replace")
            summary = f"已抽取 TXT 文字，{len(text)} 字元"
        elif suffix == ".pdf":
            text = extract_pdf_text(input_path)
            summary = f"已產生 PDF 文字抽取結果，{len(text)} 字元"
        else:
            raise ValueError("不支援的檔案格式")
        out.write_text(text + "\n", encoding="utf-8")
        return out, summary

    if task_type == "split":
        out = output_file(task, "-split.zip")
        if suffix == ".txt":
            text = input_path.read_text(encoding="utf-8", errors="replace")
            lines = text.splitlines()
            mid = max(1, len(lines) // 2)
            with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.writestr("part-1.txt", "\n".join(lines[:mid]) + "\n")
                zf.writestr("part-2.txt", "\n".join(lines[mid:]) + "\n")
            return out, "TXT 已拆成 2 份並打包成 ZIP"
        if suffix == ".pdf":
            pages = split_pdf_pages(input_path, out)
            return out, f"PDF 已拆成 {pages} 頁並打包成 ZIP"
        raise ValueError("split 支援 TXT 或 PDF")

    if task_type == "merge":
        missing = [str(path) for path in paths if not path.exists()]
        if missing:
            raise FileNotFoundError(f"找不到合併輸入檔案：{', '.join(missing)}")
        if len(paths) < 2:
            raise ValueError("檔案合併至少需要一次選擇 2 個檔案")

        suffixes = {path.suffix.lower() for path in paths}
        if suffixes == {".pdf"}:
            try:
                import fitz
            except ModuleNotFoundError as exc:
                raise RuntimeError("PDF 合併需要 PyMuPDF") from exc
            out = output_file(task, "-merged.pdf")
            merged = fitz.open()
            try:
                for path in paths:
                    with fitz.open(path) as src:
                        merged.insert_pdf(src)
                merged.save(out)
            finally:
                merged.close()
            return out, f"已合併 {len(paths)} 個 PDF"

        if suffixes == {".txt"}:
            out = output_file(task, "-merged.txt")
            chunks = []
            for path in paths:
                chunks.append(f"===== {path.name} =====\n")
                chunks.append(path.read_text(encoding="utf-8", errors="replace").strip())
                chunks.append("\n\n")
            out.write_text("".join(chunks), encoding="utf-8")
            return out, f"已合併 {len(paths)} 個 TXT"

        out = output_file(task, "-merged-files.zip")
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
            for path in paths:
                zf.write(path, arcname=path.name)
        return out, f"檔案格式不同，已將 {len(paths)} 個檔案打包成 ZIP"

    if task_type == "compress":
        out = output_file(task, "-compressed.zip")
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(input_path, arcname=task["original_filename"])
        return out, "檔案已壓縮成 ZIP"

    raise ValueError(f"未知任務類型：{task_type}")


def run_once(worker_name: str) -> bool:
    task = claim_task(worker_name)
    if not task:
        return False
    print(f"[{now_text()}] {worker_name} 開始處理 {task['id']} ({task['task_type']})")
    try:
        time.sleep(1.2)
        output_path, summary = process_task(task)
    except Exception as exc:
        fail_task(task["id"], str(exc))
        print(f"[{now_text()}] {worker_name} 失敗 {task['id']}: {exc}")
        return True
    finish_task(task["id"], output_path, summary)
    print(f"[{now_text()}] {worker_name} 完成 {task['id']}: {summary}")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="智慧文件處理雲平台 worker")
    parser.add_argument("worker_name", choices=sorted(WORKERS))
    parser.add_argument("--once", action="store_true", help="只處理一筆任務後結束")
    parser.add_argument("--interval", type=float, default=2.0, help="沒有任務時的輪詢秒數")
    args = parser.parse_args()

    ensure_storage()
    print(f"[{now_text()}] {args.worker_name} 已啟動")
    while True:
        did_work = run_once(args.worker_name)
        if args.once:
            break
        if not did_work:
            time.sleep(args.interval)


if __name__ == "__main__":
    main()
