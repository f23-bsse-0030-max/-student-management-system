import sqlite3

import psycopg
from flask import current_app
from psycopg.rows import dict_row


def get_db_connection():
    database_url = current_app.config.get("DATABASE_URL")

    if database_url:
        return psycopg.connect(database_url, row_factory=dict_row)

    connection = sqlite3.connect(current_app.config["DATABASE"])
    connection.row_factory = sqlite3.Row
    return connection


def get_placeholder():
    return "%s" if current_app.config.get("DATABASE_URL") else "?"


def init_db():
    connection = get_db_connection()

    if current_app.config.get("DATABASE_URL"):
        connection.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id BIGSERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                course TEXT NOT NULL
            )
        """)
    else:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                course TEXT NOT NULL
            )
        """)

    connection.commit()
    connection.close()
