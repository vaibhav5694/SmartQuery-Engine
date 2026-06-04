from models import QueryRequest
from database import SessionLocal

def create_query(db, question: str):
    query = QueryRequest(question=question, status="PENDING")
    db.add(query)
    db.commit()
    db.refresh(query)
    return query


def get_all_queries(db):
    return db.query(QueryRequest).all()


def get_query_by_id(db, task_id: int):
    return db.query(QueryRequest).filter(QueryRequest.id == task_id).first()


