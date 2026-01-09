"""
Migration script to add health data fields to users table.
Run this script once to update the database schema.
"""
import os
from sqlalchemy import create_engine, text, inspect
from dotenv import load_dotenv

load_dotenv()

def migrate_database():
    """Add missing columns to users table if they don't exist"""
    db_url = os.getenv("DATABASE_URL", "mysql+pymysql://root:YOUR_PASSWORD@127.0.0.1:3306/health_assistant_db?charset=utf8mb4")
    
    engine = create_engine(db_url, pool_pre_ping=True)
    
    with engine.connect() as conn:
        # Check which columns exist
        inspector = inspect(engine)
        columns = [col['name'] for col in inspector.get_columns('users')]
        
        print("Existing columns:", columns)
        
        # Add missing columns
        columns_to_add = [
            ("age", "INTEGER NULL"),
            ("height_cm", "FLOAT NULL"),
            ("weight_kg", "FLOAT NULL"),
            ("fitness_level", "VARCHAR(20) NULL"),
            ("goal", "VARCHAR(50) NULL"),
        ]
        
        for col_name, col_type in columns_to_add:
            if col_name not in columns:
                try:
                    alter_sql = f"ALTER TABLE users ADD COLUMN {col_name} {col_type}"
                    print(f"Adding column {col_name}...")
                    conn.execute(text(alter_sql))
                    conn.commit()
                    print(f"✓ Added column {col_name}")
                except Exception as e:
                    print(f"✗ Error adding column {col_name}: {e}")
            else:
                print(f"✓ Column {col_name} already exists")
    
    print("\nMigration completed!")

if __name__ == "__main__":
    migrate_database()

