# Backend & API Security Journey (Dec 2026 – Sept 2027)

Documenting my progression from frontend engineering to backend systems, API architecture, and application security ahead of my MSc in Information Security Management. If i am fast enough, we might complete this before the set date.

## Roadmap Tracker

- [ ] **Month 1 (Dec):** FastAPI setup, HTTP/HTTPS mechanics, routing, and Pydantic request validation
- [ ] **Month 2 (Jan):** PostgreSQL schema design, SQL queries, and database transactions
- [ ] **Month 3 (Feb):** Authentication & Authorization (Password hashing, JWTs, OAuth2, RBAC)
- [ ] **Month 4–6 (Mar–May):** Production Banking Ledger API, webhooks, rate limiting, and Docker
- [ ] **Month 7–9 (Jun–Aug):** OWASP API Security Top 10 labs, Burp Suite testing, and security hardening

## How to Run

Each day lives in its own folder (`day-01-basics/`, `day-02-transfers/`, …) with its own `main.py`.

```bash
# from the project root, activate the virtual environment
source .venv/Scripts/activate   # Windows (Git Bash)
# .venv\Scripts\activate        # Windows (PowerShell / CMD)
# source .venv/bin/activate     # macOS/Linux

# go into the day you want and start the dev server (auto-reloads on save)
cd day-02-transfers
fastapi dev main.py
```

Then open http://127.0.0.1:8000/docs to test the endpoints in Swagger UI.

## Daily Log

### Day 1: Mini Banking API Foundations & Defensive Validation (`day-01-basics/`)

#### What I Built & Refactored

- Initialized a Python 3.11 virtual environment (`.venv`) and built my first FastAPI application (`main.py`) running on Uvicorn.
- Implemented four core banking endpoints:
  - `GET /` — API health check endpoint.
  - `GET /accounts/{account_id}` — Account lookup using path parameters.
  - `POST /accounts/deposit` — Crediting funds into an existing account.
  - `POST /accounts/withdraw` — Debiting funds with balance verification.
- Refactored my request schema into a reusable `TransactionRequest(BaseModel)` shared across both deposit and withdrawal routes (`deposit_funds` and `withdraw_funds`) to keep validation consistent and avoid duplicate code.

#### Key Findings & What I Learned

1. **Never Trust Raw Client Input (`BaseModel` & `Field`):**
   - Learned how Pydantic acts as a strict gatekeeper before business logic executes. Using `Field(..., gt=0)` makes `amount` strictly required (`...`) and blocks zero or negative values (`gt=0`).
   - _Security takeaway:_ Without `gt=0`, a malicious user sending `-500` to `/withdraw` could invert the arithmetic (`balance - (-500)`) and secretly credit their own account.
2. **Intentional Error Handling (`HTTPException` vs. Automatic Errors):**
   - Understood the difference between errors my code explicitly catches vs. framework/server errors:
     - `404 Not Found` when an `account_id` does not exist.
     - `400 Bad Request` when a withdrawal exceeds the available balance (`Insufficient funds`).
     - `422 Unprocessable Entity` automatically returned by FastAPI when JSON types or `Field` rules fail.
     - `500 Internal Server Error` left to the server for unexpected crashes—never manually raised for normal business checks, and never exposing raw stack traces to clients.
3. **Interactive API Testing with Swagger UI (`/docs`):**
   - Verified every endpoint and edge case directly through FastAPI's auto-generated `/docs` interface—confirming valid transactions (`200 OK`), overdraft blocks (`400`), missing accounts (`404`), and invalid amounts (`422`).
4. **Why Floating-Point Numbers Are Risky in Banking (Next Improvement):**
   - Discovered that standard Python `float` types can introduce binary rounding inaccuracies in financial calculations. In upcoming modules, monetary values will transition to Python's `Decimal` type (or integer pesewas) alongside database transactions.

### Day 2: Secure Account-to-Account Transfers (`day-02-transfers/`)

#### What I Built

- Created a `TransferRequest(BaseModel)` schema with three required fields: `from_account_id`, `to_account_id`, and `amount` (`Field(..., gt=0)`).
- Implemented `POST /accounts/transfer`, which runs every security check **before** any balance is touched:
  1. **Positive amount** — enforced by Pydantic (`gt=0`) → `422`.
  2. **Both accounts must exist** — source and destination are verified first → `404`.
  3. **Self-transfer block** — `from_account_id == to_account_id` is rejected → `400`.
  4. **Sufficient funds** — source balance must cover the amount → `400`.
- Only after all checks pass does it debit the source account and credit the destination account.

#### Key Findings & What I Learned

1. **Validate Everything Before Moving Money (Order Matters):**
   - If money is deducted from `ACC001` before confirming that `ACC999` exists, the funds vanish. All checks run first; the two balance updates happen together at the end.
2. **Why Self-Transfers Are Blocked:**
   - In real banking systems, self-transfers pollute transaction logs, can trigger fake rewards/cashback, and can be used to bypass daily velocity rules.
3. **Don't Leak Other Users' Data (Excessive Data Exposure):**
   - My first version returned the **destination** account's new balance to the sender. A sender should never see someone else's balance, so the response now only returns the transferred amount and the **source** account's new balance.
4. **Naming Consistency Prevents Crashes:**
   - A casing typo (`to_Account_id` vs. `to_account_id`) between my schema and route logic caused an `AttributeError` and a `500 Internal Server Error`. Reading the traceback from the bottom up pointed straight to the bad line. I standardized all field names and response keys to `snake_case`.
5. **Test Cases Verified in `/docs`:**
   - Valid transfer: 500 from `ACC001` → `ACC002` → `200 OK`.
   - Self-transfer attack: 100 from `ACC001` → `ACC001` → `400 Bad Request`.
   - Ghost recipient: 100 from `ACC001` → `ACC999` → `404 Not Found` (and `ACC001`'s balance did not drop).
   - Overdraft: 99999 from `ACC001` → `ACC002` → `400 Bad Request`.
