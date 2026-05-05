from app import app
from models.db import db, Transaction

def clear_database():
    with app.app_context():
        try:
            count = Transaction.query.count()

            if count == 0:
                print("⚠️ Database already empty.")
                return

            Transaction.query.delete()
            db.session.commit()

            print(f"✅ Successfully deleted {count} transactions.")

        except Exception as e:
            db.session.rollback()
            print("❌ Error clearing database:", e)


if __name__ == "__main__":
    clear_database()