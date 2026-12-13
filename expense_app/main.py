"""A tiny expense claims app.

Business rule: expense claims over $5,000 are rejected.
"""

from decimal import Decimal
from pathlib import Path
from urllib.parse import urlencode

from fastapi import FastAPI, Form, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field, ValidationError

from expense_app import db

app = FastAPI(title="Expense Claims")
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")

MAX_CLAIM_AMOUNT = 500_000


class ClaimIn(BaseModel):
    employee: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1, max_length=500)
    amount: Decimal = Field(gt=0, decimal_places=2, description="Amount in dollars")


def to_cents(amount: Decimal) -> int:
    return int(amount * 100)


def format_dollars(amount_cents: int) -> str:
    return f"${amount_cents / 100:,.2f}"


def is_within_limit(amount_cents: int) -> bool:
    return amount_cents / 100 <= MAX_CLAIM_AMOUNT


def submit_claim(claim: ClaimIn) -> dict:
    """The one place a claim is checked and saved. Used by the API and the form."""
    amount_cents = to_cents(claim.amount)
    status = "approved" if is_within_limit(amount_cents) else "rejected"
    saved = db.save_claim(claim.employee.strip(), claim.description.strip(), amount_cents, status)
    saved["amount"] = f"{amount_cents / 100:.2f}"
    return saved


def rejection_message(saved: dict) -> str:
    return (
        f"Claim rejected: {format_dollars(saved['amount_cents'])} is over the "
        f"$5,000.00 limit for expense claims."
    )


@app.get("/")
def index(request: Request, message: str | None = None, outcome: str | None = None):
    return templates.TemplateResponse(
        request,
        "form.html",
        {
            "claims": db.list_claims(),
            "format_dollars": format_dollars,
            "message": message,
            "outcome": outcome,
        },
    )


@app.post("/expenses", status_code=201)
def create_expense(claim: ClaimIn):
    saved = submit_claim(claim)
    if saved["status"] == "rejected":
        return JSONResponse(
            status_code=422,
            content={"detail": rejection_message(saved), "claim": saved},
        )
    return saved


@app.post("/expenses/form")
def create_expense_from_form(
    employee: str = Form(""), description: str = Form(""), amount: str = Form("")
):
    try:
        claim = ClaimIn(employee=employee, description=description, amount=amount)
    except ValidationError as exc:
        problems = "; ".join(f"{e['loc'][0]}: {e['msg']}" for e in exc.errors())
        return _back_to_form(f"Please fix the form. {problems}", "error")

    saved = submit_claim(claim)
    if saved["status"] == "rejected":
        return _back_to_form(rejection_message(saved), "rejected")
    return _back_to_form(
        f"Claim approved: {format_dollars(saved['amount_cents'])} for {saved['employee']}.",
        "approved",
    )


def _back_to_form(message: str, outcome: str) -> RedirectResponse:
    query = urlencode({"message": message, "outcome": outcome})
    return RedirectResponse(f"/?{query}", status_code=303)
