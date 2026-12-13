# AI Delivery OS

AI Delivery OS is a small public demo built over four weekends. The end goal: read one business rule, have Claude turn it into test scenarios, generate and run the tests, and catch a planted bug, with human approval and an audit log at every step. This repo is at **weekend 1**: a tiny FastAPI + SQLite expense app that enforces one rule (*expense claims over $5,000 are rejected*, see `requirements/expense_limit.md`) and one hand-written test that checks it.

> **Intentional bug:** the app contains a deliberate bug in its expense limit check, so a claim over $5,000 can be approved. It is there on purpose for the demo, and the failing test in `tests/test_expense_limit.py` is expected to fail. Please don't open a PR to fix it.

## Install

Requires Python 3.11+.

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # not used yet; later weekends need ANTHROPIC_API_KEY
```

## Run the app

```bash
uvicorn expense_app.main:app --reload
```

Open http://127.0.0.1:8000 for the form and the list of claims. The JSON API is `POST /expenses` with `{"employee": "...", "description": "...", "amount": 123.45}` (amount in dollars); it returns `201` for an approved claim and `422` for a rejected one. Claims are stored in `expenses.db` (amounts as integer cents).

## Run the tests

```bash
pytest
```

Expected result: `tests/test_smoke.py` passes and `tests/test_expense_limit.py` **fails** because of the intentional bug.
