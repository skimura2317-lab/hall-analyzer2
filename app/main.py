from pathlib import Path
import tempfile

from fastapi import FastAPI, Request, UploadFile, File, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.services.db import (
    init_db, get_counts, get_halls, get_dates, get_events, get_daily_rows,
    get_trend_rows, get_history_groups, clear_records, insert_rows, read_csv_file,
    upsert_event_alias, get_event_aliases, get_prediction_rows
)
from app.services.analysis import calc_daily, calc_trend, calc_prediction

app = FastAPI(title="Hall Analyzer")
templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))
app.mount("/static", StaticFiles(directory=str(Path(__file__).parent / "static")), name="static")

@app.on_event("startup")
def startup():
    init_db()

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    counts = get_counts()
    halls = get_halls()
    dates = get_dates()
    return templates.TemplateResponse("home.html", {
        "request": request,
        "counts": counts,
        "halls": halls,
        "dates": dates,
        "title": "トップ",
    })

@app.get("/daily", response_class=HTMLResponse)
def daily(request: Request, hall_name: str | None = None, play_date: str | None = None):
    halls = get_halls()
    if not hall_name and halls:
        hall_name = halls[0]
    dates = get_dates(hall_name) if hall_name else []
    if not play_date and dates:
        play_date = dates[0]

    result = None
    prediction = None
    if hall_name and play_date:
        rows = get_daily_rows(hall_name, play_date)
        if rows:
            result = calc_daily(rows)
            norm_event = rows[0].get("normalized_event_name", "")
            pred_rows = get_prediction_rows(hall_name, norm_event or None, exclude_date=play_date)
            prediction = calc_prediction(pred_rows)

    return templates.TemplateResponse("daily.html", {
        "request": request,
        "title": "単日分析",
        "halls": halls,
        "dates": dates,
        "selected_hall": hall_name,
        "selected_date": play_date,
        "result": result,
        "prediction": prediction,
    })

@app.get("/trend", response_class=HTMLResponse)
def trend(request: Request, hall_name: str | None = None, event_name: str | None = None):
    halls = get_halls()
    events = get_events(hall_name)
    rows = get_trend_rows(hall_name, event_name)
    result = calc_trend(rows) if rows else None
    prediction = calc_prediction(rows) if rows else None
    return templates.TemplateResponse("trend.html", {
        "request": request,
        "title": "傾向分析",
        "halls": halls,
        "events": events,
        "selected_hall": hall_name or "",
        "selected_event": event_name or "",
        "result": result,
        "prediction": prediction,
    })

@app.get("/history", response_class=HTMLResponse)
def history(request: Request):
    groups = get_history_groups()
    return templates.TemplateResponse("history.html", {
        "request": request,
        "title": "過去データ管理",
        "groups": groups,
    })

@app.get("/admin", response_class=HTMLResponse)
def admin(request: Request, message: str | None = None):
    counts = get_counts()
    aliases = get_event_aliases()
    return templates.TemplateResponse("admin.html", {
        "request": request,
        "title": "管理",
        "counts": counts,
        "aliases": aliases,
        "message": message or "",
    })

@app.post("/admin/import")
async def admin_import(file: UploadFile = File(...), mode: str = Form("append")):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = Path(tmp.name)

    rows = read_csv_file(tmp_path)
    if mode == "replace":
        clear_records()
    count = insert_rows(rows)
    tmp_path.unlink(missing_ok=True)
    return RedirectResponse(url=f"/admin?message={count}件取り込みました", status_code=303)

@app.post("/admin/clear")
def admin_clear():
    clear_records()
    return RedirectResponse(url="/admin?message=全データを削除しました", status_code=303)

@app.post("/admin/alias")
def admin_alias(alias_name: str = Form(...), normalized_name: str = Form(...)):
    upsert_event_alias(alias_name, normalized_name)
    return RedirectResponse(url="/admin?message=イベント辞書を保存しました", status_code=303)
