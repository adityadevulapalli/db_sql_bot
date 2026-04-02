import sqlite3
import requests
import faiss
import numpy as np

OLLAMA_URL = "http://localhost:11434/api"
MODEL = "mistral"
EMBED_MODEL = "nomic-embed-text"


def ollama_generate(prompt: str) -> str:
    res = requests.post(f"{OLLAMA_URL}/generate", json={
        "model": MODEL,
        "prompt": prompt,
        "stream": False
    })
    return res.json()["response"]


def ollama_embed(text: str):
    res = requests.post(f"{OLLAMA_URL}/embeddings", json={
        "model": EMBED_MODEL,
        "prompt": text
    })
    return np.array(res.json()["embedding"], dtype="float32")


def get_schema():
    conn = sqlite3.connect("enterprise.db")
    cur = conn.cursor()

    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cur.fetchall()

    schema = ""
    for (t,) in tables:
        cur.execute(f"PRAGMA table_info({t})")
        cols = cur.fetchall()
        schema += f"\nTable {t}:\n"
        for c in cols:
            schema += f"- {c[1]} ({c[2]})\n"

    conn.close()
    return schema


class Memory:
    def __init__(self):
        self.index = None
        self.data = []

    def add(self, question, sql):
        vec = ollama_embed(question)

        if self.index is None:
            self.index = faiss.IndexFlatL2(len(vec))

        self.index.add(np.array([vec]))
        self.data.append((question, sql))

    def search(self, question, k=3):
        if self.index is None:
            return []

        vec = ollama_embed(question)
        D, I = self.index.search(np.array([vec]), k)

        return [self.data[i] for i in I[0] if i < len(self.data)]


memory = Memory()


def generate_sql(question, schema, context):
    prompt = f"""
You are a STRICT SQL generator.

Schema:
{schema}

Context:
{context}

Question:
{question}

IMPORTANT RULES:
1. ALWAYS use human-readable columns (names instead of IDs)
2. ONLY include necessary tables
3. DO NOT over-join tables
4. DO NOT assume filters (like date/year) unless explicitly asked
5. Keep query minimal and optimal
6. Use SQLite syntax

STRICT OUTPUT:
- ONLY SQL
- NO explanation

SQL:
"""
    return ollama_generate(prompt)


def fix_sql(error, sql, schema):
    prompt = f"""
Fix SQL query.

Schema:
{schema}

SQL:
{sql}

Error:
{error}

Rules:
- Keep query minimal
- Use only required joins
- Use readable columns

SQL:
"""
    return ollama_generate(prompt)


def execute_sql(sql):
    conn = sqlite3.connect("enterprise.db")
    cur = conn.cursor()
    try:
        cur.execute(sql)
        return cur.fetchall(), None
    except Exception as e:
        return None, str(e)
    finally:
        conn.close()