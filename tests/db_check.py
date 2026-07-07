from database import engine
import traceback

try:
    with engine.connect() as conn:
        conn.execute("SELECT 1")
        print("DB CONNECT: OK")
except Exception as e:
    traceback.print_exc()
    print("DB CONNECT: ERROR ->", repr(e))
