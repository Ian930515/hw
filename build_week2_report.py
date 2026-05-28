from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / ".python-packages"))

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    ListFlowable,
    ListItem,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "B1144236_第二週_架構與優缺點比較報告.pdf"
FONT = "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"


def register_fonts() -> None:
    pdfmetrics.registerFont(TTFont("CJK", FONT))


def p(text: str, style: ParagraphStyle) -> Paragraph:
    return Paragraph(text, style)


def bullet(items: list[str], styles: dict[str, ParagraphStyle]) -> ListFlowable:
    return ListFlowable(
        [ListItem(p(item, styles["body"]), leftIndent=10) for item in items],
        bulletType="bullet",
        start="circle",
        leftIndent=16,
        bulletFontName="CJK",
        bulletFontSize=8,
    )


def make_table(data: list[list[str]], widths: list[float], styles: dict[str, ParagraphStyle]) -> Table:
    converted = []
    for i, row in enumerate(data):
        row_style = styles["table_header"] if i == 0 else styles["table"]
        converted.append([p(cell, row_style) for cell in row])
    table = Table(converted, colWidths=widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), "CJK"),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2F4F5F")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#CAD3DA")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F6F8FA")]),
            ]
        )
    )
    return table


def styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "TitleCJK",
            parent=base["Title"],
            fontName="CJK",
            fontSize=24,
            leading=32,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#263846"),
            spaceAfter=14,
        ),
        "subtitle": ParagraphStyle(
            "SubtitleCJK",
            parent=base["Normal"],
            fontName="CJK",
            fontSize=13,
            leading=20,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#496170"),
            spaceAfter=16,
        ),
        "h1": ParagraphStyle(
            "H1CJK",
            parent=base["Heading1"],
            fontName="CJK",
            fontSize=17,
            leading=24,
            textColor=colors.HexColor("#1F4E5F"),
            spaceBefore=4,
            spaceAfter=10,
        ),
        "h2": ParagraphStyle(
            "H2CJK",
            parent=base["Heading2"],
            fontName="CJK",
            fontSize=13,
            leading=20,
            textColor=colors.HexColor("#2D3A44"),
            spaceBefore=8,
            spaceAfter=6,
        ),
        "body": ParagraphStyle(
            "BodyCJK",
            parent=base["BodyText"],
            fontName="CJK",
            fontSize=10.5,
            leading=17,
            alignment=TA_LEFT,
            textColor=colors.HexColor("#20262D"),
            spaceAfter=6,
        ),
        "body_center": ParagraphStyle(
            "BodyCenterCJK",
            parent=base["BodyText"],
            fontName="CJK",
            fontSize=10.5,
            leading=17,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#20262D"),
            spaceAfter=6,
        ),
        "note": ParagraphStyle(
            "NoteCJK",
            parent=base["BodyText"],
            fontName="CJK",
            fontSize=10,
            leading=16,
            leftIndent=10,
            rightIndent=10,
            textColor=colors.HexColor("#30424C"),
            spaceBefore=4,
            spaceAfter=8,
        ),
        "table": ParagraphStyle(
            "TableCJK",
            parent=base["BodyText"],
            fontName="CJK",
            fontSize=8.7,
            leading=12,
            alignment=TA_LEFT,
            textColor=colors.HexColor("#20262D"),
        ),
        "table_header": ParagraphStyle(
            "TableHeaderCJK",
            parent=base["BodyText"],
            fontName="CJK",
            fontSize=8.8,
            leading=12,
            alignment=TA_CENTER,
            textColor=colors.white,
        ),
        "small": ParagraphStyle(
            "SmallCJK",
            parent=base["BodyText"],
            fontName="CJK",
            fontSize=8.3,
            leading=12,
            textColor=colors.HexColor("#5A6872"),
            spaceAfter=4,
        ),
    }


