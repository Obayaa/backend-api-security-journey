from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Mini Banking API - Week 1")

accounts_db = {
    "ACC001": {"owner": "Ama Mensah", "balance": 1500.00},
    "ACC002": {"owner": "Kwame Boateng", "balance": 3200.00},
}

class TransactionRequest(BaseModel):
    account_id: str
    amount: float = Field(..., gt=0, description="Must be greater than zero")


@app.get("/")
def health_check():
    return{"status": "online", "message": "Banking API Week 1 running"}

@app.get("/accounts/{account_id}")
def get_account(account_id: str):
    if account_id not in accounts_db:
        raise HTTPException(status_code=404, detail="Account not found")
    return {"account_id": account_id, **accounts_db[account_id]}

@app.post("/accounts/deposit")
def deposit_funds(payload: TransactionRequest):
    if payload.account_id not in accounts_db:
        raise HTTPException(status_code=404, detail="Account not found")
    accounts_db[payload.account_id]["balance"] += payload.amount
    return {
        "message": "Deposit successful",
        "new_balance": accounts_db[payload.account_id]["balance"],
    }
@app.post("/accounts/withdraw")
def withdraw_funds(payload: TransactionRequest):
    if payload.account_id not in accounts_db:
        raise HTTPException(status_code=404, detail="Account not found")
    if accounts_db[payload.account_id]["balance"] < payload.amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")
    accounts_db[payload.account_id]["balance"] -= payload.amount

    return {
        "message": "Withdrawal successful",
        "new_balance": accounts_db[payload.account_id]["balance"],
    }    