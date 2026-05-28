const pptxgen = require("pptxgenjs");
const path = require("path");
const fs = require("fs");

const ROOT = "/Users/huangchenen/Documents/New project";
const OUT = path.join(ROOT, "B1144236_智慧文件處理雲平台_demo簡報.pptx");
const DASHBOARD = path.join(ROOT, "ppt-dashboard-current.png");

const pptx = new pptxgen();
pptx.layout = "LAYOUT_WIDE";
pptx.author = "B1144236 黃晨恩";
pptx.subject = "智慧文件處理雲平台 Demo 簡報";
pptx.title = "智慧文件處理雲平台";
pptx.company = "Course Project";
pptx.lang = "zh-TW";
pptx.theme = {
  headFontFace: "PingFang TC",
  bodyFontFace: "PingFang TC",
  lang: "zh-TW",
};
pptx.defineLayout({ name: "WIDE", width: 13.333, height: 7.5 });

const C = {
  navy: "263746",
  ink: "1F2937",
  muted: "64748B",
  line: "D6DEE8",
  bg: "F6F8FB",
  card: "FFFFFF",
  teal: "1F6F83",
  teal2: "2A8CA2",
  green: "2E7D5B",
  orange: "C56A2D",
  red: "B33A3A",
  blue: "315A93",
};

function addTitle(slide, title, subtitle) {
  slide.addShape(pptx.ShapeType.rect, { x: 0, y: 0, w: 13.333, h: 0.16, fill: { color: C.teal } });
  slide.addText(title, {
    x: 0.62, y: 0.36, w: 9.7, h: 0.48,
    fontFace: "PingFang TC", fontSize: 24, bold: true, color: C.ink,
    margin: 0,
  });
  if (subtitle) {
    slide.addText(subtitle, {
      x: 0.64, y: 0.88, w: 10.7, h: 0.28,
      fontFace: "PingFang TC", fontSize: 9.5, color: C.muted,
      margin: 0,
    });
  }
}

function addFooter(slide, page) {
  slide.addText("智慧文件處理雲平台｜B1144236 黃晨恩", {
    x: 0.62, y: 7.08, w: 5.8, h: 0.18, fontSize: 7.2, color: "7A8794", margin: 0,
  });
  slide.addText(String(page).padStart(2, "0"), {
    x: 12.25, y: 7.08, w: 0.42, h: 0.18, fontSize: 7.2, color: "7A8794", margin: 0,
    align: "right",
  });
}

function card(slide, x, y, w, h, opts = {}) {
  slide.addShape(pptx.ShapeType.roundRect, {
    x, y, w, h,
    rectRadius: 0.08,
    fill: { color: opts.fill || C.card },
    line: { color: opts.line || C.line, transparency: 0, width: 1 },
  });
}

function label(slide, text, x, y, w, color = C.teal) {
  slide.addText(text, {
    x, y, w, h: 0.22, fontSize: 8.5, bold: true, color, margin: 0,
    breakLine: false,
  });
}

function body(slide, text, x, y, w, h, opts = {}) {
  slide.addText(text, {
    x, y, w, h,
    fontFace: "PingFang TC",
    fontSize: opts.size || 13,
    color: opts.color || C.ink,
    margin: opts.margin ?? 0.04,
    breakLine: false,
    fit: "shrink",
    valign: opts.valign || "top",
    bold: opts.bold || false,
  });
}

function bulletList(slide, items, x, y, w, h, opts = {}) {
  const runs = [];
  items.forEach((item, idx) => {
    runs.push({
      text: item + (idx === items.length - 1 ? "" : "\n"),
      options: { bullet: { type: "bullet" }, hanging: 3, breakLine: false },
    });
  });
  slide.addText(runs, {
    x, y, w, h, fontSize: opts.size || 12.2, color: opts.color || C.ink,
    fontFace: "PingFang TC", margin: 0.06, breakLine: false,
    paraSpaceAfterPt: 8, fit: "shrink",
  });
}

