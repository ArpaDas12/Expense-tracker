"""Database er current data diye expenses.json file ta update kore ."""
import json
import logging
import os
import tempfile
import threading
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from models import ExpenseDB

logger = logging.getLogger(__name__)


JSON_PATH = Path(__file__).parent / "expenses.json"
_lock = threading.Lock()  


def sync_json(db: Session) -> bool:
    
    rows = db.scalars(select(ExpenseDB).order_by(ExpenseDB.id)).all()
    data = {row.id: row.to_dict() for row in rows}

    with _lock:
        tmp_path = None
        try:
            # age temp file e lekha, tarpor replace -> majhpothe fail korle purano file thik thake
            fd, tmp_path = tempfile.mkstemp(dir=JSON_PATH.parent, suffix=".tmp")
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False, default=float)
            os.replace(tmp_path, JSON_PATH)
            return True
        except Exception:
            logger.exception("expenses.json update kora gelo na")
            if tmp_path and os.path.exists(tmp_path):
                os.remove(tmp_path)
            return False