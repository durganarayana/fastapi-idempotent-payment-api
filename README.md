fastapi-idempotent-payment-api

A FastAPI-based idempotent payment API that prevents duplicate transactions using unique idempotency keys, database constraints, and concurrency-safe request handling. FastAPI Idempotent Payment API

Project Description

This project implements an idempotent payment API using FastAPI and SQLite to prevent duplicate payment processing when clients retry requests.

Features

Accepts unique Idempotency-Key headers.
Prevents duplicate payment transactions.
Stores previous payment responses.
Returns the original response for repeated requests.
Uses a database primary key constraint.
Handles concurrent requests using database transactions.
Working Principle

Client sends a payment request with an idempotency key.
API checks whether the key already exists.
If the key exists, the previously stored response is returned.
If the key is new, the payment is processed and its response is stored.
Database transactions and unique constraints prevent duplicate processing.
Database Design

The payments table contains:

idempotency_key: Unique primary key.
amount: Payment amount.
response: Stored payment response.
Concurrency Handling

SQLite's "BEGIN IMMEDIATE" transaction obtains a write lock before checking and inserting the payment. The primary key constraint provides an additional uniqueness guarantee.

Test Cases

Process a new payment successfully.
Return the same response for a duplicate request.
Process separate payments with different idempotency keys.
Technologies Used

Python
FastAPI
SQLite
Pydantic
Pytest
Conclusion

The API prevents duplicate payment processing using idempotency keys, database constraints, and transaction locking. It provides consistent responses when clients retry payment requests.