function pill(slide, text, x, y, w, fill, color = "FFFFFF") {
  slide.addShape(pptx.ShapeType.roundRect, {
    x, y, w, h: 0.34, rectRadius: 0.08,
    fill: { color: fill },
    line: { color: fill, transparency: 100 },
  });
  slide.addText(text, { x, y: y + 0.07, w, h: 0.14, fontSize: 8.5, bold: true, color, align: "center", margin: 0 });
}

function arrow(slide, x1, y1, x2, y2, color = C.teal) {
  slide.addShape(pptx.ShapeType.line, {
    x: x1, y: y1, w: x2 - x1, h: y2 - y1,
    line: { color, width: 2, beginArrowType: "none", endArrowType: "triangle" },
  });
}

function addNotes(slide, lines) {
  slide.addNotes(lines.join("\n"));
}

// 1
{
  const slide = pptx.addSlide();
  slide.background = { color: C.bg };
  slide.addShape(pptx.ShapeType.rect, { x: 0, y: 0, w: 13.333, h: 7.5, fill: { color: C.navy }, line: { transparency: 100 } });
  slide.addShape(pptx.ShapeType.rect, { x: 0, y: 6.95, w: 13.333, h: 0.55, fill: { color: C.teal }, line: { transparency: 100 } });
  slide.addText("智慧文件處理雲平台", {
    x: 0.8, y: 1.35, w: 10.4, h: 0.76,
    fontSize: 36, bold: true, color: "FFFFFF", margin: 0,
  });
  slide.addText("分散式文件批次處理與任務排程雲平台", {
    x: 0.84, y: 2.18, w: 9.4, h: 0.36,
    fontSize: 16, color: "D8E4EC", margin: 0,
  });
  slide.addText("Web 上傳 · 任務佇列 · 三個 Worker · Dashboard 監控", {
    x: 0.84, y: 3.05, w: 9.5, h: 0.42,
    fontSize: 18, bold: true, color: "FFFFFF", margin: 0,
  });
  ["queued", "running", "done", "failed", "canceled"].forEach((t, i) => {
    pill(slide, t, 0.85 + i * 1.18, 3.7, 0.92, i === 2 ? C.green : i === 3 ? C.red : C.teal2);
  });
  slide.addText("B1144236 黃晨恩", { x: 0.86, y: 6.12, w: 3, h: 0.24, fontSize: 12, color: "E8F2F5", margin: 0 });
  slide.addText("Demo 簡報", { x: 10.78, y: 6.12, w: 1.65, h: 0.24, fontSize: 12, color: "E8F2F5", margin: 0, align: "right" });
  addNotes(slide, [
    "開場：這個專題不是單機文件工具，而是把文件處理包裝成雲端背景任務。",
    "我要展示的是 Web 建立任務、worker 分工處理、dashboard 顯示狀態與結果下載。",
  ]);
}

// 2
{
  const slide = pptx.addSlide();
  addTitle(slide, "題目目標與需求對應", "把課程要求轉成一條可以 demo 的任務生命週期");
  const reqs = [
    ["提供一種計算服務", "文件處理任務：文字抽取、頁數統計、拆分、合併、壓縮"],
    ["新增三個計算節點", "worker-1 / worker-2 / worker-3 可同時取任務"],
    ["Web 版工作管理員", "上傳表單、任務列表、狀態統計、結果下載"],
    ["監看工作狀態", "queued / running / done / failed / canceled"],
    ["未執行工作可刪除", "queued 任務可取消成 canceled"],
  ];
  reqs.forEach((r, i) => {
    const y = 1.48 + i * 0.82;
    card(slide, 0.82, y, 2.7, 0.54, { fill: i % 2 ? "F8FBFC" : "FFFFFF" });
    body(slide, r[0], 1.02, y + 0.16, 2.3, 0.16, { size: 10.5, bold: true, color: C.teal });
    arrow(slide, 3.72, y + 0.27, 4.35, y + 0.27, C.line);
    card(slide, 4.55, y, 7.75, 0.54, { fill: "FFFFFF" });
    body(slide, r[1], 4.78, y + 0.13, 7.1, 0.2, { size: 11.2 });
  });
  addFooter(slide, 2);
  addNotes(slide, [
    "這張說明我不是只做功能清單，而是把老師要求逐項對應到實作。",
    "重點是三個 worker、任務狀態與 Web 管理員都有對應。",
  ]);
}

