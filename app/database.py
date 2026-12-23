from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import text

import os
DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()

# def setup_db():
#     with engine.connect() as conn:
#         # Thiết lập mức độ cô lập giao dịch
#         conn.execute(text("SET SESSION TRANSACTION ISOLATION LEVEL REPEATABLE READ;"))

#         # Bật durability (ghi log ngay khi commit)
#         conn.execute(text("SET SESSION innodb_flush_log_at_trx_commit = 1;"))

#         # Commit các thay đổi 
#         conn.commit()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
