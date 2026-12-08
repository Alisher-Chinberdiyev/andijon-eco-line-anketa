import os, csv, io, sqlite3, secrets
from datetime import datetime
from functools import wraps
from fastapi import FastAPI, Request, Form, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, StreamingResponse
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from dotenv import load_dotenv

load_dotenv()
DB = os.getenv("DATABASE_PATH", "anketalar.db")
app = FastAPI(title="Andijon Eco Line — Nomzod anketasi")
app.add_middleware(SessionMiddleware, secret_key=os.getenv("SECRET_KEY", "replace-me"))
templates = Jinja2Templates(directory="templates")

FIELDS = [
    ("full_name","F.I.Sh."), ("position","Kutilayotgan lavozim"),
    ("birth_date","Tug'ilgan sana"), ("height_weight","Bo'y/vazn"),
    ("nationality","Millat"), ("phone","Telefon raqami"),
    ("home_phone","Uy/Mob. qo'shimcha raqami"), ("address","Yashash manzili"),
    ("family_status","Oilaviy ahvol"), ("criminal_admin","Jinoiy yoki ma'muriy javobgarlik"),
    ("medical_registry","Tibbiy muassasada ro'yxatda turish"),
    ("shift_ready","Smenali jadvalda ishlashga tayyorlik"),
    ("education_1_start","1-ta'lim boshlanish sanasi"), ("education_1_end","1-ta'lim tugash sanasi"),
    ("education_1_org","1-ta'lim tashkiloti"), ("education_1_specialty","1-diplom mutaxassisligi"),
    ("education_2_start","2-ta'lim boshlanish sanasi"), ("education_2_end","2-ta'lim tugash sanasi"),
    ("education_2_org","2-ta'lim tashkiloti"), ("education_2_specialty","2-diplom mutaxassisligi"),
    ("languages","Tillarni bilish darajasi"), ("computer_skills","Kompyuter bilimi"),
    ("job_1_period","1-ish davri"), ("job_1_company","1-kompaniya"),
    ("job_1_position","1-ish lavozimi"), ("job_1_reason","1-ishdan ketish sababi"),
    ("job_2_period","2-ish davri"), ("job_2_company","2-kompaniya"),
    ("job_2_position","2-ish lavozimi"), ("job_2_reason","2-ishdan ketish sababi"),
    ("job_3_period","3-ish davri"), ("job_3_company","3-kompaniya"),
    ("job_3_position","3-ish lavozimi"), ("job_3_reason","3-ishdan ketish sababi"),
    ("salary_expectation","Kutilayotgan ish haqi"),
    ("vacancy_source","Vakansiya haqida qayerdan bildingiz"),
    ("consent","Shaxsga doir ma'lumotlarga ishlov berishga rozilik")
]

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS applications(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Yangi',
            data TEXT NOT NULL
        )""")
init_db()

def logged_in(request: Request):
    return bool(request.session.get("admin"))

def admin_required(request: Request):
    if not logged_in(request):
        raise HTTPException(status_code=401, detail="Administrator tizimiga kirish talab qilinadi")
    return True

@app.get("/", response_class=HTMLResponse)
def form_page(request: Request):
    return templates.TemplateResponse("form.html", {"request": request})

@app.post("/submit")
async def submit(request: Request):
    form = await request.form()
    data = {k: str(form.get(k, "")).strip() for k, _ in FIELDS}
    if not data["full_name"] or not data["phone"] or data["consent"] != "yes":
        return templates.TemplateResponse("form.html", {
            "request": request, "error": "F.I.Sh., telefon va rozilik maydonlarini to'ldiring."
        }, status_code=400)
    created = datetime.now().astimezone().isoformat(timespec="seconds")
    import json
    with db() as con:
        cur = con.execute("INSERT INTO applications(created_at,data) VALUES(?,?)",
                          (created, json.dumps(data, ensure_ascii=False)))
        app_id = cur.lastrowid
    notify_admin(app_id, data, created)
    return templates.TemplateResponse("success.html", {"request": request, "app_id": app_id})

def notify_admin(app_id, data, created):
    token, chat = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("ADMIN_CHAT_ID")
    if not token or not chat: return
    try:
        import urllib.request, json
        msg = f"🆕 Yangi anketa №{app_id}\nF.I.Sh.: {data.get('full_name')}\nTelefon: {data.get('phone')}\nSana: {created}"
        payload = json.dumps({"chat_id": chat, "text": msg}).encode()
        req = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage",
                                     data=payload, headers={"Content-Type":"application/json"})
        urllib.request.urlopen(req, timeout=5).read()
    except Exception:
        pass

@app.get("/admin/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "error": ""})

@app.post("/admin/login")
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    good_user = secrets.compare_digest(username, os.getenv("ADMIN_USERNAME", "admin"))
    good_pass = secrets.compare_digest(password, os.getenv("ADMIN_PASSWORD", ""))
    if good_user and good_pass and os.getenv("ADMIN_PASSWORD"):
        request.session["admin"] = True
        return RedirectResponse("/admin", status_code=303)
    return templates.TemplateResponse("login.html", {"request": request, "error":"Login yoki parol noto'g'ri."}, status_code=401)

@app.get("/admin/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/admin/login", status_code=303)

@app.get("/admin", response_class=HTMLResponse)
def dashboard(request: Request, _=Depends(admin_required)):
    with db() as con:
        rows = con.execute("SELECT id,created_at,status,data FROM applications ORDER BY id ASC").fetchall()
    import json
    items = []
    for r in rows:
        d=json.loads(r["data"])
        items.append({"id":r["id"],"created_at":r["created_at"],"status":r["status"],
                      "name":d.get("full_name",""),"phone":d.get("phone","")})
    return templates.TemplateResponse("admin.html", {"request":request,"items":items,"total":len(items)})

@app.get("/admin/application/{app_id}", response_class=HTMLResponse)
def detail(request: Request, app_id: int, _=Depends(admin_required)):
    import json
    with db() as con:
        r=con.execute("SELECT * FROM applications WHERE id=?",(app_id,)).fetchone()
    if not r: raise HTTPException(404,"Anketa topilmadi")
    return templates.TemplateResponse("detail.html", {"request":request,"row":r,"data":json.loads(r["data"]),"fields":FIELDS})

@app.post("/admin/status/{app_id}")
def set_status(request: Request, app_id: int, status: str=Form(...), _=Depends(admin_required)):
    if status not in ["Yangi","Ko'rib chiqilmoqda","Qabul qilindi","Rad etildi"]: raise HTTPException(400)
    with db() as con: con.execute("UPDATE applications SET status=? WHERE id=?",(status,app_id))
    return RedirectResponse(f"/admin/application/{app_id}",status_code=303)

@app.get("/admin/export.csv")
def export_csv(request: Request, _=Depends(admin_required)):
    import json
    output=io.StringIO()
    writer=csv.writer(output)
    writer.writerow(["Anketa №","Yuborilgan vaqt","Holat"]+[label for _,label in FIELDS])
    with db() as con: rows=con.execute("SELECT * FROM applications ORDER BY id ASC").fetchall()
    for r in rows:
        d=json.loads(r["data"])
        writer.writerow([r["id"],r["created_at"],r["status"]]+[d.get(k,"") for k,_ in FIELDS])
    raw=io.BytesIO(("\ufeff"+output.getvalue()).encode("utf-8"))
    return StreamingResponse(raw,media_type="text/csv",headers={"Content-Disposition":"attachment; filename=anketalar.csv"})
