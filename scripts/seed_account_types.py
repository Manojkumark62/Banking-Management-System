from database import engine
from sqlalchemy import text


def seed():
    defaults = [
        ("SAVINGS", 100.0, 3.5, 50000),
        ("CURRENT", 0.0, 0.0, 100000),
    ]
    created = 0
    # use a transaction context to ensure inserts are committed
    with engine.begin() as conn:
        for (name, min_bal, rate, limit) in defaults:
            # check existence
            row = conn.execute(text("SELECT id FROM account_types WHERE account_name = :name"), {"name": name}).fetchone()
            if not row:
                conn.execute(
                    text(
                        "INSERT INTO account_types (account_name, minimum_balance, interest_rate, withdrawal_limit, status) VALUES (:name, :min_bal, :rate, :limit, 'ACTIVE')"
                    ),
                    {"name": name, "min_bal": min_bal, "rate": rate, "limit": limit},
                )
                created += 1
    print(f"Seeded {created} account types")


if __name__ == '__main__':
    seed()
