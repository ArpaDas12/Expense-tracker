from datetime import date
from decimal import Decimal
from sqlalchemy import String,Numeric,Date,Text
from sqlalchemy.orm import Mapped,mapped_column
from database import Base

class ExpenseDB(Base):
    __tablename__="expenses"
    id:Mapped[str]=mapped_column(String(20),primary_key=True)
    name:Mapped[str]=mapped_column(String(200),nullable=False)
    amount:Mapped[Decimal]=mapped_column(Numeric(12,2),nullable=False)
    category:Mapped[str]=mapped_column(String(100),nullable=False)
    date:Mapped[date]=mapped_column(Date,nullable=False)
    description:Mapped[str]=mapped_column(Text,nullable=False,default="")


    def to_dict(self):
        return {
            "name":self.name,
            "amount":self.amount,
            "category":self.category,
            "date":self.date.isoformat(),
            "description":self.description,
        }