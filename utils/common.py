import uuid
import random
from datetime import datetime

def generate_uuid() -> str:
    return str(uuid.uuid4())

def generate_reference(prefix: str) -> str:
    return f"{prefix}{datetime.now().strftime('%Y%m%d%H%M%S')}{random.randint(1000,9999)}"

def generate_customer_number() -> str:
    return generate_reference("CUST")

def generate_account_number() -> str:
    return "".join(random.choices("0123456789", k=12))

def generate_transaction_reference() -> str:
    return generate_reference("TXN")

def generate_loan_number() -> str:
    return generate_reference("LOAN")

def generate_card_number() -> str:
    return "".join(random.choices("0123456789", k=16))