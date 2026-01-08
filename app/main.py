import os
from fastapi import FastAPI, Depends, HTTPException, Header
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import select

from .db import Base, engine, SessionLocal
from .models import User, Publication, Project, Thesis
from .auth import hash_password, verify_password, create_token, decode_token
from fastapi.staticfiles import StaticFiles

# DB tablolarını otomatik oluştur (sade yaklaşım)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="ACADEX")
app.mount("/web", StaticFiles(directory="web"), name="web")


# Frontend (web/) klasörünü static olarak servis et
app.mount("/web", StaticFiles(directory="web"), name="web")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_me(authorization: str = Header(default="")):
    # "Bearer <token>"
    if not authorization.startswith("Bearer "):
        return None
    token = authorization.split(" ", 1)[1].strip()
    data = decode_token(token)
    return data

def require_login(me=Depends(get_me)):
    if not me:
        raise HTTPException(status_code=401, detail="Giriş gerekli")
    return me

def require_researcher(me=Depends(require_login)):
    if me.get("role") != "researcher":
        raise HTTPException(status_code=403, detail="Bu işlem için araştırmacı yetkisi gerekli")
    return me

# ---------- Front pages ----------
@app.get("/")
def root():
    return FileResponse("web/index.html")

@app.get("/yayinlar.html")
def p1(): return FileResponse("web/yayinlar.html")

@app.get("/projeler.html")
def p2(): return FileResponse("web/projeler.html")

@app.get("/tezler.html")
def p3(): return FileResponse("web/tezler.html")

@app.get("/arastirmacilar.html")
def p4(): return FileResponse("web/arastirmacilar.html")

@app.get("/panel.html")
def p5(): return FileResponse("web/panel.html")

# ---------- Auth ----------
@app.post("/api/register")
def register(payload: dict, db: Session = Depends(get_db)):
    name = (payload.get("name") or "").strip()
    email = (payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""
    role = payload.get("role") or "student"

    if role not in ["student", "researcher"]:
        raise HTTPException(400, detail="Geçersiz rol")

    if not name or not email or not password:
        raise HTTPException(400, detail="Eksik bilgi")

    exists = db.scalar(select(User).where(User.email == email))
    if exists:
        raise HTTPException(409, detail="Bu e-posta zaten kayıtlı")

    u = User(name=name, email=email, password_hash=hash_password(password), role=role)
    db.add(u); db.commit(); db.refresh(u)

    token = create_token({"sub": str(u.id), "role": u.role})

    return {"access_token": token, "user": {"id": u.id, "name": u.name, "email": u.email, "role": u.role}}

@app.post("/api/login")
def login(payload: dict, db: Session = Depends(get_db)):
    email = (payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""
    u = db.scalar(select(User).where(User.email == email))
    if not u or not verify_password(password, u.password_hash):
        raise HTTPException(401, detail="Hatalı e-posta veya şifre")

    token = create_token({"sub": str(u.id), "role": u.role})

    return {"access_token": token, "user": {"id": u.id, "name": u.name, "email": u.email, "role": u.role}}

@app.get("/api/me")
def me(me=Depends(require_login), db: Session = Depends(get_db)):
    u = db.get(User, int(me["sub"]))
    return {"id": u.id, "name": u.name, "email": u.email, "role": u.role}

# ---------- Public lists (everyone can view) ----------
@app.get("/api/publications")
def list_publications(q: str = "", db: Session = Depends(get_db)):
    stmt = select(Publication).order_by(Publication.created_at.desc())
    rows = db.scalars(stmt).all()
    out = []
    ql = q.strip().lower()
    for r in rows:
        if ql and ql not in (r.title or "").lower():
            continue
        owner = db.get(User, r.owner_id)
        out.append({"id": r.id, "title": r.title, "year": r.year, "summary": r.summary, "owner_name": owner.name})
    return out

@app.get("/api/projects")
def list_projects(q: str = "", db: Session = Depends(get_db)):
    stmt = select(Project).order_by(Project.created_at.desc())
    rows = db.scalars(stmt).all()
    out = []
    ql = q.strip().lower()
    for r in rows:
        if ql and ql not in (r.title or "").lower():
            continue
        owner = db.get(User, r.owner_id)
        out.append({"id": r.id, "title": r.title, "summary": r.summary, "owner_name": owner.name})
    return out

@app.get("/api/theses")
def list_theses(q: str = "", db: Session = Depends(get_db)):
    stmt = select(Thesis).order_by(Thesis.created_at.desc())
    rows = db.scalars(stmt).all()
    out = []
    ql = q.strip().lower()
    for r in rows:
        if ql and ql not in (r.title or "").lower():
            continue
        owner = db.get(User, r.owner_id)
        out.append({
            "id": r.id, "title": r.title, "author_name": r.author_name,
            "year": r.year, "summary": r.summary, "owner_name": owner.name
        })
    return out

@app.get("/api/researchers")
def list_researchers(db: Session = Depends(get_db)):
    stmt = select(User).where(User.role == "researcher").order_by(User.name.asc())
    rows = db.scalars(stmt).all()
    return [{"id": r.id, "name": r.name, "email": r.email} for r in rows]

# ---------- Create content (researcher only) ----------
@app.post("/api/publications")
def add_publication(payload: dict, me=Depends(require_researcher), db: Session = Depends(get_db)):
    title = (payload.get("title") or "").strip()
    if not title:
        raise HTTPException(400, detail="Başlık gerekli")
    year = payload.get("year")
    summary = payload.get("summary")
    r = Publication(title=title, year=year, summary=summary, owner_id=int(me["sub"]))
    db.add(r); db.commit()
    return {"ok": True}

@app.post("/api/projects")
def add_project(payload: dict, me=Depends(require_researcher), db: Session = Depends(get_db)):
    title = (payload.get("title") or "").strip()
    if not title:
        raise HTTPException(400, detail="Başlık gerekli")
    summary = payload.get("summary")
    r = Project(title=title, summary=summary, owner_id=int(me["sub"]))
    db.add(r); db.commit()
    return {"ok": True}

@app.post("/api/theses")
def add_thesis(payload: dict, me=Depends(require_researcher), db: Session = Depends(get_db)):
    title = (payload.get("title") or "").strip()
    if not title:
        raise HTTPException(400, detail="Başlık gerekli")
    r = Thesis(
        title=title,
        author_name=payload.get("author_name"),
        year=payload.get("year"),
        summary=payload.get("summary"),
        owner_id=int(me["sub"]),
    )
    db.add(r); db.commit()
    return {"ok": True}

@app.get("/api/stats")
def stats(db: Session = Depends(get_db)):
    return {
        "projects": db.query(Project).count(),
        "publications": db.query(Publication).count(),
        "theses": db.query(Thesis).count(),
        "researchers": db.query(User).filter(User.role=="researcher").count()
    }