// 3 Architecture
{
  const slide = pptx.addSlide();
  addTitle(slide, "系統架構", "Web 負責建立任務，worker 負責背景處理，資料庫保存狀態");
  const boxes = [
    ["使用者 / 管理員", 0.7, 2.2, 1.65, 0.75, C.blue],
    ["Web Server", 3.0, 1.42, 1.65, 0.75, C.teal],
    ["Task Queue\n(SQLite queued)", 5.35, 1.42, 1.85, 0.75, C.orange],
    ["worker-1", 8.0, 0.98, 1.35, 0.5, C.green],
    ["worker-2", 8.0, 1.68, 1.35, 0.5, C.green],
    ["worker-3", 8.0, 2.38, 1.35, 0.5, C.green],
    ["Database\n(tasks.db)", 5.3, 3.28, 1.9, 0.75, C.navy],
    ["Storage\nuploads / outputs", 8.0, 3.28, 2.15, 0.75, C.navy],
    ["Dashboard", 3.0, 3.28, 1.65, 0.75, C.teal2],
  ];
  boxes.forEach(([t, x, y, w, h, c]) => {
    slide.addShape(pptx.ShapeType.roundRect, { x, y, w, h, rectRadius: 0.08, fill: { color: c }, line: { color: c } });
    body(slide, t, x + 0.08, y + 0.15, w - 0.16, h - 0.12, { size: 10.5, color: "FFFFFF", bold: true, valign: "mid" });
  });
  arrow(slide, 2.38, 2.57, 2.95, 1.84);
  arrow(slide, 4.68, 1.8, 5.28, 1.8);
  arrow(slide, 7.25, 1.8, 7.92, 1.8);
  arrow(slide, 6.25, 2.18, 6.25, 3.22, C.muted);
  arrow(slide, 8.7, 2.94, 8.7, 3.22, C.muted);
  arrow(slide, 4.68, 3.65, 5.22, 3.65, C.muted);
  arrow(slide, 4.0, 3.25, 4.0, 2.22, C.muted);
  card(slide, 0.82, 5.1, 11.7, 0.78, { fill: "EFF7F8", line: "C9E1E5" });
  body(slide, "資料流：上傳檔案 → 建立 queued 任務 → worker 取走變 running → 產生結果 → done / failed → dashboard 顯示", 1.0, 5.35, 11.2, 0.22, { size: 12.6, bold: true, color: C.teal });
  addFooter(slide, 3);
  addNotes(slide, [
    "這張講架構。Web 只負責接收上傳和建立任務，不直接做耗時處理。",
    "Worker 會從 queued 任務取工作，處理後更新資料庫與輸出檔。",
  ]);
}

// 4 lifecycle
{
  const slide = pptx.addSlide();
  addTitle(slide, "任務生命週期", "用狀態欄位把背景工作從提交到完成完整追蹤");
  const states = [
    ["queued", "已建立，等待 worker", C.teal2],
    ["running", "worker 正在處理", C.orange],
    ["done", "結果已產生", C.green],
  ];
  states.forEach((s, i) => {
    const x = 1.15 + i * 3.6;
    slide.addShape(pptx.ShapeType.roundRect, { x, y: 1.82, w: 2.35, h: 1.05, rectRadius: 0.11, fill: { color: s[2] }, line: { color: s[2] } });
    body(slide, s[0], x, 2.05, 2.35, 0.24, { size: 20, bold: true, color: "FFFFFF", valign: "mid" });
    body(slide, s[1], x + 0.1, 2.42, 2.15, 0.18, { size: 9.8, color: "FFFFFF" });
    if (i < 2) arrow(slide, x + 2.55, 2.35, x + 3.35, 2.35, C.muted);
  });
  card(slide, 1.15, 4.05, 4.95, 0.95, { fill: "FFF8F2", line: "F1D7C6" });
  body(slide, "例外流程", 1.35, 4.25, 1.3, 0.16, { size: 10, bold: true, color: C.orange });
  bulletList(slide, ["queued 任務可取消成 canceled", "處理錯誤會改成 failed 並保存錯誤訊息"], 1.35, 4.55, 4.4, 0.34, { size: 10.5 });
  card(slide, 6.55, 4.05, 4.95, 0.95, { fill: "F5F8FC", line: "D7E3F2" });
  body(slide, "避免搶同一筆任務", 6.75, 4.25, 2.2, 0.16, { size: 10, bold: true, color: C.blue });
  bulletList(slide, ["worker 取任務時使用 BEGIN IMMEDIATE", "取到後立刻改成 running 並記錄 worker_name"], 6.75, 4.55, 4.4, 0.34, { size: 10.5 });
  addFooter(slide, 4);
  addNotes(slide, [
    "老師問 queue 在哪裡時，可以說目前是 SQLite queued 狀態作為簡易 queue。",
    "Worker 取任務時會鎖資料庫，避免兩個 worker 同時拿到同一筆。",
  ]);
}

