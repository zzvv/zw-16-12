"""
数据库迁移脚本：为 skus 表添加 low_stock_threshold 字段
运行方式：python migrate_add_low_stock_threshold.py
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from sqlalchemy import text
from app.core.database import engine

def migrate():
    with engine.connect() as conn:
        try:
            conn.execute(text("""
                ALTER TABLE skus 
                ADD COLUMN low_stock_threshold INT NOT NULL DEFAULT 10 
                AFTER warning_days
            """))
            conn.commit()
            print("✅ 迁移成功：已为 skus 表添加 low_stock_threshold 字段")
        except Exception as e:
            if "Duplicate column name" in str(e):
                print("ℹ️  字段已存在，跳过迁移")
            else:
                print(f"❌ 迁移失败：{e}")
                raise

if __name__ == "__main__":
    migrate()
