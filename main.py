from fastapi import FastAPI, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from sqlalchemy.orm import Session

import models
from database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")


def get_db():
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


@app.get("/")
def home(request: Request):
    db: Session = SessionLocal()
    students = db.query(models.Student).all()

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "students": students
        }
    )


@app.post("/add")
def add_student(
    name: str = Form(...),
    age: int = Form(...),
    course: str = Form(...)
):
    db: Session = SessionLocal()

    student = models.Student(
        name=name,
        age=age,
        course=course
    )

    db.add(student)
    db.commit()

    return RedirectResponse(url="/", status_code=303)


@app.get("/delete/{student_id}")
def delete_student(student_id: int):
    db: Session = SessionLocal()

    student = db.query(models.Student).filter(models.Student.id == student_id).first()

    if student:
        db.delete(student)
        db.commit()

    return RedirectResponse(url="/", status_code=303)