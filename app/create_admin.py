import os
from sqlalchemy import text
from app.postgres.database import SessionLocal, engine, Base
from app.users.models import User
from app.users.hashing import get_password_hash
from app.products.models import BundleItemModel  # noqa: F401  (registers the table before create_all)
from app.products.crud import seed_types_and_flavours, backfill_slugs

def create_admin():
    Base.metadata.create_all(bind=engine)
    # create_all does not alter existing tables: add columns introduced later
    with engine.begin() as conn:
        conn.execute(text("ALTER TABLE products ADD COLUMN IF NOT EXISTS instructions VARCHAR"))
        conn.execute(text("ALTER TABLE products ADD COLUMN IF NOT EXISTS slug VARCHAR"))
        conn.execute(text("ALTER TABLE products ADD COLUMN IF NOT EXISTS ingredients VARCHAR"))
        conn.execute(text("ALTER TABLE products ADD COLUMN IF NOT EXISTS characteristics JSONB"))
        conn.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS ix_products_slug ON products (slug)"))
        conn.execute(text("ALTER TABLE IF EXISTS orders ADD COLUMN IF NOT EXISTS attribution JSON"))
        # older databases predate the human-readable order number
        conn.execute(text("ALTER TABLE IF EXISTS orders ADD COLUMN IF NOT EXISTS order_number VARCHAR"))
        conn.execute(text(
            "ALTER TABLE IF EXISTS orders ADD COLUMN IF NOT EXISTS privacy_policy_accepted BOOLEAN NOT NULL DEFAULT TRUE"
        ))
        conn.execute(text(
            "CREATE TABLE IF NOT EXISTS bundle_items ("
            "bundle_id VARCHAR NOT NULL REFERENCES products(id) ON DELETE CASCADE, "
            "item_product_id VARCHAR NOT NULL REFERENCES products(id) ON DELETE CASCADE, "
            "quantity INTEGER NOT NULL DEFAULT 1, "
            "PRIMARY KEY (bundle_id, item_product_id), "
            "CONSTRAINT ck_bundle_items_quantity_positive CHECK (quantity >= 1), "
            "CONSTRAINT ck_bundle_items_no_self CHECK (bundle_id <> item_product_id))"
        ))
    db = SessionLocal()
    try:
        seed_types_and_flavours(db)
        backfill_slugs(db)
        admin_email = os.environ.get("ADMIN_EMAIL", "admin@example.com")
        admin_username = os.environ.get("ADMIN_USERNAME", "admin")
        admin_password = os.environ.get("ADMIN_PASSWORD", "jhgMvjhgbyhb11@!")

        existing_admin = db.query(User).filter(User.email == admin_email).first()
        if existing_admin:
            print("Admin already exists. Deleting old admin...")
            db.delete(existing_admin)
            db.commit()

        print(f"Current users in database: {db.query(User).count()}")

        hashed_password = get_password_hash(admin_password)
        print(f"[create_admin] Generated Argon2 hash: {hashed_password}")

        admin = User(
            username=admin_username,
            email=admin_email,
            password=hashed_password,
            role=1,
            is_admin=True
        )

        db.add(admin)
        db.flush()
        print(f"Admin user flushed with ID: {admin.id}")
        db.commit()
        print("Transaction committed!")
        print(f"Users after commit: {db.query(User).count()}")
        print(f"Database URL: {engine.url}")
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_admin()
