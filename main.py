import datetime
import json
from typing import Optional
from fastapi import Depends, FastAPI,HTTPException, Path
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import Base,engine,SessionLocal, get_db
from models import ExpenseDB
from json_sync import sync_json

app=FastAPI()

# Database e "expenses" table na thakle eta baniye dey
Base.metadata.create_all(bind=engine)
# SORTABLE_FIELDS={"name","amount","category","date","description"}



class Expense(BaseModel):
    id: str
    name: str
    amount: float
    category: str
    date: datetime.date
    description: str


class ExpenseUpdate(BaseModel):
    name: Optional[str]=None
    amount: Optional[float]=None
    category: Optional[str]=None
    date: Optional[datetime.date]=None
    description: Optional[str]=None




def load_data():
    with open('expenses.json','r') as f :
        data=json.load(f)
    return data

def save_data(data):
    with open('expenses.json','w') as f :
        json.dump(data,f)

@app.get("/")
def home():
    return "hello world"

@app.get("/about")
def about():
    return "This is our about page."


@app.get("/view")
def view_expenses(db: Session=Depends(get_db)):
    rows=db.query(ExpenseDB).order_by(ExpenseDB.id).all()
    results={}
    for row in rows:
        results[row.id]=row.to_dict()
    return results


@app.get("/view/{expense_id}")
def view_expense(expense_id : str=Path(...,description="Expence ID is required",example='E001'),db:Session=Depends(get_db)):
    row=db.query(ExpenseDB).filter(ExpenseDB.id==expense_id).first()
    if row is None:
        raise HTTPException(status_code=404,detail="Expense not found with this id.")
    else:
        return row.to_dict()

# url jamon dakhai /sort?sorted_by=amount&order=asc 
@app.get("/sort")
def view_sorted_expenses(sorted_by : str,order : str,db:Session=Depends(get_db)):
    # data=load_data()
    # sorted_data=list(data.values())
    # if order=='asc':
    #     sorted_data.sort(key= lambda x:x[sorted_by])
    # else:
    #     sorted_data.sort(key= lambda x:x[sorted_by],reverse=True)
    # return sorted_data
    sort_fields=["name","amount","category","date","description"]
    if sorted_by not in sort_fields:
        raise HTTPException(status_code=400,detail="please select a valid sort field.")
    if order not in ["asc","desc"]:
        raise HTTPException(status_code=400,detail="order must be asc or desc.")

    column=getattr(ExpenseDB,sorted_by)
    if order=="desc":
        column=column.desc()

    rows=db.query(ExpenseDB).order_by(column).all()

    result={}

    for row in rows:
        result[row.id]=row.to_dict()
    return result






@app.post("/create")
def create_expense(expense:Expense,db:Session=Depends(get_db)):
    # data=load_data()
    # if expense.id in data:
    #     raise HTTPException(status_code=400,detail="Expense id already exists.")
    # data[expense.id]=expense.model_dump(exclude=['id'])
    # save_data(data)
    existing=db.query(ExpenseDB).filter(ExpenseDB.id==expense.id).first()
    if existing is not None:
        raise HTTPException(status_code=400,detail="Expense id already exists.")
    new_row=ExpenseDB(
        id=expense.id,
        name=expense.name,
        amount=expense.amount,
        category=expense.category,
        date=expense.date,
        description=expense.description,
    )
    db.add(new_row)   #add new row
    db.commit()  #database a save
    sync_json(db)

    return {"message":"New Expense Created.","id":expense.id}



@app.put("/edit/{expense_id}")
def update_expense(expense:ExpenseUpdate,expense_id:str,db:Session=Depends(get_db)):
    # data=load_data()
    # if expense_id in data:
    #     data[expense_id].update(expense.model_dump(exclude_unset=True))
    #     save_data(data)
    # else:
    #     raise HTTPException(status_code=404,detail="Expense not found with this id.")
    existing=db.query(ExpenseDB).filter(ExpenseDB.id==expense_id).first()
    if existing is None:
        raise HTTPException(status_code=404,detail="Expense not found with this id.")
    if expense.name is not None:
        existing.name=expense.name
    if expense.amount is not None:
        existing.amount=expense.amount
    if expense.category is not None:
        existing.category=expense.category
    if expense.date is not None:
        existing.date=expense.date
    if expense.description is not None:
        existing.description=expense.description

    db.commit()
    sync_json(db)
    return {"mesage":"expense update successfully","id":expense_id}
        


@app.delete("/delete/{expense_id}")
def delete_expense(expense_id:str,db:Session=Depends(get_db)):
    # data=load_data()
    # if expense_id in data:
    #     del data[expense_id]
    #     save_data(data)
    # else:
    #     raise HTTPException(status_code=404,detail="Expense not found with this id.")
    existing=db.query(ExpenseDB).filter(ExpenseDB.id==expense_id).first()
    if existing is None:
        raise HTTPException(status_code=404,detail="Expense not found with this id.")
    db.delete(existing)
    db.commit()
    sync_json(db)
    return {"message":"Expense deleted successfully.","id":expense_id}




