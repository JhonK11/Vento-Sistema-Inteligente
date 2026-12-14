
from sqlalchemy import text
from database import engine

with engine.connect() as conn:
    tables = [r[0] for r in conn.execute(text("SHOW TABLES;")).fetchall()]
    print(tables)

