import re
from agent import execute_sql, generate_sql, fix_sql, memory, get_schema


FORBIDDEN = {"DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "TRUNCATE"}


def clean_sql(sql: str) -> str:
    sql = sql.strip()

    match = re.search(r"```sql\s*(.*?)```", sql, re.IGNORECASE | re.DOTALL)
    if match:
        return match.group(1).strip()

    match = re.search(r"(SELECT .*?)(?:;|$)", sql, re.IGNORECASE | re.DOTALL)
    if match:
        return match.group(1).strip()

    return sql


def is_safe_sql(sql: str) -> bool:
    sql_clean = sql.strip().upper()

    if "SELECT" not in sql_clean[:20]:
        return False

    if ";" in sql_clean[:-1]:
        return False

    sql_no_strings = re.sub(r"'[^']*'", "", sql_clean)
    tokens = set(re.findall(r"\b[A-Z]+\b", sql_no_strings))

    if tokens & FORBIDDEN:
        return False

    return True


def enforce_limit(sql: str, limit: int = 50) -> str:
    if "LIMIT" not in sql.upper():
        return sql.rstrip(";") + f" LIMIT {limit}"
    return sql


# 🔥 NEW: auto enrich SQL
def enrich_sql(sql: str) -> str:
    if "product_id" in sql and "products" not in sql:
        sql = sql.replace(
            "SELECT product_id",
            "SELECT p.name as product_name"
        )
        sql = sql.replace(
            "FROM order_items",
            "FROM order_items oi JOIN products p ON oi.product_id = p.id"
        )
    return sql


# 🔥 NEW: remove unnecessary joins
def remove_unnecessary_joins(sql: str) -> str:
    if "customers" in sql and "customers." not in sql:
        sql = re.sub(r"JOIN customers .*? ON .*?", "", sql, flags=re.IGNORECASE)
    return sql


class SecureAgent:
    def __init__(self):
        self.schema = get_schema()

    def ask(self, question):
        ctx_pairs = memory.search(question)
        ctx = "\n".join([f"{q} -> {s}" for q, s in ctx_pairs])

        raw_sql = generate_sql(question, self.schema, ctx)
        sql = clean_sql(raw_sql)

        print("RAW SQL:", raw_sql)
        print("CLEAN SQL:", sql)

        for _ in range(3):
            sql = enrich_sql(sql)
            sql = remove_unnecessary_joins(sql)
            sql = enforce_limit(sql)

            if not is_safe_sql(sql):
                return {"error": "Unsafe query blocked", "raw_sql": raw_sql}

            result, err = execute_sql(sql)

            if err:
                sql = clean_sql(fix_sql(err, sql, self.schema))
            else:
                memory.add(question, sql)
                return {"sql": sql, "result": result[:20]}

        return {"error": "failed after retries"}