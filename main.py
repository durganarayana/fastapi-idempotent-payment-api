import json
import sqlite3
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

app = FastAPI()
DB_PATH = "payments.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            idempotency_key TEXT PRIMARY KEY,
            amount REAL NOT NULL,
            response TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


init_db()


class PaymentRequest(BaseModel):
    amount: float


@app.post("/pay")
def process_payment(
    payment: PaymentRequest,
    idempotency_key: str = Header(..., alias="Idempotency-Key"),
):
    conn = sqlite3.connect(DB_PATH, isolation_level=None)
    cursor = conn.cursor()

    try:
        # Obtain a write lock immediately to handle concurrent requests safely
        cursor.execute("BEGIN IMMEDIATE")

        # Check if the idempotency key already exists
        cursor.execute(
            "SELECT response FROM payments WHERE idempotency_key = ?",
            (idempotency_key,),
        )
        row = cursor.fetchone()

        if row:
            conn.commit()
            return json.loads(row[0])

        # Process the new payment and store the response
        response_data = {
            "status": "success",
            "amount": payment.amount,
            "idempotency_key": idempotency_key,
            "message": "Payment processed successfully",
        }

        cursor.execute(
            "INSERT INTO payments (idempotency_key, amount, response) VALUES (?, ?, ?)",
            (idempotency_key, payment.amount, json.dumps(response_data)),
        )
        conn.commit()
        return response_data

    except sqlite3.IntegrityError:
        conn.rollback()
        cursor.execute(
            "SELECT response FROM payments WHERE idempotency_key = ?",
            (idempotency_key,),
        )
        row = cursor.fetchone()
        if row:
            return json.loads(row[0])
        raise HTTPException(status_code=500, detail="Database integrity error")

    finally:
        conn.close()
