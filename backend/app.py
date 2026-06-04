from fastapi import FastAPI
from database import engine, Base, SessionLocal
from schemas import QuestionRequest
import crud
from tasks import process_question
from models import QueryRequest

# DB create tables
Base.metadata.create_all(bind=engine)

app = FastAPI()


# dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/ask")
def ask(request: QuestionRequest):

    db = SessionLocal()

    task = QueryRequest(
        question=request.question,
        status="PENDING"
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    # 🔥 send to celery
    process_question.delay(task.id, request.question)

    return {
        "id": task.id,
        "status": task.status
    }


@app.get("/tasks")
def tasks():
    db = SessionLocal()
    data = crud.get_all_queries(db)

    return [
        {
            "id": t.id,
            "question": t.question,
            "status": t.status
        }
        for t in data
    ]


@app.get("/task/{task_id}")
def task(task_id: int):
    db = SessionLocal()

    t = db.query(QueryRequest).filter(QueryRequest.id == task_id).first()

    return {
        "id": t.id,
        "question": t.question,
        "status": t.status,
        "sql": t.sql_query,
        "result": t.result
    }

@app.get("/")
def home():
    return {"msg": "NLP2SQL API running"}


from fastapi.middleware.cors import CORSMiddleware


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

