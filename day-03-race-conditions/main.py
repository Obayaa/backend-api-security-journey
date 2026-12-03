import time
import threading
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Banking Transfers API - Day 2")

accounts_db = {
    "ACC001": {"owner": "Ama Mensah", "balance": 1500.00},
    "ACC002": {"owner": "Kwame Boateng", "balance": 3200.00},
}

transfer_lock = threading.Lock()  # Lock to prevent race conditions

class TransferRequest(BaseModel):
    from_account_id: str
    to_account_id: str
    amount: float = Field(..., gt=0, description="Transfer amount must be greater than zero")

@app.post("/accounts/transfer")
def transfer_funds(payload: TransferRequest):
    if payload.from_account_id not in accounts_db:
        raise HTTPException(status_code=404, detail="Source account not found")
    if payload.to_account_id not in accounts_db:
        raise HTTPException(status_code=404, detail="Destination account not found")
    if payload.to_account_id == payload.from_account_id:
        raise HTTPException(status_code=400, detail="Cannot transfer to the same account")
    
    # Check balance
    with transfer_lock:  # Acquire lock to prevent race conditions
        if accounts_db[payload.from_account_id]["balance"] < payload.amount:
            raise HTTPException(status_code=400, detail="Insufficient funds in source account")
        
        # Simulate database latency so two requests can overlap
        time.sleep(0.2)

        
        
        # Perform the transfer i.e. Update balances
        accounts_db[payload.from_account_id]["balance"] -= payload.amount
        accounts_db[payload.to_account_id]["balance"] += payload.amount

    return {
        "message": "Transfer successful",
        "transferred_amount": payload.amount,
        "new_balance_of_source_account": accounts_db[payload.from_account_id]["balance"],
    }