// 5 implementation proof
{
  const slide = pptx.addSlide();
  addTitle(slide, "目前實作成果", "已完成 Web 管理介面、三個 worker、結果下載");
  if (fs.existsSync(DASHBOARD)) {
    slide.addImage({ path: DASHBOARD, x: 0.72, y: 1.25, w: 7.15, h: 4.02 });
  }
  card(slide, 8.25, 1.25, 4.05, 4.02, { fill: "FFFFFF" });
  label(slide, "已完成", 8.55, 1.55, 1.2);
  bulletList(slide, [
    "PDF / TXT 多檔上傳",
    "SQLite 任務資料表",
    "三個 worker 分工處理",
    "結果輸出到 outputs/",
    "結果欄可直接下載",
    "Dashboard 顯示狀態統計",
  ], 8.55, 1.9, 3.35, 2.25, { size: 11.3 });
  card(slide, 8.55, 4.35, 3.38, 0.54, { fill: "EAF7EF", line: "BFE4CD" });
  body(slide, "實測：5 種任務全部 done，下載路由回 200", 8.75, 4.54, 3.0, 0.16, { size: 9.3, bold: true, color: C.green });
  addFooter(slide, 5);
  addNotes(slide, [
    "這張是實作證據。畫面可以看到 done、worker 和下載結果。",
    "我已經測過 extract、count、split、compress、merge，結果都能下載。",
  ]);
}

// 6 functions table
{
  const slide = pptx.addSlide();
  addTitle(slide, "文件處理功能", "先完成穩定可 demo 的功能，再保留後續擴充空間");
  const rows = [
    ["文字抽取", "TXT 直接讀取；PDF 使用 PyMuPDF 抽文字", "輸出 .txt"],
    ["頁數統計", "PDF 取頁數；TXT 統計行數、詞數、字元數", "輸出統計 .txt"],
    ["檔案拆分", "TXT 拆成兩份", "輸出 ZIP"],
    ["檔案壓縮", "將原始檔案壓縮", "輸出 ZIP"],
    ["檔案合併", "多個 PDF 合成 PDF；多個 TXT 合成 TXT", "輸出 PDF / TXT"],
  ];
  const x = 0.82, y = 1.36;
  const col = [2.15, 6.3, 2.3];
  slide.addShape(pptx.ShapeType.rect, { x, y, w: 10.75, h: 0.44, fill: { color: C.navy }, line: { color: C.navy } });
  ["功能", "目前實作方式", "輸出"].forEach((h, i) => body(slide, h, x + col.slice(0, i).reduce((a, b) => a + b, 0) + 0.12, y + 0.13, col[i] - 0.2, 0.12, { size: 9.5, bold: true, color: "FFFFFF" }));
  rows.forEach((r, ri) => {
    const yy = y + 0.44 + ri * 0.73;
    slide.addShape(pptx.ShapeType.rect, { x, y: yy, w: 10.75, h: 0.73, fill: { color: ri % 2 ? "F7FAFC" : "FFFFFF" }, line: { color: C.line, width: 0.6 } });
    let xx = x;
    r.forEach((t, ci) => {
      body(slide, t, xx + 0.12, yy + 0.2, col[ci] - 0.2, 0.22, { size: ci === 0 ? 11.4 : 10.4, bold: ci === 0, color: ci === 0 ? C.teal : C.ink });
      xx += col[ci];
    });
  });
  addFooter(slide, 6);
  addNotes(slide, [
    "這張講目前有哪些處理功能。",
    "如果老師問 PDF 拆分目前沒有做，我會說 demo 先完成文字抽取、頁數統計與多檔合併，PDF 拆分是後續擴充。",
  ]);
}

