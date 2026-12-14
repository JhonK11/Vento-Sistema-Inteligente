
from sqlalchemy import text
from database import engine

with engine.connect() as conn:
    print(conn.execute(text("SHOW CREATE PROCEDURE sp_registrar_compra;")).fetchone()[2])
    print([(r[0], r[1]) for r in conn.execute(text("DESCRIBE compras;")).fetchall()])

