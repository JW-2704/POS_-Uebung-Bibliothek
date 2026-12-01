
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi_restful.cbv import cbv
from pydantic import BaseModel

JSON_FILE = Path(__file__).parent.parent.parent / "04-01_library_testdata_v2.json"

router = APIRouter(prefix="", tags=["Loan"])


class CreateLoanRequest(BaseModel):
    bookId: int
    userId: int


class UpdateLoanRequest(BaseModel):
    returnedAt: datetime
    status: str


class Loan(BaseModel):
    id: int
    bookId: int
    userId: int
    borrowedAt: datetime
    dueDate: datetime
    returnedAt: datetime | None
    status: str


def load_data():
    with open(JSON_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_data(data):
    with open(JSON_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


@cbv(router)
class LoanAPI:

    @router.post("/loans",response_model=Loan, status_code=201)
    def loan_book(self, request: CreateLoanRequest):
        data = load_data()

        data.setdefault("loans", [])

        book = next((b for b in data["books"] if b["id"] == request.bookId), None)

        if book is None:
            raise HTTPException(status_code=404, detail="Book not found")

        if not book["isAvailable"]:
            raise HTTPException(status_code=400, detail="Book is not available")

        new_id = max((loan["id"] for loan in data["loans"]), default=0) + 1

        borrowed_at = datetime.now(timezone.utc)
        due_date = borrowed_at + timedelta(days=28)

        new_loan = {
            "id": new_id,
            "bookId": request.bookId,
            "userId": request.userId,
            "borrowedAt": borrowed_at.isoformat(),
            "dueDate": due_date.isoformat(),
            "returnedAt": None,
            "status": "ACTIVE"
        }

        data["loans"].append(new_loan)

        book["isAvailable"] = False

        save_data(data)

        return new_loan

    @router.patch("/loans/{id}", response_model=Loan)
    def return_book(self, id: int, request: UpdateLoanRequest):
        data = load_data()

        loan = next((l for l in data.get("loans", []) if l["id"] == id), None)

        if loan is None:
            raise HTTPException(status_code=404, detail="Loan not found")

        if loan["status"] not in ["ACTIVE", "OVERDUE"]:
            raise HTTPException(status_code=400, detail="Loan already returned")

        if request.status != "RETURNED":
            raise HTTPException(status_code=400, detail="Status must be RETURNED")

        book = next((b for b in data["books"] if b["id"] == loan["bookId"]), None)

        if book is None:
            raise HTTPException(status_code=404, detail="Book not found")

        loan["returnedAt"] = request.returnedAt.isoformat()
        loan["status"] = "RETURNED"

        book["isAvailable"] = True

        save_data(data)

        return loan