// 7 worker
{
  const slide = pptx.addSlide();
  addTitle(slide, "三個計算節點如何分工", "用三個 worker 程式模擬三個容器或節點");
  ["worker-1", "worker-2", "worker-3"].forEach((w, i) => {
    const x = 0.95 + i * 3.95;
    card(slide, x, 1.55, 3.1, 2.25, { fill: "FFFFFF" });
    slide.addShape(pptx.ShapeType.roundRect, { x: x + 0.28, y: 1.92, w: 1.15, h: 0.48, rectRadius: 0.08, fill: { color: C.green }, line: { color: C.green } });
    body(slide, w, x + 0.28, 2.08, 1.15, 0.12, { size: 10, bold: true, color: "FFFFFF" });
    bulletList(slide, ["查詢 queued 任務", "鎖定並改 running", "處理檔案", "寫入 done / failed"], x + 0.35, 2.65, 2.35, 0.72, { size: 10.2 });
  });
  card(slide, 1.15, 4.7, 10.8, 0.9, { fill: "EFF7F8", line: "C9E1E5" });
  body(slide, "關鍵設計：worker_name 會寫入資料庫，所以 dashboard 可以顯示每筆任務由哪個節點處理。", 1.42, 5.0, 10.2, 0.22, { size: 13.2, bold: true, color: C.teal });
  addFooter(slide, 7);
  addNotes(slide, [
    "目前是用三個 worker 程式模擬三個計算節點。",
    "如果放到 Docker，就可以變成三個 container，架構概念相同。",
  ]);
}

// 8 market comparison
{
  const slide = pptx.addSlide();
  addTitle(slide, "市面系統比較", "本組系統取核心概念，不追求商用雲服務的完整規模");
  const rows = [
    ["AWS Batch", "大型雲端批次運算", "自動資源配置、適合大規模工作", "設定與成本較高"],
    ["Google Cloud Batch", "Google Cloud 批次工作", "和 GCP 生態整合", "需雲端帳號與 IAM"],
    ["Azure Batch", "Pool / Node / Job / Task", "企業與 HPC 場景成熟", "學習與部署較重"],
    ["Celery", "開源任務佇列", "Python Web 專案常用", "需自行維運 broker"],
    ["本組系統", "文件處理任務平台", "符合課程要求、可本機展示", "規模與資安仍是原型"],
  ];
  const x = 0.62, y = 1.26, w = [1.75, 2.72, 3.55, 3.45];
  slide.addShape(pptx.ShapeType.rect, { x, y, w: 11.45, h: 0.42, fill: { color: C.navy }, line: { color: C.navy } });
  ["系統", "定位", "優點", "限制"].forEach((h, i) => body(slide, h, x + w.slice(0, i).reduce((a, b) => a + b, 0) + 0.1, y + 0.13, w[i], 0.1, { size: 8.9, bold: true, color: "FFFFFF" }));
  rows.forEach((r, ri) => {
    const yy = y + 0.42 + ri * 0.73;
    slide.addShape(pptx.ShapeType.rect, { x, y: yy, w: 11.45, h: 0.73, fill: { color: ri === 4 ? "EAF7EF" : (ri % 2 ? "F7FAFC" : "FFFFFF") }, line: { color: C.line, width: 0.55 } });
    let xx = x;
    r.forEach((t, ci) => {
      body(slide, t, xx + 0.1, yy + 0.17, w[ci] - 0.18, 0.32, { size: ci === 0 ? 9.7 : 8.8, bold: ci === 0, color: ri === 4 && ci === 0 ? C.green : C.ink });
      xx += w[ci];
    });
  });
  addFooter(slide, 8);
  addNotes(slide, [
    "比較時不要說我們比 AWS 強，而是說我們取它們的核心概念做課程可展示版本。",
    "本組優勢是架構清楚、可控、能完整 demo。",
  ]);
}