def footer(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFont("CJK", 8)
    canvas.setFillColor(colors.HexColor("#6C7780"))
    canvas.drawString(1.6 * cm, 1.05 * cm, "智慧文件處理雲平台｜第二週架構與系統優缺點比較")
    canvas.drawRightString(A4[0] - 1.6 * cm, 1.05 * cm, f"第 {doc.page} 頁")
    canvas.restoreState()


def build() -> None:
    register_fonts()
    s = styles()
    doc = BaseDocTemplate(
        str(OUT),
        pagesize=A4,
        leftMargin=1.65 * cm,
        rightMargin=1.65 * cm,
        topMargin=1.55 * cm,
        bottomMargin=1.55 * cm,
        title="智慧文件處理雲平台第二週報告",
        author="B1144236 黃晨恩",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin + 0.25 * cm, doc.width, doc.height - 0.45 * cm, id="normal")
    doc.addPageTemplates([PageTemplate(id="main", frames=[frame], onPage=footer)])

    story = []

    story += [
        Spacer(1, 1.3 * cm),
        p("智慧文件處理雲平台", s["title"]),
        p("第二週報告：本組架構、系統優缺點與市面系統比較", s["subtitle"]),
        Spacer(1, 0.6 * cm),
        p("組員：B1144236 黃晨恩", s["body_center"]),
        p("日期：2026/05/21", s["body_center"]),
        Spacer(1, 1.0 * cm),
        p("報告摘要", s["h1"]),
        p(
            "本報告說明本組專題「智慧文件處理雲平台」的系統架構、主要元件、資料流、任務狀態設計、優點與限制，並和市面上常見的批次處理或任務佇列系統進行比較。"
            "本組系統的核心不是單純做文件工具，而是把文件處理包裝成可排隊、可分派、可監控的雲端工作服務。使用者由 Web 介面上傳 PDF 或 TXT，任務進入佇列後，由多個 worker 計算節點處理，管理者可從 dashboard 追蹤任務狀態與節點負載。",
            s["body"],
        ),
        p(
            "本組選擇文件批次處理作為應用場景，是因為它能清楚展示雲端系統課程要求的重點：Web 服務、任務佇列、三個計算節點、執行狀態、資源監控與尚未執行任務的取消機制。",
            s["body"],
        ),
        Spacer(1, 0.5 * cm),
        make_table(
            [
                ["項目", "本組設計"],
                ["服務類型", "文件批次處理與任務排程雲平台"],
                ["核心架構", "Web 管理端、任務佇列、三個 worker、資料庫、檔案儲存、監控 dashboard"],
                ["主要功能", "上傳文件、建立任務、排隊、分派、處理、查詢狀態、取消 queued 任務"],
                ["比較對象", "AWS Batch、Google Cloud Batch、Azure Batch、Celery"],
            ],
            [3.2 * cm, 12.0 * cm],
            s,
        ),
        PageBreak(),
    ]

    story += [
        p("一、本組系統架構說明", s["h1"]),
        p(
            "本組系統採用分層式架構，將使用者介面、任務管理、背景執行、資料保存與監控功能分開。這樣設計的目的，是避免 Web 伺服器直接處理耗時工作，讓系統在多個任務同時進來時仍能保持回應速度。",
            s["body"],
        ),
        p("1. 架構元件", s["h2"]),
        make_table(
            [
                ["元件", "職責", "設計目的"],
                ["使用者 / 管理員", "透過瀏覽器上傳文件、建立任務、查詢狀態。", "提供可操作的服務入口。"],
                ["Web Server", "接收上傳、驗證檔案、建立任務紀錄、顯示 dashboard。", "讓前端操作和背景處理解耦。"],
                ["Task Queue", "保存尚未執行的任務，讓 worker 依序取出。", "避免大量工作阻塞 Web 請求。"],
                ["Worker-1 / 2 / 3", "負責實際執行文字抽取、頁數統計、拆分、合併、壓縮。", "模擬多個計算節點分工。"],
                ["Database", "記錄任務 ID、狀態、worker 名稱、時間與錯誤訊息。", "支援任務追蹤與狀態查詢。"],
                ["Storage", "保存原始上傳檔與處理後輸出檔。", "讓任務輸入與結果可被管理。"],
                ["Monitor", "顯示任務數量、節點狀態、CPU 與記憶體。", "讓管理者掌握系統負載。"],
            ],
            [3.0 * cm, 6.4 * cm, 5.8 * cm],
            s,
        ),
        Spacer(1, 0.25 * cm),
        p("2. 系統資料流", s["h2"]),
        p(
            "資料流可簡化為：使用者上傳文件 → Web Server 儲存檔案並建立任務 → 任務狀態為 queued → queue 保存等待工作 → worker 取出任務後狀態變 running → 處理完成後變 done，若失敗則變 failed → dashboard 顯示任務與節點資訊。",
            s["body"],
        ),
        make_table(
            [
                ["步驟", "動作", "狀態變化"],
                ["1", "使用者上傳 PDF/TXT 並選擇處理類型。", "尚未建立"],
                ["2", "Web Server 將檔案存入 uploads，並在資料庫建立任務。", "queued"],
                ["3", "worker 從 queue 取出任務並開始處理。", "running"],
                ["4", "任務成功產生結果檔或摘要。", "done"],
                ["5", "任務發生錯誤或使用者取消未執行任務。", "failed / canceled"],
            ],
            [1.4 * cm, 9.0 * cm, 4.8 * cm],
            s,
        ),
        PageBreak(),
    ]

    story += [
        p("二、任務狀態與資料表設計", s["h1"]),
        p(
            "任務狀態設計是本系統的核心，因為雲端背景工作通常不會在使用者送出後立刻完成，而是需要被追蹤、排隊、分派與回報結果。本組系統使用狀態欄位表示任務生命週期，讓 dashboard 可以清楚呈現目前有多少工作在等待、執行、完成或失敗。",
            s["body"],
        ),
        p("1. 任務狀態", s["h2"]),
        make_table(
            [
                ["狀態", "意義", "畫面呈現"],
                ["queued", "任務已建立，等待 worker 取走。", "可顯示取消按鈕。"],
                ["running", "任務已被某一個 worker 取走並正在執行。", "顯示 worker 名稱與開始時間。"],
                ["done", "任務成功完成，結果已產生。", "提供處理摘要或輸出檔。"],
                ["failed", "任務執行失敗，需記錄錯誤原因。", "顯示錯誤訊息方便除錯。"],
                ["canceled", "使用者取消尚未開始的任務。", "保留紀錄但不再執行。"],
            ],
            [2.5 * cm, 7.0 * cm, 5.7 * cm],
            s,
        ),
        p("2. 資料表欄位", s["h2"]),
        make_table(
            [
                ["欄位", "說明"],
                ["task_id", "任務唯一編號，用於查詢與追蹤。"],
                ["filename / input_path", "原始檔名與實際儲存位置。"],
                ["task_type", "處理類型，例如 extract_text、count_pages、split、merge、compress。"],
                ["status", "任務目前狀態，包含 queued、running、done、failed、canceled。"],
                ["worker_name", "目前或最後執行任務的節點名稱。"],
                ["created_at / started_at / finished_at", "記錄任務建立、開始與完成時間。"],
                ["output_path / error_message", "記錄輸出檔案位置或失敗原因。"],
            ],
            [4.2 * cm, 11.0 * cm],
            s,
        ),
        p(
            "這樣的資料表設計讓系統可以先完成任務建立與列表，後續接上 queue 和三個 worker 時，也不必重新設計資料結構。",
            s["body"],
        ),
        PageBreak(),
    ]

    story += [
        p("三、本組實作方式與目前雛形", s["h1"]),
        p(
            "除了架構規劃外，本組目前也先完成一個可運作的 Web 雛形，用來驗證任務建立流程是否可行。此雛形的重點不是先完成所有文件處理演算法，而是先確認使用者可以上傳檔案、系統可以建立任務、資料庫可以保存狀態，並且管理介面可以查詢任務列表。",
            s["body"],
        ),
        p("1. 目前實作內容", s["h2"]),
        make_table(
            [
                ["實作項目", "目前做法", "對應架構"],
                ["Web 管理介面", "使用 Python 標準函式庫建立簡易 Web Server，提供上傳表單與任務列表頁面。", "Web Server / Dashboard"],
                ["檔案上傳", "接受 PDF 與 TXT，上傳後存入 uploads 資料夾，檔名加入隨機碼避免重複。", "Storage"],
                ["任務建立", "使用者選擇處理類型後，系統建立 task_id，並將任務狀態設為 queued。", "Task Manager"],
                ["任務資料庫", "使用 SQLite 建立 tasks 資料表，保存檔名、任務類型、狀態、時間與路徑。", "Database"],
                ["任務列表", "管理頁面可顯示 Task ID、檔名、任務類型、狀態與建立時間。", "Dashboard"],
                ["取消任務", "尚未執行的 queued 任務可取消，狀態改為 canceled。", "Task Control"],
            ],
            [3.2 * cm, 7.4 * cm, 4.6 * cm],
            s,
        ),
        p("2. 程式與資料夾設計", s["h2"]),
        make_table(
            [
                ["項目", "用途"],
                ["app.py", "主程式，包含 Web 路由、上傳處理、SQLite 操作、HTML 頁面渲染。"],
                ["data/tasks.db", "SQLite 任務資料庫，保存所有任務狀態與相關欄位。"],
                ["uploads/", "保存使用者上傳的 PDF / TXT 原始檔。"],
                ["README.md", "記錄執行方式與目前完成的功能。"],
            ],
            [4.0 * cm, 11.2 * cm],
            s,
        ),
        p("3. 目前實作流程", s["h2"]),
        make_table(
            [
                ["步驟", "實作行為", "結果"],
                ["1", "使用者從 Web 頁面選擇 PDF 或 TXT，並選擇任務類型。", "前端送出 multipart 表單。"],
                ["2", "Web Server 檢查副檔名與檔案內容，將檔案存入 uploads。", "系統保存原始檔案。"],
                ["3", "系統產生 task_id，並新增一筆 SQLite 任務紀錄。", "任務狀態為 queued。"],
                ["4", "dashboard 重新讀取資料庫並顯示任務列表與統計數字。", "管理者可看到任務狀態。"],
                ["5", "若任務尚未開始，使用者可按取消。", "任務狀態改為 canceled。"],
            ],
            [1.4 * cm, 9.0 * cm, 4.8 * cm],
            s,
        ),
        p(
            "目前雛形已能驗證任務管理的基本可行性。下一步不是重做架構，而是在既有資料表與狀態流程上加入真正的 queue 與 worker，使 queued 任務能被三個計算節點取走並進入 running。",
            s["body"],
        ),
        PageBreak(),
    ]

    story += [
        p("四、本組系統的優點", s["h1"]),
        p(
            "本組系統的最大優點，是能用相對清楚且可控的方式呈現雲端系統的核心概念。相較於直接實作大型 AI 服務，本專題更重視任務排程、節點分工、狀態追蹤與管理介面，因此完成度與展示性較高。",
            s["body"],
        ),
        bullet(
            [
                "<b>架構清楚：</b>Web、queue、worker、database、storage 分工明確，容易解釋與維護。",
                "<b>可水平擴充：</b>若任務量增加，可以增加 worker 數量來提升處理能力。",
                "<b>使用者體驗較好：</b>耗時工作不會卡住 Web 頁面，使用者可先看到 queued 狀態。",
                "<b>狀態可追蹤：</b>每個任務都有 task_id、status、worker_name 與時間紀錄。",
                "<b>展示效果直接：</b>老師可以看到任務從 queued 到 running、done 的變化。",
                "<b>範圍可控：</b>文件處理功能可以從頁數統計與文字抽取開始，再逐步加入拆分、合併與壓縮。",
            ],
            s,
        ),
        p("五、本組系統的缺點與風險", s["h1"]),
        p(
            "本組系統目前定位為課程專題原型，因此和真正商用雲服務相比仍有明顯限制。這些限制不是題目失敗，而是後續可以改善的方向。",
            s["body"],
        ),
        make_table(
            [
                ["限制 / 風險", "影響", "改善方式"],
                ["目前屬於本機或 Docker Compose 模擬", "不像真正雲端服務可自動調整大量機器。", "後續可改成雲端 VM 或 Kubernetes。"],
                ["SQLite 不適合大量併發", "多 worker 同時寫入時可能遇到效能限制。", "正式版可改 PostgreSQL。"],
                ["文件處理功能較基礎", "無法處理複雜 OCR、掃描影像或 AI 摘要。", "先完成基本處理，再加入 OCR 或 AI。"],
                ["監控功能初期較簡單", "只能看到基本 CPU / 記憶體與狀態。", "可加入 Prometheus / Grafana。"],
                ["缺少帳號權限與安全控管", "多使用者環境下可能有檔案權限問題。", "加入登入、角色權限與檔案隔離。"],
                ["尚未有完整故障自癒", "worker 當機時需要人工重啟或重派。", "加入 heartbeat 與 retry 機制。"],
            ],
            [4.0 * cm, 5.4 * cm, 5.8 * cm],
            s,
        ),
        PageBreak(),
    ]

    story += [
        p("六、市面系統比較", s["h1"]),
        p(
            "市面上已有許多成熟的批次運算與任務佇列系統。本組系統不打算取代這些商用服務，而是以課程專題規模實作其核心概念：任務排隊、節點分派、狀態更新與監控。",
            s["body"],
        ),
        make_table(
            [
                ["系統", "主要特色", "優點", "限制 / 與本組差異"],
                ["AWS Batch", "由 AWS 提供的託管批次運算服務，可排程並執行容器化批次工作。", "可結合 ECS、EKS、Fargate、Spot / On-Demand，適合大規模批次任務。", "雲端設定與權限較複雜，課程 demo 成本與學習門檻較高。"],
                ["Google Cloud Batch", "託管式服務，可排程、排隊並在 Google Cloud 資源上執行批次工作。", "可自動配置雲端運算資源，和 Google Cloud 生態整合。", "需雲端帳號與 IAM 設定；對小型課程專題較重。"],
                ["Azure Batch", "以 pool、node、job、task 管理大規模平行或高效能工作。", "適合 Windows / Linux 節點與大量平行工作，企業整合度高。", "管理 pool、節點與網路設定較複雜。"],
                ["Celery", "開源分散式任務佇列，常搭配 Redis 或 RabbitMQ。", "適合 Python Web 專案背景工作，彈性高、成本低。", "需要自己部署 broker、worker、監控與錯誤處理。"],
                ["本組系統", "以文件處理為情境，實作 Web、queue、三個 worker、狀態資料庫與 dashboard。", "符合課程要求、可本機展示、架構容易說明、功能邊界可控。", "不具商用雲服務的自動擴展、高可用與完整資安能力。"],
            ],
            [2.35 * cm, 4.05 * cm, 4.2 * cm, 4.6 * cm],
            s,
        ),
        Spacer(1, 0.25 * cm),
        p("比較重點", s["h2"]),
        bullet(
            [
                "AWS Batch、Google Cloud Batch、Azure Batch 偏向正式雲端批次運算平台，適合大規模工作，但設定與成本較高。",
                "Celery 偏向開發者自行部署的任務佇列工具，彈性高，但維運責任也在開發者身上。",
                "本組系統偏向教學型雲平台原型，目標是完整展示任務生命週期與三節點分工，而不是追求商用規模。",
            ],
            s,
        ),
        PageBreak(),
    ]

    story += [
        p("七、本組架構與市面系統的差異分析", s["h1"]),
        p("1. 和商用雲端批次服務相比", s["h2"]),
        p(
            "AWS Batch、Google Cloud Batch 與 Azure Batch 的強項，是由雲端平台負責資源配置、擴展、排程與基礎設施管理。它們適合企業大量批次工作，例如科學運算、資料處理、模擬與大規模容器工作。本組系統則採用較小型的架構，重點是將這些概念轉化成可以在課堂中展示的版本。",
            s["body"],
        ),
        p(
            "因此，本組系統的優勢不是規模，而是可理解性。老師可以清楚看到任務如何建立、如何排隊、由哪個 worker 執行、狀態如何改變。若直接使用商用雲服務，雖然功能強大，但許多底層細節會被雲平台隱藏，不利於展示本組自己的架構設計。",
            s["body"],
        ),
        p("2. 和 Celery 這類開源任務佇列相比", s["h2"]),
        p(
            "Celery 是成熟的分散式任務佇列工具，適合 Python 專案處理背景工作。本組後續若要提升穩定性，可以採用 Celery + Redis 作為任務佇列核心。不過，若直接只展示 Celery，報告可能會變成介紹套件，而不是介紹本組系統。因此本組會把 Celery 或 Redis 視為底層工具，外層仍保留自己的 Web 管理介面、任務資料表與 dashboard。",
            s["body"],
        ),
        p("3. 本組選擇自製原型的原因", s["h2"]),
        bullet(
            [
                "可完整對應老師要求：三個計算節點、Web 版工作管理員、任務狀態、CPU / 記憶體監控、尚未執行任務刪除。",
                "可控制開發範圍，避免陷入雲端帳號、費用、權限與大型部署問題。",
                "可分階段擴充：先完成架構與任務資料模型，再加入 queue、worker、文件處理與監控。",
            ],
            s,
        ),
        PageBreak(),
    ]

    story += [
        p("八、後續改進方向與結論", s["h1"]),
        p("1. 後續改進方向", s["h2"]),
        make_table(
            [
                ["改進項目", "改進內容", "預期效果"],
                ["任務佇列", "加入 Redis queue，讓任務不由 Web Server 直接處理。", "任務可從 queued 進入 running，系統回應速度更穩定。"],
                ["計算節點", "加入 worker-1 / worker-2 / worker-3，讓不同節點分工處理任務。", "符合多節點運算架構，也能展示工作分派。"],
                ["文件處理", "加入 PDF / TXT 處理功能，例如文字抽取、頁數統計、拆分、合併、壓縮。", "任務完成後可產生實際結果，而不只是狀態變化。"],
                ["監控管理", "加入 CPU / Memory 監控、節點 heartbeat、queued 任務取消。", "dashboard 更接近工作管理員，可掌握節點健康狀態。"],
                ["穩定性", "加入錯誤處理、retry、failed 訊息與測試資料。", "提升展示時的穩定度與系統完整性。"],
            ],
            [2.2 * cm, 7.2 * cm, 5.8 * cm],
            s,
        ),
        p("2. 結論", s["h2"]),
        p(
            "本組「智慧文件處理雲平台」以文件批次處理為情境，設計出一套包含 Web 管理端、任務佇列、三個 worker、資料庫、檔案儲存與監控 dashboard 的雲端服務原型。和 AWS Batch、Google Cloud Batch、Azure Batch 等商用系統相比，本組系統規模較小，但更適合課堂展示與逐步實作；和 Celery 相比，本組系統不只是一個任務佇列，而是包含管理介面與文件處理情境的完整專題。",
            s["body"],
        ),
        p(
            "本系統的優點是架構清楚、可擴充、任務狀態可追蹤、展示流程明確；缺點是目前仍屬原型，尚未具備商用雲平台的高可用、自動擴展、完整資安與進階監控。後續會依照進度加入 queue、三個 worker、文件處理與資源監控，讓系統符合題目要求並能完整 demo。",
            s["body"],
        ),
        Spacer(1, 0.25 * cm),
        p("參考資料", s["h1"]),
        p("1. AWS Batch User Guide: https://docs.aws.amazon.com/batch/latest/userguide/what-is-batch.html", s["small"]),
        p("2. Google Cloud Batch documentation: https://docs.cloud.google.com/batch/docs", s["small"]),
        p("3. Azure Batch documentation: https://learn.microsoft.com/azure/batch/", s["small"]),
        p("4. Celery documentation: https://docs.celeryq.dev/", s["small"]),
    ]

    doc.build(story)
    print(OUT)


if __name__ == "__main__":
    build()
