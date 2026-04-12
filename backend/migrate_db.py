import os
from sqlalchemy import text
from database import engine

def run_migrations():
    print("Starting manual database migrations...")
    try:
        with engine.begin() as conn:
            print("1. Adding profile picture capability...")
            try:
                conn.execute(text("ALTER TABLE users ADD COLUMN profile_pic_url VARCHAR(500) NULL;"))
                print("   - Added profile_pic_url to users.")
            except Exception as e:
                if "Duplicate column" in str(e):
                    print("   - profile_pic_url already exists.")
                else:
                    print(f"   - Ignored error adding profile_pic_url: {e}")
            
            print("2. Adding user shares capability...")
            create_share_table_query = """
            CREATE TABLE IF NOT EXISTS user_shares (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                share_token VARCHAR(100) NOT NULL UNIQUE,
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP NULL,
                INDEX idx_token (share_token),
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            ) ENGINE=InnoDB;
            """
            conn.execute(text(create_share_table_query))
            print("   - user_shares table is ready.")
            
        print("Migrations complete!")
    except Exception as e:
        print(f"Migration failed completely: {e}")

if __name__ == "__main__":
    run_migrations()
