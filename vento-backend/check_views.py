
from sqlalchemy import text
from database import engine

with engine.connect() as conn:
    for v in ['v_clasificacion_abc_vigente', 'v_stock_disponible', 'v_ventas_diarias']:
        print(f'-- {v} --')
        print([(r[0], r[1]) for r in conn.execute(text(f"DESCRIBE {v};")).fetchall()])

