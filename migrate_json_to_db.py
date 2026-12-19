"""expenses.json er sob data PostgreSQL e ekbar import kore.
Run:  python migrate_json_to_db.py
(duibar run korleo duplicate hobe na - jei id already ache seta skip hoy)
"""
import json
from datetime import date
from database import Base, engine, SessionLocal
from models import ExpenseDB

Base.metadata.create_all(bind=engine)

with open("expenses.json", "r", encoding="utf-8") as f:
    data = json.load(f)

db = SessionLocal()
added = skipped = 0
try:
    for exp_id, e in data.items():
        if db.get(ExpenseDB, exp_id):
            skipped += 1
            continue
        db.add(ExpenseDB(
            id=exp_id,
            name=e["name"],
            amount=e["amount"],
            category=e["category"],
            date=date.fromisoformat(e["date"]),
            description=e.get("description", ""),
        ))
        added += 1
    db.commit()
finally:
    db.close()

print(f"Done. Added: {added}, Skipped (already exists): {skipped}")