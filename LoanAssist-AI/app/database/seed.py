from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from app.core.security import hasher
from app.database.models import Customer, Loan, EMI, Payment


def money(value):
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def seed(db):
    for i, (name, kind, amount) in enumerate([
        ("Asha Demo", "Personal", 500000), ("Ravi Demo", "Vehicle", 750000),
        ("Mira Demo", "Education", 300000)
    ], 1):
        customer_id = f"C-{i:03}"
        if db.get(Customer, customer_id):
            continue
        customer = Customer(id=customer_id, name=name, email=name.split()[0].lower() + "@example.test",
                            password_hash=hasher.hash("SyntheticDemo!42"))
        db.add(customer)
        loan = Loan(id=f"LN-{100+i}", customer=customer, loan_type=kind,
                    principal_amount=amount, interest_rate=12, application_date=date(2026, 8, 15),
                    outstanding_amount=amount, status="Active")
        db.add(loan)
        balance = Decimal(amount)
        rate = Decimal("0.01")
        regular = money(balance * rate / (1 - (1 + rate) ** -24))
        for month in range(24):
            offset = 8 + month
            due = date(2026 + offset // 12, offset % 12 + 1, 15)
            interest = money(balance * rate)
            payment = regular if month < 23 else balance + interest
            balance -= payment - interest
            ref = f"{i}-{month+1:02}"
            paid = month < 3
            db.add(EMI(id="EMI-" + ref, loan=loan, due_date=due, amount=payment,
                       status="Paid" if paid else "Scheduled"))
            if paid:
                loan.outstanding_amount = balance
                db.add(Payment(id="PAY-" + ref, loan=loan, amount=payment, payment_date=due,
                               status="Settled", reference_id="SYN-" + ref))
    db.commit()
