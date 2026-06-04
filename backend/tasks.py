import os
import requests
import sqlite3

from celery_worker import celery
from database import SessionLocal
from models import QueryRequest

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "nlp2sql.db")

print("CELERY DB PATH:", DB_PATH)


@celery.task
def process_question(task_id: int, question: str):

    db = SessionLocal()

    try:

        task = (
            db.query(QueryRequest)
            .filter(QueryRequest.id == task_id)
            .first()
        )

        if not task:
            return

        # RUNNING
        task.status = "RUNNING"
        db.commit()

        prompt = f"""
You are an SQLite expert.

Table name: customers

Columns:
customer_id
customer_name
city
sale_date
medicine_category
medicine_name
quantity_sold
unit_price
total_sales

Generate ONLY valid SQLite SQL.

Question:
{question}

Rules:
1. Return ONLY SQL
2. No explanation
3. No markdown
4. No code block
"""

        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "mistral",
                "prompt": prompt,
                "stream": False
            }
        )

        sql_query = response.json()["response"].strip()

        print("Generated SQL:")
        print(sql_query)

        task.sql_query = sql_query
        db.commit()

        # Execute SQL
        conn = sqlite3.connect(DB_PATH)

        cursor = conn.cursor()

        cursor.execute(sql_query)

        rows = cursor.fetchall()

        conn.close()

        task.result = str(rows)
        task.status = "SUCCESS"

        db.commit()

    except Exception as e:

        db.rollback()

        print("ERROR:", str(e))

        task = (
            db.query(QueryRequest)
            .filter(QueryRequest.id == task_id)
            .first()
        )

        if task:
            task.status = "FAILED"
            task.result = str(e)
            db.commit()

    finally:
        db.close()

        