// 9 strengths & limits
{
  const slide = pptx.addSlide();
  addTitle(slide, "優點與限制", "原型已能展示核心流程，後續可往正式雲平台演進");
  card(slide, 0.85, 1.35, 5.45, 4.15, { fill: "F5FBF8", line: "C8E6D5" });
  label(slide, "優點", 1.15, 1.68, 1.0, C.green);
  bulletList(slide, [
    "架構分層清楚，Web 與 worker 解耦",
    "支援三個 worker 分工處理",
    "任務狀態完整可追蹤",
    "多檔上傳、合併與結果下載可 demo",
    "本機即可展示，不依賴雲端帳號",
  ], 1.2, 2.05, 4.6, 2.65, { size: 11.5 });
  card(slide, 7.0, 1.35, 5.45, 4.15, { fill: "FFF8F2", line: "F1D7C6" });
  label(slide, "限制 / 後續", 7.3, 1.68, 1.8, C.orange);
  bulletList(slide, [
    "目前 queue 仍由 SQLite 狀態模擬",
    "CPU / Memory 監控可再接 psutil",
    "正式部署可改 Docker Compose / Redis",
    "帳號權限與檔案隔離尚未加入",
    "PDF 拆分可作為進階功能補強",
  ], 7.35, 2.05, 4.6, 2.65, { size: 11.5 });
  addFooter(slide, 9);
  addNotes(slide, [
    "這張可以很誠實：目前是原型，但核心功能已經通。",
    "後續改善方向要講得具體，不要說很多大話。",
  ]);
}

// 10 demo flow
{
  const slide = pptx.addSlide();
  addTitle(slide, "Demo 流程", "照這個順序展示，老師會最容易看懂");
  const steps = [
    ["1", "開啟 Web 管理介面", "http://127.0.0.1:8000"],
    ["2", "啟動三個 worker", "worker-1 / worker-2 / worker-3"],
    ["3", "上傳多個 PDF / TXT", "選擇文字抽取、統計、合併或壓縮"],
    ["4", "觀察狀態變化", "queued → running → done"],
    ["5", "下載結果檔", "TXT / ZIP / PDF"],
  ];
  steps.forEach((s, i) => {
    const y = 1.35 + i * 0.82;
    slide.addShape(pptx.ShapeType.ellipse, { x: 0.95, y, w: 0.46, h: 0.46, fill: { color: C.teal }, line: { color: C.teal } });
    body(slide, s[0], 0.95, y + 0.14, 0.46, 0.1, { size: 9.5, bold: true, color: "FFFFFF" });
    card(slide, 1.65, y - 0.05, 9.9, 0.57, { fill: i % 2 ? "F7FAFC" : "FFFFFF" });
    body(slide, s[1], 1.92, y + 0.1, 3.0, 0.16, { size: 12, bold: true, color: C.ink });
    body(slide, s[2], 5.05, y + 0.11, 5.95, 0.16, { size: 10.5, color: C.muted });
  });
  card(slide, 0.95, 5.9, 10.6, 0.55, { fill: "EAF7EF", line: "BFE4CD" });
  body(slide, "一句話總結：這個系統展示了工作排程、多節點分工、狀態監控與結果輸出。", 1.18, 6.08, 10.1, 0.16, { size: 12.6, bold: true, color: C.green });
  addFooter(slide, 10);
  addNotes(slide, [
    "最後一張可以當你 demo 前的提示。",
    "結尾就說：系統已能完整呈現從上傳、排隊、worker 處理到下載結果的流程。",
  ]);
}

pptx.writeFile({ fileName: OUT });
console.log(OUT);
