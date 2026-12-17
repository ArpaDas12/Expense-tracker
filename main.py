from fastapi import FastAPI,HTTPException,Path
import json
from pydantic import BaseModel,Field
from typing import Annotated,Optional
app=FastAPI()



class Expense(BaseModel):
    id: Annotated[str,Field(...,description="Expence ID is required",example='E001')]
    name: Annotated[str,Field(...,description="Name of the expense",example='Lunch')]
    amount: Annotated[int,Field(...,description="Amount of the expense",example='500')]
    category: Annotated[str,Field(...,description="Expence ID is required",example='Food')]
    date: Annotated[str,Field(...,description="Date of the expense",example='2026-12-02')]
    description: Annotated[str,Field(...,description="Description of the expense",example='the food quality is good.')]


class ExpenseUpdate(BaseModel):
    name: Annotated[Optional[str],Field(default=None)]
    amount: Annotated[Optional[int],Field(default=None)]
    category: Annotated[Optional[str],Field(default=None)]
    date: Annotated[Optional[str],Field(default=None)]
    description: Annotated[Optional[str],Field(default=None)]




def load_data():
    with open('expenses.json','r') as f :
        data=json.load(f)
    return data

def save_data(data):
    with open('expenses.json','w') as f :
        json.dump(data,f)

@app.get("/")
def view():
    return "hello world"

@app.get("/about")
def view():
    return "This is our about page."


@app.get("/view")
def view_expenses():
    data=load_data()
    return data

@app.get("/view/{expense_id}")
def view_expense(expense_id : str=Path(...,description="Expence ID is required",example='E001')):
    data=load_data()
    if expense_id in data:
        return data[expense_id]
    else:
        raise HTTPException(status_code=404,detail="Expense not found with this id.")

# url jamon dakhai /sort?sorted_by=amount&order=asc 
@app.get("/sort")
def view_sorted_expenses(sorted_by : str,order : str):
    data=load_data()
    sorted_data=list(data.values())
    if order=='asc':
        sorted_data.sort(key= lambda x:x[sorted_by])
    else:
        sorted_data.sort(key= lambda x:x[sorted_by],reverse=True)
    return sorted_data

@app.post("/create")
def create_expense(expense:Expense):
    data=load_data()
    if expense.id in data:
        raise HTTPException(status_code=400,detail="Expense id already exists.")
    data[expense.id]=expense.model_dump(exclude=['id'])
    save_data(data)


@app.put("/edit/{expense_id}")
def update_expense(expense:ExpenseUpdate,expense_id:str):
    data=load_data()
    if expense_id in data:
        data[expense_id].update(expense.model_dump(exclude_unset=True))
        save_data(data)
    else:
        raise HTTPException(status_code=404,detail="Expense not found with this id.")

@app.delete("/delete/{expense_id}")
def delete_expense(expense_id:str):
    data=load_data()
    if expense_id in data:
        del data[expense_id]
        save_data(data)
    else:
        raise HTTPException(status_code=404,detail="Expense not found with this id.")



